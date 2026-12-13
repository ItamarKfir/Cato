> **Note:** This is an Early Availability (EA) feature that is only available for limited release. For more information, contact your Cato Networks representative or send an email to [ea@catonetworks.com](mailto:ea@catonetworks.com).

## Overview

Anti-tampering prevents users from making changes to the Cato Client, that you, as an administrator, do not want them to make. For example, a user might try to disable certain global settings that an admin configured or try to force the Client's process or service to stop. Tampering is usually done for one of the following reasons:

* Malicious actors who want to disable various defense mechanisms so they can carry out their attacks.
* Employees who do not like the limitations imposed by admins and are looking to circumvent those.

Anti-tampering protects the various resources on the hosts from any attempt to alter or disable these defense mechanisms, even if the user has local admin privileges.

### Supported Client Versions

Anti-Tampering is supported on these Client versions:

* macOS v6.3.1 and higher (an additional extension is installed to support Anti-Tampering. This extension is not loaded unless you enable Anti-Tampering)

### What Does Anti-Tampering Prevent

Anti-Tampering prevents unauthorized modifications of the Client. When Anti-Tampering is enabled, users cannot do the following:

* Delete the Client or stop processes running via Activity Monitor or the Terminal
* Modify config files or system extensions
* Upgrade or uninstall the Cato Client

Users can contact their admins to receive a code to temporarily disable the different protections.

* To disable Anti-Tampering protection to make changes to the operating system, e.g. edit the registry or uninstall an application, see [Protecting Users with Always-On Security](/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security").

  ### Use Case

When Anti-Tampering is enforced, users cannot uninstall the Client. However, when the admin wants to uninstall several clients at the same time, it's not possible to ask the admin to bypass each host individually. Instead, they can use the one code for all Clients, which is valid for 2 weeks.

## Enabling Anti-Tampering Protection

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(297).png)

Anti-Tampering protection is enabled within the Always-On policy. For more information, see [Protecting Users with Always-On Security](/v1/docs/protecting-users-with-always-on-security).

### Understanding the User Experience

When Anti-Tampering protection is enabled, users must approve to the Client installing the additional extension and grant full disk access. This permission can be granted when installing the Client with an MDM.

When Anti-Tampering protection is enabled, the Client displays a padlock in the bottom corner of the home screen.   
![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(298).png)

## Disabling Anti-Tampering Protection to Enable Client Upgrades

As part of the Anti-Tampering protections, when Anti-Tampering is enabled, by design, the Client can't be upgraded. To enable an upgrade either manually or using an MDM, there is a specific bypass code that is not connected to disabling Anti-Tampering for the configured duration. You do not need to disable Anti-Tamper protection if your Clients are automatically upgraded using the [Cato upgrade service](/v1/docs/managing-the-rollout-of-client-versions-client-upgrade-policy "Managing the Rollout of Client Versions (Client Upgrade Policy)").

**To disable Anti-Tampering for Client upgrades:**

1. Navigate to **Access > Client Rollout**.
2. Under the relevant client operating system version, copy the **Upgrade code**. If the upgrade policy for that operating system is set to **Managed by the admin**, copy the code to your MDM, or provide the code to a specific user for a manual upgrade.

## Disabling Anti-Tampering Protection to Enable Client Uninstall

As part of the Anti-Tampering protections, when Anti-Tampering is enabled, the Client can't be uninstalled. To enable admins to uninstall the Client either manually or using an MDM, there is a specific bypass code that is not connected to disabling Anti-Tampering for the configured duration.

If you’re not sure if a specific Client has Anti-Tampering enabled, you can still insert the code – if Anti-Tampering is not enabled, the upgrade will still work.

**To disable Anti-Tampering to uninstall the Client:**

1. Navigate to **Access > Client Access**.
2. Under the **Client Uninstall Code** section, copy the **bypass code** to your MDM, or provide the code to a specific user for a manual uninstall.