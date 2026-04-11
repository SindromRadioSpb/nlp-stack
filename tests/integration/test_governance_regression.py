from __future__ import annotations

from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.container import get_container
from infra.db.unit_of_work import SQLAlchemyUnitOfWork
from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_reviewer_workspace_surfaces_stale_version_relation(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()
    package_response = await api_client.post(
        "/api/v1/packages/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "lesson_id": seeded["lesson_id"],
            "source_document_id": seeded["source_document_id"],
            "package_kind": "reading",
            "target_level": "A1",
            "created_by": seeded["teacher_id"],
        },
    )
    package = package_response.json()
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    review_bundle_response = await api_client.post(
        "/api/v1/review/bundles",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "artifact_type": "package",
            "artifact_id": package["package_id"],
            "queue_type": "publish_approval",
            "severity": "normal",
            "created_by": seeded["teacher_id"],
        },
    )
    bundle = review_bundle_response.json()
    await api_client.post(
        f"/api/v1/review/bundles/{bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    await api_client.post(
        f"/api/v1/review/bundles/{bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "stale version setup",
        },
    )

    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        new_version = await uow.artifact_versions.create(
            version_id=f"ver-stale-{uuid4().hex[:8]}",
            artifact_type="package",
            artifact_id=package["package_id"],
            parent_version_id=None,
            payload_checksum="sha-stale-version",
            diff_summary="stale follow-up",
            created_by=seeded["teacher_id"],
        )
        await uow.content_packages.update(
            package["package_id"],
            current_version_id=new_version.version_id,
        )
        await uow.commit()

    response = await api_client.get(
        f"/workspace/reviewer/reviewer-api/bundles/{bundle['review_bundle_id']}"
    )
    assert response.status_code == 200
    assert "Operational warning" in response.text
    assert "review_is_lagging_current_version" in response.text
    assert (
        "Reviewed version context is missing or lagging behind the current package version."
        in (response.text)
    )


@pytest.mark.asyncio
async def test_reviewer_workspace_surfaces_incomplete_audit_metadata(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()
    package_response = await api_client.post(
        "/api/v1/packages/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "lesson_id": seeded["lesson_id"],
            "source_document_id": seeded["source_document_id"],
            "package_kind": "reading",
            "target_level": "A1",
            "created_by": seeded["teacher_id"],
        },
    )
    package = package_response.json()
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        bundle = await uow.review_bundles.create(
            review_bundle_id="rb-incomplete-audit",
            artifact_type="package",
            artifact_id=package["package_id"],
            queue_type="publish_approval",
            status="open",
            severity="normal",
            assigned_to="reviewer-api",
            created_by=seeded["teacher_id"],
        )
        await uow.review_decisions.create(
            decision_id="rd-incomplete-audit",
            review_bundle_id=bundle.review_bundle_id,
            reviewer_id="reviewer-api",
            decision="approved",
            comment="manually seeded incomplete audit",
        )
        await uow.content_packages.update(
            package["package_id"],
            review_state="approved",
        )
        await uow.commit()

    response = await api_client.get(
        "/workspace/reviewer/reviewer-api/bundles/rb-incomplete-audit"
    )
    assert response.status_code == 200
    assert "Decision audit timestamp missing" in response.text
    assert "Governance context exists, but audit evidence is incomplete." in (
        response.text
    )
