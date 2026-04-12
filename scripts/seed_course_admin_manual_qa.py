from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.config import reload_settings
from app.container import get_container, reset_container
from infra.db.unit_of_work import SQLAlchemyUnitOfWork
from scripts.seed_workspace_manual_qa import IDS, seed_manual_qa_entities


async def seed_course_admin_entities() -> dict[str, str]:
    await seed_manual_qa_entities()

    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        extra_course = await uow.courses.create(
            course_id="course-manualqa-admin",
            organization_id=IDS.organization_id,
            title="Manual QA Admin Course",
            description="Institutional breadth seed",
            owner_user_id=IDS.teacher_id,
            status="active",
        )
        await uow.cohorts.create(
            cohort_id="cohort-manualqa-admin",
            course_id=extra_course.course_id,
            title="Manual QA Admin Cohort",
            status="active",
        )
        await uow.commit()

    return {
        "course_admin_home": f"/workspace/course-admin/{IDS.teacher_id}",
        "course_workspace": f"/workspace/course-admin/{IDS.teacher_id}/courses/{IDS.course_id}",
        "cohort_workspace": f"/workspace/course-admin/{IDS.teacher_id}/cohorts/{IDS.cohort_id}",
        "admin_library": f"/workspace/admin/{IDS.teacher_id}/library",
    }


async def main() -> None:
    reload_settings()
    reset_container()
    try:
        routes = await seed_course_admin_entities()
        print(
            json.dumps(
                {"status": "seeded", "routes": routes}, ensure_ascii=False, indent=2
            )
        )
    finally:
        await get_container().engine().dispose()
        reset_container()


if __name__ == "__main__":
    asyncio.run(main())
