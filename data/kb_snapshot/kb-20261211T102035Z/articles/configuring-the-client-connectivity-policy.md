This article discusses how to configure rules for the Client Connectivity Policy as part of implementing and enforcing Zero Trust Network Access (ZTNA) in your Cato account.

For more information, see [What is the Client Connectivity Policy?](/v1/docs/what-is-the-client-connectivity-policy "What is the Client Connectivity Policy?").

## Overview

Use the Client Connectivity Policy to apply the requirements of your ZTNA policy that the Cato Client performs on devices for users, such as: Device Postures and Checks, confidence level, device OS, and more. If the device fails to comply with the policy that was set for the profile, then the user can't connect to the Cato Cloud.

For example, you can only allow remote users to access internal resources when they are compliant with the Device Posture policies. This can improve your confidence in the devices that are connected to your internal resources.

You can also use the Client Connectivity Policy to provide users with secured remote Internet access after one time authentication. For more information, see [Remote Internet Security with One Time Authentication](/v1/docs/remote-internet-security-with-one-time-authentication "Remote Internet Security with One-Time Authentication").

### Understanding Actions

The **Action** defines the level of access provided to the user. The Actions are:

* **Allow WAN and Internet:** The user has secured Internet access and can access the private network (WAN)  
  **Note:** This option provides permission for a user to access the private network (WAN). A user's access to the private network (WAN) is dependent on rules in the [WAN Firewall](/v1/docs/managing-the-wan-firewall-policy).
* **Allow Internet only:** The user only has secured Internet access and cannot access the private network (WAN)

  This Action also includes the option to **Terminate active WAN sessions**. This option applies when a remote user was previously allowed WAN access under one rule, but their circumstances change, and they now match only a rule that allows Internet access. In this case, you can choose whether to terminate the remote user’s existing WAN sessions.

  For example, a remote user is granted WAN access based on their confidence level. If that condition later changes, such as when the token expires, the remote user is no longer allowed to access the WAN. This setting determines whether their current WAN sessions are disconnected. This option does not apply in Office Mode.   
  **Note:** This option provides permission for a user to access the Internet. A user's access to the Internet is dependent on rules in the [Internet Firewall](/v1/docs/managing-the-internet-firewall-policy).
* **Block WAN and Internet:** The user is blocked from accessing the Internet and WAN

  Existing WAN sessions are always terminated once a user meets a rule with this action.

### Prerequisites

Device Checks are supported for Windows and macOS Clients. For more information about the requirements for each check, see [Creating Device Posture Profiles and Device Checks](/v1/docs/creating-device-posture-profiles-and-device-checks "Creating Device Posture Profiles and Device Checks").

## Preparing to Implement Client Connectivity Policy

The goal of the policy is to only trust devices that match the policy. Therefore, define rules that block all non-trusted devices so they are NOT allowed to connect to the network.

Before you enable the Client Connectivity Policy, make sure that you decide what the behavior is for users with unsupported Clients and operating systems. Do you want to allow these users to connect to your account? For example, users with Linux Clients or Windows Client v4.7 and earlier.

### Supported Connectivity Policy Features

* Configuring checks for a variety of Anti-Malware and endpoint Firewall vendors, to make sure that the relevant software is installed and running to allow remote access with the Client.
* We recommend that you do not enable Always-On connectivity with Real-Time Checks, because if a device fails to meet the policy requirements, the Client may abruptly disconnect from the network. This can provide a bad user experience for the user.

  You can review the list of supported vendors and versions for Real-Time Checks [here](/v1/docs/creating-device-posture-profiles-and-device-checks).
* The Connectivity Policy is an ordered policy, therefore, you can add users to multiple profiles or rules. However, the first matching rule is applied to the user.

### Client Connectivity Policy and Always-On Policy in the Office

Cato Clients automatically detect when they are behind a Cato site. In [Office Mode](https://knowledge.catonetworks.com/docs/configuring-office-mode), user traffic normally goes directly to the local network, and Cato skips the Client Connectivity Policy, including any country and device posture checks in that policy. Traffic that passes through the site tunnel is subject to the site’s WAN and Internet Firewall, DLP, and other security policies.

On-Demand users normally use the site connection without opening a Client tunnel. On Windows, the Client shows **Office Network**.

Always-On requires a control tunnel in Office Mode in the following cases.

* **Windows.** The **Require authentication in office** setting is enabled. This setting is disabled by default. We recommend leaving it disabled unless your organization requires users to authenticate to Cato in the office.
* **macOS and other platforms that support Always-On.** Always-On is enabled for the user.

When Always-On requires a control tunnel, Cato evaluates the Client Connectivity Policy before the Client allows user traffic onto the local network. This includes applicable device posture and certificate checks. The user may need to re-authenticate.

A matching rule with **Allow WAN and Internet** or **Allow Internet** permits the control tunnel. If a **Block** rule matches, the Client blocks traffic locally. If Always-On bypass is available, the user can bypass Always-On to let traffic flow through the site under its security policies.

For more information, see [Protecting Users with Always-On Security](/v1/docs/protecting-users-with-always-on-security).

## Configuring the Client Connectivity Policy and Settings

This section explains how to create the Client Connectivity Policy and add one or more profiles to each rule.

### Creating the Client Connectivity Policy

The Client Connectivity Policy is an ordered rulebase, and each rule has a scope of users that the rule applies to, including: geo-location (Countries) and device OS. When users or groups match the rule, the Cato Cloud manages the connections as follows:

* When they meet the Device Profile requirements for a rule, they are allowed to connect to your account.
* When they don't meet the Device Profile requirements for a rule, the Cato Cloud continues to inspect the posture according to the lower priority rules in the policy.
* The device for any user or group that doesn't match any rule is blocked by the final implicit rule of the policy (ANY ANY block).

**To create the rules for the Client Connectivity policy:**

1. From the navigation menu, click **Access > Client Connectivity Policy**.
2. Click **New**.

   The **New Rule** panel opens.
3. Configure the scope of the rule:

   1. Define the **Users/Groups**, **Confidence Level**, **Platforms**, **Public ISP IP Range**, **Connection Origin** and **Countries** for this rule.
4. Expand the **Device Posture Profiles** section, and select the profiles for this rule.

   If multiple Profiles are included in a single Policy rule, there is an implicit OR between them.

   **Note**: Selecting **Any** Device Posture Profile means no Device Posture Profiles are included in the rule.
5. Select the **Action** for the rule. For more information on available actions, see [Remote Internet Security with One-Time Authentication](/v1/docs/remote-internet-security-with-one-time-authentication "Remote Internet Security with One-Time Authentication").
6. Click **Apply**.
7. Repeat steps 2-5 for each rule in the Client Connectivity policy.
8. Enable the **Client Connectivity Policy** and then click **Save**.

   The slider is green when the rule is enabled, and gray when the rule is disabled.

### Sample Client Connectivity Policy

This section shows an example of a Client Connectivity Policy and how the rules are applied.

![ClientConnectivity Policy.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/29832100230429.png)

The policy checks rules in order, starting with rule 1. The first matching rule determines the action; subsequent rules are not evaluated.

| Rule | Matching conditions | Configured action |
| --- | --- | --- |
| 1 | The user belongs to **Sr. ENG**, with any public IP address. | Allow WAN and Internet |
| 2 | The user belongs to **ENG** and connects from the **Seoul Office** public IP range. | Allow WAN and Internet |
| 3 | The user belongs to **Contractors** and connects from the **Seoul Office** public IP range. | Allow Internet only |
| 4 | The user belongs to **ENG** and connects from the **TLV Office** public IP range. | Allow Internet only |

For example, a user who belongs to both **Sr. ENG** and **ENG** matches rule 1, including when connecting from the TLV Office public IP range.

All other conditions are set to **Any**, including **Device Posture Profiles**, so these rules require no posture profile. Connections that match none of the rules are blocked by the final implicit rule.

Allowed traffic remains subject to the applicable firewall rules. For Office Mode limitations, see **Client Connectivity Policy and Always-On Policy in the Office** above.

## User Experience with Device Posture

When devices match the Device Checks, they can connect to the Cato Cloud, and the experience for the user is that the Client shows that it is **Connected**. This is the same user experience as when there is no Device Posture policy for the account.

When a device fails to match a Device Check, the Client does not connect to the Cato Cloud, and the Client shows an error message to the user. If a device fails a [periodic check](/v1/docs/creating-device-posture-profiles-and-device-checks "Creating Device Posture Profiles and Device Checks") after the Client is connected, the Client disconnects, and the same error message is displayed.

This is an example of the error message:

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/DevicePosture_ClientError.png)

Click **Details** to show the specific requirements that the device doesn't meet. An event is also generated that shows the same details.

### User Experience with Unsupported Client Versions

When you create a Client Connectivity policy for an OS, we strongly recommend that you make sure that all the Clients installed on all devices are upgraded to the [minimum supported Client version](/v1/docs/preparing-to-install-the-cato-client "Preparing to Install the Cato Client"). For rules that don't allow access for earlier (unsupported) Client versions, this is the end-user experience:

* Windows OS - no message is shown to the user, and the Client continuously tries to connect to the encrypted tunnel
* macOS, iOS, Android, and Linux - users are shown a message that says this device is blocked from the network (for example, connecting from this OS is forbidden)

## Understanding Events for the Client Connectivity Policy

The CMA generates two types of events related to the Client Connectivity Policy:

* Whenever users or user groups comply with the requirements of a Client Connectivity Policy rule and are allowed to connect to the network.
* Whenever users or user groups are blocked from connecting to the network because they fail to meet the requirements of the Client Connectivity Policy.

The following table explains some of the event fields from an **Allow** action event:

| Field | Explanation |
| --- | --- |
| Device Posture Profile | The name of the Device Posture Profile that the device complies with. |
| Rule | The name of the Client Connectivity Policy rule that allowed the device to connect. |
| Authentication Method | The authentication method used by the user to authenticate to the Client. |

The following table explains the different Connectivity events with the **Block** action and the reason that the connection was blocked.

| Event Sub-Type | Reason for Blocking | Description of Event Message |
| --- | --- | --- |
| Client Connectivity Policy | Device fails to meet the Device Check | Shows the details of the Anti-Malware or Firewall installed on the device, and what is required for the Device Check. |
| Client Connectivity Policy | Unsupported Client | The device is connecting using a Client OS or version that is not supported, and the matching rule doesn't allow an unsupported Client to connect. |
| Client Connectivity Policy | Device fails to match any rule | The device did not match the scope of any rule in the Client Connectivity Policy. So, the connection was blocked by the final implicit rule. |