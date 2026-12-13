This article explains how to configure the App Activities integration for Zendesk.

## Overview

App Activities provides you with an API-based solution for out-of-band visibility of all activity made by any user in a connected SaaS application. To provide App Activities with visibility of data within an app, you need to set up an integration with the required application. Once you create the integration, if a field has changed or expired, you can edit it from the **Resources >Integrations > Integrated Apps** page. For more information, see [What is Application Control via API with App Activities](/v1/docs/what-is-application-control-via-api-with-app-activities "What is Application Control via API with App Activities").

To configure the App Activities integration, you need to:

1. Configure the integration within the SaaS application
2. Create the API connector in the CMA

A CASB license is required for App Activities. This license includes [app and data control](/v1/docs/what-is-the-unified-casb-solution "What is the Unified CASB Solution?") and App Activities via API. For more about purchasing a CASB license, please contact your Cato representative.

## Configuring the Zendesk Integration

Use OAuth 2.0 client credentials to authenticate the Zendesk integration.

Authentication with a Zendesk admin email and API token is deprecated. If your connector uses an API token, switch to OAuth 2.0 client credentials before April 30, 2027. Zendesk permanently deactivates remaining API tokens on that date. For details, see [Zendesk’s API token retirement announcement](https://support.zendesk.com/hc/en-us/articles/10851263566234-Announcing-the-removal-of-API-tokens-as-an-authentication-method-for-API-requests).

### Prerequisites

* Zendesk Enterprise plan
* Zendesk administrator account that can create an OAuth client and access account audit logs

### Step 1: Configure the Integration in the Zendesk Admin Center

The OAuth client acts on behalf of the Zendesk administrator who creates it.

**To create an OAuth client in Zendesk**

1. Sign in to `https://<your_tenant>.zendesk.com` as a Zendesk administrator and open **Admin Center**.
2. Go to **Apps and integrations > APIs > OAuth clients** and click **Add OAuth client**.
3. Configure the OAuth client.

   * **Name**. Enter a name, for example, `Cato Networks`.
   * **Description** and **Company**. Enter a description and company name if applicable.
   * **Identifier**. Use the generated identifier or enter your own.
   * **Client kind**. Select **Confidential**.
   * **Redirect URLs**. Leave this field empty.
   * **Allowed scopes**. Leave this field empty to allow all scopes, or include `read` if you restrict scopes.
4. Click **Save** to generate the **Secret**.
5. Copy and save the **Identifier** and **Secret** so they can be entered into the CMA.

   Zendesk displays the full secret only once.
6. Click **Save** again to finish creating the OAuth client.

### Step 2: Create the API Connector in the CMA

After you have set up an integration with the required application, add the details in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations**.
2. Click the **Configured Integrations** tab.
3. Click **New**.

   The **New Integration** panel opens.
4. Select **Zendesk** as the **SaaS Application**.
5. In the **Capability** drop-down, select **App Activities**.
6. In **Auth**, select **OAuth2 client credentials for Zendesk** and enter these values.

   * **Instance URL**. Your Zendesk tenant URL, such as `https://<your_tenant>.zendesk.com`.
   * **Client ID**. The OAuth client’s **Identifier**.
   * **Client Secret**. The **Secret** you saved in Step 1.
7. Click **Save**.

The app is visible in the **Integrated Apps** table with a **Connected** status.

After connecting your APIs, you can track the App activities in the [Cloud Apps dashboard](/v1/docs/using-the-cloud-activity-dashboard "Using the Cloud Activity Dashboard"). Data may take a few minutes to appear.

## Sources

The connector collects data from these Zendesk API endpoints.

* The connector collects four activities from the [Ticket Audit endpoint](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket_audits/) (`/api/v2/ticket_audits.json`).

  + Ticket Create
  + Ticket Comment
  + Ticket Status Change
  + Attachment Added
* The connector collects all events from the [Audit Log endpoint](https://developer.zendesk.com/api-reference/ticketing/account-configuration/audit_logs/) (`/api/v2/audit_logs`).
* The connector collects user information for enrichment from the [Users endpoint](https://developer.zendesk.com/api-reference/ticketing/users/users/) (`/api/v2/users`).

## Known Limitations

Ticket Audit collection is limited to the four activities listed under [Sources](/docs/zendesk-configuring-the-app-activities-integration#sources).