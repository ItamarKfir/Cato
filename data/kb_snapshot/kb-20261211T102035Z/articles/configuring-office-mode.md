This article explains how to use Office Mode to avoid tunnel-in-tunnel traffic when remote users are located behind a site and the site is processing the traffic for those users.

## Overview

Office Mode optimizes Client performance when users with a ZTNA license are physically located in a branch office. It avoids tunnel-within-a-tunnel scenarios by seamlessly routing traffic through the local site instead of the Client's encrypted tunnel. This reduces latency and simplifies traffic routing. You can configure Office Mode globally or allow users to enable or disable it manually in the Client.

Use the Advanced Configuration page to manage Office Mode behavior:

* For all users in the account: go to **Resources > Advanced Configuration**
* For an individual user: go to the user’s **Advanced Configuration** page

### Prerequisites

* Send HTTPS requests over TCP port 443 to the Cato tunnel API services:

  + `tunnel-api.catonetworks.com`
  + `tunnel-ws-api.catonetworks.com`

## How Office Mode Works

Office Mode first detects whether the device is behind a Socket or IPsec site. If it is, and the configuration allows it, the Client operates in Office Mode and uses the site tunnel to the PoP.

When Office Mode is enabled, and the Client detects a direct connection to a site:

* The Client tunnel is bypassed
* All traffic routes through the site’s tunnel to the PoP
* The site’s security policy is enforced instead of the Client policy

### Office Mode Behavior for Always-On Users

On Windows Clients, when Always-On is enabled, the Client ignores the user’s **SDP Office Mode** checkbox setting. Clearing the checkbox does not prevent the Client from entering Office Mode when it detects a site connection.

For Client resiliency, there are scenarios where the Client maintains a tunnel to the PoP even in Office Mode. The Client is not sending data over this tunnel.

* macOS Clients always maintain a tunnel using UDP
* Windows Clients with **Require auth in Office** setting enabled always maintain a tunnel using UDP  
  For more about the **Require auth in Office** setting, see this [article](/v1/docs/configuring-the-client-connectivity-policy#h_01KSPRX1HQM4T0QWX3FMA80K0Q).

### What Happens When Office Mode Is Disabled

If the user disables Office Mode and the Client is connected to the network while behind a site:

* All traffic, including local LAN traffic, is routed through the Client’s encrypted tunnel
* Local traffic is sent to the PoP and then back to the site, increasing latency
* The security policy for the user identity is enforced instead of the site policy

If the Client is not connected to the network, the traffic is processed as regular user traffic for the site.

### Automatic Connection Behind a Site (Windows, macOS, and Linux)

For Windows, macOS, and Linux Clients:

* The Client automatically connects behind a site without requiring user authentication
* The Connect button is disabled while behind the site
* Office Mode is enforced to avoid redundant tunnels

This simplifies the user experience and enforces consistent routing policies. For more information, see [Using Cato Identity Agents for User Awareness](/v1/docs/using-cato-identity-agents-for-user-awareness).

**Note:** If Office Mode is disabled for the Client, then it does not automatically connect to Office Mode.

## Using Office Mode with a Private DNS Server

For accounts that use a private DNS server, you must make these configuration changes:

* Add the following DNS entry to the private DNS server to support Client office mode:

  + `vpn.catonetworks.net` as IP address 10.254.254.5 (or the customized reserved service range x.y.z.2 IP address)
  + `tunnel-api.catonetworks.com` as IP address 10.254.254.3 (or the customized reserved service range x.y.z.7 IP address)

**Note:** You must also ensure that your firewall is configured to allow traffic to these addresses for Office Mode to function properly.

For configurations where the private DNS server is located on the local LAN, then the static DNS entry and the connectivity over the local LAN means that the SDP users are always identified as being connected with office mode. Even if the site (and the SDP users in office mode) aren't connected to the Cato Cloud, because the SDP users have connectivity to the private DNS server, they are shown as being connected using office mode.

## Managing User Control of Office Mode Globally

By default, Office Mode is enabled, and users cannot change it in their Client. The **VPN Office Mode** parameter controls whether users can enable or disable Office Mode themselves.

**To control whether users can enable or disable Office Mode themselves:**

1. From the navigation menu, select **Resources > Advanced Configuration**
2. Open the **VPN Office Mode** parameter and configure these fields:

   ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(295).png)

The following table describes the **global setting**. You can override this setting for individual users.

| Status | Value | Office Mode state | Can users enable/disable Office Mode in the Client? |
| --- | --- | --- | --- |
| **Disabled** (default) | N/A | Office Mode is enabled | **No** |
| **Enabled** | **Off** | Office Mode is disabled | **No** |
| **Enabled** | **On** | Office Mode is enabled | **Yes.**  The user can toggle the Office Mode checkbox from the Client’s Settings page (to apply, they must reconnect).  (On Windows, Always-On must be disabled) |

## Managing User Control of Office Mode for Individual Users

You can allow individual users to override the global setting.

**To configure Office Mode per user:**

1. From the navigation menu, select **Access > Users** and select a user.
2. Select **Advanced Configuration**:
3. Open the VPN Office Mode parameter and configure these fields:

   * Status - set to **Enabled**
   * Value

     + On – Office Mode is enabled, but the user can disable it by toggling the Office Mode checkbox from the Client (to apply, they must reconnect).
     + Off – Office Mode is disabled, and the user cannot enable it

   This setting only applies when the user connects behind a site.

## Known Limitations

* Office mode is only supported with a UDP connection
* This setting only applies when the user connects behind a site.