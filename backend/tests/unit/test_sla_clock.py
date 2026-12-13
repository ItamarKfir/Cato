from datetime import datetime, timezone

from backend.app.agents.sla_clock import TicketTransition, calculate_sla
from backend.app.config import load_config


def test_p1_clock_runs_24x7() -> None:
    result = calculate_sla(
        load_config(),
        account_id="ACC-1008",
        tier="Standard",
        priority="P1",
        product_area="incident",
        created_at=datetime(2026, 8, 28, 20, 0, tzinfo=timezone.utc),
        transitions=[],
        as_of=datetime(2026, 8, 28, 20, 10, tzinfo=timezone.utc),
    )

    assert result.first_response_due_at == datetime(
        2026, 8, 28, 20, 15, tzinfo=timezone.utc
    )
    assert result.resolution_due_at == datetime(
        2026, 8, 29, 0, 0, tzinfo=timezone.utc
    )


def test_pending_customer_pauses_only_resolution_clock() -> None:
    start = datetime(2026, 8, 28, 12, 0, tzinfo=timezone.utc)
    result = calculate_sla(
        load_config(),
        account_id="ACC-1002",
        tier="Standard",
        priority="P2",
        product_area="cloud",
        created_at=start,
        transitions=[
            TicketTransition(
                at=datetime(2026, 8, 28, 12, 30, tzinfo=timezone.utc),
                state="pending_customer",
            ),
            TicketTransition(
                at=datetime(2026, 8, 28, 12, 45, tzinfo=timezone.utc),
                state="open",
            ),
        ],
        as_of=datetime(2026, 8, 28, 13, 0, tzinfo=timezone.utc),
    )

    assert result.first_response_due_at < result.resolution_due_at
    assert result.resolution_active_minutes == 45


def test_pending_approval_does_not_pause_resolution_clock() -> None:
    start = datetime(2026, 8, 28, 13, 0, tzinfo=timezone.utc)
    result = calculate_sla(
        load_config(),
        account_id="ACC-1002",
        tier="Standard",
        priority="P3",
        product_area="billing",
        created_at=start,
        transitions=[
            TicketTransition(
                at=datetime(2026, 8, 28, 13, 30, tzinfo=timezone.utc),
                state="pending_approval",
            )
        ],
        as_of=datetime(2026, 8, 28, 15, 0, tzinfo=timezone.utc),
    )

    assert result.resolution_active_minutes == 120


def test_premium_performance_p4_uses_eight_hour_response() -> None:
    result = calculate_sla(
        load_config(),
        account_id="ACC-1001",
        tier="Premium",
        priority="P4",
        product_area="performance",
        created_at=datetime(2026, 8, 28, 6, 0, tzinfo=timezone.utc),
        transitions=[],
        as_of=datetime(2026, 8, 28, 6, 0, tzinfo=timezone.utc),
    )

    assert result.first_response_due_at == datetime(
        2026, 8, 28, 14, 0, tzinfo=timezone.utc
    )
