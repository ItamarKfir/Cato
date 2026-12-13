## Overview

The Cato service generates rich and granular events, providing comprehensive visibility across network and security features. You can directly consume these events in the following ways:

* Directly in the Cato Management Application (see [Analyzing Events in Your Network](/v1/docs/analyzing-events-in-your-network "Analyzing Events in Your Network"))
* A high-scale feed to Cloud Storage, such as [AWS S3](/v1/docs/integrating-cato-events-with-aws-s3 "Integrating Cato Events with AWS S3") and Azure Blob Storage
* Using the [Cato API](https://api.catonetworks.com/documentation/#definition-EventFieldName)

Event Integrations let you automatically forward Cato event data to external platforms and storage destinations for retention, monitoring, and analysis. This helps you use Cato events in your existing SOC, SIEM, and data lake workflows without manually exporting data or continuously polling for it.

Depending on the integration type, Cato either continuously uploads events to cloud storage, forwards data directly to a supported third-party platform through a native connector, or streams events and flows to a compatible HTTP endpoint using the [Custom HTTP Push integration](/v1/docs/sending-cato-data-to-external-platforms-http-push). Use the Custom HTTP Push integration when the destination platform has no dedicated Cato integration and can accept the standard Cato JSON or NDJSON payload.

### Event Fields Reference

The full list of Cato event fields, including each field's name, type, and description, is documented in the [**Cato API reference under**](https://api.catonetworks.com/documentation/#definition-EventFieldName) `EventFieldName`. That reference is generated directly from the Cato API schema and is continuously updated, so it is the source of truth for event field definitions across all Event Integrations.

Events are delivered as JSON, with one event per JSON object. When events are streamed or uploaded as newline-delimited JSON (NDJSON), each object is separated by a new line. Field availability varies by event type and sub-type; so each event contains only the fields that apply to it.

**Note:** We no longer maintain event field lists in the Knowledge Base. For the current set of fields, always refer to [EventFieldName](https://api.catonetworks.com/documentation/#definition-EventFieldName) in the Cato API reference.

### Filtering Events

The available filtering options depend on the integration type:

* Cloud storage integrations, such as Amazon S3 and Azure Storage, support filtering by event type or sub-type.
* Native CMA integrations for SIEMs, such as CrowdStrike, Microsoft Sentinel, and Splunk, support filter groups. These groups let you filter events using fields such as action, severity, rule name, application, site, or user.

### Prerequisites

* If access to the third-party service is limited to specific IP addresses, see this [article](/v1/docs/cma-ip-allowlist) for the Cato IP addresses that you need to allow (you must be signed in to view this article).
* You can define up to three Event Integrations for your account.

## Turnkey Integrations

The table shows examples of turnkey integrations you can configure in the Cato Management Application.

| Vendor | Cato Knowledge Base Documentation |
| --- | --- |
|  | [Integrating Cato Events with CrowdStrike Falcon NG-SIEM](/v1/docs/integrating-cato-events-with-crowdstrike) |
| Microsoft Sentinel | [Integrating Cato Events with Microsoft Sentinel](/v1/docs/integrating-cato-events-with-microsoft-sentinel "Integrating Cato Events with Microsoft Sentinel") |
| Splunk | [Integrating Cato Events with Splunk](/v1/docs/integrating-cato-data-with-splunk "Integrating Cato Events with Splunk") |
|  | [Integrating Cato Events with AWS S3](/v1/docs/integrating-cato-events-with-aws-s3) |
|  | [Integrating Cato Events with Azure Storage](/v1/docs/integrating-cato-events-with-azure-storage-account) |
|  | [Integrating Cato Events with Datadog](/v1/docs/integrating-cato-data-with-datadog) |
| Google SecOps | [Integrating Cato Data with Google SecOps](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-google-secops) (Preview) |
| Exabeam | [Integrating Cato Data with Exabeam](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-exabeam) (Preview) |
| Stellar Cyber | [Integrating Cato Data with Stellar Cyber](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-stellar-cyber) (Preview) |
| TrendAI | [Integrating Cato Data with TrendAI](https://knowledge.catonetworks.com/docs/integrating-cato-data-with-trendai) (Preview) |

## Custom HTTP Push Integration

For organizations that send data to systems for which there isn’t a dedicated Cato integration, we provide the [Custom HTTP Push Integration](/v1/docs/sending-cato-data-to-external-platforms-http-push).

Use the **Custom HTTP Push** integration to stream events, and optionally flows, directly to any external platform that accepts JSON or newline-delimited JSON (NDJSON) over HTTP. Data is pushed continuously as it's generated, rather than retrieved on a scheduled basis. This allows downstream systems to receive near real-time updates without polling.

## Third-party Integrations

To learn about the many other services which integrate with Cato, see [catonetworks.com/integrations/](https://www.catonetworks.com/integrations/)