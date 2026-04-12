from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.config import reload_settings
from app.container import get_container, reset_container
from app.services.search_service import SearchService
from scripts.seed_course_admin_manual_qa import seed_course_admin_entities
from scripts.seed_workspace_manual_qa import IDS


async def seed_search_entities() -> dict[str, str]:
    await seed_course_admin_entities()
    search_service: SearchService = get_container().search_service()
    await search_service.rebuild_package_index_jobs(actor_id=IDS.teacher_id)
    return {
        "search_teacher": f"/workspace/search/{IDS.teacher_id}?q=manualqa",
        "search_student": f"/workspace/search/{IDS.learner_id}?q={IDS.package_available}",
        "search_reviewer": f"/workspace/search/{IDS.reviewer_id}?q=rb-manualqa",
    }


async def main() -> None:
    reload_settings()
    reset_container()
    try:
        routes = await seed_search_entities()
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
