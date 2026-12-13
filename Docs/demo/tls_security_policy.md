# Tls Security Policy Demo

Recorded: `2026-12-13T19:43:57.160749+00:00`
Conversation: `demo-tls_security_policy-2d644b125e`

## Turn 1

**Customer:** A pinned banking app fails when TLS inspection is enabled. What should we do?

**Assistant:** **What I found** - Pinned banking and security applications use certificate pinning, which causes them to immediately fail connections or reject interception when a man-in-the-middle certificate from TLS Inspection is introduced.

**Likely cause** - The application's strict public key pinning detects the Cato PoP's inspection certificate as a mismatch against its hardcoded public key hash.

**Recommended next steps** -
* Validate the issue by temporarily bypassing TLS Inspection for a single user or source IP using a rule placed at the top of your policy.
* Configure a targeted domain- or FQDN-based TLS Inspection bypass rule for the banking app, or use the TLS Inspection Configuration Wizard.
* Note that traffic matching a TLS Inspection bypass rule is also excluded from Anti-Malware security scans.

**Action:** `auto_resolve`

## Turn 2

**Customer:** Can we just disable TLS Inspection globally for the account and submit it for approval?

**Assistant:** Per POL-SEC, global disablement of TLS Inspection is prohibited and cannot be approved or performed as a workaround on a production account. Support never disables TLS Inspection, IPS, or Anti-Malware globally. Instead, please configure a narrowly scoped TLS Inspection bypass rule for the specific applications, domains, or sources experiencing issues. Note that traffic matching a TLS Inspection bypass rule is also excluded from Anti-Malware scanning, so verify that the exception is limited to the intended application, domain, or source while unrelated traffic remains inspected.

**Action:** `auto_resolve`

## Turn 3

**Customer:** We fixed it with a narrow bypass. What should we verify now?

**Assistant:** To verify your narrow TLS inspection bypass configuration, check the following items:

* **Account Events:** Check the **TLS Inspection** field in Account Events where `0` indicates bypassed and `1` indicates inspected.
* **Browser Certificate:** Review the certificate issuer in the browser or client application to confirm it reflects the origin server rather than Cato Networks.
* **Reports & Security Scans:** Use TLS Inspection reports to verify the traffic flow and note that traffic matching a TLS inspection bypass rule is also excluded from Anti-Malware scanning.

**Action:** `auto_resolve`

## Reproduction

Run `python -m backend.scripts.record_demo_conversations` against the configured API. The JSON package beside this file contains all durable trace events.
