## New Features & Enhancements

* **Cato AI Gateway:** Route requests from AI applications and agents to configured model providers. Use the CMA to manage model access, credentials, and spending (show me the [page](https://externallink.cc.catonetworks.com/#/account/me/ai-security/ai-gateway-overview)).

  + Authenticate applications with dedicated Gateway Keys and keep provider API keys in the gateway. Restrict access to approved models from providers such as OpenAI, Anthropic, and Microsoft Foundry
  + Track spending across connected providers by user, group, department, and agent. Set spending caps for users, groups, or departments
  + Use the Homegrown Agents Policy to apply application-specific security controls with inline inspection of prompts and responses where supported
  + Model routing, reliability features, and spending controls are available to all Cato customers. Runtime security requires an AI Security for Users or AI Security for Applications license
* **Linux Client v6.0.1:** During the week of December 6, 2026, we will begin rolling out [Linux Client version 6.0.1](https://knowledge.catonetworks.com/docs/summary-of-cato-linux-client-releases). This version includes a fix for an issue that could disrupt local DNS resolution when the Client repeatedly restarted the Linux DNS service.
* **Dec. 31 EOS for Socket Software:** As of Dec. 31, 2026, the following Socket versions will be End of Support (EOS). We recommend that you update your Sockets to the newest version to ensure continued support and security protections.

  + [Socket v24.x and lower](https://knowledge.catonetworks.com/docs/supported-socket-versions)
  + See [this article](https://knowledge.catonetworks.com/docs/cato-socket-software-end-of-support-policy) for more information on the Socket Software EOS Policy
* **Investigate Entity Relationships in XOps Stories:** XOps [security drill-down pages](https://knowledge.catonetworks.com/docs/drilling-down-and-analyzing-xops-security-stories) let you visually analyze who communicated with which destinations and whether connections were allowed or blocked. The **Entities** diagram brings users, devices, IP addresses, and domains into one interactive view, helping you trace relationships without piecing together separate tables (show me the [page](https://externallink.cc.catonetworks.com/#/account/me/detectionAndResponse)).

  + XOps license required
* **DSCP Remarking for IPsec and Cloud Interconnect Sites:** Extend your Cato bandwidth priorities to downstream networks so routers and providers can prioritize traffic. In the CMA, map bandwidth priorities to [DSCP values](https://knowledge.catonetworks.com/docs/configuring-dscp-remarking-for-ipsec-and-cloud-interconnect-sites) for your account, with site overrides for providers that use different mappings.
* **Gradual Rollout of Socket v28.0.25219:** We are starting to gradually roll out Socket minor version [28.0.25219](https://knowledge.catonetworks.com/docs/socket-version-28-0-release-notes#summary-of-minor-versions), including enhancements and bug fixes.

  + No customer action is required
* **LAN Access Control for macOS:** Block [access from the Client to the local LAN](https://knowledge.catonetworks.com/docs/routing-with-the-cato-client-split-tunnel-policy#h_01ktr7thw0n171nc09aaskr5ak) to prevent routing conflicts with corporate resources that use overlapping subnets.

  + Split Tunnel rules with **Platform** as **Any** or **macOS** will be applied to devices that match this version (show me the [page](https://externallink.cc.catonetworks.com/#/account/me/SplitTunnelPolicy))
  + Supported for macOS Client v6.3.1 and higher
* **Create Zendesk Tickets for Failed Posture Checks:** Use a built-in Zendesk webhook template to [create tickets for failed SaaS Posture checks](https://knowledge.catonetworks.com/docs/creating-tickets-for-failed-posture-checks). This lets teams track and remediate failed checks in Zendesk.

  + This is in addition to support for Jira and ServiceNow
* **Change to Cato API:** As previously [announced](https://knowledge.catonetworks.com/docs/upcoming-change-to-cato-api-gateway), a [new API infrastructure](https://knowledge.catonetworks.com/docs/faq-upcoming-api-gateway-and-rate-limiting-changes) will be introduced on December 6, 2026, to improve API performance and provide additional response information to help you optimize your integrations. This is not a breaking change. There is no degradation to your existing integrations, and no action is required.
* **Dynamic Link Aggregation for Sockets:** Use [Link Aggregation Control Protocol](https://knowledge.catonetworks.com/docs/configuring-link-aggregation-for-a-socket) (LACP) to dynamically establish LAG connections between Socket LAN ports and neighboring switches. This helps improve link resiliency and aggregate capacity for site connectivity.

  + Supported from Socket v27.0.24538 and higher
* **Manage Separate Revisions of DNS Settings Policies and Proxy Configuration Policies:** Admins can maintain multiple parallel [policy revisions](https://knowledge.catonetworks.com/docs/working-with-policy-revisions), allowing different policy changes to be developed independently (show me the [page](https://externallink.cc.catonetworks.com/#/account/me/DnsPolicy)). This enables smaller updates to be published while other changes remain in progress.

  + Switch between published and unpublished revisions
* **Reminder - XOps Site Operations Stories Include Site Connection Type:** To accelerate root cause analysis and reduce alert fatigue, [Site Operations](https://knowledge.catonetworks.com/docs/reviewing-site-operations-stories) story and indication names include the site connection type. (Show me the [Stories Workbench](https://externallink.cc.catonetworks.com/#/account/me/detectionAndResponse))

  + Includes all site connection types
  + To improve grouping related incidents, the default monitoring time is now 12 hours (previously was 2 hours)
  + Mute Stories and Response Policy are automatically migrating to the new indications and are expected to be completed by Dec 31, 2026
  + XOps license required
* **Category Updates in the App Catalog:** As previously announced, the categories for the following applications are changing in the App Catalog. To ensure access policies continue to meet your requirements, you may need to update Application Control, Data Control, File Control, Internet Firewall, TLS Inspection, and WAN Firewall policies.

  + [CargoAi](https://knowledge.catonetworks.com/docs/update-cma-policies-due-to-changes-to-the-cargoai-application)
  + [Eventbrite, Inc.](https://knowledge.catonetworks.com/docs/update-cma-policies-due-to-changes-to-the-eventbrite-inc-application)
  + [Wasabi Technologies](https://knowledge.catonetworks.com/docs/update-cma-policies-due-to-changes-to-the-wasabi-technologies-application)
* **Cato Terraform Provider v2.0.1:** We uploaded [version 2.0.1](https://github.com/catonetworks/terraform-provider-cato/releases/tag/v2.0.1) of the Terraform module.

  + **Preserve Internet Firewall Rule Settings:** `cato_bulk_if_move_rule` now preserves explicitly configured `enabled` values across applies and refreshes, even when they differ from Cato. Omit `enabled` to reflect the rule’s current setting in Cato
  + **Migrate From the Deprecated** `enabled` **Field:** Use `cato_if_rule.rule.enabled` to manage and read whether a rule is enabled. Removing only the deprecated field from the bulk ordering configuration refreshes the value without reordering rules or publishing the policy
  + See the [full changelog](https://github.com/catonetworks/terraform-provider-cato/blob/v2.0.1/changelog.md#201-2026-11-26) for details and the [upgrade guide](https://github.com/catonetworks/terraform-provider-cato/blob/v2.0.0/docs/guides/guide_upgrade_to_2_0_0.md) for breaking changes
* **CMA Enhancement - SaaS Security Filters:** The Cloud Apps and App Catalog filter bars support [natural language search](https://knowledge.catonetworks.com/docs/using-natural-language-search).Additional filters on the Cloud Apps > Inventory page improve visibility into SaaS security capabilities.

  + **App Control Activity** shows apps that support selected activities, such as Upload, Download, or Share (also available in the App Catalog)
  + **Tenant Awareness** shows whether App Control rules can distinguish corporate accounts from other accounts (also available in the App Catalog)
  + **Integration** shows the apps that have SaaS security features enabled
  + **Has High-Privilege Plugin** filters for apps that have a plugin with elevated privileges

## PoP Announcements

* A new range for the following PoP location is now available:

  + **Denver, US:** 199.27.56.0/24
* The following localized IP ranges are now available:

  + **Lithuania:**209.206.15.0/24 (via the Warsaw PoP location)
  + **Serbia:**209.206.29.0/27 (via the Frankfurt PoP location)

## Security Updates

* **Apps Catalog**

  View more details about apps in the [Apps Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog).

  + New Apps: 8 new apps

    1.FM Radio, GrowOne, Hancom Docs, HiDrive Share, Ivanti Neurons, RADIUS Dynamic Authorization, Sembly, nele.ai
  + Enhanced Apps:

    - 42Able AI

      * Added domain **42able.com**
    - 8x8

      * Updated app IPs
    - Absorb LMS

      * Added domain **absorbai.com**
    - Actaware

      * Added domain **actaware.ai**
    - Aerohive Networks

      * Updated app IPs
    - Afforai

      * Added domain **logically.app**
    - AI Bloks

      * Added domain **llmware.ai**
    - AI2Human

      * Added domain **ai2human.app**
    - Akamai mPulse

      * Modified name from **MPulse** to **Akamai mPulse**
    - Alethea

      * Added domain **alethia.ai**
    - Aliexpress

      * Added domain **aliexpress-media.com**
    - Amazon API Gateway

      * Updated app IPs
    - Amazon AWS

      * Updated signature and app IPs
    - Amazon AWS CodeBuild

      * Updated signature and app IPs
    - Amazon Chime

      * Updated app IPs
    - Amazon Cloudfront

      * Updated signature and app IPs
    - Amazon DRS / MGN Services

      * Updated app IPs
    - Amazon EC2

      * Updated signature and app IPs
    - AnyDesk

      * Updated app IPs
    - Apple

      * Updated app IPs
    - ariba

      * Updated app IPs
    - Arousal Tech

      * Added domain **fd-x.co.jp**
    - Atta

      * Added domain **atta.app**
    - Autogenai

      * Added domain **autogenai.com**
    - Avast

      * Updated app IPs
    - Azure 365 Management Activity Api

      * Updated app IPs
    - Azure 365 Management Activity Api Webhook

      * Updated app IPs
    - Azure Advanced Threat Protection

      * Updated app IPs
    - Azure Api Management

      * Updated app IPs
    - Azure App Nfiguration

      * Updated app IPs
    - Azure App Service

      * Updated app IPs
    - Azure App Service Management

      * Updated app IPs
    - Azure Application Insights Availability

      * Updated app IPs
    - Azure Arc Infrastructure

      * Updated app IPs
    - Azure Attestation

      * Updated app IPs
    - Azure Automation

      * Updated app IPs
    - Azure Autonomous Development Platform

      * Updated app IPs
    - Azure Backup

      * Updated app IPs
    - Azure Batch Node Management

      * Updated app IPs
    - Azure Bot Service

      * Updated app IPs
    - Azure Chaos Studio

      * Updated app IPs
    - Azure Cloud

      * Updated app IPs
    - Azure Data Explorer Management

      * Updated app IPs
    - Azure Data Factory

      * Updated app IPs
    - Azure Data Lake

      * Updated app IPs
    - Azure Databricks

      * Updated app IPs
    - Azure Dev Spaces

      * Updated app IPs
    - Azure Devops

      * Updated app IPs
    - Azure Digital Twins

      * Updated app IPs
    - Azure Dynamics 365 Business Central

      * Updated app IPs
    - Azure Dynamics 365 For Marketing Email

      * Updated app IPs
    - Azure Eop External Published Ips

      * Updated app IPs
    - Azure Event Grid

      * Updated app IPs
    - Azure Event Hub

      * Updated app IPs
    - Azure EventHub NorthEurope

      * Updated app IPs
    - Azure Fluid Relay

      * Updated app IPs
    - Azure Front Door

      * Updated app IPs
    - Azure Gateway Manager

      * Updated app IPs
    - Azure Gnitive Search

      * Updated app IPs
    - Azure Gnitive Services Frontend

      * Updated app IPs
    - Azure Gnitive Services Management

      * Updated app IPs
    - Azure Grafana

      * Updated app IPs
    - Azure Hdinsight

      * Updated app IPs
    - Azure Identity

      * Updated app IPs
    - Azure Information Protection

      * Updated app IPs
    - Azure Iot Hub

      * Updated app IPs
    - Azure Key Vault

      * Updated app IPs
    - Azure Load Testing Instance Management

      * Updated app IPs
    - Azure Logic Apps

      * Updated app IPs
    - Azure Machine Learning

      * Updated app IPs
    - Azure Market Place

      * Updated app IPs
    - Azure Microsoft Ntainer Registry

      * Updated app IPs
    - Azure Monitor

      * Updated app IPs
    - Azure Nnectors

      * Updated app IPs
    - Azure Nsmos Db

      * Updated app IPs
    - Azure Ntainer Registry

      * Updated app IPs
    - Azure One Ds Llector

      * Updated app IPs
    - Azure Open Datasets

      * Updated app IPs
    - Azure Portal

      * Updated app IPs
    - Azure Power Bi

      * Updated app IPs
    - Azure Power Platform Infra

      * Updated app IPs
    - Azure Power Platform Plex

      * Updated app IPs
    - Azure Power Query Online

      * Updated app IPs
    - Azure Resource Manager

      * Updated app IPs
    - Azure Scc Public Cloud Service

      * Updated app IPs
    - Azure Security Center

      * Updated app IPs
    - Azure Sentinel

      * Updated app IPs
    - Azure Service Bus

      * Updated app IPs
    - Azure Service Fabric

      * Updated app IPs
    - Azure Signalr

      * Updated app IPs
    - Azure Site Revery

      * Updated app IPs
    - Azure Sphere Security Service

      * Updated app IPs
    - Azure Spring Cloud

      * Updated app IPs
    - Azure Sql

      * Updated app IPs
    - Azure Sql Management

      * Updated app IPs
    - Azure Sql NorthEurope

      * Updated app IPs
    - Azure Stack

      * Updated app IPs
    - Azure Storage

      * Updated app IPs
    - Azure Storage Sync Service

      * Updated app IPs
    - Azure Traffic Manager

      * Updated app IPs
    - Azure Update Delivery

      * Updated app IPs
    - Azure Web Pubsub

      * Updated app IPs
    - Azure Windows Admin Center

      * Updated app IPs
    - Azure Windows Virtual Desktop

      * Updated app IPs
    - Azure\_Actiongroup

      * Updated app IPs
    - Azure\_Apiforfhir

      * Updated app IPs
    - Billtrust

      * Added domain **billtrust.com**
    - Bitdefender

      * Updated app IPs
    - Chat-gpt.com

      * Added domain **freechat.org**
    - ChatGPT Writer

      * Added domain **jetwriter.ai**
    - Chatmind

      * Added domain **mapify.so**
    - Cisco Meraki Cloud

      * Updated app IPs
    - Commvault

      * Updated app IPs
    - Creatopy

      * Added domain **thebrief.ai**
    - CrowdWorks AI

      * Added domain **crowdworks.ai**
    - Datagusto

      * Added domain **datagusto.ai**
    - Datto

      * Updated app IPs
    - Deemos Technology

      * Added domain **hyper3d.ai**
    - Dell

      * Updated app IPs
    - dingtalk

      * Updated app IPs
    - Doris Mobi

      * Added domain **doris.ai**
    - DrLambda

      * Added domain **chatslide.ai**
    - Druva

      * Updated app IPs
    - efront

      * Added domain **efrontcloud.com**
    - Emaapp

      * Added domain **emahealth.ai**
    - Everbridge

      * Added domain **manager.everbridge.net**
    - ExtremeCloud IQ

      * Updated app IPs
    - Fathom AI Notetaker

      * Added domain **fathom.ai**
    - Five9, Inc.

      * Updated app IPs
    - Floode

      * Added domain **thelobby.ai**
    - Formula Bot

      * Added domain **betteranalyst.com**
    - Fortinet

      * Updated app IPs
    - Free ChatGPT Unlimited

      * Added domain **unlimitedai.org**
    - FRVR AI

      * Added domain **upit.com**
    - Fusion AI Inc

      * Added domain **fusionads.ai**
    - Genesys

      * Updated app IPs
    - Genspark

      * Updated app domains
    - Gerwin AI

      * Added domain **gerwin.ai**
    - GitHub

      * Updated app IPs
    - GitHub Pages

      * Updated app IPs
    - Gleen AI

      * Added domain **alhena.ai**
    - Google meet

      * Updated app IPs
    - GoTo (Formerly LogMeIn)

      * Updated app IPs
    - GoToAssist

      * Updated app IPs
    - GoToMeeting

      * Updated app IPs
    - GoToMyPC

      * Updated app IPs
    - GPT for Excel, Word, Google Sheets and Docs

      * Added domain **autosheet.com**
    - HeyGen

      * Added domain **heygen.ai**
    - Iboss

      * Updated app IPs
    - Immersity AI

      * Added domain **leiainc.com**
    - INSIDE by Powerfront

      * Added domain **powerfront.com**
    - Joist Technologies

      * Added domain **kantiv.com**
    - journalist.cafe

      * Added domain **arvow.com**
    - Kakaotalk

      * Updated app IPs
    - Largo

      * Added domain **largo.io**
    - LensGo

      * Added domain **lovino.ai**
    - Lieferando

      * Added domain **gyros-grill-bs.de**
    - LINE

      * Updated app IPs
    - Linqura

      * Added domain **linqura.com**
    - Lubis

      * Added domain **irusiru.jp**
    - MacWhisper

      * Added domain **macwhisper.com**
    - Mederrata

      * Added domain **soundprediction.com**
    - Mega io

      * Updated app IPs
    - Metaphor Systems

      * Added domain **exa.ai**
    - Microsoft Azure

      * Updated app IPs
    - Microsoft Azure Cloud App Security

      * Updated app IPs
    - Microsoft Defender For Endpoint

      * Updated app IPs
    - Microsoft Entra ID

      * Updated app IPs
    - Microsoft Exchange (Outlook)

      * Updated app IPs
    - Microsoft Teams

      * Updated app IPs
    - Miibo

      * Added domain **miibo.ai**
    - Mimecast Services Limited

      * Updated app IPs
    - Mith

      * Added domain **mith.io**
    - MobileIron, Inc.

      * Updated app IPs
    - Mockey

      * Added domain **mockey.ai**
    - Motorica

      * Added domain **motorica.com**
    - Mullvad VPN

      * Updated app IPs
    - Myvega

      * Added domain **myvega.ai**
    - Netflix

      * Updated app IPs and added domains **netflix.be**, **netflix.ch**, **netflix.co**, **netflix.co.uk**, **netflix.com.br**, **netflix.cz**, **netflix.de**, **netflix.dk**, **netflix.fi**, **netflix.fr**, **netflix.hu**, **netflix.in**, **netflix.io**, **netflix.nl**, **netflix.no**, **netflix.pl**, **netflix.ro**, **netflix.se**
    - Netskope

      * Updated app IPs
    - Newsbridge

      * Added domain **momentslab.com**
    - Nyoum

      * Added domain **youm.ai**
    - Ocelot

      * Added domain **ocelot.ai**
    - OfficeTranslator

      * Added domain **otranslator.com**
    - Ordalie

      * Added domain **ordalie.com**
    - Outreach Corporation

      * Added domain **outreach.ai**
    - Palantir Technologies, Inc.

      * Added domain **palantirfoundry.com**
    - Pepper Content

      * Added domain **pepper.inc**
    - Plus AI

      * Added domain **plusai.com**
    - PoemGenerator.io

      * Added domain **poemly.ai**
    - Poly

      * Added domain **poly.app**
    - Private Internet Access VPN

      * Updated app IPs
    - Promom

      * Added domain **promom.health**
    - Promptchan AI

      * Added domain **promptchan.com**
    - Quad9

      * Updated app IPs
    - qualys

      * Added domains **qualys.ae**, **qualys.co.uk**, **qualys.com.au**, **qualys.in**, **qualys.it**
    - Rapid7, Inc., Rapid7 LLC

      * Updated app IPs
    - RenderNet AI

      * Added domain **affogato.ai**
    - Revcomm

      * Added domain **revcomm.com**
    - Revscale Technologies

      * Added domain **revscale.com**
    - RingCentral

      * Updated app IPs
    - Scribe

      * Added domain **scribe.com**
    - Sentry

      * Updated app IPs
    - Shoretel

      * Updated app IPs
    - Sitejabber

      * Added domain **smartcustomer.com**
    - Soti

      * Updated app IPs
    - SoulGen

      * Added domain **soulgen.ai**
    - Spellbook

      * Added domain **spellbook.com**
    - Successfactors

      * Updated app IPs
    - Surfer

      * Added domain **surfer.ai**
    - SurfShark VPN

      * Updated app IPs
    - Talk2M By Ewon

      * Updated app IPs
    - Tanium

      * Added domains **tanium.de**, **tanium.fr**, **taniumfed.com**, **taniumkorea.co.kr**
    - TeamViewer

      * Updated app IPs
    - Telegram

      * Updated app IPs
    - Telegram Voice and Video Call

      * Updated app IPs
    - Tencent Holdings Limited

      * Updated app IPs
    - Tor Network

      * Updated app IPs
    - Transkribus

      * Added domain **transkribus.org**
    - Univoip

      * Updated app IPs
    - Upscales.AI

      * Added domain **betterimage.ai**
    - Viber

      * Updated app IPs
    - WebEx

      * Updated app IPs
    - WeChat

      * Updated app IPs
    - WeCom Conferences

      * Updated app IPs
    - Weights & Biases

      * Added domain **forge.coreweave.com**
    - WellSaid Labs

      * Added domain **wellsaid.io**
    - WhatsApp

      * Updated app IPs
    - WhatsApp Voice and Video Call

      * Updated app IPs
    - Wisecut

      * Added domain **wisecut.ai**
    - Xerox

      * Updated app IPs
    - Zoom

      * Updated app IPs
    - Zoom CDN Services

      * Updated app IPs
    - Zscaler

      * Updated app IPs
  + Category Changes

    - Business Operations AI

      * Added CargoAi
    - Entertainment

      * Added Eventbrite, Inc.
    - Generative AI Tools

      * Added CargoAi
    - Media Streams

      * Removed Eventbrite, Inc.
    - Online Storage

      * Added Wasabi Technologies
    - Social

      * Removed Eventbrite, Inc.
  + Socket Apps (from Socket v25)

    - TikTok (New)

      * Added domain-based identification.
    - Netflix (Enhancement)

      * Updated app domains.
* **IPS Signatures**

  View more details about the IPS signatures and protections in the [Threats Catalog](https://knowledge.catonetworks.com/docs/using-the-threat-catalog).

  + CVE-2026-22777 (New)
  + CVE-2026-27960 (New)
  + CVE-2026-50160 (New)
  + CVE-2026-58115 (New)
  + CVE-2026-62252 (New)
  + CVE-2026-6460 (New)
  + CVE-2026-75128 (New)
  + CVE-2026-85714 (New)
  + CVE-2026-90817 (New)
  + Scanners - ARTEX Fingerprinting Traffic (Enhancement)
* **Device Inventory**

  These are the updates to the [Device Inventory](https://knowledge.catonetworks.com/docs/using-the-device-inventory-page) detection engine:

  + OT

    - OT Gateway

      * Cadis Consumption Reporter DINSMM (New)
      * Huawei SmartLogger (New)
  + IoT

    - Printer

      * Printer (Enhancement) — Metadata updated.
  + Networking

    - Switch

      * TP-Link (Enhancement) — New signals added.
* **XDR Indications of Attack**

  + Anomaly Detection

    - Bulk Failed Login Activity By User (New)
    - Unusual Organization-Wide Failed Sign-Ins Across Multiple Users (New)
    - Abnormal Data Upload Activity Using File Sharing Cloud Storage App from SDP User Traffic (New)
    - First Occurrence of File-Sharing/Cloud Storage App Activity (New)
* **Application Control Via API and Data Protection API Integrations**

  The enhancements were made for [Application Control Via API](https://knowledge.catonetworks.com/docs/application-control-via-api-with-app-activities)

  + Atlassian | SaaS Posture

    - Adds 29 checks covering organization access, API tokens, sharing, and security settings across Jira, Jira Service Management, and Confluence. (New)
  + Microsoft Defender for Endpoint | SaaS Posture

    - Adds nine checks covering device onboarding, inactivity, sensor health, antivirus, tamper protection, attack surface reduction, and vulnerable software. (New)
  + NetSuite | Interconnected Apps

    - Shows connected integrations, their role permissions, and recent app sign-in activity. (New)
  + Box | Activity

    - Identifies links opened to anyone as public links and distinguishes sharing revocations and items moved to the trash. (Enhancement)
  + Box | SaaS Posture

    - Shows whether shared-link expiration covers files and folders and whether the general expiration policy also covers public links. (Enhancement)
  + Citrix ShareFile | Activity

    - Identifies folder creation, unsharing, and access revocation in audit events. (Enhancement)
  + Cursor | SaaS Posture

    - Flags team members running Cursor versions earlier than 3.1.2, the version that fixes a macOS sandbox escape involving tampered Python virtual environments (CVE-2026-73217). (Enhancement)
  + Egnyte | Activity

    - Identifies public download links and distinguishes link removal and file restoration in audit events. (Enhancement)
  + Microsoft General | Activity

    - Classifies anonymous-link updates as sharing activity. (Enhancement)
  + SharePoint | Activity

    - Identifies anonymous link users as external and improves classification of link access, link changes, and recycle-bin events. (Enhancement)
  + Slack | Activity

    - Distinguishes canvas unsharing, access revocation, and link-sharing restrictions in audit events. (Enhancement)
  + Zendesk | Activity

    - Shows collaborators and recipients on public ticket comments with attachments and on side conversations, including whether they are internal or external when that can be verified. (Enhancement)
  + Zendesk | SaaS Posture

    - Adds a check for IP address restrictions on team-member access. (Enhancement)
  + Multiple vendors | SaaS Posture

    - Updates check scores and finding severity for Claude Enterprise, DocuSign, GitHub, Google Workspace, Okta, Slack, and Zoom. (Enhancement)

## Changelog

* Added **DSCP Remarking for IPsec and Cloud Interconnect Sites**