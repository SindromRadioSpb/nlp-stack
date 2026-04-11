from __future__ import annotations

from app.dto.workspace import (
    StudentHomeDTO,
    StudentPackageCardDTO,
    StudentReadingUnitDTO,
    StudentReadingWorkspaceDTO,
)
from app.services.content_package_service import ContentPackageService
from app.services.learning_state_service import LearningStateService
from app.services.package_lifecycle_service import PackageLifecycleService


class StudentWorkspaceService:
    def __init__(
        self,
        *,
        content_package_service: ContentPackageService,
        learning_state_service: LearningStateService,
        package_lifecycle_service: PackageLifecycleService,
    ) -> None:
        self._content_package_service = content_package_service
        self._learning_state_service = learning_state_service
        self._package_lifecycle_service = package_lifecycle_service

    async def get_home(self, *, learner_id: str) -> StudentHomeDTO:
        packages = await self._content_package_service.list_packages(
            status="published",
            limit=200,
            skip=0,
        )
        due_srs_cards = await self._learning_state_service.get_due_srs_queue(
            learner_id=learner_id,
            limit=20,
        )
        states = await self._learning_state_service.list_states(
            learner_id=learner_id,
            limit=200,
            skip=0,
        )
        states_by_package = {state.package_id: state for state in states}

        cards: list[StudentPackageCardDTO] = []
        for package in packages:
            state = states_by_package.get(package.package_id)
            cards.append(
                StudentPackageCardDTO(
                    package=package,
                    completion_percent=(
                        float(state.completion_percent) if state is not None else None
                    ),
                    next_recommended_action=(
                        state.next_recommended_action if state is not None else None
                    ),
                    current_text_unit_id=(
                        state.current_text_unit_id if state is not None else None
                    ),
                    last_seen_at=state.last_seen_at if state is not None else None,
                    entry_label=(
                        "Continue learning" if state is not None else "Start reading"
                    ),
                    is_continue=state is not None,
                )
            )

        cards.sort(
            key=lambda item: (
                1 if item.is_continue else 0,
                item.last_seen_at or "",
                item.package.package_id,
            ),
            reverse=True,
        )
        continue_package_id = cards[0].package.package_id if cards else None

        if not cards:
            return StudentHomeDTO(
                learner_id=learner_id,
                continue_package_id=None,
                packages=[],
                due_srs_cards=due_srs_cards,
                empty_state_title="No published reading packages yet",
                empty_state_detail=(
                    "A teacher needs to publish the first package before the student "
                    "workspace can continue the loop."
                ),
            )

        return StudentHomeDTO(
            learner_id=learner_id,
            continue_package_id=continue_package_id,
            packages=cards,
            due_srs_cards=due_srs_cards,
        )

    async def get_reading_workspace(
        self,
        *,
        learner_id: str,
        package_id: str,
        selected_unit_id: str | None = None,
    ) -> StudentReadingWorkspaceDTO:
        package = await self._content_package_service.get_by_id(package_id)
        if package is None:
            raise LookupError(f"Package {package_id} not found.")
        if package.status != "published":
            raise PermissionError("Package is not available for student reading.")

        units = await self._content_package_service.get_text_units(
            package_id,
            skip=0,
            limit=500,
        )
        current_state = await self._learning_state_service.get_state(
            learner_id=learner_id,
            package_id=package_id,
        )
        recent_events = await self._learning_state_service.list_events(
            learner_id=learner_id,
            package_id=package_id,
            limit=8,
            skip=0,
        )
        due_srs_cards = await self._learning_state_service.get_due_srs_queue(
            learner_id=learner_id,
            package_id=package_id,
            limit=20,
        )

        active_unit_id = selected_unit_id
        if active_unit_id is None and current_state is not None:
            active_unit_id = current_state.current_text_unit_id
        if active_unit_id is None and units:
            active_unit_id = units[0].text_unit_id

        completed_order = 0
        if current_state is not None and current_state.current_text_unit_id is not None:
            for unit in units:
                if unit.text_unit_id == current_state.current_text_unit_id:
                    completed_order = unit.unit_order
                    break

        unit_views: list[StudentReadingUnitDTO] = []
        active_unit = None
        for unit in units:
            if unit.text_unit_id == active_unit_id:
                active_unit = unit
            unit_views.append(
                StudentReadingUnitDTO(
                    unit=unit,
                    is_active=unit.text_unit_id == active_unit_id,
                    is_completed=unit.unit_order <= completed_order,
                )
            )

        progress_percent = (
            float(current_state.completion_percent)
            if current_state is not None
            else 0.0
        )
        next_action = (
            current_state.next_recommended_action
            if current_state is not None and current_state.next_recommended_action
            else "continue_reading"
        )
        review_visibility = (
            f"{package.status} / review: {package.review_state}"
            if package.review_state
            else package.status
        )
        lifecycle_summary = await self._package_lifecycle_service.get_summary(
            package_id=package_id
        )

        empty_state_title = None
        empty_state_detail = None
        if not units:
            empty_state_title = "Reading package has no text units yet"
            empty_state_detail = (
                "The package exists, but the reading sequence has not been assembled."
            )

        return StudentReadingWorkspaceDTO(
            learner_id=learner_id,
            package=package,
            units=unit_views,
            active_unit=active_unit,
            current_state=current_state,
            recent_events=recent_events,
            due_srs_cards=due_srs_cards,
            progress_percent=progress_percent,
            next_action=next_action,
            completion_label=f"{round(progress_percent)}% completed",
            review_visibility=review_visibility,
            lifecycle_summary=lifecycle_summary,
            empty_state_title=empty_state_title,
            empty_state_detail=empty_state_detail,
        )
