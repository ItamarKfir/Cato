from backend.app.config import load_config
from backend.app.rag.models import IndexManifest


def test_seed_manifest_matches_configured_full_snapshot() -> None:
    config = load_config()
    manifest = IndexManifest.model_validate_json(
        (config.sources.public_kb.root.parent / "db_seed" / "index_manifest.json")
        .read_text(encoding="utf-8")
    )

    assert manifest.snapshot_id == config.runtime.snapshot_id
    assert manifest.chunk_count == 13023
    assert manifest.status.value == "ready"
    assert manifest.embedding_dimensions == 384
