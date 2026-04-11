from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.dto.learning import LearningEventDTO, LearningStateDTO
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class LearningStateService:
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
            state = await uow.learning_states.upsert(
                learner_id=learner_id,
                package_id=package_id,
                current_text_unit_id=current_text_unit_id,
                completion_percent=completion_percent,
                weak_spots_json=[],
                next_recommended_action=resolved_action,
                last_seen_at=datetime.now(timezone.utc).isoformat(),
            )
            await uow.learning_events.log(
                learning_event_id=f"le-{uuid4().hex[:12]}",
                learner_id=learner_id,
                package_id=package_id,
                event_type="progress_updated",
                payload={
                    "completion_percent": completion_percent,
                    "current_text_unit_id": current_text_unit_id,
                    "next_recommended_action": resolved_action,
                    "actor_id": learner_id,
                    "source": "api.readings.progress",
                    "recommendation_logic_version": "v1",
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()
            return LearningStateDTO.model_validate(state.to_dict())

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
            return "review_due"
        if completion_percent >= 60:
            return "practice"
        return "continue_reading"

    @staticmethod
    def _validate_completion_percent(completion_percent: float) -> None:
        if completion_percent < 0 or completion_percent > 100:
            raise ValueError("Completion percent must be between 0 and 100.")
