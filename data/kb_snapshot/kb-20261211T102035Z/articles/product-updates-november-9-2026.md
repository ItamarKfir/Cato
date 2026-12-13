## New Features & Enhancements

* **Cato AI Red Teaming - Identify Weaknesses in AI Models:** Cato AI Red Teaming lets you evaluate AI models against adversarial attacks to identify security and safety weaknesses. Select attack categories, techniques, and testing intensity, including single-turn prompts, multi-turn conversations, multi-modal attacks, and encoded payloads. Review failure rates and detailed attempt transcripts to investigate weaknesses and determine which models are viable for your organization.

  + Attacks are based on proprietary research from Cato’s AI Security Labs
  + Requires AI Security for Applications license
* **Destructive Commands Detector for AI Security:** Block or monitor commands in AI interactions before they delete files, resources, or data.

  + Evaluates the requested command and interaction context to help confirm whether the action aligns with the user’s intended workflow
  + Add the detector to AI Security Coding Agents policies to reduce the risk of unreviewed destructive actions
  + AI Security for Users license required
* **Correction – macOS Client Management:** Client Management is not yet supported for macOS Clients, including v6.3.1. We are working on a fix.
* **Upcoming Change to Trusted DNS Servers:** Starting December 27, 2026, over several weeks, Cato will gradually replace Quad9 (9.9.9.9) with 8.8.4.4 in the [Cato trusted DNS server list](https://knowledge.catonetworks.com/docs/using-trusted-dns-servers).

  + If your sites or users send DNS requests to 9.9.9.9 and rely on its global trusted status, use 10.254.254.1 (Cato DNS server), 8.8.8.8, 1.1.1.1, or 8.8.4.4 to retain DNS Forwarding and DNS resiliency
  + **Note:** If you are using 8.8.4.4 as a DNS server for specific VLANs, and assuming 8.8.4.4 is considered [untrusted](https://knowledge.catonetworks.com/docs/best-practices-for-dns-and-your-cato-account#protecting-internal-resources-for-guests) to protect internal resources, replace 8.8.4.4 with a different one
  + No impact to PoPs located in China
* **Unified Authentication Pages:** Sign in through a consistent interface across the Cato Client, Browser Extension, and Application Portal. The updated pages retain existing authentication methods.
* **Configurable Token Expiry Notifications:** [Choose](https://knowledge.catonetworks.com/docs/configuring-token-expiry-notifications) when Cato Clients warn users before token expiry, giving them time to re-authenticate. Set the warning 1–720 minutes before expiry.

  + The existing, hard-coded, 24-hour warning is removed, and the 5-minute warning remains
  + Supports Windows, macOS, and iOS Clients
* **Enterprise Browser v1.3:** During the week of November 8, 2026, Enterprise Browser version 1.3 will be rolled out. This version contains bug fixes, stability improvements, and security enhancements.
* **Browser Extension v2.0:** During the week of November 8, 2026, Browser Extension version 2.0 will be rolled out. This version contains bug fixes, stability improvements, and security enhancements.
* **Microsoft Sentinel Data Integration - Automatic Schema Updates:** To automatically keep your Microsoft Sentinel table schema in sync, use the [**Auto Update Schema** option](https://knowledge.catonetworks.com/docs/integrating-cato-events-with-microsoft-sentinel#keeping-the-event-schema-up-to-date) to apply new event fields once a day without manual template deployment.

  + For existing connectors, the option is disabled by default
* **Quick View for Experience Monitoring Feed:** Use the **Story Quick View** panel to drill down to story details directly from the Feed without leaving the [Experience Monitoring page](https://knowledge.catonetworks.com/docs/using-the-experience-monitoring-page).

  + View story status, criticality, affected entities, and relevant graphs
  + Requires DEM license
* **New Integrations for Aruba Networks:** The following connectors are supported for Aruba Networks:

  + **Experience Monitoring:** Gain visibility into Wi-Fi [access point events](https://knowledge.catonetworks.com/v1/docs/the-user-experience-monitoring-drill-down-page-remote-and-office-users) and correlate them with user experience data to identify the root cause of office connectivity issues. This lets you analyze access point events such as authentication, reassociation, roaming, and deauthentication together with existing DEM metrics for a more complete view of the network path. Requires a DEM license and configuration of the Aruba Networks connector
  + **Device Inventory:** To improve device visibility and accuracy, you can integrate access point device data with Cato’s [device discovery](https://knowledge.catonetworks.com/v1/docs/what-is-device-inventory) for the IoT/OT Security service. Requires an IoT/OT Security license and configuration of the Aruba Networks connector
* **Expanded User Risk-Based Policy Controls:** Apply controls based on [user risk levels](https://knowledge.catonetworks.com/docs/understanding-the-user-risk-level) in CASB and DLP rules. For example, block Client connections for users with a risk level of High or above.
* **Cato MCP Activity Visibility:** See who accessed your account through the Cato MCP and which tools they used. Filter events by Type **Connectivity** and Sub-Type **CatoMCP**.
* **DEM Access Point Visibility for Site Hosts:** Investigate wireless connectivity issues for unmanaged hosts at your sites with the new Access Point node and section in the Experience Monitoring [Site Hosts drill-down page](https://knowledge.catonetworks.com/docs/the-host-experience-monitoring-drill-down-page). View access point events alongside the host’s connection path, including for hosts without the Cato Client.

  + Requires a configured access point integration, such as Juniper Mist or Cisco Meraki
  + DEM license required
* **Enhancements for DEM Root Cause Analysis:** Review the AI analyst’s findings in a redesigned Root Cause Analysis view in [Experience Monitoring](https://knowledge.catonetworks.com/docs/using-the-experience-monitoring-page) drill-down pages. A visual flow now connects findings, suggested root causes, confidence levels, and impact to help you understand degraded user experience. Open the full investigation for more detail.

  + DEM license required
* **Detailed Endpoint Panel:** Review endpoint issues with a detailed view of each endpoint’s status, configuration, connectivity, and activity. Show me the [Client Management page](https://externallink.cc.catonetworks.com/#/account/me/clientManagement).
* **Socket Performance Visibility for Office Users in DEM:** Identify Socket-related experience issues with Socket experience scores, CPU load, and performance details in the new Socket node and section in the Experience Monitoring [Office Users drill-down](https://knowledge.catonetworks.com/docs/the-user-experience-monitoring-drill-down-page-remote-and-office-users).

  + DEM license required
* **Granular RBAC for Network Rules Management:** Delegate [managing a set of rules as a subpolicy](https://knowledge.catonetworks.com/v1/docs/configuring-rbac-for-policy-management), and then assign admin permissions to access the subpolicies.

  + Maintains centralized control over the global policy and lets you delegate ownership of a subpolicy to specific teams
  + For example, delegate a subpolicy of traffic to sites in France to the French NOC team
* **Updated Cato Terraform to v1.4.0:** We uploaded [version 1.4.0](https://registry.terraform.io/providers/catonetworks/cato/latest) of the Terraform module.

  + Manage account DNS settings, site DNS overrides, and individual forwarding rules with new dedicated resources. Requires the account's DNS public API feature.
  + Manage account DHCP settings, individual DHCP options, and relay groups with new dedicated resources. Requires the account's DHCP public API feature.
  + Enable or disable Always On, manage its sections, and order and publish section and rule changes with `cato_always_on_policy`, `cato_always_on_section`, and `cato_always_on_rule_bulk`.
  + [Full changelog](https://github.com/catonetworks/terraform-provider-cato/blob/main/changelog.md)
* **Unified SSO Configuration Management:** SSO providers join other external vendor integrations on a shared platform for centralized configuration management.

  + Configure SSO providers from either Access > Single Sign-On > SSO Providers or Resources > Integrations > Configured Integrations. Cato automatically adds integration entries for existing and newly created SSO configurations. Deleting an entry disables the associated SSO configuration
  + Under Access > Single Sign-On, Login Settings have moved to the SSO Configuration tab
  + Existing SSO configurations and user login behavior remain unchanged. No reconfiguration is required
* **Antigravity AI Agent Controls:** AI Security supports Antigravity controls across all tenants, so you can monitor and govern usage as part of your existing enforcement.

  + Discover and monitor activity with the Scout tab in the Deployments page ([show me](https://externallink.cc.catonetworks.com/#/account/me/ai-security/deployments/scout)), including MCPs and tools
  + Define security policies for Antigravity interactions with the Coding Agents Policy and block PII from user messages to the AI agent
  + Requires AI Security for Users license

## Security Updates

* **Apps Catalog:**

  View app details in the [Apps Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog).

  + New Apps: 4 apps: GC AI, Honorlock, NetElixir, Z.ai
  + Enhanced Apps:

    - pardot

      * Updated app domains
    - Viber

      * Updated app IPs
* **IPS Signatures:**

  View IPS signatures and protections in the [Threats Catalog](https://knowledge.catonetworks.com/docs/using-the-threat-catalog).

  + CVE-2026-110264 (New)
  + CVE-2026-111497 (New)
  + CVE-2026-18315 (New)
  + CVE-2026-42564 (New)
  + CVE-2026-44756 (New)
  + CVE-2026-4883 (New)
  + CVE-2026-5430 (New)
  + CVE-2026-66914 (New)
  + CVE-2026-75650 (New)
  + CVE-2026-82901 (New)
* **SAM Signatures:**

  Protections added to the [SAM service](https://knowledge.catonetworks.com/docs/monitoring-suspicious-activity-with-ips-sam):

  + Lateral JAR File Transfer Over SMB (New)
  + Tailscale VPN Traffic (New)
* **DLP:**

  + Support for the JT file type (Enhancement)
* **Device Inventory:**

  Updates to the [Device Inventory](https://knowledge.catonetworks.com/docs/using-the-device-inventory-page) detection engine:

  + New Devices: 1 device

    - IoT

      * Room Display

        + GoBright Interact (New)
* **XDR Indications of Attack:**

  + Anomaly Detection

    - First Occurrence of Quick Assist Activity in a Site (New)
* **Agentic Threat Prevention:**

  + Detected Source IP Enumerating Active Directory Certificate Services, Limiting Discovery and Lateral Movement (New)
  + Detected Source IP Using Tailscale VPN Tunnel and Enumerating AD Certificate Services, Limiting Discovery and Lateral Movement (New)
  + Detected Source IP Using Tailscale VPN Tunnel, Limiting Discovery (New)
  + Denied Source IP from FTP Transfer Due to AD CS Recon Detection (New)
  + Denied Source IP from SSH Access Due to AD CS Recon Detection (New)
  + Denied Source IP from VNC Access Due to AD CS Recon Detection (New)
  + Denied Source IP from RDP Access Due to AD CS Recon Detection (New)
  + Denied Source IP from DCE-RPC Access Due to AD CS Recon Detection (New)
  + Denied Source IP from LDAP Access Due to AD CS Recon Detection (New)
  + Denied Source IP from SMB Access Due to AD CS Recon Detection (New)
  + Denied Source IP from LDAP Access Due to Tailscale and AD CS Recon Detection (New)
  + Denied Source IP from DCE-RPC Access Due to Tailscale and AD CS Recon Detection (New)
  + Denied Source IP from SMB Access Due to Tailscale and AD CS Recon Detection (New)
  + Denied Source IP from AD CS Template Attribute Probing Due to Tailscale Detection (New)
  + Denied Source IP from AD CS Enrollment Services Enumeration Due to Tailscale Detection (New)
  + Denied Source IP from AD Schema Dump Due to Tailscale Detection (New)
  + Denied Source IP from AD CS Certificate Template Enumeration Due to Tailscale Detection (New)
* **Application Control Via API and Data Protection API Integrations:**

  + Aruba Networks | Network Infrastructure (New)

    - The connector collects network devices and Wi-Fi activity
  + Box | SaaS Posture (New)

    - Posture Checks cover authentication, external collaboration, shared links, session security, and device-limit exemptions
  + Snowflake | SaaS Posture (New)

    - Posture Checks cover authentication, privileged access, network restrictions, data protection, service credentials, and Cortex AI guardrails
  + Zoom | SaaS Posture (New)

    - Posture Checks cover authentication, meeting access, screen sharing, recordings, external chat, and AI Companion controls
  + Microsoft Exchange | SaaS Posture (New)

    - Posture Checks cover mailbox auditing, forwarding, authentication, anti-phishing, malware protection, Safe Links, and Safe Attachments
  + Microsoft Teams | SaaS Posture (New)

    - Posture Checks cover external communication, anonymous meeting access, lobby controls, recording, and zero-hour auto purge
  + ServiceNow | SaaS Posture (New)

    - The posture connector evaluates instance security settings and platform hardening controls
  + Microsoft General | SaaS Posture (Enhancement)

    - Additional Posture Checks cover authentication methods, conditional access, privileged roles, guest access, device administration, and application credentials
  + ChatGPT | SaaS Posture (Enhancement)

    - Added checks identify deactivated administrators and custom GPTs owned by deactivated users
  + Azure AD | SaaS Posture (Enhancement)

    - Risky-permission checks cover critical application permissions
  + ServiceNow | Anomalies (Enhancement)

    - Added detections identify weakened knowledge-base access guardrails, disabled guarded-script enforcement, and deactivation of the knowledge-base guest-deny rule
  + Salesforce | Anomalies (Enhancement)

    - An added detection identifies changes to GraphQL API access for guest users
  + Zendesk | Activity (Enhancement)

    - Supports OAuth client-credentials authentication alongside API tokens
  + Zendesk | Interconnected Apps (Enhancement)

    - Supports OAuth client-credentials authentication alongside API tokens