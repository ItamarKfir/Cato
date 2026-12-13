This article explains how to configure the App Activities integration for ChatGPT.

### Overview

App Activities provides you with an API-based solution for out-of-band visibility of all activity made by any user in a connected SaaS application. To provide App Activities with visibility of data within an app, you need to set up an integration with the required application. Once you create the integration, if a field has changed or expired, you can edit it from the **Resources >Integrations > Integrated Apps** page. For more information, see [What is Application Control via API with App Activities](/v1/docs/what-is-application-control-via-api-with-app-activities "What is Application Control via API with App Activities").

To configure the App Activities integration, you need to:

1. Configure the integration within the SaaS application
2. Create the API connector in the CMA

A CASB license is required for App Activities. This license includes [app and data control](/v1/docs/what-is-the-unified-casb-solution "What is the Unified CASB Solution?") and App Activities via API. For more about purchasing a CASB license, please contact your Cato representative.

## Configuring the ChatGPT Integration

The ChatGPT integration includes two separate connectors, to be configured individually:

* **Audit Log Connector**: Provides visibility into admin activities regarding settings and policies

  + To configure this connector, follow these procedures in Step 1:

    - Configure the ChatGPT Audit Log Connector (Access Token)
    - Create a compliance API key (Admin Token)

      * This must be a unique key different to the one used for the Conversations connector
    - Identify your workspace ID

      * This is the same for both connectors
* **Conversations Connector**: Provides visibility into conversations, including uploads

  + To configure this connector, follow these procedures in Step 1:

    - Configure the ChatGPT Conversations Connector (Access Token)
    - Create a compliance API key (Admin Token)

      * This must be a unique key different to the one used for the Audit Log connector
    - Identify your workspace ID

      * This is the same for both connectors

### Prerequisites

* You must have purchased the ChatGPT Enterprise license
* A Workspace Owner account in the OpenAI Admin Console

### Step 1: Configure the Integrations in the OpenAI Platform Center

In the OpenAI Platform Center, identify the information to enter into the CMA.

**To configure the ChatGPT Audit Log Connector (Access Token):**

1. Log into your [OpenAI Platform Center](https://platform.openai.com/).
2. In your OpenAI Platform Center, navigate to **Settings > Data Controls**.
3. On the **Data retention** tab, Enable **Audit logging** and click **Save**.

   ![ChatGPT1.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/28338258192029.png)
4. Navigate to **Settings > Organization > Admin Keys**.
5. Click **Create new Admin key**.
6. (Optional) Enter a name for the Admin key and update the Project and click **Create Admin key**.
7. Copy the key so it can be entered into the CMA. This should be entered into the **Access Token** field.

   ![ChatGPT3.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/28338288938141.png)

**To configure the ChatGPT Conversations Connector (Access Token):**

1. Log into your [Open AI Platform Center](https://platform.openai.com/).
2. Navigate to **Identity & Access > Credentials > Admin Keys**.
3. Click **Create Admin Key**.
4. (Optional) Enter a name for the Admin key and update the Project and click **Create Admin key**.
5. Copy the secret key so it can be entered into the CMA. This should be entered into the **Access Token** field.

**To Create the Compliance API Key (Admin Token)**

The Compliance API provides additional posture checks for custom GPTs and workspace-level projects.

1. Sign in to the [OpenAI Admin Console](https://admin.openai.com) as a **Workspace Owner**.
2. Select your tenant if prompted, then select the ChatGPT Enterprise workspace you want Cato to monitor.
3. Open **Credentials**, then select **Admin keys**.
4. Click **Create new admin key** and enter a name.
5. For **Expiration**, we recommend selecting **Never**. If you set an expiration date, the connector stops polling when the key expires.
6. For **Permissions**, select **All**.
7. Click **Submit**.
8. Copy and save the Compliance API key so it can be entered into the CMA. The console displays the key only once. Use this key for the **Admin Token** field.

**To identify your workspace ID:**

1. Navigate to the [OpenAI Platform API settings](https://platform.openai.com/settings/organization/general "https://platform.openai.com/settings/organization/general").
2. Verify it matches the Workspace ID of the ChatGPT workspace at <https://chatgpt.com/admin/settings.>  
   If the Workspace IDs do not match, contact [support@openai.com](mailto:support@openai.com) to resolve the issue before proceeding.
3. Copy and save the Workspace ID so it can be entered into the CMA.

#### Step 2: Create the API Connector in the CMA

After you have set up an integration with the required application, add the details in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations**.
2. Click the **Integrated Apps** tab.
3. Click **New**.

   The **New Integration** panel opens.
4. Select the **SaaS Application** you want to add.
5. In the **Capability** drop down select **App Activities**.
6. Add the details created during step one:

   * Auth: Admin Bearer (Access) tokens authentication for ChatGPT Enterprise
   * Name: Choose a name for the connector
   * Workspace ID: Workspace ID
   * Access Token: Admin key
   * Admin Token: Compliance API key
7. Click **Save**.
8. The app is visible on the **Integrated Apps** table with a **Connected** status.

After connecting your APIs, you can track the App activities in the [Cloud Apps dashboard](/v1/docs/using-the-cloud-activity-dashboard "Using the Cloud Activity Dashboard"). Data may take a few minutes to appear.

### Sources

* **Audit Logs** - Use the audit\_logs endpoint to query ChatGPT audit logs

### Known Limitations

* All events are currently fetched