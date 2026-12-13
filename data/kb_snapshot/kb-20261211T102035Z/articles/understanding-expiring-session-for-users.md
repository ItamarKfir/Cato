Users are authenticated to the Cato Cloud for the duration of the SSO or MFA session. While the Cato authentication token is valid, the user has a **High** confidence level. When the token expires, the user is disconnected or moves to a **Low** confidence level, with access determined by the Client Connectivity Policy. The token duration is configured in the Cato Management Application. For more information, see [Configuring the Client Connectivity Policy](/v1/docs/configuring-the-client-connectivity-policy).

Enable pre-expiry notifications in the CMA under **Access > Client Access > End-User Notifications > Client Operation Notifications > About to expire**. Users can re-authenticate from the Client before expiry without interrupting their session. For configuration and notification behavior, see [Configuring Token Expiry Notifications](/v1/docs/configuring-token-expiry-notifications).

> Note:
>
> **Best Practice:** For Always-On users, configure the Client Connectivity Policy to allow secured Internet access at a **Low** confidence level. This keeps Internet traffic protected after the authentication token expires. Access to the private network (WAN) depends on the matching policy rule and requires re-authentication when the rule requires a **High** confidence level. For more information, see [Remote Internet Security with One-Time Authentication](/v1/docs/remote-internet-security-with-one-time-authentication).

The token duration determines when the session expires. Configure token validity in one of the following screens:

* SSO token (entire account) - Access > Single Sign-On
* MFA token (entire account) - Access > Authentication > User Authentication
* MFA and SSO token (individual users) - Access > Users > {user name} > User Configuration > Authentication

  The MFA and SSO token settings for individual users take precedence and override the account settings.

The Client displays the remaining time until token expiry. When users click **Reconnect** and re-authenticate, the message disappears. If they do not re-authenticate, their token expires, and they are disconnected or move to a **Low** confidence level, according to the Client Connectivity Policy.

## Prerequisites

* Configurable token expiry notifications are supported on Windows, macOS, and iOS Clients.

## Sample Expiring Session for a User

In this example, a user authenticates to the Cato Client with SSO.

1. The account warning time is set to 60 minutes, and the SSO session expires in one hour.
2. A message appears in the Client showing the remaining time before the session expires.
3. At a convenient time, the user clicks **Reconnect** and then re-authenticates to the Cato Client.

   The Client reconnects to the Cato Cloud without disruption to the user.