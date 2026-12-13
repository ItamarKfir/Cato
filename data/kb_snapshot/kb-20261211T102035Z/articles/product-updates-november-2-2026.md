## New Features & Enhancements

* **Strengthen SaaS Security With Your Existing CASB License:** Get more from CASB with [expanded SaaS security capabilities](https://knowledge.catonetworks.com/docs/what-is-saas-security) to keep your apps securely configured, uncover risky app connections, and detect malicious activity.

  + **New Cloud Apps Dashboard:** Quickly spot urgent items across CASB, SaaS security posture, and SaaS alerts in one highlights bar, with dedicated sections below for deeper investigation
  + **Interconnected Apps Insights:** Visualize app relationships and uncover excessive permissions to business-critical applications with dedicated posture checks
  + **New Posture Drift Detection:** Identify configuration changes that cause previously passing checks to fail, and review remediation guidance to restore secure settings
  + **Expanded SSPM Coverage:** Coverage is expanding to over 20 apps, including administrative-level Posture checks for GenAI apps. Assess configurations against industry benchmarks for Salesforce, Microsoft 365 (CIS), and Google Workspace (CIS)
  + **Included With CASB:** All enhancements are included at no additional cost. A CASB license is required

* **New macOS Client v6.3.1:** During the week of Nov. 1, 2026, we are rolling out [macOS Client version 6.3.1](https://knowledge.catonetworks.com/docs/summary-of-cato-macos-client-releases). This version contains:

  + Cap how many times users can postpone a Client upgrade in User Managed mode, keeping devices current while users still choose when to upgrade
  + Cover employees working in the office with user education notifications, so they receive a Client notification from wherever they connect
  + We updated the [OPSWAT OESIS framework](https://www.opswat.com/products/endpoint-security-sdk/device-compliance) used by the Client to version 4.3.6028
  + Support for new installation parameters for automatic authentication and Always On
  + Bug fixes, stability improvements, and security enhancements

* **Threats Map - Geographic Threat Investigation:** Investigate where threats affect your organization with two views of the enhanced Threats Map on the Threats Dashboard (show me [the page](https://externallink.cc.catonetworks.com/#/account/me/threats)):

  + **Threats Map** view: Select a marker to explore connections between protected sites or ZTNA users and malicious locations, with threat details in a side panel
  + **Sites and Users** view: See the geographic distribution of threats detected at your protected sites and ZTNA users

* **ID Entrance SSO Supported for CMA Admins:** Admins can sign in to the CMA using [ID Entrance](https://knowledge.catonetworks.com/docs/configuring-id-entrance-sso-for-your-account) as an SSO provider.

* **Upcoming - Manage eventsFeed in the Integrations Catalog:** In the coming weeks, eventsFeed configuration will move to the Integrations Catalog as the Data Pull (eventsFeed API) connector. This enables you to manage the configuration alongside your other integrations.

  + Existing configurations will migrate automatically, with uninterrupted eventsFeed access and no changes required to your API integrations

* **Completing DEM Service Architecture Update:** We are completing the rollout of Experience Monitoring running as a separate service to improve resiliency. To ensure the service operates correctly for devices deployed with the Cato Client, add the following Cato service components to your security allowlist:

  + Windows: `demapp.exe`
  + Mac: `/Library/Application Support/CatoNetworks/DemService.app`
  + Linux: `/usr/sbin/cato-demd`
  + If you need to delay implementation for your account, please contact Support

* **Updated Cato Terraform to v1.3.0:** We uploaded [version 1.3.0](https://registry.terraform.io/providers/catonetworks/cato/latest/docs/guides/guide_upgrade_to_1_0_0) of the Terraform module.

  + Manage custom RBAC roles and assign them to users or user groups, including access scoped to firewall sub-policies, with `cato_role` and `cato_rbac_assignment`
  + Discover roles and permissions with the new data sources
  + [Full changelog](https://github.com/catonetworks/terraform-provider-cato/blob/main/changelog.md)

* **Data Obfuscation Enhancement:** [Obfuscated](https://knowledge.catonetworks.com/docs/data-obfuscation-in-the-cma) PII fields now display a unique alias for each original value, consistent throughout the CMA. This lets you investigate your data without exposing PII or other sensitive information.

  + Correlate activity tied to the same user across all analytics data and filter by an alias to focus on a specific user
  + Previously, obfuscated fields were displayed as asterisks (\*\*\*)