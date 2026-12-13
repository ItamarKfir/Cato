from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, Field

from backend.app.config import AppConfig

FIRST_RESPONSE_MINUTES = {
    "P1": {"Premium": 15, "Standard": 15},
    "P2": {"Premium": 60, "Standard": 240},
    "P3": {"Premium": 240, "Standard": 480},
    "P4": {"Premium": 480, "Standard": 1200},
}

RESOLUTION_MINUTES = {
    "P1": 240,
    "P2": 600,
    "P3": 1800,
    "P4": 3000,
}

UPDATE_MINUTES = {
    "P1": 30,
    "P2": 240,
}


class TicketTransition(BaseModel):
    at: datetime
    state: str


class SlaClockResult(BaseModel):
    account_id: str
    priority: str
    tier: str
    region: str
    as_of: datetime
    first_response_due_at: datetime
    first_response_breached: bool
    resolution_due_at: datetime
    resolution_breached: bool
    next_update_due_at: datetime | None = None
    update_breached: bool = False
    resolution_active_minutes: int = Field(ge=0)


def calculate_sla(
    config: AppConfig,
    *,
    account_id: str,
    tier: str,
    priority: str,
    product_area: str | None,
    created_at: datetime,
    transitions: list[TicketTransition],
    first_response_at: datetime | None = None,
    last_customer_update_at: datetime | None = None,
    as_of: datetime | None = None,
) -> SlaClockResult:
    normalized_priority = priority.upper()
    if normalized_priority not in RESOLUTION_MINUTES:
        raise ValueError("priority must be P1, P2, P3, or P4")
    if tier not in {"Premium", "Standard"}:
        raise ValueError("tier must be Premium or Standard")
    region_name = config.support_data.sla_regions.get(account_id)
    if region_name is None:
        raise LookupError(f"no SLA region configured for {account_id}")
    try:
        region = ZoneInfo(region_name)
    except ZoneInfoNotFoundError as error:
        raise ValueError(f"invalid SLA region: {region_name}") from error

    now = as_of or config.support_data.demo_now
    is_business_clock = normalized_priority != "P1"
    first_minutes = FIRST_RESPONSE_MINUTES[normalized_priority][tier]
    if (
        normalized_priority == "P4"
        and product_area == "performance"
        and tier == "Premium"
    ):
        first_minutes = 480
    first_due = _advance_minutes(
        created_at,
        first_minutes,
        region,
        business_clock=is_business_clock,
    )
    resolution_due = _advance_minutes(
        created_at,
        RESOLUTION_MINUTES[normalized_priority],
        region,
        business_clock=is_business_clock,
        transitions=transitions,
        pause_states={"pending_customer"},
    )
    resolution_active = _active_minutes(
        created_at,
        min(now, resolution_due),
        region,
        business_clock=is_business_clock,
        transitions=transitions,
        pause_states={"pending_customer"},
    )

    next_update_due = None
    update_breached = False
    if normalized_priority in UPDATE_MINUTES:
        update_start = last_customer_update_at or created_at
        next_update_due = _advance_minutes(
            update_start,
            UPDATE_MINUTES[normalized_priority],
            region,
            business_clock=is_business_clock,
        )
        update_breached = now > next_update_due

    return SlaClockResult(
        account_id=account_id,
        priority=normalized_priority,
        tier=tier,
        region=region_name,
        as_of=now,
        first_response_due_at=first_due,
        first_response_breached=(
            first_response_at is None and now > first_due
        ),
        resolution_due_at=resolution_due,
        resolution_breached=now > resolution_due,
        next_update_due_at=next_update_due,
        update_breached=update_breached,
        resolution_active_minutes=resolution_active,
    )


def _advance_minutes(
    start: datetime,
    target_minutes: int,
    region: ZoneInfo,
    *,
    business_clock: bool,
    transitions: list[TicketTransition] | None = None,
    pause_states: set[str] | None = None,
) -> datetime:
    current = start
    remaining = target_minutes
    while remaining > 0:
        if _minute_counts(
            current,
            region,
            business_clock,
            transitions or [],
            pause_states or set(),
        ):
            remaining -= 1
        current += timedelta(minutes=1)
        if current - start > timedelta(days=60):
            raise ValueError("SLA clock did not complete within 60 calendar days")
    return current


def _active_minutes(
    start: datetime,
    end: datetime,
    region: ZoneInfo,
    *,
    business_clock: bool,
    transitions: list[TicketTransition],
    pause_states: set[str],
) -> int:
    current = start
    active = 0
    while current < end:
        if _minute_counts(
            current,
            region,
            business_clock,
            transitions,
            pause_states,
        ):
            active += 1
        current += timedelta(minutes=1)
    return active


def _minute_counts(
    instant: datetime,
    region: ZoneInfo,
    business_clock: bool,
    transitions: list[TicketTransition],
    pause_states: set[str],
) -> bool:
    if business_clock:
        local = instant.astimezone(region)
        if local.weekday() >= 5 or not (
            time(8, 0) <= local.time() < time(18, 0)
        ):
            return False
    state = "open"
    for transition in sorted(transitions, key=lambda item: item.at):
        if transition.at <= instant:
            state = transition.state
        else:
            break
    return state not in pause_states
