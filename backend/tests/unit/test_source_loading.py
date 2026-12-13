from types import SimpleNamespace

import pytest

from backend.app.config import RuntimeConfig, load_config
from backend.app.rag.models import SourceType
from backend.app.rag.source_loading import load_sources


def test_sources_include_selected_snapshot_and_policies() -> None:
    config = load_config().model_copy(
        update={"runtime": RuntimeConfig(snapshot_id="kb-20261211T090122Z")}
    )
    documents = load_sources(config)

    public = [
        document
        for document in documents
        if document.article.source_type is SourceType.PUBLIC_KB
    ]
    policies = [
        document
        for document in documents
        if document.article.source_type is SourceType.INTERNAL_POLICY
    ]

    assert len(public) == 20
    assert len(policies) == 6
    assert any(document.article.article_id == "configuring-bgp-neighbors-for-a-cato-socket" for document in public)
    assert any(document.article.article_id == "POL-CREDIT" for document in policies)


def test_partial_snapshot_cannot_be_indexed(monkeypatch) -> None:
    from backend.app.rag import source_loading

    def fail_after_crawl(path):
        assert path
        return SimpleNamespace(
            articles=[],
            failures=[SimpleNamespace()],
        )

    monkeypatch.setattr(
        source_loading,
        "verify_snapshot",
        fail_after_crawl,
    )

    with pytest.raises(ValueError, match="failed fetches"):
        source_loading.load_sources(load_config())

