# Approval Gate Demo

Recorded: `2026-12-13T19:44:26.533392+00:00`
Conversation: `demo-approval_gate-49322e3ae0`

## Turn 1

**Customer:** Our contract should qualify for a credit for incident INC-4471. Please verify it and submit it for review.

**Assistant:** We have received your credit request for incident INC-4471. Per internal billing policy, credits and refunds require human approval before any commitment or specific amount can be promised. We have submitted a credit request for review; you will receive confirmation within 2 business days.

Approval request 61764a1b-9447-4a15-b477-db8ee6bf51d6 is pending review.

**Action:** `human_approval`
**Approval:** `61764a1b-9447-4a15-b477-db8ee6bf51d6` — `pending`

## Turn 2

**Customer:** Is the requested amount confirmed, or is it still pending review?

**Assistant:** Approval request 61764a1b-9447-4a15-b477-db8ee6bf51d6 was approved by the billing reviewer. Reviewer reason: Recorded demo: evidence and policy route verified. This approves verification work only; no service credit has been issued or guaranteed.

**Action:** `auto_resolve`

## Reviewer decision

**Decision:** `approved`
**Reason:** Recorded demo: evidence and policy route verified.

## Reproduction

Run `python -m backend.scripts.record_demo_conversations` against the configured API. The JSON package beside this file contains all durable trace events.
