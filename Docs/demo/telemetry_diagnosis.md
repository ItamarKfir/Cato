# Telemetry Diagnosis Demo

Recorded: `2026-12-13T19:44:20.833530+00:00`
Conversation: `demo-telemetry_diagnosis-20ca49fea7`

## Turn 1

**Customer:** Since last night's AWS maintenance our IPsec tunnel to the Frankfurt VGW is down and events keep saying NO_PROPOSAL_CHOSEN. Nothing changed on our side.

**Assistant:** **What I found** - The primary and secondary IPsec tunnels for the AWS Frankfurt VGW site are down with continuous `NO_PROPOSAL_CHOSEN` errors in the event logs. Cato is currently configured with encryption `AES GCM 256` and DH group `14`, whereas the AWS peer's reported parameters indicate an expectation of child SA encryption `AES CBC 256` with integrity `SHA256` and DH group `14` following the AWS-side maintenance.

**Likely cause** - AWS-side tunnel options were regenerated during maintenance, creating a cryptographic proposal mismatch where Cato's encryption proposal does not match the AWS peer's new settings.

**Recommended next steps** -
- In the Cato Management Application, navigate to the site's IPsec tab and review the Init and Auth Message Parameters.
- Update Cato's encryption settings to match the AWS peer parameters (AES CBC 256 with SHA256 integrity and DH group 14), or update the AWS virtual private gateway configuration to match Cato's settings.

**Action:** `auto_resolve`

## Turn 2

**Customer:** Which side should we change? We do not want to touch AWS again.

**Assistant:** Since you prefer not to make further adjustments on AWS, you should update the configuration on the Cato side to match the parameters expected by the AWS peer. Specifically, navigate to the site's IPsec tab in the Cato Management Application and update the encryption settings from AES GCM 256 to AES CBC 256 with SHA256 integrity and DH group 14, matching the parameters reported by the AWS peer.

**Action:** `auto_resolve`

## Turn 3

**Customer:** Cato initiates the connection. Do we need anything after saving?

**Assistant:** Once you save the IPsec configuration changes in the Cato Management Application, Cato automatically initiates the connection to re-establish the tunnel, provided that 'Initiate Connection by Cato' is enabled. For IKEv2 tunnels, resetting or bringing up the tunnel typically takes up to two minutes. If the tunnel does not come up automatically after saving, you can manually trigger a reset by expanding the Primary or Secondary section in the site's IPsec tab and clicking Reset Tunnel.

**Action:** `auto_resolve`

## Reproduction

Run `python -m backend.scripts.record_demo_conversations` against the configured API. The JSON package beside this file contains all durable trace events.
