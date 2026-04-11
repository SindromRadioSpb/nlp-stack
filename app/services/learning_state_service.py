from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.dto.learning import LearningEventDTO, LearningStateDTO, SRSCardDTO
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class LearningStateService:
    SRS_SOURCE_TYPE = "text_unit"
    ACTION_CONTINUE = "continue_reading"
    ACTION_PRACTICE = "practice"
    ACTION_REVIEW_DUE = "review_due"

    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def get_state(
        self,
        *,
        learner_id: str,
        package_id: str,
    ) -> LearningStateDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            state = await uow.learning_states.get_state(learner_id, package_id)
            if state is None:
                return None
            return LearningStateDTO.model_validate(state.to_dict())

    async def list_states(
        self,
        *,
        learner_id: str,
        limit: int = 100,
        skip: int = 0,
    ) -> list[LearningStateDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            rows = await uow.learning_states.list_for_learner(
                learner_id=learner_id,
                limit=limit,
                offset=skip,
            )
            return [LearningStateDTO.model_validate(item.to_dict()) for item in rows]

    async def list_events(
        self,
        *,
        learner_id: str,
        package_id: str | None = None,
        limit: int = 50,
        skip: int = 0,
    ) -> list[LearningEventDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            rows = await uow.learning_events.get_for_learner(
                learner_id=learner_id,
                package_id=package_id,
                limit=limit,
                offset=skip,
            )
            return [LearningEventDTO.model_validate(item.to_dict()) for item in rows]

    async def get_due_srs_queue(
        self,
        *,
        learner_id: str,
        package_id: str | None = None,
        limit: int = 50,
    ) -> list[SRSCardDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            now = datetime.now(timezone.utc).isoformat()
            if package_id is None:
                rows = await uow.srs_cards.get_due_queue(
                    learner_id=learner_id,
                    now=now,
                    limit=limit,
                )
            else:
                rows = await uow.srs_cards.get_due_queue_for_package(
                    learner_id=learner_id,
                    package_id=package_id,
                    now=now,
                    limit=limit,
                )
            return [SRSCardDTO.model_validate(item.to_dict()) for item in rows]

    async def update_progress(
        self,
        *,
        package_id: str,
        learner_id: str,
        completion_percent: float,
        current_text_unit_id: str | None,
        next_recommended_action: str | None,
    ) -> LearningStateDTO:
        self._validate_completion_percent(completion_percent)
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            now = datetime.now(timezone.utc)
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise ValueError(f"Package {package_id} not found.")
            if package.status != "published":
                raise ValueError("Progress can be updated only for published packages.")

            if current_text_unit_id is not None:
                text_unit = await uow.text_units.get_by_id(current_text_unit_id)
                if text_unit is None:
                    raise ValueError(
                        f"Text unit {current_text_unit_id} does not exist."
                    )
                if text_unit.package_id != package_id:
                    raise ValueError(
                        "Current text unit does not belong to the requested package."
                    )

            resolved_action = next_recommended_action or self._default_next_action(
                completion_percent
            )
            queue_created = False
            if current_text_unit_id is not None and resolved_action in {
                self.ACTION_PRACTICE,
                self.ACTION_REVIEW_DUE,
            }:
                await uow.srs_cards.upsert(
                    learner_id=learner_id,
                    source_ref_type=self.SRS_SOURCE_TYPE,
                    source_ref_id=current_text_unit_id,
                    due_at=now.isoformat(),
                )
                queue_created = True

            effective_next_action = await self._resolve_next_action(
                uow=uow,
                learner_id=learner_id,
                package_id=package_id,
                fallback_action=resolved_action,
                now=now,
            )
            state = await uow.learning_states.upsert(
                learner_id=learner_id,
                package_id=package_id,
                current_text_unit_id=current_text_unit_id,
                completion_percent=completion_percent,
                weak_spots_json=[],
                next_recommended_action=effective_next_action,
                last_seen_at=now.isoformat(),
            )
            await uow.learning_events.log(
                learning_event_id=f"le-{uuid4().hex[:12]}",
                learner_id=learner_id,
                package_id=package_id,
                event_type="progress_updated",
                payload={
                    "completion_percent": completion_percent,
                    "current_text_unit_id": current_text_unit_id,
                    "next_recommended_action": effective_next_action,
                    "actor_id": learner_id,
                    "source": "api.readings.progress",
                    "recommendation_logic_version": "v1",
                    "recorded_at": now.isoformat(),
                },
            )
            if queue_created:
                await uow.learning_events.log(
                    learning_event_id=f"le-{uuid4().hex[:12]}",
                    learner_id=learner_id,
                    package_id=package_id,
                    event_type="srs_card_queued",
                    payload={
                        "source_ref_type": self.SRS_SOURCE_TYPE,
                        "source_ref_id": current_text_unit_id,
                        "next_recommended_action": effective_next_action,
                        "actor_id": learner_id,
                        "source": "service.learning_state.srs_queue",
                        "recommendation_logic_version": "v1",
                        "recorded_at": now.isoformat(),
                    },
                )
            await uow.commit()
            return LearningStateDTO.model_validate(state.to_dict())

    async def review_srs_card(
        self,
        *,
        learner_id: str,
        card_id: str,
        outcome: str,
    ) -> SRSCardDTO:
        normalized_outcome = outcome.strip().lower()
        if normalized_outcome not in {"again", "good"}:
            raise ValueError("SRS outcome must be one of: again, good.")

        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            now = datetime.now(timezone.utc)
            card = await uow.srs_cards.get_by_id(card_id)
            if card is None:
                raise LookupError(f"SRS card {card_id} not found.")
            if card.learner_id != learner_id:
                raise PermissionError("Actor cannot review another learner SRS card.")
            if card.source_ref_type != self.SRS_SOURCE_TYPE:
                raise ValueError("Only text-unit SRS cards are supported.")

            text_unit = await uow.text_units.get_by_id(card.source_ref_id)
            if text_unit is None:
                raise ValueError("SRS card points to missing text unit.")

            if normalized_outcome == "again":
                review_stage = 0
                ease_factor = max(float(card.ease_factor) - 0.2, 1.3)
                due_at = (now + timedelta(minutes=30)).isoformat()
                lapse_count = card.lapse_count + 1
            else:
                review_stage = card.review_stage + 1
                ease_factor = min(float(card.ease_factor) + 0.15, 3.0)
                due_at = (
                    now + timedelta(days=self._days_until_next_review(review_stage))
                ).isoformat()
                lapse_count = card.lapse_count

            updated = await uow.srs_cards.update_review(
                card_id,
                review_stage=review_stage,
                ease_factor=ease_factor,
                due_at=due_at,
                lapse_count=lapse_count,
            )
            if updated is None:
                raise LookupError(f"SRS card {card_id} not found.")

            state = await uow.learning_states.get_state(
                learner_id, text_unit.package_id
            )
            effective_next_action = await self._resolve_next_action(
                uow=uow,
                learner_id=learner_id,
                package_id=text_unit.package_id,
                fallback_action=self.ACTION_CONTINUE,
                now=now,
            )
            if state is not None:
                await uow.learning_states.upsert(
                    learner_id=state.learner_id,
                    package_id=state.package_id,
                    current_text_unit_id=state.current_text_unit_id,
                    completion_percent=state.completion_percent,
                    weak_spots_json=state.weak_spots_json,
                    next_recommended_action=effective_next_action,
                    last_seen_at=now.isoformat(),
                )

            await uow.learning_events.log(
                learning_event_id=f"le-{uuid4().hex[:12]}",
                learner_id=learner_id,
                package_id=text_unit.package_id,
                event_type="srs_review_recorded",
                payload={
                    "srs_card_id": card_id,
                    "source_ref_id": card.source_ref_id,
                    "outcome": normalized_outcome,
                    "review_stage": review_stage,
                    "ease_factor": ease_factor,
                    "next_recommended_action": effective_next_action,
                    "actor_id": learner_id,
                    "source": "api.readings.srs.review",
                    "recommendation_logic_version": "v1",
                    "recorded_at": now.isoformat(),
                },
            )
            await uow.commit()
            return SRSCardDTO.model_validate(updated.to_dict())

    def describe_next_action(
        self,
        *,
        next_action: str | None,
        has_due_cards: bool,
        progress_percent: float,
    ) -> str:
        if has_due_cards or next_action == self.ACTION_REVIEW_DUE:
            return "Review due cards before continuing into the next reading segment."
        if next_action == self.ACTION_PRACTICE:
            return "Practice the current unit before moving further in the package."
        if progress_percent >= 100:
            return "Reading pass is complete; continue with review to keep the loop repeatable."
        return "Continue reading and save the next checkpoint."

    async def record_progress_rejection(
        self,
        *,
        learner_id: str,
        requested_package_id: str,
        reason: str,
        completion_percent: float | None = None,
        current_text_unit_id: str | None = None,
    ) -> None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            learner = await uow.users.get_by_id(learner_id)
            if learner is None:
                return
            package = await uow.content_packages.get_by_id(requested_package_id)
            package_id = package.package_id if package is not None else None
            await uow.learning_events.log(
                learning_event_id=f"le-{uuid4().hex[:12]}",
                learner_id=learner_id,
                package_id=package_id,
                event_type="progress_update_rejected",
                payload={
                    "reason": reason,
                    "requested_package_id": requested_package_id,
                    "completion_percent": completion_percent,
                    "current_text_unit_id": current_text_unit_id,
                    "actor_id": learner_id,
                    "source": "api.readings.progress",
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()

    @staticmethod
    def _default_next_action(completion_percent: float) -> str:
        if completion_percent >= 100:
            return LearningStateService.ACTION_REVIEW_DUE
        if completion_percent >= 60:
            return LearningStateService.ACTION_PRACTICE
        return LearningStateService.ACTION_CONTINUE

    @staticmethod
    def _validate_completion_percent(completion_percent: float) -> None:
        if completion_percent < 0 or completion_percent > 100:
            raise ValueError("Completion percent must be between 0 and 100.")

    async def _resolve_next_action(
        self,
        *,
        uow: SQLAlchemyUnitOfWork,
        learner_id: str,
        package_id: str,
        fallback_action: str,
        now: datetime,
    ) -> str:
        due_cards = await uow.srs_cards.get_due_queue_for_package(
            learner_id=learner_id,
            package_id=package_id,
            now=now.isoformat(),
            limit=1,
        )
        if due_cards:
            return self.ACTION_REVIEW_DUE
        return fallback_action

    @staticmethod
    def _days_until_next_review(review_stage: int) -> int:
        if review_stage <= 1:
            return 1
        if review_stage == 2:
            return 3
        return 7
