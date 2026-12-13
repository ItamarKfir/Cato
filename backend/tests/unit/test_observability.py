from backend.app.agents.observability import configure_phoenix
from backend.app.config import ObservabilityConfig


def test_phoenix_is_optional_and_disabled_by_default() -> None:
    assert (
        configure_phoenix(
            ObservabilityConfig(
                persist_postgres_trace=True,
                phoenix_enabled=False,
            )
        )
        is False
    )
