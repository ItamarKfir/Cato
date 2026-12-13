from __future__ import annotations

import os

import pytest

from backend.app.agents.runner import ChatAgentModel
from backend.app.config import load_config


class ModelSmokeOutput:
    pass


def test_google_model_smoke_when_key_is_available() -> None:
    if not os.getenv("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY is not available")
    if os.getenv("RUN_LIVE_MODEL_TESTS") != "1":
        pytest.skip("set RUN_LIVE_MODEL_TESTS=1 to permit paid live model calls")

    from pydantic import BaseModel

    class SmokeOutput(BaseModel):
        response: str

    model = ChatAgentModel(load_config().chat)
    result = model.structured(
        "triage",
        SmokeOutput,
        {"instruction": "Return only the word ready."},
    )

    assert result.response.strip().lower() == "ready"
