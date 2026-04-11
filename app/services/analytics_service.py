from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select

from app.dto.analytics import PackageLearningAnalyticsDTO
from infra.db.models.learning_models import LearningEvent, LearningState
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class AnalyticsService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def get_package_learning_analytics(
        self,
        *,
        package_id: str,
    ) -> PackageLearningAnalyticsDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise ValueError(f"Package {package_id} not found.")

            states_result = await uow.session.execute(
                select(LearningState).where(LearningState.package_id == package_id)
            )
            states = list(states_result.scalars().all())

            learners_with_state = len(states)
            completion_values = [
                self._to_float_decimal(item.completion_percent) for item in states
            ]
            progress_completion_rate = (
                sum(completion_values) / learners_with_state
                if learners_with_state
                else 0.0
            )

            action_frequency = Counter(
                item.next_recommended_action
                for item in states
                if item.next_recommended_action is not None
            )

            event_counts_result = await uow.session.execute(
                select(LearningEvent.event_type, func.count())
                .where(LearningEvent.package_id == package_id)
                .group_by(LearningEvent.event_type)
            )
            event_counts = {
                event_type: count for event_type, count in event_counts_result.all()
            }

            progress_events_result = await uow.session.execute(
                select(LearningEvent)
                .where(
                    LearningEvent.package_id == package_id,
                    LearningEvent.event_type.in_(
                        ["progress_updated", "progress_update_rejected"]
                    ),
                )
                .order_by(LearningEvent.learning_event_id.asc())
            )
            progress_events = list(progress_events_result.scalars().all())

            active_learners = len(
                {
                    item.learner_id
                    for item in progress_events
                    if item.event_type == "progress_updated"
                }
            )
            rejected_progress_updates = event_counts.get("progress_update_rejected", 0)

            last_action_by_learner, action_changes = self._recommendation_dynamics(
                progress_events
            )

            return PackageLearningAnalyticsDTO(
                package_id=package_id,
                metric_version="v1",
                progress_completion_rate=round(progress_completion_rate, 4),
                learners_with_state=learners_with_state,
                active_learners=active_learners,
                event_counts=event_counts,
                recommended_action_frequency=dict(action_frequency),
                last_recommended_action_by_learner=last_action_by_learner,
                recommended_action_changes=action_changes,
                rejected_progress_updates=rejected_progress_updates,
                authoritative_sources=[
                    "learning_state.completion_percent",
                    "learning_state.next_recommended_action",
                    "learning_event.event_type",
                    "learning_event.event_payload.recorded_at",
                    "learning_event.event_payload.recommendation_logic_version",
                ],
            )

    async def get_teacher_uptake_summary(
        self, *, package_id: str
    ) -> dict[str, str | int]:
        analytics = await self.get_package_learning_analytics(package_id=package_id)
        dominant_action = (
            max(
                analytics.recommended_action_frequency.items(),
                key=lambda item: (item[1], item[0]),
            )[0]
            if analytics.recommended_action_frequency
            else "continue_reading"
        )
        return {
            "active_learners": analytics.active_learners,
            "learners_with_state": analytics.learners_with_state,
            "rejected_progress_updates": analytics.rejected_progress_updates,
            "dominant_next_action": dominant_action,
        }

    @staticmethod
    def _to_float_decimal(value: Decimal | float) -> float:
        return float(value) if isinstance(value, Decimal) else value

    @staticmethod
    def _recommendation_dynamics(
        events: list[LearningEvent],
    ) -> tuple[dict[str, str], int]:
        per_learner_events: dict[str, list[tuple[datetime, str]]] = defaultdict(list)
        for event in events:
            payload = event.event_payload or {}
            action = payload.get("next_recommended_action")
            recorded_at = payload.get("recorded_at")
            if not action or not recorded_at or event.event_type != "progress_updated":
                continue
            try:
                ts = datetime.fromisoformat(recorded_at)
            except ValueError:
                continue
            per_learner_events[event.learner_id].append((ts, action))

        last_action: dict[str, str] = {}
        changes = 0
        for learner_id, sequence in per_learner_events.items():
            sequence.sort(key=lambda item: item[0])
            previous_action: str | None = None
            for _, action in sequence:
                if previous_action is not None and previous_action != action:
                    changes += 1
                previous_action = action
            if previous_action is not None:
                last_action[learner_id] = previous_action
        return last_action, changes
