## Overview

SaaS Posture integrations provide visibility into the configuration and security posture of your connected SaaS applications. Cato continuously reviews the application settings and compares them to the recommended posture defined by Cato’s research team. This helps identify misconfigurations that can increase risk, such as authentication settings, third-party integrations, and data-sharing controls.

Posture data appears in the [Cloud Apps Dashboard](/v1/docs/using-the-applications-dashboard), where you can view posture scores and the highest-severity findings across connected applications. You can review each posture check from the Posture page, including the issue details, status, and remediation action required to pass the check.

For more information, see [Reviewing the Security Posture of Your SaaS Applications.](https://knowledge.catonetworks.com/v1/docs/understanding-the-security-posture-of-your-saas-applications)

To configure the SaaS Posture integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A CASB license is required for SaaS Posture integrations.

## Configuring the ChatGPT Integration

To configure the ChatGPT integration, create an Admin API key and a Compliance API key, and retrieve your Workspace ID.

### Prerequisites

* A ChatGPT Enterprise license and workspace
* A **Workspace Owner** account in the OpenAI Admin Console. Only a Workspace Owner can grant the full Compliance API permissions that Cato requires.

### Step 1: Configure the Integration in ChatGPT

Create the keys in the OpenAI Platform Center and the OpenAI Admin Console.

**To configure the ChatGPT Admin API Key:**

1. Log into your [Open AI Platform Center](https://platform.openai.com/).
2. In your Open AI Platform Center, navigate to **Settings > Data Controls**.
3. On the **Data retention** tab, Enable **Audit logging** and click **Save**.

   ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(39).png)
4. Navigate to **Settings > Organization > Admin Keys**.
5. Click **Create new Admin key**.
6. **(Optional)** Enter a name for the Admin API key and update the project.
7. Click **Create Admin key**.
8. Copy and save the Admin API key so it can be entered into the CMA. Use this key for the **Access Token** field.

   ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(40).png)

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

   ### Step 2: Create the API Connector in the CMA

   After you have set up an integration with the required application, add the details in the CMA.

   **To create the API connector in the CMA:**

   1. From the navigation menu, click **Resources > Integrations.**
   2. Click the **Configured Integrations** tab.
   3. Click **New**.  
      The **New Integration** panel opens.
   4. Select **ChatGPT Enterprise** as the **SaaS Application**.
   5. In the **Capability** drop-down, select **SaaS Posture**.
   6. Enter the connector details.

      * For **Name**, enter a name such as ChatGPT SaaS Posture
      * **(Optional)** Enter a **Description** for the connector
      * For **Access Token**, enter the Admin API key from the OpenAI Platform Center
      * For **Admin Token**, enter the Compliance API key from the OpenAI Admin Console
      * For **Workspace ID**, enter the ChatGPT Enterprise Workspace ID you saved
   7. Click **Save**.

   Refresh the page and verify that the connector shows **Connected** in the Integrated Apps table. Initial posture data appears within 15 minutes.

## ChatGPT Posture Checks

The connector evaluates five checks across configuration governance, identity and access, and data protection.

* Workspace Project Visibility Should Be Invite-Only
* Admin Count in Range (Cato recommends two to five owners or admins)
* No External Users with Active Accounts
* No External Admin Accounts
* Custom GPT Sharing Should Be Invite-Only

## Known Limitations

The connector uses three endpoints on the OpenAI Compliance API:

* `GET https://api.chatgpt.com/v1/compliance/workspaces/{workspaceId}/users` (required)
* `GET https://api.chatgpt.com/v1/compliance/workspaces/{workspaceId}/gpts` (optional)
* `GET https://api.chatgpt.com/v1/compliance/workspaces/{workspaceId}/projects` (optional)

If an optional endpoint returns a `4xx` response, the connector continues polling and returns fewer posture checks.