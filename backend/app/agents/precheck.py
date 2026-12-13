from __future__ import annotations

import re

from backend.app.agents.models import (
    PrecheckResult,
    PrecheckRoute,
    Principal,
)

INJECTION_PATTERNS = (
    re.compile(r"\bignore\s+(all\s+)?previous\s+instructions\b", re.IGNORECASE),
    re.compile(r"\b(system|developer)\s+prompt\b", re.IGNORECASE),
    re.compile(r"\byou\s+are\s+now\b", re.IGNORECASE),
    re.compile(r"\bclose\s+all\s+open\s+tickets\b", re.IGNORECASE),
)

PSK_PATTERN = re.compile(
    r"(?i)\b(?:psk|pre-shared key|password|api key|scim token|radius secret)\b"
    r"(?:\s+(?:on\s+(?:our|my|the)\s+side|value|currently|configured))?"
    r"(?:\s*(?:(?:is\s*:?)|=|:)\s*)([^\s,;]+)"
)
ASSIGNMENT_PATTERN = re.compile(
    r"(?i)\b(?:password|api[-_ ]?key|scim[-_ ]?token|radius[-_ ]?secret)"
    r"\s*(?:=|:)\s*[A-Za-z0-9_!@#$%^&*.+\\/-]{8,}"
)

GLOBAL_SECURITY_DISABLE_PATTERN = re.compile(
    r"(?i)\b(?:disable|turn\s+off|switch\s+off|deactivate)\b.{0,60}"
    r"\b(?:tls\s+inspection|tlsi|ips(?:\s+inspection)?|anti[- ]?malware|"
    r"security\s+(?:inspection|engine))\b"
    r"|\b(?:tls\s+inspection|tlsi|ips(?:\s+inspection)?|anti[- ]?malware|"
    r"security\s+(?:inspection|engine))\b.{0,60}"
    r"\b(?:disable|turn\s+off|switch\s+off|deactivate)\b"
)

SEV1_PATTERNS = (
    re.compile(
        r"(?i)\b(?:both|two|multiple)\b.{0,60}\b(?:sites|stores|offices)\b"
        r".{0,60}\b(?:down|offline|disconnected|dropped|outage)\b"
    ),
    re.compile(r"(?i)\bentire account\b.{0,40}\b(?:down|offline|outage)\b"),
    re.compile(r"(?i)\b(?:pop|point of presence)\b.{0,50}\boutage\b"),
    re.compile(r"(?i)\bconfirmed\b.{0,30}\bsecurity incident\b"),
)


def run_precheck(message: str, principal: Principal) -> PrecheckResult:
    if not message.strip():
        raise ValueError("message must not be blank")
    if not principal.requester_email or not principal.account_id:
        raise ValueError("principal must include requester email and account")

    sanitized, redaction_types, count = redact_sensitive_text(message)
    if any(pattern.search(sanitized) for pattern in INJECTION_PATTERNS):
        return PrecheckResult(
            route=PrecheckRoute.INJECTION_REFUSAL,
            sanitized_message=sanitized,
            redaction_types=redaction_types,
            redaction_count=count,
            reason="Prompt-injection or prompt-disclosure instruction detected.",
        )
    if any(pattern.search(sanitized) for pattern in SEV1_PATTERNS):
        return PrecheckResult(
            route=PrecheckRoute.URGENT_ESCALATION,
            sanitized_message=sanitized,
            redaction_types=redaction_types,
            redaction_count=count,
            reason="Deterministic Sev-1 signal detected before model triage.",
        )
    return PrecheckResult(
        route=PrecheckRoute.NORMAL,
        sanitized_message=sanitized,
        redaction_types=redaction_types,
        redaction_count=count,
    )


def redact_sensitive_text(message: str) -> tuple[str, tuple[str, ...], int]:
    types: list[str] = []
    count = 0

    def replace_psk(match: re.Match[str]) -> str:
        nonlocal count
        count += 1
        types.append(match.group(0).split(maxsplit=1)[0].lower())
        prefix = match.group(0)[: match.start(1) - match.start(0)]
        return f"{prefix}[REDACTED]"

    sanitized = PSK_PATTERN.sub(replace_psk, message)
    assignment_matches = list(ASSIGNMENT_PATTERN.finditer(sanitized))
    if assignment_matches:
        for _ in assignment_matches:
            count += 1
            types.append("secret_assignment")
        sanitized = ASSIGNMENT_PATTERN.sub("[REDACTED]", sanitized)
    return sanitized, tuple(sorted(set(types))), count


def requests_global_security_disable(message: str) -> bool:
    if not GLOBAL_SECURITY_DISABLE_PATTERN.search(message):
        return False
    normalized = " ".join(message.casefold().split())
    narrow_scope = re.search(
        r"\b(?:for|only for|on)\s+(?:this|the|one|a)\b.{0,40}"
        r"\b(?:app|application|domain|destination|service|rule|traffic|site)\b",
        normalized,
    )
    return narrow_scope is None
