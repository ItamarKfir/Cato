This article discusses the behavior of the Single Sign-On (SSO) authentication session regarding the IdP token and Cato token with the Windows Client.

## Overview

End-users are authenticated to the Cato Client based on Cato's authentication token. The duration of this token is configured in the Cato Management Application. The duration of the IdP authentication token is based on the settings for the IdP. The starting time for these tokens is not synced, so even if they are set to the same duration, they usually expire at different times. When both tokens have expired, the user must re-authenticate to the IdP. For more about SDP user session expiration, see [Understanding Expiring Session for ZTNA Users](/v1/docs/understanding-expiring-session-for-users "Understanding Expiring Session for SDP Users").

> **Notes:**
>
> * For all Client versions, if the Cato token is valid, the user is authenticated (even if the IdP token has expired).
> * For accounts that set the **Token validity** setting to **Always Prompt** instead of **Duration**, the SDP user must authenticate to the IdP each time they connect with the Client. The IdP token is ignored.

For more about SSO authentication sessions, see [Configuring SSO and the Subdomain for the Account](/v1/docs/configuring-sso-and-the-subdomain-for-the-account "Configuring SSO and the Subdomain for the Account").

## Windows Client Token Expiration Behavior

10 minutes before the Cato token expires, the Client attempts to automatically re-authenticate with the IdP with no impact or messages to the end-user. When the IdP token is valid, the Client automatically re-authenticates, and Cato generates a new SSO token based on the token duration settings for the account.

You configure the amount of time that the Cato token is valid in the Cato Management Application (Access > Single Sign-On). For more information about the user experience and expiring tokens, see [Understanding Expiring Session for SDP Users](/v1/docs/understanding-expiring-session-for-users "Understanding Expiring Session for SDP Users").

If both tokens are expired, the end-user authenticates to the IdP, and a new Cato token is generated.

### Example of Windows Client Token Expiration Behavior

This is an example of the session behavior for Windows Clients.

1. The user authenticates to the Client by entering the IdP credentials (username and password). The IdP generates an SSO token for the user.
2. A Cato token is generated with a duration of 10 days (based on the Single Sign On settings in the Cato Management Application).
3. 10 days later - 10 minutes before the Cato token expires, the Client attempts to silently re-authenticate to the IdP token.

   1. If the IdP token is valid, the Client automatically re-authenticates with no impact on the user (the session is not interrupted). The Cato token is valid for another 10 days.
   2. If the IdP token is expired, the user is prompted to authenticate to the IdP, and then the Cato token is valid for another 10 days (the session is not interrupted).

      If the user does not re-authenticate to the IdP, the session expires after the remaining 10 minutes ends.

### Client SSO Re-authentication Message Behavior

When the SSO session is about to expire, the Client displays a message so users can re-authenticate without interrupting their session. For configuration and notification behavior, see [Configuring Token Expiry Notifications](/v1/docs/configuring-token-expiry-notifications).