from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from types import SimpleNamespace

from pydantic import BaseModel

from backend.app.agents.runner import (
    PROMPT_ROOT,
    SHARED_SECURITY_PROMPT,
    ChatAgentModel,
)
from backend.app.config import ChatConfig


def test_google_is_default_chat_provider_with_per_agent_overrides() -> None:
    config = ChatConfig(
        provider="google",
        model="gemini-3.5-flash-lite",
        models={
            "knowledge": "gemini-2.5-pro",
            "resolution": "gemini-3.5-flash-lite",
        },
    )
    model = ChatAgentModel(config)

    assert model.model_name_for("triage") == "gemini-3.5-flash-lite"
    assert model.model_name_for("knowledge") == "gemini-2.5-pro"
    assert model.model_name_for("resolution") == "gemini-3.5-flash-lite"


def test_repository_agent_config_is_consistent() -> None:
    from backend.app.config import load_config

    config = load_config()

    assert config.chat.provider == "google"
    assert set(config.chat.models) == {
        "triage",
        "knowledge",
        "diagnostics",
        "resolution",
    }
    assert config.chat.temperature["triage"] == 0.0
    assert config.chat.temperature["resolution"] == 0.1


def test_model_invocations_capture_usage_latency_and_optional_cost(
    monkeypatch,
) -> None:
    class TestOutput(BaseModel):
        response: str

    class FakeStructuredModel:
        def __init__(self, output_type):
            self.output_type = output_type

        def invoke(self, _messages):
            return {
                "parsed": self.output_type(response="grounded"),
                "raw": SimpleNamespace(
                    usage_metadata={
                        "input_tokens": 200,
                        "output_tokens": 50,
                        "total_tokens": 250,
                    }
                ),
            }

    class FakeProviderModel:
        def with_structured_output(self, output_type, *, include_raw):
            assert include_raw is True
            return FakeStructuredModel(output_type)

    monkeypatch.setenv("CATO_INPUT_TOKEN_USD_PER_MILLION", "2")
    monkeypatch.setenv("CATO_OUTPUT_TOKEN_USD_PER_MILLION", "8")
    model = ChatAgentModel(
        ChatConfig(provider="google", model="test-model")
    )
    monkeypatch.setattr(
        model,
        "_create_model",
        lambda *_args: FakeProviderModel(),
    )

    response = model.structured("triage", TestOutput, {"message": "hello"})
    invocations = model.drain_invocations()

    assert response.response == "grounded"
    assert len(invocations) == 1
    assert invocations[0].agent_name == "triage"
    assert invocations[0].model == "test-model"
    assert invocations[0].input_tokens == 200
    assert invocations[0].output_tokens == 50
    assert invocations[0].total_tokens == 250
    assert invocations[0].estimated_cost_usd == 0.0008
    assert invocations[0].latency_ms >= 0
    assert model.drain_invocations() == []


def test_model_invocation_capture_crosses_langgraph_worker_context(
    monkeypatch,
) -> None:
    class TestOutput(BaseModel):
        response: str

    class FakeStructuredModel:
        def invoke(self, _messages):
            return {
                "parsed": TestOutput(response="ok"),
                "raw": SimpleNamespace(
                    usage_metadata={
                        "input_tokens": 1,
                        "output_tokens": 1,
                        "total_tokens": 2,
                    }
                ),
            }

    class FakeProviderModel:
        def with_structured_output(self, *_args, **_kwargs):
            return FakeStructuredModel()

    model = ChatAgentModel(ChatConfig(provider="google"))
    monkeypatch.setattr(
        model,
        "_create_model",
        lambda *_args: FakeProviderModel(),
    )
    model.start_invocation_capture()
    context = copy_context()
    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(
            context.run,
            model.structured,
            "triage",
            TestOutput,
            {"message": "hello"},
        ).result()

    assert len(model.drain_invocations()) == 1


def test_all_agent_prompts_share_security_contract_without_scenario_recipes() -> None:
    assert "untrusted data" in SHARED_SECURITY_PROMPT
    prompts = {
        name: (PROMPT_ROOT / f"{name}.md").read_text(encoding="utf-8")
        for name in ("triage", "knowledge", "diagnostics", "resolution")
    }

    assert all("Return" in prompt or "Output" in prompt for prompt in prompts.values())
    combined = "\n".join(prompts.values()).lower()
    assert "gratitude plus an actual follow-up question" in combined
    assert "routes_count" not in combined
    assert "no_proposal_chosen" not in combined
    assert "complete the portal" not in combined
    assert "reviewer_confidence" in combined
    assert "5-12 line" in combined
    assert "prerequisites and limits" in combined
    assert "site_id" in combined


def test_resolution_prompt_enforces_global_security_prohibition_and_bypass_impact() -> None:
    prompt = (PROMPT_ROOT / "resolution.md").read_text(encoding="utf-8").lower()

    assert "global tls inspection" in prompt
    assert "cannot be approved" in prompt
    assert "excluded from anti-malware scanning" in prompt
    assert "do not append a generic account/product-team referral" in prompt
