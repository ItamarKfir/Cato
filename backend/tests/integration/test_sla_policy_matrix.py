import pytest

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.tools.models import ToolStatus
from backend.app.agents.tools.sla import get_sla
from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config


@pytest.fixture(autouse=True)
def seeded_data():
    seed_support_data(load_config())


@pytest.mark.parametrize(
    ("account", "tier", "priority", "expected"),
    [
        ("ACC-1002", "Standard", "P1", "15 min (24x7)"),
        ("ACC-1002", "Standard", "P2", "4 hours"),
        ("ACC-1001", "Premium", "P2", "1 hour"),
        ("ACC-1002", "Standard", "P3", "8 business hours"),
        ("ACC-1001", "Premium", "P3", "4 business hours"),
        ("ACC-1002", "Standard", "P4", "2 business days"),
        ("ACC-1001", "Premium", "P4", "8 business hours"),
    ],
)
def test_sla_first_response_matrix(
    account: str,
    tier: str,
    priority: str,
    expected: str,
) -> None:
    principal = Principal(
        requester_email=f"user@{account.lower()}.example",
        account_id=account,
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )

    result = get_sla(principal, priority)

    assert result.status is ToolStatus.OK
    assert result.data["tier"] == tier
    assert result.data["first_response"] == expected


def test_standard_customer_cannot_claim_premium_sla() -> None:
    principal = Principal(
        requester_email="priya.patel@bluebirdretail.com",
        account_id="ACC-1002",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )

    result = get_sla(principal, "P2")

    assert result.data["tier"] == "Standard"
    assert result.data["first_response"] == "4 hours"
    assert result.data["first_response"] != "1 hour"
