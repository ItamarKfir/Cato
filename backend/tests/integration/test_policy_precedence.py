from backend.app.agents.tools.models import ToolStatus
from backend.app.agents.tools.policy import get_policy
from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.config import load_config
from backend.app.rag.crawler import sha256_text


def principal() -> Principal:
    return Principal(
        requester_email="nina.haddad@meridian-air.com",
        account_id="ACC-1011",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )


def test_internal_policy_lookup_wins_for_support_permissions() -> None:
    config = load_config()
    credit = get_policy(config, principal(), "POL-CREDIT")
    identity = get_policy(config, principal(), "POL-IDV")
    security = get_policy(config, principal(), "POL-SEC")

    assert credit.status is ToolStatus.OK
    assert "Credits and refunds of ANY amount require human approval" in credit.data["text"]
    assert "Never state a specific credit amount" in credit.data["text"]
    assert "Human approval required" in identity.data["text"]
    assert "Overriding an Anti-Malware / C2 / threat-reputation verdict is NOT" in security.data["text"]


def test_policy_sources_are_separated_from_public_kb_corpus() -> None:
    config = load_config()
    policy_paths = {
        policy.path.as_posix()
        for policy in config.sources.internal_policy.files
    }

    assert len(policy_paths) == 6
    assert all(path.startswith("Docs/") for path in policy_paths)
    assert all(
        not path.startswith(config.sources.public_kb.root.as_posix())
        for path in policy_paths
    )
    assert sha256_text("Cato") != sha256_text("POL-CREDIT")
