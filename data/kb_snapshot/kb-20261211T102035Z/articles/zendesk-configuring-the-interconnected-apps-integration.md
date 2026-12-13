This article explains how to configure the Interconnected Apps integration for Zendesk.

## Overview

Interconnected Apps provides you with visibility into third-party plugins connected to sanctioned SaaS applications. To provide Cato with visibility of data within an app, you need to set up an integration with the required application. For more information, see [Viewing and Analyzing Interconnected Apps](/v1/docs/viewing-and-analyzing-interconnected-apps "Viewing and Analyzing Interconnected Apps").

To configure the Interconnected Apps integration, you need to:

1. Configure the integration within the SaaS application
2. Create the API connector in the Cato Management Application (CMA)

A CASB license is required for Interconnected Apps. For more about purchasing a CASB license, please contact your Cato representative.

### Benefits of Connecting Zendesk

The connector shows how users authorize and use Zendesk apps.

* **App Inventory**. View OAuth apps authorized by users, including local custom apps and Zendesk Marketplace apps.
* **Permission Analysis**. Review OAuth scopes grouped by category and rated low, medium, or high risk. Categories include Collaboration and Communication, Basic Profile and Presence, Directory and App Mgmt, and Security and Compliance.
* **User Mapping**. See who authorized each app, including their names and email addresses.
* **Usage Tracking**. See when each OAuth grant was last used to identify inactive integrations.

## Configuring the Zendesk Integration

Use OAuth 2.0 client credentials to authenticate the Zendesk integration.

If your [Zendesk App Activities connector](/v1/docs/zendesk-configuring-the-app-activities-integration) already uses OAuth 2.0, reuse its instance URL and client credentials. Skip to [Step 2](/docs/zendesk-configuring-the-interconnected-apps-integration#step-2-create-the-api-connector-in-the-cma).

### Prerequisites

* Zendesk Enterprise plan
* Zendesk administrator account with the Admin role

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

Use your Zendesk OAuth client credentials to create the Interconnected Apps connector in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations**.
2. Click the **Configured Integrations** tab.
3. Click **New**.

   The **New Integration** panel opens.
4. Select **Zendesk** as the **SaaS Application**.
5. In the **Capability** drop-down, select **Interconnected Apps**.
6. Select OAuth 2.0 client credentials for Zendesk and enter these values.

   * **Instance URL**. Your Zendesk tenant URL, such as `https://<your_tenant>.zendesk.com`.
   * **Client ID**. The OAuth client’s **Identifier**.
   * **Client Secret**. The **Secret** you saved when creating the OAuth client.
7. Click **Save**.

The app appears in the **Integrated Apps** table with a **Connected** status.

After connecting your APIs, you can track the interconnected apps on the **Interconnected Apps** page. Data may take a few minutes to appear.

## Sources

The connector collects data from these Zendesk API endpoints.

* [OAuth Clients](https://developer.zendesk.com/api-reference/ticketing/oauth/oauth_clients/) (`/api/v2/oauth/clients`). Lists local OAuth clients created in your Zendesk instance.
* [Global OAuth Clients](https://developer.zendesk.com/api-reference/ticketing/oauth/global_clients/#list-global-oauth-clients) (`/api/v2/oauth/global_clients`). Lists global OAuth clients, including Zendesk Marketplace apps.
* [OAuth Tokens](https://developer.zendesk.com/api-reference/ticketing/oauth/oauth_tokens/) (`/api/v2/oauth/tokens?all=true`). Lists OAuth grants across users, including client IDs, user IDs, scopes, and last-used timestamps.
* [Show Many Users](https://developer.zendesk.com/api-reference/ticketing/users/users/#show-many-users) (`/api/v2/users/show_many.json`). Retrieves user names and email addresses for enrichment.

## Known Limitations

* The connector discovers only OAuth-based integrations. For example, it cannot detect webhooks that use a different authentication method.
* The Zendesk Admin role is required to retrieve OAuth grants across users with `all=true`. Without `all=true`, the token list covers only the authenticated user.