from __future__ import annotations

from app.adapters.registry import ADAPTER_REGISTRY
from app.config import reload_settings
from app.contracts.runtime_capabilities import (
    CapabilityFamily,
    CapabilityStatus,
    build_runtime_capability_snapshot,
)


def test_stack_prep_registry_contains_expected_families(monkeypatch):
    monkeypatch.setenv("APP_CAP_HEBREW_NLP", "prep_only")
    monkeypatch.setenv("APP_CAP_DOCUMENT_PIPELINE", "prep_only")
    monkeypatch.setenv("APP_CAP_SPEECH", "prep_only")
    monkeypatch.setenv("APP_CAP_RETRIEVAL_SEMANTIC", "prep_only")
    monkeypatch.setenv("APP_CAP_INTEGRATIONS", "prep_only")

    settings = reload_settings()
    snapshot = build_runtime_capability_snapshot(settings)

    families = {capability.family for capability in snapshot.capabilities}
    assert families == {
        CapabilityFamily.HEBREW_NLP,
        CapabilityFamily.DOCUMENT_PIPELINE,
        CapabilityFamily.SPEECH,
        CapabilityFamily.RETRIEVAL_SEMANTIC,
        CapabilityFamily.INTEGRATIONS,
    }
    assert all(
        capability.status == CapabilityStatus.PREP_ONLY
        for capability in snapshot.capabilities
    )


def test_stack_prep_registry_has_adapter_descriptors_for_every_family():
    families = {descriptor.family for descriptor in ADAPTER_REGISTRY}
    assert families == {
        CapabilityFamily.HEBREW_NLP,
        CapabilityFamily.DOCUMENT_PIPELINE,
        CapabilityFamily.SPEECH,
        CapabilityFamily.RETRIEVAL_SEMANTIC,
        CapabilityFamily.INTEGRATIONS,
    }
    assert all(descriptor.optional_dependency_group for descriptor in ADAPTER_REGISTRY)
