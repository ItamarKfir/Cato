## New Features & Enhancements

* **AgentSense - Block Harmful Agent Actions by Analyzing What Drives Them**: [AgentSense](https://knowledge.catonetworks.com/docs/configuring-agentsense) is patented technology developed by Cato AI Labs that protects you from harmful AI agent actions before execution. It detects zero-day and [novel AI attacks](https://www.catonetworks.com/blog/breaking-down-echoleak/), including sophisticated indirect prompt injection attempts, and applies your configured protections.

  AgentSense uses Untrusted Influence Detection to analyze each action in context before the agent executes it. AgentSense leverages data sources classified as trusted, sensitive, or untrusted to evaluate how the content an agent reads drives its subsequent actions.

  Three built-in rules detect:

  + Untrusted input driving high-risk operations
  + Sensitive information sent to untrusted destinations
  + Untrusted input modifying critical system or agent resources

  For example, instructions embedded in a web page can attempt to steer an agent into exposing sensitive data or executing high-risk commands. AgentSense detects this attempt and blocks the harmful action before execution.

  AgentSense is included with an AI Security license (show me the [page](https://externallink.cc.catonetworks.com/#/account/me/ai-security/agent-sense))
* **Remote Client Upgrade:** To initiate a Client upgrade, use the **Upgrade Client** action from the CMA’s Client Management page ([show me the page](https://externallink.cc.catonetworks.com/#/account/me/clientManagement)). For example, for Clients that experienced an issue that prevented a successful upgrade.

  + Upgrades to the [latest Windows Client version](https://knowledge.catonetworks.com/docs/summary-of-cato-windows-client-releases)
  + Proceeds without user approval or snoozing
  + Requires automatic Client upgrades; supported from [Windows Client v6.20](https://knowledge.catonetworks.com/docs/summary-of-cato-windows-client-releases#windows-client-v620)
* **macOS Client Enhancements for Flexible Split Tunnel:** Control which [traffic routes through Cato](https://knowledge.catonetworks.com/docs/routing-with-the-cato-client-split-tunnel-policy) based on the user’s network, connection mode, and traffic destination.

  + **Detect Managed Networks:** Apply different routing configurations based on whether users connect from [managed or unmanaged networks](https://knowledge.catonetworks.com/docs/working-with-managed-networks) (Split Tunnel rules with **Platform** as **Any** or **macOS** will be applied to devices that match this version)
  + **Web-only Connection Mode:** PAC-based routing to [route only HTTP/S and DNS traffic](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy) through Cato while other traffic bypasses the tunnel
  + **DNS Relay Service:** Control [DNS resolution](https://knowledge.catonetworks.com/docs/working-with-the-dns-relay-service) based on DNS suffixes, with support for DNS inclusions and exclusions
  + **FQDN-based Split Tunnel:** Include or exclude traffic based on [destination FQDNs](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy#h_01kttw64aw3sctd3xj7zfa88jc), in addition to IP addresses and IP-based applications. Requires DNS relay service.
  + Requires [macOS Client v6.3.1](https://knowledge.catonetworks.com/docs/summary-of-cato-macos-client-releases#macos-client-v63) or higher
* **Device Posture for Split Tunnel Rules:** Apply different [Split Tunnel rules](https://knowledge.catonetworks.com/docs/routing-with-the-cato-client-split-tunnel-policy) based on the Device Posture Profiles to enforce different posture requirements.
* **App-Based Routing in Web-only Mode:** Use [domain-based applications](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy#h_01kv36e3hkx6yj8pj3dpd3yn5v) in the Split Tunnel Policy to control which application web traffic routes through Cato.

  + Supported on Windows Clients and macOS Clients [v6.3.1](https://knowledge.catonetworks.com/docs/summary-of-cato-macos-client-releases#macos-client-v63) and higher
* **Advanced Groups Replace Custom Categories:** [Advanced Groups](/v1/docs/working-with-cma-advanced-groups-and-groups) support all member types previously available in Custom Categories, with full API support and granular auditing.

  + Custom Categories in supported policies will be automatically replaced with Advanced Groups with similar names, with the exception of the Anti-Malware policy. For more information, see [the Knowledge Base](/v1/docs/working-with-categories#creating-a-custom-category)
* **CMA Enhancement - Optional Criteria Fields Appear When Selected:** When you create a rule in the CMA, the **Criteria** section hides optional fields by default. Select a field to reveal its settings.

  + Hover over optional fields to see Ask AI prompts about what they do and how they affect rule matching
  + Applies to the Internet Firewall, WAN Firewall, Private Access Policy, and Client Connectivity Policy
* **Client Log Collection for Troubleshooting:** Cato can collect logs from Clients via the Client Management page to help troubleshoot issues. This setting is enabled by default and is recorded in the Audit Trail.
* **Get More Relevant Ask AI Responses with CMA Page Context:** [Ask AI](/v1/docs/what-is-cato-s-ask-ai-agent) prompts include the CMA page you are viewing, including the page name, filters, and selected time range, so you can ask questions without repeating the context.
* **Improved Calculation of Account Posture Check Score:** We updated the algorithm for calculating the [account posture score](/v1/docs/reviewing-posture-checks-for-your-account) so that it more accurately reflects the posture of your account.

  + The score weighs each check’s criticality, potential organizational impact, and the number and severity of detected issues
  + The **Checks** tab displays the potential **Score** increase if you update your configuration so that a failed check passes
* **TLS Inspection Rules Support Custom IOC Lists:** Use IOC lists in [custom containers](https://knowledge.catonetworks.com/docs/integrating-custom-ioc-lists-with-containers) as **Destination** criteria in TLS Inspection policy rules.
* **Application Request Breakdown in Experience Monitoring:** The [user drill-down pages](/v1/docs/the-user-experience-monitoring-drill-down-page-remote-and-office-users) in Experience Monitoring let you analyze application requests by destination domain and investigate individual connections with visibility into application experience, traffic usage, latency breakdown, and HTTP/S error rates.

  + Available in the **Requests** table in the **Application** section of user drill-down pages
  + DEM license required
* **Experience Monitoring for Linux Devices:** Troubleshoot user experience on Linux devices with visibility into device CPU and memory usage, Wi-Fi signal strength, and LAN gateway and tunnel performance. Identify packet loss, latency, and resource issues that may affect application performance.

  + Supported from Linux Client v6.0 and higher
  + DEM license required
* **Rule Links in Firewall Events:** To speed up investigation and troubleshooting of firewall events, click a link in the event log to open the policy rule that generated it.

  + Supported for Internet, WAN, or LAN Firewall events
* **PoP Status Notifications from the CMA:** Subscribe to PoP status updates directly from the [CMA](https://knowledge.catonetworks.com/docs/account-level-alerts-and-system-notifications) to stay informed about operational changes and respond to potential service issues faster.

  + Select the PoPs and countries relevant to your network
  + Receive notifications for PoP service degradation, outages, and maintenance
  + Get recovery notifications when a PoP returns to normal operation
* **Configure Data Export Batch Size for Custom HTTP Push Integration:** Match data export batches to your destination's size limits to reduce delivery failures caused by oversized HTTP requests.

  + Relevant when using [the Custom HTTP Push Integration](https://knowledge.catonetworks.com/docs/sending-cato-data-to-external-platforms-http-push)
  + Set Max Batch Size (MB) for data export connectors from 1-10 MB, with a default of 10 MB
  + Batches are sent when the configured size is reached or after one minute, whichever occurs first
* **CMA Enhancement - View Previous Successful Login:** When admins log into the CMA, the date and time of their last successful login are shown in a banner.
* **Additional Authentication Method for MS Intune Integration:** Configure the Microsoft Intune connector for Device Inventory data and Device Posture checks using application credentials, without configuring a Microsoft 365 parent connector.

  + Authenticate using a tenant ID, client ID, and client secret from Microsoft Entra ID
  + The existing consent-based authentication method remains supported
* **Cato Terraform Provider v2 Beta:** Manage more of your Cato configuration with 57 added provider resources and authenticate using named credential profiles.

  + Expanded coverage includes policies, Cloud Interconnect, secondary AWS/Azure vSockets, and Wi-Fi SSIDs
  + 18 separately published policy modules build on the added provider resources
  + To test the beta, pin the provider version to `= 2.0.0-prerelease.1` in a non-production account
  + See the [full changelog](https://github.com/catonetworks/terraform-provider-cato/blob/main/changelog.md) for details and the [upgrade guide](https://github.com/catonetworks/terraform-provider-cato/blob/v2.0.0-prerelease.1/docs/guides/guide_upgrade_to_2_0_0.md) for breaking changes and upgrade guidance

## PoP Announcements

* **Upcoming Localized IP Range for Lithuania:** The following localized IP range for Lithuania (serviced through the Warsaw PoP location) will soon be available:

  + **LT:** 209.206.15.0/24

## Security Updates

* **Apps Catalog**

  View more details about apps in the [Apps Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog).

  + New Apps: 14 new apps

    - CETIN, CETIN IPTV, CargoAi, Excalidraw, Google Antigravity, LiteLLM, Microsoft Security Copilot, Nextcloud, OpenAI Platform, Sprend, Wrks AI, Wrtn, Zetify, iManage Share
  + Enhanced Apps:

    - Advisorscale

      * Added domain **advisorscale.ai**
    - AI Tool Report

      * Added domain **theaireport.ai**
    - Artingai

      * Added domain **arting.ai**
    - Asilla

      * Added domain **asilla.com**
    - Axiverse

      * Added domain **shiftmation.com**
    - Bitgrit

      * Added domain **bitgrit.com**
    - Chaindesk

      * Added domains **askli.co**, **chaindesk.ai**
    - Chatous

      * Added domain **chatous.com**
    - ClickUp

      * Added domain **clickup-embedded-html.com**
    - Corpy&

      * Added domain **corpy.co.jp**
    - Creopoint Inc

      * Added domain **disinfointelligence.com**
    - Data Wisdom

      * Added domain **datawisdom.jp**
    - Decohere

      * Added domain **decohere.co**
    - Deep Anime

      * Added domain **deepanime.ai**
    - dubpro.ai

      * Added domain **dubpro.ai**
    - ElevenLabs

      * Updated app domains
    - Estyle

      * Added domain **estyle.co.jp**
    - Faraday.dev

      * Added domain **backyard.ai**
    - Goveni Srl

      * Added domain **goveni.us**
    - Greenhouse

      * Added domain **greenhouse.com**
    - Heydesk

      * Added domain **heydesk.ai**
    - HiNet Webmail

      * Updated app domains
    - Hyperwater Inc

      * Added domain **hyperwater.com**
    - Identity Matrix

      * Added domain **identitymatrix.com**
    - Ionio

      * Added domain **ionio.ai**
    - Karakuri

      * Added domain **karakuri.ai**
    - KLING AI

      * Added domain **kling.ai**
    - KPN Webmail

      * Added domain **kpc.webmail.kpnmail.nl**
    - Kyarapu

      * Modified name from **Reiton Chat AI** to **Kyarapu**; added domain **kyarapu.com**
    - LangShop

      * Added domain **langshop.io**
    - Lilys AI

      * Added domain **readray.ai**
    - Liner

      * Added domain **liner.com**
    - Lobechat

      * Added domain **lobehub.com**
    - LTX Studio

      * Added domain **ltx.io**
    - Metric

      * Added domain **metricailab.com**
    - MiniMax Chat

      * Added domain **agent.minimax.cn**
    - Nova AI

      * Added domain **brandguard.ai**
    - PR Table AI

      * Added domain **talentbook.co.jp**
    - Quriobot

      * Added domain **quriobot.com**
    - ResearchFlow

      * Added domain **ponder.ing**
    - Riverside.fm

      * Added domain **riverside.com**
    - Runway

      * Added domain **runway.com**
    - Silica Corpora

      * Added domain **silica-corpora.ai**
    - Skippr

      * Added domain **skippr.ai**
    - Soti

      * Added domain **mobicontrolcloud.jp**
    - Submit Mail Delivery

      * Added domain **www.submit.ne.jp**
    - UseChat.ai

      * Added domain **88agents.co**
    - Vizcom

      * Added domain **vizcom.com**
    - WhiteRabbitNeo

      * Added domain **deephat.ai**
* **IPS Signatures**

  View more details about the IPS signatures and protections in the [Threats Catalog](https://knowledge.catonetworks.com/docs/using-the-threat-catalog).

  + CVE-2026-104286 (New)
  + CVE-2026-107181 (New)
  + CVE-2026-116690 (New)
  + CVE-2026-119302 (New)
  + CVE-2026-124194 (Enhancement)
  + CVE-2026-125357 (New)
  + CVE-2026-12609 (New)
  + CVE-2026-76268 (New)
  + CVE-2026-7873 (New)
  + CVE-2026-87902 (New)
* **Application Control Policy / CASB**

  + Google AI Studio

    - Conversation (New)
* **Device Inventory**

  These are the updates to the [Device Inventory](https://knowledge.catonetworks.com/docs/using-the-device-inventory-page) detection engine:

  + IoT

    - Access Control

      * ELKA EJOIN IoT-Ready LAN Module (New)
      * Synchronic Xprime (New)
    - IoT Gateway

      * VusionGroup (New)
    - Sensor

      * AVTECH Software Room Alert (New)
    - VoIP

      * Avaya 9620 (New)
    - Media Player

      * Improved classification rule; new signals added; metadata updated (Enhancement)
  + Mobile

    - Mobile Phone

      * Doogee (New)
      * FairPhone (New)
      * Nothing (New)
      * Pepperl+Fuchs (New)
      * Samsung Galaxy A Series Galaxy A13 (New)
      * Samsung Galaxy A Series Galaxy A51 (New)
      * TCL (New)
      * Asus: Improved classification rule; metadata updated (Enhancement)
      * Crosscall: Improved classification rule; metadata updated (Enhancement)
      * Infinix: Metadata updated (Enhancement)
      * Realme: Metadata updated (Enhancement)
      * Samsung Galaxy A Series: Metadata updated (Enhancement)
      * Samsung Galaxy J Series: Metadata updated (Enhancement)
      * Samsung Galaxy Note Series: Metadata updated (Enhancement)
      * Samsung Galaxy S Series: Metadata updated (Enhancement)
      * Sony Xperia: Metadata updated (Enhancement)
      * Tecno: Metadata updated (Enhancement)
      * vivo: Metadata updated (Enhancement)
      * Xiaomi: Metadata updated (Enhancement)
      * ZTE: Improved classification rule; metadata updated (Enhancement)
    - Smart Watch

      * OnePlus (New)
      * Oppo (New)
      * Samsung: Metadata updated (Enhancement)
    - Tablet

      * TCL (New)
      * Unitech (New)
      * Xiaomi (New)
      * Lenovo Tab: Metadata updated (Enhancement)
  + OT

    - AC Drive

      * Schneider Electric Altivar 71 ATV71HU22N4 (New)
    - Mobile Computer

      * Zebra: Metadata updated (Enhancement)
  + PC

    - Thin Client

      * Axel (New)
* **XDR Indications of Attack**

  + Threat Prevention

    - Sign-In Using Offensive Cloud Identity Tool (New)
* **Application Control Via API and Data Protection API Integrations**

  The enhancements were made for [Application Control Via API](https://knowledge.catonetworks.com/docs/application-control-via-api-with-app-activities).

  + SaaS Posture

    - Microsoft Exchange: New check identifies whether Microsoft 365 unified audit log search is enabled (Enhancement)
    - Microsoft General: Disabled accounts are excluded from affected administrator and risky-user checks (Enhancement)
    - Azure AD: Risky-permission findings include app-related privileged contacts and tenant administrators to assist with remediation (Enhancement)
    - Slack: Risky-permission findings include app approvers and tenant administrators to assist with remediation (Enhancement)
  + Device

    - Microsoft Intune: Adds direct client-credentials authentication without requiring a parent Microsoft integration (Enhancement)
  + Interconnected Apps

    - Azure AD: Adds privileged-contact information from application owners, approvers, installers, and tenant administrators (Enhancement)
    - GitHub: Expands recognized application coverage (Enhancement)
    - Google Apps: Expands recognized application coverage (Enhancement)
    - Okta: Expands recognized application coverage (Enhancement)
    - Zendesk: Identifies Zendesk Support mobile clients (Enhancement)
  + Activity+Anomalies

    - Box: Adds file-type information to file activity events and relevant SaaS alerts (Enhancement)
    - GitHub: Adds actor account creation time and, in relevant SaaS alerts, target-user account creation time when available (Enhancement)
    - Gmail: Adds actor account creation time and two-step verification enrollment when available (Enhancement)
    - Google Drive: Adds actor administrator status, account creation time, and two-step verification enrollment when available, plus file-type information in relevant SaaS alerts (Enhancement)
    - Salesforce: Adds actor account creation time when available, plus file-type information in relevant SaaS alerts (Enhancement)
    - Zendesk: Adds actor administrator status and account creation time when available, plus target-user account creation time in relevant SaaS alerts (Enhancement)
  + Anomalies

    - Dropbox: Adds file-type information to relevant SaaS alerts (Enhancement)
    - Slack: Adds MFA status for actors and relevant users when Slack provides it (Enhancement)
  + Activity

    - ServiceNow: Adds attachment upload and download activity (Enhancement)