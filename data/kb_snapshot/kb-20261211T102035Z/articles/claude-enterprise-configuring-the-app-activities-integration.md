## Overview

App Activities provides you with an API-based solution for out-of-band visibility of all activity made by any user in a connected SaaS application. To provide App Activities with visibility of data within an app, you need to set up an integration with the required application. Once you create the integration, if a field has changed or expired, you can edit it from the **Resources >Integrations > Integrated Apps** page. For more information, see [What are SaaS Events?](/v1/docs/what-is-application-control-via-api-with-app-activities).

To configure the App Activities integration, you need to:

1. Configure the integration within the SaaS application
2. Create the API connector in the CMA

A CASB license is required for App Activities. This license includes [app and data control](/v1/docs/what-is-the-unified-casb-solution "What is the Unified CASB Solution?") and App Activities via API. For more about purchasing a CASB license, please contact your Cato representative.

### Benefits of Connecting Claude Enterprise

You can monitor these events in Cato's Activity view for auditing and threat detection. Events include:

* Sign-in and authentication events
* Chat, file, and project actions
* Administrative operations, including user, workspace, and API key management

## Configuring the Claude Enterprise Integration

To configure the Claude Enterprise integration, enable the Compliance API and create a Compliance Access Key.

### Prerequisites

* A Claude Enterprise tenant
* Primary owner access to enable the Compliance API for your organization

### Step 1: Configure the Integration in Claude Enterprise

Enabling the Compliance API in the parent organization also enables it for every linked organization.

1. Sign in to [claude.ai](https://claude.ai) as the primary owner of your Claude Enterprise organization.
2. In the bottom left, open your profile menu and select **Organization settings > API**.

   You can also open the [API settings page](https://claude.ai/admin-settings/api-access) directly.
3. Under **APIs**, turn on the **Compliance API** toggle.
4. In the same **API** section, under **Keys**, click **Create key**.
5. Name the key and select `read:compliance_activities` to grant read access to the Activity Feed.

   Note: You can't change the key's scopes after creation.
6. Click **Create**.
7. Copy and save the **Compliance Access Key** so it can be entered into the CMA.

   Claude displays the key only once. It starts with `sk-ant-api01-`. Store it securely.

### Step 2: Create the API Connector in the CMA

After you have set up an integration with the required application, add the details in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations.**
2. Click the **Configured Integrations** tab.
3. Click **New**. The **New Integration** panel opens.
4. Select the **SaaS Application** you want to add.

   For this integration, select **Claude Enterprise**.
5. In the **Capability** drop-down, select **App Activities**.
6. Add the details created during step one.

   * Under **Auth**, select **Compliance API key**.
   * Enter a **Name** and **Description** for the connector.
   * In **Compliance API Key**, paste the Compliance Access Key you saved in step 1.
7. Click **Save**.

The app is visible on the **Integrated Apps** table with a **Connected** status.

## Known Limitations

Only events recorded while the Compliance API is enabled are available. Events from periods when the API was disabled cannot be recovered.