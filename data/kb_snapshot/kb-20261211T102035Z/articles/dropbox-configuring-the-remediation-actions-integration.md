## Overview

XOps integrations let you take response actions in connected third-party applications as part of an investigation. You can revoke a user’s sessions or disable their account in your single sign-on (SSO) provider or a specific application. These actions help you contain threats by restricting access to affected accounts. To enable these actions, configure a connector for the relevant third-party application.

For more information, see [Mitigating Threats in XOps Stories](/v1/docs/mitigating-threats-in-xops-stories).

To configure the Remediation Actions integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A XOps license is required for Remediation Actions integrations.

### Benefits of Connecting Dropbox

The Dropbox Remediation Actions connector lets Cato take response actions on Dropbox team members during an investigation. It uses a Dropbox app you create for your team and has separate write permissions. Existing Dropbox connectors, such as App Activities, continue to work independently.

* **Disable User:** Finds the team member whose email matches the requested email and suspends the account. The member loses access to the team account, including team files, folders, and Paper docs. Dropbox signs them out of all devices and deletes team files from their linked computers. The member’s shared folders and shared links continue to work. If the member is already suspended, the action reports that condition and succeeds.
* **Revoke Sign-In Sessions:** Finds the team member in the same way and ends all web, desktop, and mobile sessions. The member must sign in again. Files on the member's computers are not deleted. The account stays active, and the action also works for suspended members. If the member has no sessions, the action reports that there was nothing to revoke and succeeds. The result shows how many sessions were found and ended.

Each action targets one team member by email and reports **Completed** or **Failed**, with a reason for failures.

An action fails if the email is missing, no team member matches, or the target is the admin who authorized the connector. If a lookup, suspension, session listing, or session revocation fails in Dropbox, the result includes the Dropbox error.

## Configuring the Dropbox Integration

To configure the integration, create a Dropbox app and enter its credentials in the Cato Management Application (CMA).

### Prerequisites

* A Dropbox team on a Business Plus, Advanced, or Enterprise plan
* A Dropbox **team admin** who can suspend team members and manage their devices. Only a team admin can authorize an app that uses team permissions.

**Disable User deletes the member's team files from their linked computers.**

### Step 1: Configure the Integration in Dropbox

Create a Dropbox app linked to your team. The app can stay in **Development** status.

1. Sign in to the [Dropbox App Console](https://www.dropbox.com/developers/apps) and click **Create app**.
2. Under **Choose an API**, select **Scoped access**.
3. Under **Choose the type of access you need**, select **Full Dropbox**.
4. Enter an app name, such as **Cato Networks Remediation Actions**. Accept the Dropbox API Terms and Conditions and click **Create app**.
5. On the app’s **Settings** tab, navigate to **OAuth 2 > Redirect URIs**.
6. Add each of these URIs exactly as shown. For each URI, click **Add**, then click **Add redirect URI** to confirm.

   * `https://cc.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.us1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.in1.catonetworks.com/redirect/cas/appconnector/callback`
   * `https://cc.jp1.catonetworks.com/redirect/cas/appconnector/callback`

   Add all four URIs so authorization works in every CMA region. Use these URIs even if your CMA sign-in address has a different prefix.
7. On the **Permissions** tab, select the following permissions:

   * `team_info.read` to identify and exclude the team admin who authorized the connector from both actions
   * `members.read` to look up the target member by email and read their account status
   * `members.write` to suspend a team member for **Disable User**
   * `sessions.list` to list the member’s web, desktop, and mobile sessions for **Revoke Sign-In Sessions**
   * `sessions.modify` to end the member’s sessions for **Revoke Sign-In Sessions**
   * `team_data.member` to let Dropbox save team permissions alongside the default `account_info.read` permission

   Leave the permissions Dropbox automatically selects enabled, including any grayed-out permissions such as `team_data.governance.write`. Click **Save changes**.
8. On the **Settings** tab, locate the **App key** and click **Reveal app secret**.
9. Copy and save the **App key** and **App secret** so they can be entered into the CMA. Store the **App secret** securely.

### Step 2: Create the API Connector in the CMA

After you have set up an integration with the required application, add the details in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations.**
2. Click the **Integrated Apps** tab.
3. Click **New**. The **New Integration** panel opens.
4. In **SaaS Application**, select **Dropbox**.
5. In the **Capability** drop-down, select **Remediation Actions**.
6. In **Auth**, select **Consent Client Credentials**.
7. Enter the connector details:

   * **Name:** Enter a name for the integration
   * **Description:** Optionally, enter a description
   * **App Key:** Enter the Dropbox app key from Step 1
   * **App Secret:** Enter the Dropbox app secret from Step 1
8. Click **Save**.

After saving, Cato connects to Dropbox. This can take up to 30 seconds. Complete the authorization to connect the integration.

**To authorize the Dropbox connector:**

1. When **Connector successfully created** appears, click **Authorize**. A new browser tab opens.
2. If prompted, sign in to Dropbox as a team admin. If Dropbox shows **Before you connect this app…**, click **Continue**.
3. Review the requested permissions and click **Allow**.
4. When Dropbox confirms that you granted the requested permissions, return to the CMA and refresh the page.
5. In the **Integrated Apps** table, confirm that the connector status is **Connected**.

## Known Limitations

* **Team files are deleted from linked computers:** **Disable User** wipes the member's team files from linked computers, and the wipe cannot be undone. Unsuspending the member restores account access immediately, but the member must link the computer again to get the files back. The wipe occurs when the computer comes online with the Dropbox desktop app running. Phones and tablets are signed out because files are not synced to them. See [How to remote wipe files from a team member's device](https://help.dropbox.com/delete-restore/remote-wipe) and [How to suspend a Dropbox team member](https://help.dropbox.com/security/suspend-member).
* **Authorizing administrator:** Neither action can target the administrator who authorized the connector.
* **Suspension restrictions:** Dropbox cannot suspend a member who is not active, such as someone who has not accepted the invitation, or the team's last administrator. Dropbox also reports an error when the team has no available licenses. The action reports **Failed** with the Dropbox error.
* **Subsequent sign-ins:** **Revoke Sign-In Sessions** leaves the account active and its password unchanged. It does not block the next sign-in. Use **Disable User** to block access.
* **Partial failures:** **Revoke Sign-In Sessions** processes every session. If some sessions cannot be ended, the others are still ended. The result is **Failed**, with counts of sessions found and sessions that could not be ended.
* **Connection status:** **Connected** confirms only that Cato has valid Dropbox authorization. A missing permission is reported as a **Failed** result when an action runs.
* **Permission changes:** Dropbox retains the permissions in effect when the team admin authorized the connector. After adding a permission to the app, the team admin must authorize the connector again.