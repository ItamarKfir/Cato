## New Features & Enhancements

* **macOS Client v6.6:** During the week of Nov. 29, 2026, we will begin rolling out [macOS Client version 6.6](https://knowledge.catonetworks.com/docs/summary-of-cato-macos-client-releases#macos-client-v66). This version includes stability improvements and bug fixes.

* **Gradual Rollout of Socket Minor Versions:** We are starting to gradually roll out the following minor versions of Socket v27 and v28, including enhancements and bug fixes:

  + [v27.0.24895](https://knowledge.catonetworks.com/docs/socket-version-27-0-release-notes#summary-of-minor-versions)
  + [v28.0.25078](https://knowledge.catonetworks.com/docs/socket-version-28-0-release-notes#summary-of-minor-versions)
  + No customer action is required

* **AI-Assisted Custom Detectors:** Define [custom detectors](https://knowledge.catonetworks.com/docs/creating-free-text-detectors) in natural language to identify prohibited topics or intents, protect sensitive data that patterns can't match, or keep external users’ requests within your AI application's intended scope. The guided flow suggests AI-generated conditions to help you refine detection criteria and reduce false positives.

  + Existing custom topic and intent detectors are moved to the **Free Text Detectors** tab
  + AI Security for Users or AI Security for Apps license required

* **OAuth 2.0 for Notification Webhooks:** Use OAuth 2.0 as an additional authentication option for CMA notification webhooks.

  + Zendesk is retiring API tokens on April 30, 2027. If your Zendesk webhooks use API tokens, [migrate them to OAuth 2.0](https://developer.zendesk.com/documentation/authentication/oauth-migration/) before that date

* **Automatically Disable Inactive Admin Accounts:** Admin accounts can be [automatically disabled](https://knowledge.catonetworks.com/docs/configuring-admin-login-restrictions) after a configurable period without a successful login. This reduces the risk of dormant accounts being compromised.

* **Upcoming Migration to JPNIC for Japanese PoP Locations:** To improve access to websites and services that restrict connections based on Japanese IP registration, Cato is migrating Japan PoP IP registrations from APNIC to JPNIC.

  + No impact is expected for sites and users connected to Japanese PoPs. The range 150.195.219.0/24 in the Tokyo PoP is the first range that will be migrated. For more information, see this [article](https://knowledge.catonetworks.com/docs/jpnic-registration-migration-for-cato-pop-ip-ranges-in-japan)

* **BGP Configuration Updates Without Session Reset:** We are starting to gradually roll out the ability to apply supported BGP routing changes, including summary route and advertisement settings, while [keeping the BGP session established](https://knowledge.catonetworks.com/docs/understanding-bgp-configuration-changes-for-socket-sites). This helps reduce traffic disruption during configuration updates.

  + Supported from Socket v27 and higher

* **CMA Enhancement - Ask AI Prompts in More Policies:** Click an entity in a supported policy rule to see suggested questions about it. Select a question to open the Ask AI panel with the prompt already filled in. Additional supported policies are:

  + Client Connectivity, TLS, Remote Port Forwarding, WAN Firewall, and Private Access

* **Compare Policy Revisions - Support for More Policies:** Review a [side-by-side comparison](https://knowledge.catonetworks.com/docs/working-with-policy-revisions#comparing-policy-revisions) of any two policy revisions before publishing in these additional policies:

  + Network Rules
  + LAN Firewall
  + Bypass

* **Cato Terraform Provider v2:** Manage more of your Cato configuration with 54 added provider resources and authenticate using named credential profiles.

  + Expanded coverage includes policies, Cloud Interconnect, secondary AWS/Azure vSockets, and Wi-Fi SSIDs
  + 18 separately published policy modules build on the added provider resources
  + See the [full changelog](https://github.com/catonetworks/terraform-provider-cato/blob/v2.0.0/changelog.md#200-2026-11-24) for details and the [upgrade guide](https://github.com/catonetworks/terraform-provider-cato/blob/v2.0.0/docs/guides/guide_upgrade_to_2_0_0.md) for breaking changes and further information

* **Kiro AI Agent Controls:** AI Security supports Kiro controls across all tenants, so you can monitor and govern usage as part of your existing enforcement.

  + Discover and monitor activity with the **Scout** tab in the Deployments page ([show me](https://externallink.cc.catonetworks.com/#/account/me/ai-security/deployments/scout)), including MCPs and tools
  + Define security policies for Kiro interactions with the Coding Agents Policy
  + Requires AI Security for Users license