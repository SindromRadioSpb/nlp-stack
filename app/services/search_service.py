from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from app.dto.search import (
    SearchContextLinkDTO,
    SearchContextPanelDTO,
    SearchResponseDTO,
    SearchResultDTO,
)
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


OBJECT_PRIORITY = {
    "course": 60,
    "cohort": 55,
    "content_package": 50,
    "glossary_entry": 45,
    "review_bundle": 40,
    "assignment": 35,
}


@dataclass
class _Candidate:
    object_type: str
    object_id: str
    title: str
    subtitle: str
    status: str
    matched_fields: list[str]
    score: int
    state_summary: str


class SearchService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def search(
        self,
        *,
        actor_id: str,
        query: str,
        object_types: list[str] | None = None,
        limit: int = 20,
    ) -> SearchResponseDTO:
        normalized_query = self._normalize(query)
        if not normalized_query:
            trace_id = f"rt-{uuid4().hex[:12]}"
            return SearchResponseDTO(
                trace_id=trace_id,
                query=query,
                actor_id=actor_id,
                results=[],
                warnings=["Search query is empty after normalization."],
            )

        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            actor = await uow.users.get_by_id(actor_id)
            if actor is None:
                raise LookupError("Actor not found.")
            candidates = await self._collect_candidates(
                uow=uow,
                actor_id=actor_id,
                organization_id=actor.organization_id,
                normalized_query=normalized_query,
                object_types=set(object_types or []),
            )
            candidates.sort(
                key=lambda item: (-item.score, item.object_type, item.object_id)
            )
            results = [
                SearchResultDTO(
                    object_type=item.object_type,
                    object_id=item.object_id,
                    title=item.title,
                    subtitle=item.subtitle,
                    status=item.status,
                    deep_link=await self._build_deep_link(
                        uow=uow,
                        actor_id=actor_id,
                        object_type=item.object_type,
                        object_id=item.object_id,
                    ),
                    context_label=f"{item.object_type}:{item.object_id}",
                    ranking_score=item.score,
                    ranking_explanation=self._build_ranking_explanation(item),
                    matched_fields=item.matched_fields,
                    visibility_state=item.status,
                )
                for item in candidates[:limit]
            ]

            trace_id = f"rt-{uuid4().hex[:12]}"
            chosen = results[0] if results else None
            await uow.search_traces.create(
                retrieval_trace_id=trace_id,
                query_text=query,
                scope_json={
                    "actor_id": actor_id,
                    "filters": {"object_types": object_types or []},
                    "chosen_target": (
                        {
                            "object_type": chosen.object_type,
                            "object_id": chosen.object_id,
                            "deep_link": chosen.deep_link,
                        }
                        if chosen is not None
                        else None
                    ),
                },
                result_refs_json=[
                    {
                        "object_type": item.object_type,
                        "object_id": item.object_id,
                        "deep_link": item.deep_link,
                        "ranking_explanation": item.ranking_explanation,
                    }
                    for item in results
                ],
                rerank_model="deterministic_lexical_v1",
                created_by=actor_id,
            )
            await uow.commit()

        return SearchResponseDTO(
            trace_id=trace_id,
            query=query,
            actor_id=actor_id,
            results=results,
            warnings=[]
            if results
            else ["No role-safe objects matched the current query."],
        )

    async def get_context_panel(
        self,
        *,
        actor_id: str,
        object_type: str,
        object_id: str,
    ) -> SearchContextPanelDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            actor = await uow.users.get_by_id(actor_id)
            if actor is None:
                raise LookupError("Actor not found.")
            links: list[SearchContextLinkDTO] = []
            title = object_id
            subtitle = object_type
            state_summary = "available"
            warnings: list[str] = []

            if object_type == "course":
                course = await uow.courses.get_by_id(object_id)
                if course is None:
                    raise LookupError("Object not found.")
                title = course.title
                subtitle = course.description or "Course"
                state_summary = course.status
                for cohort in await uow.cohorts.get_for_course(object_id):
                    links.append(
                        SearchContextLinkDTO(
                            label=f"Cohort: {cohort.title}",
                            object_type="cohort",
                            object_id=cohort.cohort_id,
                            deep_link=f"/workspace/course-admin/{actor_id}/cohorts/{cohort.cohort_id}",
                        )
                    )
            elif object_type == "cohort":
                cohort = await uow.cohorts.get_by_id(object_id)
                if cohort is None:
                    raise LookupError("Object not found.")
                title = cohort.title
                subtitle = f"Course {cohort.course_id}"
                state_summary = cohort.status
                links.append(
                    SearchContextLinkDTO(
                        label="Open course workspace",
                        object_type="course",
                        object_id=cohort.course_id,
                        deep_link=f"/workspace/course-admin/{actor_id}/courses/{cohort.course_id}",
                    )
                )
            elif object_type == "content_package":
                package = await uow.content_packages.get_by_id(object_id)
                if package is None:
                    raise LookupError("Object not found.")
                title = package.package_id
                subtitle = f"Package level {package.target_level}"
                state_summary = f"{package.status} / {package.review_state}"
                if package.lesson_id:
                    lesson = await uow.lessons.get_by_id(package.lesson_id)
                    if lesson is not None:
                        links.append(
                            SearchContextLinkDTO(
                                label=f"Lesson: {lesson.title}",
                                object_type="lesson",
                                object_id=lesson.lesson_id,
                                deep_link=f"/workspace/course-admin/{actor_id}/courses/{lesson.module.course_id}",
                            )
                        )
            elif object_type == "review_bundle":
                bundle = await uow.review_bundles.get_by_id(object_id)
                if bundle is None:
                    raise LookupError("Object not found.")
                title = bundle.review_bundle_id
                subtitle = f"{bundle.queue_type} / {bundle.artifact_type}"
                state_summary = bundle.status
                links.append(
                    SearchContextLinkDTO(
                        label="Open governance workspace",
                        object_type="review_bundle",
                        object_id=bundle.review_bundle_id,
                        deep_link=f"/workspace/reviewer/{actor_id}/bundles/{bundle.review_bundle_id}",
                    )
                )
            elif object_type == "assignment":
                assignment = await uow.assignments.get_by_id(object_id)
                if assignment is None:
                    raise LookupError("Object not found.")
                title = assignment.title
                subtitle = f"Cohort {assignment.cohort_id}"
                state_summary = assignment.status
                links.append(
                    SearchContextLinkDTO(
                        label="Open cohort workspace",
                        object_type="cohort",
                        object_id=assignment.cohort_id,
                        deep_link=f"/workspace/course-admin/{actor_id}/cohorts/{assignment.cohort_id}",
                    )
                )
            elif object_type == "glossary_entry":
                entry = await uow.glossary_entries.get_by_id(object_id)
                if entry is None:
                    raise LookupError("Object not found.")
                title = entry.source_term_he
                subtitle = entry.target_term_ru
                state_summary = entry.status
            else:
                warnings.append(
                    "Context panel for this object type is minimal in current baseline."
                )

            return SearchContextPanelDTO(
                trace_id=f"ctx-{uuid4().hex[:12]}",
                object_type=object_type,
                object_id=object_id,
                title=title,
                subtitle=subtitle,
                state_summary=state_summary,
                neighboring_links=links,
                warnings=warnings,
            )

    async def rebuild_package_index_jobs(self, *, actor_id: str) -> int:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            packages = await uow.content_packages.get_all_for_creator(
                actor_id, limit=500, offset=0
            )
            for package in packages:
                await uow.search_jobs.mark_done_for_package(package.package_id)
            await uow.commit()
            return len(packages)

    async def _collect_candidates(
        self,
        *,
        uow: SQLAlchemyUnitOfWork,
        actor_id: str,
        organization_id: str | None,
        normalized_query: str,
        object_types: set[str],
    ) -> list[_Candidate]:
        candidates: list[_Candidate] = []
        allowed = object_types or {
            "course",
            "cohort",
            "content_package",
            "glossary_entry",
            "review_bundle",
            "assignment",
        }

        if "course" in allowed and organization_id:
            for course in await uow.courses.get_all_for_org(
                organization_id, limit=200, offset=0
            ):
                candidates.extend(
                    self._match_candidate(
                        object_type="course",
                        object_id=course.course_id,
                        title=course.title,
                        subtitle=course.description or "Course",
                        status=course.status,
                        normalized_query=normalized_query,
                        fields={
                            "title": course.title,
                            "description": course.description or "",
                        },
                    )
                )

        if "cohort" in allowed:
            visible_cohorts = await self._visible_cohorts(uow=uow, actor_id=actor_id)
            for cohort in visible_cohorts:
                candidates.extend(
                    self._match_candidate(
                        object_type="cohort",
                        object_id=cohort.cohort_id,
                        title=cohort.title,
                        subtitle=f"Course {cohort.course_id}",
                        status=cohort.status,
                        normalized_query=normalized_query,
                        fields={"title": cohort.title, "course": cohort.course_id},
                    )
                )

        if "content_package" in allowed:
            package_rows = await self._visible_packages(
                uow=uow, actor_id=actor_id, organization_id=organization_id
            )
            for package in package_rows:
                candidates.extend(
                    self._match_candidate(
                        object_type="content_package",
                        object_id=package.package_id,
                        title=package.package_id,
                        subtitle=f"Level {package.target_level} / lesson {package.lesson_id or 'none'}",
                        status=f"{package.status}:{package.review_state}",
                        normalized_query=normalized_query,
                        fields={
                            "package_id": package.package_id,
                            "lesson_id": package.lesson_id or "",
                            "level": package.target_level,
                        },
                    )
                )

        if "glossary_entry" in allowed:
            entries = await uow.glossary_entries.get_all(limit=200, offset=0)
            for entry in entries:
                if entry.owner_user_id != actor_id:
                    continue
                candidates.extend(
                    self._match_candidate(
                        object_type="glossary_entry",
                        object_id=entry.glossary_entry_id,
                        title=entry.source_term_he,
                        subtitle=entry.target_term_ru,
                        status=entry.status,
                        normalized_query=normalized_query,
                        fields={
                            "source_term_he": entry.source_term_he,
                            "target_term_ru": entry.target_term_ru,
                        },
                    )
                )

        if "review_bundle" in allowed:
            for bundle in await uow.review_bundles.get_assigned_to(actor_id):
                candidates.extend(
                    self._match_candidate(
                        object_type="review_bundle",
                        object_id=bundle.review_bundle_id,
                        title=bundle.review_bundle_id,
                        subtitle=f"{bundle.queue_type} / {bundle.artifact_id}",
                        status=bundle.status,
                        normalized_query=normalized_query,
                        fields={
                            "bundle_id": bundle.review_bundle_id,
                            "artifact_id": bundle.artifact_id,
                            "queue_type": bundle.queue_type,
                        },
                    )
                )

        if "assignment" in allowed:
            cohort_ids = [
                item.cohort_id
                for item in await uow.cohort_members.get_learner_cohorts(actor_id)
            ]
            owned_course_ids = [
                item.course_id
                for item in (
                    await uow.courses.get_all_for_org(
                        organization_id, limit=200, offset=0
                    )
                    if organization_id
                    else []
                )
                if item.owner_user_id == actor_id
            ]
            seen_assignments: dict[str, object] = {}
            for cohort_id in cohort_ids:
                for assignment in await uow.assignments.get_for_cohort(
                    cohort_id, status=None, limit=200, offset=0
                ):
                    seen_assignments[assignment.assignment_id] = assignment
            for course_id in owned_course_ids:
                for cohort in await uow.cohorts.get_for_course(course_id):
                    for assignment in await uow.assignments.get_for_cohort(
                        cohort.cohort_id, status=None, limit=200, offset=0
                    ):
                        seen_assignments[assignment.assignment_id] = assignment
            for assignment in seen_assignments.values():
                candidates.extend(
                    self._match_candidate(
                        object_type="assignment",
                        object_id=assignment.assignment_id,
                        title=assignment.title,
                        subtitle=f"Package {assignment.package_id}",
                        status=assignment.status,
                        normalized_query=normalized_query,
                        fields={
                            "title": assignment.title,
                            "package_id": assignment.package_id,
                        },
                    )
                )

        return candidates

    @staticmethod
    def _normalize(value: str) -> str:
        return " ".join(value.lower().strip().split())

    def _match_candidate(
        self,
        *,
        object_type: str,
        object_id: str,
        title: str,
        subtitle: str,
        status: str,
        normalized_query: str,
        fields: dict[str, str],
    ) -> list[_Candidate]:
        tokens = set(normalized_query.split())
        score = OBJECT_PRIORITY.get(object_type, 10)
        matched_fields: list[str] = []
        reasons: list[str] = []
        for field_name, value in fields.items():
            normalized_value = self._normalize(value)
            if normalized_value == normalized_query:
                score += 50
                matched_fields.append(field_name)
                reasons.append(f"exact {field_name}")
            elif normalized_value.startswith(normalized_query):
                score += 35
                matched_fields.append(field_name)
                reasons.append(f"prefix {field_name}")
            elif tokens and tokens.intersection(set(normalized_value.split())):
                score += 20
                matched_fields.append(field_name)
                reasons.append(f"token overlap {field_name}")
        if not matched_fields:
            return []
        if "published" in status or "approved" in status or "active" in status:
            score += 5
            reasons.append("fresh status modifier")
        return [
            _Candidate(
                object_type=object_type,
                object_id=object_id,
                title=title,
                subtitle=subtitle,
                status=status,
                matched_fields=matched_fields,
                score=score,
                state_summary=", ".join(reasons),
            )
        ]

    @staticmethod
    def _build_ranking_explanation(candidate: _Candidate) -> list[str]:
        explanations = []
        explanations.extend(candidate.matched_fields)
        explanations.append(candidate.state_summary)
        return explanations

    async def _visible_cohorts(
        self,
        *,
        uow: SQLAlchemyUnitOfWork,
        actor_id: str,
    ) -> list:
        visible = {}
        for member in await uow.cohort_members.get_learner_cohorts(actor_id):
            cohort = await uow.cohorts.get_by_id(member.cohort_id)
            if cohort is not None:
                visible[cohort.cohort_id] = cohort
        actor = await uow.users.get_by_id(actor_id)
        if actor and actor.organization_id:
            for course in await uow.courses.get_all_for_org(
                actor.organization_id, limit=200, offset=0
            ):
                if course.owner_user_id == actor_id:
                    for cohort in await uow.cohorts.get_for_course(course.course_id):
                        visible[cohort.cohort_id] = cohort
        return list(visible.values())

    async def _visible_packages(
        self,
        *,
        uow: SQLAlchemyUnitOfWork,
        actor_id: str,
        organization_id: str | None,
    ) -> list:
        visible = {}
        for package in await uow.content_packages.get_all_for_creator(
            actor_id, limit=200, offset=0
        ):
            visible[package.package_id] = package
        if organization_id:
            for package in await uow.content_packages.get_all_for_org(
                organization_id, limit=200, offset=0
            ):
                if package.status == "published":
                    visible[package.package_id] = package
        for bundle in await uow.review_bundles.get_assigned_to(actor_id):
            package = await uow.content_packages.get_by_id(bundle.artifact_id)
            if package is not None:
                visible[package.package_id] = package
        return list(visible.values())

    async def _build_deep_link(
        self,
        *,
        uow: SQLAlchemyUnitOfWork,
        actor_id: str,
        object_type: str,
        object_id: str,
    ) -> str:
        if object_type == "course":
            return f"/workspace/course-admin/{actor_id}/courses/{object_id}"
        if object_type == "cohort":
            return f"/workspace/course-admin/{actor_id}/cohorts/{object_id}"
        if object_type == "review_bundle":
            return f"/workspace/reviewer/{actor_id}/bundles/{object_id}"
        if object_type == "assignment":
            assignment = await uow.assignments.get_by_id(object_id)
            if assignment is not None:
                return (
                    f"/workspace/course-admin/{actor_id}/cohorts/{assignment.cohort_id}"
                )
        if object_type == "content_package":
            package = await uow.content_packages.get_by_id(object_id)
            if package is not None:
                if package.created_by == actor_id:
                    return f"/workspace/teacher/{actor_id}/packages/{object_id}"
                assigned_bundles = await uow.review_bundles.get_assigned_to(actor_id)
                match = next(
                    (
                        item
                        for item in assigned_bundles
                        if item.artifact_id == object_id
                    ),
                    None,
                )
                if match is not None:
                    return f"/workspace/reviewer/{actor_id}/bundles/{match.review_bundle_id}"
            return f"/workspace/student/{actor_id}/readings/{object_id}"
        if object_type == "glossary_entry":
            return f"/workspace/teacher/{actor_id}"
        return f"/workspace/search/{actor_id}"
