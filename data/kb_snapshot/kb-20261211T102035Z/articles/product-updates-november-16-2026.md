## New Features & Enhancements

* **Windows Client v6.20:** During the week of November 15, 2026, we will begin the roll out of Windows Client version 6.20. This version includes stability improvements, security updates, and bug fixes.

  + We updated the [OPSWAT OESIS framework](https://www.opswat.com/products/endpoint-security-sdk/device-compliance) used by the Client to version 4.3.6788
* **Linux Client v6.0:** Starting the week of November 15, 2026, we will begin the rollout of [Linux Client version 6.0](https://knowledge.catonetworks.com/docs/summary-of-cato-linux-client-releases). This version includes:

  + Graphical Interface for managing connections, switching between multiple users, configuring options, and more. The command-line interface remains available
  + Supportability features available from the Client’s Support screen
  + Bug fixes
* **Gradual Rollout of Socket v28:** We are starting to gradually roll out [Socket version 28](https://knowledge.catonetworks.com/docs/socket-version-28-0-release-notes), including support for new features, enhancements, and bug fixes.
* **SNMP Monitoring for Sockets and App Connectors:** [Monitor your Sockets](https://knowledge.catonetworks.com/docs/configuring-snmp-monitoring-for-sockets-and-app-connectors), vSockets, and App Connectors alongside other network devices in your existing monitoring platform, such as SolarWinds or PRTG. Use SNMPv3 polling to track CPU and memory usage, interface status, and traffic statistics, helping you investigate network issues from a central location.

  + Supported from Socket v28 and higher
* **Centralized Socket WebUI Password Management:** Use the [CMA to identify Sockets](https://knowledge.catonetworks.com/docs/managing-socket-webui-passwords-from-the-cma) using default passwords and keep track of password expiration across your account. Change individual Socket passwords without needing to access each Socket’s WebUI.

  + Supported from Socket v28 and higher
* **LAN Access Control for the Socket WebUI:** Use the [CMA to restrict access](https://knowledge.catonetworks.com/docs/controlling-lan-access-to-the-socket-webui) to the Socket WebUI to trusted management subnets and jump hosts, reducing exposure to unauthorized access attempts from local devices.

  + Centrally manage account default access and per-site overrides
  + Supported from Socket v28 and higher
* **Improved WAN Recovery for Hub & Spoke HA Deployments:** Restore Off-Cloud connectivity between [spokes and hubs](https://knowledge.catonetworks.com/docs/hub-spoke-off-cloud-topology-for-wan-recovery) faster after a hub HA failover. You can configure a static IP address with port forwarding for the secondary hub Socket, allowing spokes to reconnect without relying on NAT punching.

  + Supported from Socket v28 and higher
* **Preserve DNS and DHCP Settings During WAN Recovery:** Maintain consistent network settings for LAN clients when your site loses connectivity to the Cato Cloud. When acting as the local DHCP server during WAN Recovery, the Socket uses the DNS servers, DNS search suffixes, custom DHCP options, and IP reservations configured in the CMA, helping preserve access to internal resources.

  + Supported from Socket v28 and higher
* **Improved Performance and Socket WebUI Diagnostics for IPv6 WAN Links:** Reduce TCP performance issues on [IPv6](https://knowledge.catonetworks.com/docs/configuring-a-socket-site-for-ipv6-only-internet-connectivity) WAN links with automatic upstream MSS adjustment to account for the effective path MTU. You can also run IPv6 ping tests from the Socket WebUI to check gateway and Internet connectivity, using custom payload sizes to investigate MTU issues.

  + Supported from Socket v28 and higher
* **SRT Route Advertisement and Resiliency:** Connect sites with overlapping subnets by advertising [Static Range Translation (SRT) subnets to LAN BGP peers](https://knowledge.catonetworks.com/docs/using-bgp-in-the-cato-cloud), reducing the need for manual static routes on local routers.

  + Sockets also perform SRT locally to preserve connectivity to translated subnets over Off-Cloud tunnels, Alt-WAN links, and during WAN Recovery
  + Supported from Socket v28 and higher
* **Manage Different Policy Changes in Separate Revisions:**[Maintain multiple parallel revisions](https://knowledge.catonetworks.com/docs/working-with-policy-revisions) of Split Tunnel, Always On, and IP Allocation policies. This allows different policy changes to be developed independently. This lets you publish smaller updates while other changes remain in progress.

  + Switch between published and unpublished revisions
* **CMA Idle Timeout:** Configure an [inactivity period](https://knowledge.catonetworks.com/docs/configuring-admin-login-restrictions) after which the CMA automatically logs out admins. A pop-up displays a countdown before the session expires.

  + Supports both username and password authentication and SSO
  + Disabled by default, with the timeout field blank. Existing account behavior remains unchanged until you configure a timeout
* **Custom Certificate Trust for Custom HTTP Push and SIEM Connectors:** Stream Cato data to HTTPS destinations that use private CAs or self-signed certificates through the [Elasticsearch](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-elastic), [Stellar Cyber](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-stellar-cyber), and [Splunk](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-splunk) connectors, as well as the [Custom HTTP Push integration](https://knowledge.catonetworks.com/docs/sending-cato-data-to-external-platforms-http-push).

  + Configure trust using public certificates in PEM format, certificate and hostname verification remain enabled
* **XOps Enhancement - Revoke Sessions and Disable Users in Third-Party Services:** Contain suspected account compromise [directly from XOps stories](https://knowledge.catonetworks.com/docs/mitigating-threats-in-xops-stories) through connectors for:

  + SSO providers: Revoke sign-in sessions in Microsoft Entra ID or disable users in Microsoft Entra ID, Okta, and Google Workspace
  + Applications: Disable users directly in Salesforce, Dropbox, and Box
  + Requires XOps license and configuration of new connectors in the **Integrated Apps** tab (show me the [Integrations page](https://externallink.cc.catonetworks.com/#/account/me/integrationsCatalog))
* **Identify Privileged SaaS Users:** The App Quick View panel in the [Cloud Apps](https://knowledge.catonetworks.com/docs/using-the-cloud-apps-dashboard) dashboard’s **Inventory** tab identifies privileged users, such as app admins, helping you review elevated access.

  + CASB license required
* **Improved User Group Member Management:** View User Group member information more clearly and manage membership directly from the member list.

  + Filter and sort members, open user details, or add multiple users to a manual User Group in one action
  + Adding or removing members takes effect immediately, without a separate save action
* **Claude Inference Hooks Support:** You can now inspect prompts and tool calls and enforce security policies across Claude Code and Cowork in Claude Enterprise. [The integration](https://knowledge.catonetworks.com/docs/integrating-with-claude-inference-hooks) uses Cato’s AI Engine to detect prompt injection and jailbreak attempts, without requiring endpoint agents or inline network access. A unified view of prompts, agent interactions, and tool use helps you monitor activity, apply policies, and investigate security events.

  + AI Security for Users license required

## PoP Announcements

* **Denver, US**: A new range (199.27.56.0/24) will soon be added to the Denver PoP location.