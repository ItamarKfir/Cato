This article explains how to configure the App Activities integration for Dropbox.

## Overview

App Activities provides you with an API-based solution for out-of-band visibility of all activity made by any user in a connected SaaS application. To provide App Activities with visibility of data within an app, you need to set up an integration with the required application. Once you create the integration, if a field has changed or expired, you can edit it from the **Resources >Integrations > Integrated Apps** page. For more information, see [What is Application Control via API with App Activities](/v1/docs/what-is-application-control-via-api-with-app-activities "What is Application Control via API with App Activities").

To configure the App Activities integration, you need to:

1. Configure the integration in Dropbox
2. Create the API connector in the CMA

A CASB license is required for App Activities. This license includes [app and data control](/v1/docs/what-is-the-unified-casb-solution "What is the Unified CASB Solution?") and App Activities via API. For more about purchasing a CASB license, please contact your Cato representative.

## Configuring the Dropbox Integration

To collect Dropbox team activity in Cato, create a Dropbox app and enter its credentials in the CMA.

### Prerequisites

* A Dropbox team on a Business Plus, Advanced, or Enterprise plan
* A Dropbox team admin account. Only a team admin can authorize an app that uses team permissions.

### Step 1: Configure the Integration in Dropbox

Create a Dropbox app linked to your team. The app can stay in **Development** status.

1. Sign in to the [Dropbox App Console](https://www.dropbox.com/developers/apps) and click **Create app**.
2. Under **Choose an API**, select **Scoped access**.
3. Under **Choose the type of access you need**, select **Full Dropbox**.
4. Enter an app name, such as **Cato Networks App Activities**. Accept the Dropbox API Terms and Conditions and click **Create app**.
5. On the app’s **Settings** tab, navigate to **OAuth 2 > Redirect URIs**.
6. Add all four redirect URIs exactly as shown. For each URI, click **Add**, then click **Add redirect URI** to confirm.

   * `https://cc.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.us1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.in1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.jp1.catonetworks.com/redirect/cas/appconnector/callback`

   These URIs support authorization in all four CMA regions. Use the URIs shown even if your CMA sign-in address has a different prefix.
7. On the **Permissions** tab, select the following permissions:

   * `events.read` to read the Dropbox team activity log
   * `team_data.member` to let Dropbox save team permissions alongside the default `account_info.read` permission

   Leave any permissions that Dropbox automatically selects enabled. Click **Save changes**.
8. On the **Settings** tab, locate the **App key** and click **Reveal app secret**.
9. Copy and save the **App key** and **App secret** so they can be entered into the CMA. Store the **App secret** securely.

### Step 2: Create the API Connector in the CMA

Use the Dropbox app credentials to create the connector. Then authorize it as a Dropbox team admin.

**To create the API connector in the CMA**

1. From the navigation menu, click **Resources > Integrations**.
2. Click the **Integrated Apps** tab.
3. Click **New**. The **New Integration** panel opens.
4. In **SaaS Application**, select **Dropbox**.
5. In **Capability**, select **App Activities**.
6. In **Auth**, select **Consent Client Credentials**.
7. Enter a **Name** and optionally enter a **Description**.
8. Enter the **App Key** and **App Secret** from Step 1.
9. **(Optional)** If the option appears, choose to track integration errors.
10. Click **Save**. The CMA can take up to 30 seconds to connect to Dropbox.

**To authorize the Dropbox connector**

1. When **Connector successfully created** appears, click **Authorize**. A new browser tab opens.
2. If prompted, sign in to Dropbox as a team admin. If Dropbox shows **Before you connect this app…**, click **Continue**.
3. Review the requested permissions and click **Allow**.
4. When Dropbox confirms that you granted the requested permissions, return to the CMA and refresh the page.
5. In the **Integrated Apps** table, confirm that the connector status is **Connected**.

After connecting your APIs, you can track the App activities in the [Cloud Apps Dashboard](https://knowledge.catonetworks.com/docs/using-the-applications-dashboard "Cloud Apps Dashboard"). Data may take a few minutes to appear.

## Known Limitations

* **File activity:** Dropbox records file activity in the activity log only on plans that include it.
* **Permission changes:** Dropbox retains the permissions in effect when the team admin authorized the connector. After adding a permission to the app, the team admin must authorize the connector again.
* **Authentication:** App Activities supports only **Consent Client Credentials** with a Dropbox app you create for your team.