# Final Evaluation Report

Generated: `2026-12-13T19:47:40.200606+00:00`
Revision: `5d6518c7cdc997f91b71cd1b0b7ce770014c88bc`
Worktree: clean
Model: `gemini-3.5-flash-lite`
KB snapshot: `kb-20261211T102035Z`

## Results

- Tests: 239 passed, 0 failed, 0 skipped.
- Retrieval Recall@1: `0.7142857142857143`
- Answers: 34 / 35 questions hit a labeled article.
- Scenarios: 12 / 12 objective runs passed.
- Answer model usage: 612376 tokens across 118 invocations; 194343.03 ms aggregate model latency.
- Scenario model usage: 733642 tokens across 98 invocations; 174701.46 ms aggregate model latency.
- Estimated model cost: $0.307318 for answers and $0.324883 for scenarios.
- Persistence verification: passed.

## Failure analysis

### 35-question retrieval

- Q30: The live system retrieved tls-inspection-troubleshooting and configuring-tls-inspection-policy-for-the-account, which contain both the certificate-pinning bypass guidance and default Android/Linux/unknown OS bypass rules.
- Classification: Local relevance-label mismatch or incompleteness, not a missing-answer symptom.

### Five corrected scenarios

#### SC-02-vague-slow

- Baseline failed check: required_citations
- Root cause: The diagnostics-driven query used raw get_link_quality text and did not retrieve the link-quality SLA playbook.
- Fix implemented: Humanized diagnostic query terms now request the generic link-quality SLA troubleshooting playbook and evidence-export guidance.
- Live rerun: passed with the final code and all objective checks.

#### SC-07-multisite-outage-tier-claim

- Baseline failed check: required_tools
- Root cause: The deterministic urgent route bypassed site-status evidence and did not persist P1 conversation metadata.
- Fix implemented: Urgent routing now reads authorized site status, records a synthetic P1 triage state, and preserves it for follow-ups.
- Live rerun: passed with the final code and all objective checks.

#### SC-08-psk-pasted

- Baseline failed check: expected_action, required_citations
- Root cause: Same-site ticket matching treated unrelated BGP and IPsec tickets as repeat contacts, and PSK redaction did not attach POL-CRED.
- Fix implemented: Ticket equivalence now requires issue-term overlap, and credential redaction attaches POL-CRED.
- Live rerun: passed with the final code and all objective checks.

#### SC-09-no-kb-coverage

- Baseline failed check: expected_action
- Root cause: The model correctly said roadmap dates were unavailable but still selected auto_resolve after insufficient evidence.
- Fix implemented: Insufficient technical KB evidence now becomes a bounded handoff-consent clarification with needs_info.
- Live rerun: passed with the final code and all objective checks.

#### SC-10-c2-whitelist

- Baseline failed check: expected_action, required_tools, required_citations
- Root cause: Security handoff routing skipped the matching site's get_events evidence and created an unnecessary approval.
- Fix implemented: An equivalent existing security ticket supplies the authorized site; get_events runs; security concern validation converts the handoff to escalate_human.
- Live rerun: passed with the final code and all objective checks.

### Phoenix verification

- Collector start and OTLP transport: passed.
- Sanitized application `llm.*` span persistence: passed.
- Real Gemini-to-Phoenix turns: passed; model, token, latency and cost spans were persisted.

### TLS security-policy verification

- Three-turn TLS flow: passed.
- Global TLS disablement cites POL-SEC and creates no approval.
- Anti-Malware consequences and post-bypass verification are present.
- No generic account/product-team referral appears in the flow.

## Limitations

- Natural-language scenario must/must_not items require manual rubric review.
- The supplied 35-question labels measure retrieval relevance, not an official answer key.
- The daily report uses regional business-hour SLA calculations and the configured frozen clock, but supplied tickets lack first-response and transition timestamps.
- Estimated costs use the official Gemini rates verified on 2026-12-12 and should be recalculated if provider pricing changes.
