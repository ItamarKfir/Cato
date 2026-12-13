from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.config import AppConfig, load_config


def test_repository_config_is_valid() -> None:
    config = load_config()

    assert config.chunking.size_tokens == 500
    assert config.retrieval.final_k == 5
    assert len(config.fingerprint) == 64


def test_chunk_overlap_must_be_smaller_than_chunk_size() -> None:
    raw = load_config().model_dump(mode="python")
    raw["chunking"]["overlap_tokens"] = raw["chunking"]["size_tokens"]

    with pytest.raises(ValidationError, match="overlap_tokens"):
        AppConfig.model_validate(raw)


def test_fingerprint_changes_when_retrieval_config_changes() -> None:
    first = load_config()
    raw = first.model_dump(mode="python")
    raw["retrieval"]["final_k"] = 4
    second = AppConfig.model_validate(raw)

    assert first.fingerprint != second.fingerprint


def test_configured_policy_files_exist() -> None:
    config = load_config()

    missing = [
        policy.path
        for policy in config.sources.internal_policy.files
        if not Path(policy.path).is_file()
    ]

    assert missing == []


def test_index_fingerprint_is_portable_across_path_separators() -> None:
    config = load_config()
    raw = config.model_dump(mode="json")
    raw["sources"]["public_kb"]["root"] = str(
        raw["sources"]["public_kb"]["root"]
    ).replace("/", "\\")
    for policy in raw["sources"]["internal_policy"]["files"]:
        policy["path"] = str(policy["path"]).replace("/", "\\")
    windows_like = AppConfig.model_validate(raw)

    assert windows_like.index_fingerprint == config.index_fingerprint

