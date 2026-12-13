This article discusses how to mitigate a threat in an XOps story.

## Overview

XOps stories often involve suspicious activity originating from either a specific user or a Target (such as an IP address or FQDN). For example, a story might indicate that a user's remote session was compromised or that a device is communicating with a suspected phishing domain. The story Overview page in the Stories Workbench lets you mitigate these threats with the following actions:

* **Revoke User Session**: You can revoke the user's Cato Client session directly from the story. This logs the user out and prompts them to reauthenticate via the Client login screen. If the user isn't connected at the time of mitigation, their authentication token is revoked and they'll need to reauthenticate upon reconnection.
* **Disable or Revoke in SSO**: Revoke a user’s sign-in sessions or disable a user account in a connected SSO provider. Revoking sessions requires the user to sign in again. Disabling the account blocks new sign-ins. The effect on existing sessions and applications depends on the provider (see below, [Effects of Actions for Supported SSO Providers and Application](/v1/docs/mitigating-threats-in-xops-stories#supported-sso-and-application-actions)).
* **Disable or Revoke in Applications**: Revoke a user’s sign-in sessions or disable their account in a connected third-party application.
* **Add Target to Blocklist**: You can add suspicious Targets to a Container which you can include in your blocklist policies. This ensures that no users connected to Cato can access the Target.

  [Containers](/v1/docs/integrating-custom-ioc-lists-with-containers "Integrating Custom IoC Lists with Containers") are user-defined categories that help you manage groups of items such as IP addresses or FQDNs. Once you create a Container it can be added to a Firewall rule with the Block action. Suspicious Targets are only blocked once the Container is included in a firewall rule. When you mitigate a threat from an XOps story, you can add a Target to an existing container or create a new one. Users can still access Targets that are added to a Container but not included in a firewall rule.

### Prerequisites for SSO and Application Actions

* To use the actions **Disable or Revoke in SSO** or **Disable or Revoke in Applications**, configure the relevant integrations. For more information, see [Remediation Actions Connectors](/v1/docs/remediation-actions-connectors).

### Effects of Actions for Supported SSO Providers and Applications

The following table lists the effects of disable and revoke actions for supported third-party SSO providers and applications.

| Service | Revoke Sign-In Sessions | Disable User |
| --- | --- | --- |
| [Microsoft Entra ID](/v1/docs/microsoft-entra-id-configuring-the-remediation-actions-integration) | Requires the user to sign in again. Revocation invalidates refresh tokens and browser session cookies and can take a few minutes.  **Note:** Revoking Entra ID sessions does not disable the account or change the password. A user with valid credentials can sign in again. Select both actions to revoke sessions and block new sign-ins. | Sets **Account enabled** to **No**, blocking new sign-ins. **Note:** When you disable a user in Entra ID, existing sessions can continue until their tokens expire. Select both actions to revoke sessions and block new sign-ins. |
| [Okta](/v1/docs/okta-configuring-the-remediation-actions-integration) | Ends active Okta sessions. | Deactivates the account and deprovisions the user from assigned applications. This can permanently delete app data. |
| [Google Workspace](/v1/docs/google-workspace-configuring-the-remediation-actions-integration) | Signs the user out of Google Workspace. | Suspends the account and blocks sign-in. The user's data is retained. |
| [Salesforce](/v1/docs/salesforce-configuring-the-remediation-actions-integration) | Ends active Salesforce sessions. The user may also need to reauthorize connected apps. | Deactivates the account by clearing **Active**. The user record is retained. |
| [Dropbox](/v1/docs/dropbox-configuring-the-remediation-actions-integration) | Signs the user out of Dropbox on all devices. | Suspends the team member, signs them out of all devices, and deletes team files from linked computers. |
| [Box](/v1/docs/box-configuring-the-remediation-actions-integration) | Ends the user’s active sessions. | Sets the managed user to **Inactive**, blocks sign-in, and signs them out of all Box apps. Their files and folders are hidden from collaborators until reactivation; content and collaborator permissions are retained. |

> **Important:** Review the provider-specific effects before disabling a user. Okta deprovisioning can permanently delete application data, such as email or files. Dropbox deletes team files from linked computers, this wipe cannot be undone by unsuspending the member. Disabling a Box user also temporarily removes collaborators' access to that user's files and folders.

### Use Case - Unusual User Activity

Analysts at Example Corp. investigated an XOps story in the Overview page, and identified a user uploading a large amount of data to a file-sharing application. They are unsure if the upload activity is for legitimate reasons or not. The analysts further notice that the user agent in use for this upload activity is anomalous for this user, indicating a possible case of credential theft by an adversary. They therefore decide to revoke the user session to force reauthentication on the device. The user must reauthenticate before reconnecting. The analysts continue investigating the suspected credential theft, because revoking a session does not prevent another sign-in with valid credentials.

### Use Case - Disable a Compromised Salesforce Account

Analysts at Example Corp. investigate an XOps story and identify a user exporting an unusual volume of customer records from Salesforce. After further investigation, they confirm that the user’s account is compromised.

The analysts use the **Disable or Revoke in Applications** action to disable the user’s Salesforce account. This blocks further sign-ins while they investigate and remediate the compromise.

### Use Case - Malware Attack

A security analyst investigates an XOps story in the Overview page and identifies an IP address associated with malware. After additional investigation, the analyst confirms that this is an attack originating from a known malicious actor.

The analyst adds the Target to the company's suspicious IP address Container that is included in an Internet firewall rule with a Block action.

The threat is contained as no other users are able to access the IP address.

## Mitigating Threats in an XOps Story

From the **Actions** menu in the story Overview page, you can revoke a Cato Client session or block a Target, revoke sessions or disable users through an SSO provider, or disable users directly in supported applications. The following procedures explain how to perform each of these mitigations.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/XOps Story w Actions Menu.png)

### Revoking a Cato User Session or Adding a Target to a Container

Revoke a user’s Cato Client session to require reauthentication, or add a suspicious Target to a Container included in a blocking firewall rule.

**To revoke a Cato user session or a Target to a Container:**

1. In the story Overview, click the **Actions** button.
2. Select the mitigation action you want to take:

   * To revoke a user, click **Revoke User Session**. The Revoke User Session panel opens. Select the user whose active session you want to revoke. The panel automatically shows the user identified in the story.
   * To add a Target to the block list, click **Add Target to Blocklist**. Select a Target to mitigate and either select an existing Container you want to add it to, or click **Create New** to create a new Container. Ensure the Container is included in a firewall rule.
3. (Optional) Add a note.
4. Confirm your action.

### Disabling Users or Revoking Sessions in SSO

Revoke a user’s SSO sign-in sessions to require reauthentication, or disable the user through a supported SSO provider to block further sign-ins.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Disable or Revoke in SSO2.png)

**To disable a user or revoke a session in an SSO provider:**

1. In the story Overview, click **Actions > Disable or Revoke in SSO**. The panel shows the user identified in the story.
2. Confirm the user and email address, and select the operations to perform:

   * Under **Revoke sign-in sessions**, select the connectors where you want to revoke the user’s sessions.
   * Under **Disable user**, select the connectors where you want to disable the user’s account.

   You can select multiple available operations and services in the same submission.
3. Click **Send**.
4. Review the warning and confirm the action request. The action progress and result is shown in the story timeline.

### Disabling Users or Revoking Sessions in Applications

Revoke a user’s sign-in sessions in a connected application to require reauthentication, or disable their account to block new sign-ins.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Disable or Revoke in Applications.png)

**To disable a user or revoke sign-in sessions in an application:**

1. In the story Overview, click **Actions > Disable or Revoke in Applications**. The panel shows the user identified in the story.
2. Confirm the user and email address, and select the operations to perform:

   * Under **Revoke sign-in sessions**, select the connectors where you want to revoke the user’s sessions.
   * Under **Disable user**, select the connectors where you want to disable the user’s account.

   You can select multiple available operations and services in the same submission.
3. Click **Send**.
4. Review the warning and confirm the action request. The action progress and result is shown in the story timeline.

## Reviewing Mitigation Actions in the Action Center

After you send an SSO or application action, the story timeline records its progress. Entries such as **Action Pending**, **Action Sent**, and **Action Succeeded** identify the operation and connector. Sending a request is not confirmation that it has completed. Review the result for each selected operation, including any failure information, and allow for provider-specific enforcement delays.

The Action Center tab in the **Home > Detection & Response Policy** page lets you review the XOps mitigation actions taken in your account.

![XDR_Action_Center.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/33356138483613.png)

The Action Center shows the following information for each mitigation action:

* **Time** - Timestamp for when the mitigation action was sent
* **Action** - Description of the mitigation action
* **Subject** - The user the action was performed on
* **Status** - Reported status of the action. Review the action details and any error information to determine whether the request was processed successfully. For the **Revoke User Session** action in Cato, these are the **Status** values:

  + **Success** - The request to revoke the session was sent to the Cato user service
  + **Failure** - There was an issue with the request to revoke the session
* **Author** - Admin who performed the action
* **Trigger** - The **Story ID** for the story from which the action was sent. Click to open the Overview page for the story
* **Note** - Optional note entered by the admin

## Known Limitations

### Cato Client and Target Blocklist Limitations

* The **Revoke User Session** action is available only for remote users connecting to the network with the Cato Client. It is not supported for users behind a site
* The **Revoke User Session** action is supported for stories that identified a user and that are generated by one of the following producers:

  + Threat Prevention
  + Threat Hunting
  + Events Anomaly
  + Usage Anomaly
  + Cato Endpoint Alerts
* It may take up to 10 minutes for the Cato Client user session to be revoked
* There may be a short delay between adding a container to a block firewall rule and the target being blocked