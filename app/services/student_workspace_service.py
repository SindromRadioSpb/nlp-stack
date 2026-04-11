from __future__ import annotations

from app.dto.workspace import (
    ConfidenceMarkerDTO,
    ProvenanceCardDTO,
    SurfaceStateDTO,
    StudentHomeDTO,
    StudentPackageCardDTO,
    StudentReadingUnitDTO,
    StudentReadingWorkspaceDTO,
)
from app.services.content_package_service import ContentPackageService
from app.services.learning_state_service import LearningStateService
from app.services.package_lifecycle_service import PackageLifecycleService


class StudentWorkspaceAccessError(PermissionError):
    def __init__(self, *, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail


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
            raise StudentWorkspaceAccessError(
                code="package_not_published",
                detail="Student reading stays blocked until the package is explicitly published.",
            )
        if package.review_state in {"rejected", "changes_requested"}:
            raise StudentWorkspaceAccessError(
                code="package_review_blocked",
                detail=(
                    "Student reading is blocked because the latest review outcome still prevents learner visibility."
                ),
            )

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
        next_action_detail = self._learning_state_service.describe_next_action(
            next_action=next_action,
            has_due_cards=bool(due_srs_cards),
            progress_percent=progress_percent,
        )
        review_visibility = (
            f"{package.status} / review: {package.review_state}"
            if package.review_state
            else package.status
        )
        lifecycle_summary = await self._package_lifecycle_service.get_summary(
            package_id=package_id
        )
        student_handoff = next(
            (
                handoff
                for handoff in lifecycle_summary.role_handoffs
                if handoff.label == "Teacher → Student"
            ),
            None,
        )

        empty_state_title = None
        empty_state_detail = None
        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="published_for_student",
            loading_hint=next_action_detail,
            publish_blockers=[],
            stale_flags=lifecycle_summary.stale_dependencies,
            next_meaningful_action=(
                student_handoff.next_action
                if student_handoff is not None
                else next_action
            ),
        )
        if not units:
            empty_state_title = "Reading package has no text units yet"
            empty_state_detail = (
                "The package exists, but the reading sequence has not been assembled."
            )
            surface_state.empty_state_code = "reading_units_missing"
            surface_state.empty_state_message = empty_state_detail
            surface_state.availability_state = "empty"

        if lifecycle_summary.review_state in {"rejected", "changes_requested"}:
            surface_state.review_block_reason = (
                "Latest review outcome is still blocking learner-facing continuity."
            )
        if lifecycle_summary.stale_dependencies:
            surface_state.stale_flags = lifecycle_summary.stale_dependencies
        if lifecycle_summary.publish_readiness != "ready_for_assignment_publish":
            surface_state.publish_blockers = lifecycle_summary.trust_blockers or [
                "Publish gate is not fully clear yet; this surface remains explainable but not governance-authoritative."
            ]

        provenance_cards = [
            ProvenanceCardDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.provenance_cards
        ]
        confidence_markers = [
            ConfidenceMarkerDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.confidence_markers
            if item.label in {"Package visibility", "Freshness", "Audit completeness"}
        ]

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
            surface_state=surface_state,
            provenance_cards=provenance_cards,
            confidence_markers=confidence_markers,
            empty_state_title=empty_state_title,
            empty_state_detail=empty_state_detail,
        )
