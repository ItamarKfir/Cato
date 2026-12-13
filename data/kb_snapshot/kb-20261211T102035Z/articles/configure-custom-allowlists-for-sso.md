This article provides information about creating custom allowlists as required by your IdP.

## Overview

Custom Allowlists enable you to define additional FQDNs or IP addresses required by your Identity Provider (IdP) during the authentication process. This is useful when your IdP uses external resources, such as scripts, stylesheets, or redirect URLs, that are not already included in Cato’s default allow list. You can configure entries using IP/mask or FQDN formats, and include single-level wildcards (e.g., \*.example.com).

### Use Case

ABC company uses a third-party IdP that references additional external assets hosted on a content delivery network (CDN) like cdn.idp-example.com. While Cato automatically allows common IdP-related URLs, this custom domain isn’t included in the static allow list. To ensure a smooth login experience, you can add cdn.idp-example.com or \*.idp-example.com to the Custom Allowlist, allowing users to authenticate without connection issues.

## Known Limitations

Before users sign in, the SSO Custom Allowlist supports HTTP traffic on TCP port 80 and HTTPS traffic on TCP port 443 only. You cannot add other ports through the Custom Allowlist. Adding an FQDN or IP address does not allow access to that destination on other ports, such as TCP port 9001.

## Configuring Custom Allowlists

**To configure a Custom Allowlist**

1. Navigate to Access > Single Sign-On and click the **Custom Allowlist** tab.
2. Under **Allowlist Details**, select **IP/Mask** or **FQDN**.
3. Enter the value, for example 10.10.0.0/32 or \*.idp-example.com.
4. Click **Add** and then click **Save**.