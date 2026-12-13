## Overview

SaaS Posture integrations provide visibility into the configuration and security posture of your connected SaaS applications. Cato continuously reviews the application settings and compares them to the recommended posture defined by Cato’s research team. This helps identify misconfigurations that can increase risk, such as authentication settings, third-party integrations, and data-sharing controls.

Posture data appears in the [Cloud Apps Dashboard](/v1/docs/using-the-applications-dashboard), where you can view posture scores and the highest-severity findings across connected applications. You can review each posture check from the Posture page, including the issue details, status, and remediation action required to pass the check.

For more information, see [Reviewing the Security Posture of Your SaaS Applications.](https://knowledge.catonetworks.com/v1/docs/understanding-the-security-posture-of-your-saas-applications)

To configure the SaaS Posture integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A CASB license is required for SaaS Posture integrations.

### Benefits of Connecting Dropbox

Cato checks your Dropbox team settings and displays findings on the Posture page. The checks cover:

* **Sharing and link policies**

  + Shared folder membership is restricted to team members
  + Members cannot create public links for people outside the team by default
  + Shared folder links are limited to people already added to the folder
  + Unmanaged external users cannot join team files or folders
  + New shared links use view-only permissions by default
  + Externally shared links have a default expiration policy
  + Shared links require password protection
* **Team administration and users**

  + The team has between 2 and 5 admins
  + All admins have an active status
  + The team has no suspended accounts
  + Pending invitations older than 7 days are flagged
  + Only admins can create groups
  + Only admins can edit top-level team folders
* **Device and mobility settings**

  + Enterprise Mobility Management (EMM) is enabled for the team
  + Members with more than 10 linked web, desktop, and mobile sessions combined are flagged

## Configuring the Dropbox Integration

To configure the integration, create an app in Dropbox and use its credentials to create the connector in the CMA.

### Prerequisites

* A Dropbox Standard, Business, Advanced, Business Plus, or Enterprise team plan
* A Dropbox team admin account to authorize the connector
* Third-party app approval if required by your Dropbox team policy

### Step 1: Configure the Integration in Dropbox

Create a Dropbox app linked to your team. The app can stay in **Development** status.

1. Sign in to the [Dropbox App Console](https://www.dropbox.com/developers/apps) and click **Create app**.
2. Under **Choose an API**, select **Scoped access**.
3. Under **Choose the type of access you need**, select **Full Dropbox**.
4. Enter an app name, such as **Cato Networks SaaS Posture**. Accept the Dropbox API Terms and Conditions and click **Create app**.
5. On the app’s **Settings** tab, navigate to **OAuth 2 > Redirect URIs**.
6. Add each of the following redirect URIs exactly as shown. For each URI, click **Add**, then click **Add redirect URI** to confirm.

   * `https://cc.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.us1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.in1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.jp1.catonetworks.com/redirect/cas/appconnector/callback`

   Add all four URIs to support authorization in every CMA region. Use the listed URIs even if your CMA sign-in address has a different prefix.
7. On the **Permissions** tab, select the following permissions:

   * `team_info.read` to read team sharing and security policies and count team members and admins
   * `members.read` to read the team member list, member status, roles, and invitations
   * `sessions.list` to list each member’s linked web, desktop, and mobile sessions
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
5. In **Capability**, select **SaaS Posture**.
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

## Known Limitations

* Cato polls Dropbox team settings every 8 hours. The findings reflect the most recent poll.
* The connector reads and reports Dropbox team settings without changing them.
* Cato cannot evaluate password strength, two-step verification, or single sign-on (SSO) policies. Dropbox does not expose these settings through a public API endpoint.