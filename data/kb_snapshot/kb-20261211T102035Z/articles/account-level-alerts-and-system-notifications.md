This article discusses how to configure the Cato Management Application to send alerts and notifications to Subscription Groups, mailing lists, or integrations for different activities in your account.

## Overview

The Cato Management Application can proactively notify you and send alerts to help detect issues related to your Cato account.

Use the **System Notifications** page to define which types of activities generate alerts and who receives them. By default, all system alerts are enabled and are configured to send alerts to the **All Admins** mailing list (see [Working with Mailing Lists](/v1/docs/working-with-mailing-lists "Working with Mailing Lists")).

For notifications based on system events, additional details about certain types of events can be viewed in **Monitoring > Events**.

These are the alerts and notifications that you can enable for the account:

* **Expired Signing Certificate:** A signing certificate in your account is expired. These certificates are used for Device Authentication.
* **SCIM Provisioning:** Each hour, the Cato Management Application sends notifications that summarize the SCIM provisioning actions (success or failure).
* **Admin Locked/Unlocked:** An admin account is locked or unlocked. Cato follows PCI guidelines and best practices, and an admin is locked and disabled for 30 minutes after six consecutive failed logins to the Cato Management Application. A different admin can enable the admin and unlock the account (see [Managing Admins](/v1/docs/managing-admins "Managing Admins")).
* **User Locked/Unlocked:** A user is locked or unlocked. Cato follows PCI guidelines and best practices, and a user is locked for 30 minutes after six consecutive failed logins to the Cato Client. An admin can enable the user and unlock the account (see [Working with Users](/v1/docs/working-with-users)).
* **License Updated:** Notifications about license changes, account expiration and lifecycle changes, and expiration reminders. For triggers and recipient details, see [Understanding License Notifications](/docs/account-level-alerts-and-system-notifications#understanding-license-notifications).
* **Managed Account License:** Partner alerts about managed accounts, such as burst usage and floating-license activation. Configure this activity in the partner account. This activity does not control the partner copies of **License Updated** emails. See [Understanding License Notifications](/docs/account-level-alerts-and-system-notifications#understanding-license-notifications).
* **Activate New Socket:** A new Socket is ready to be activated for a site.
* **General Notification:** A special announcement in the Cato Management Application for situations that impact the accounts.

  These special Cato announcements are rarely sent.
* **Socket Upgrade:** There is an upcoming maintenance window for a Socket to upgrade to a new version (see [Configuring the Socket Upgrade Maintenance Window](/v1/docs/configuring-the-socket-upgrade-maintenance-window "Configuring the Socket Upgrade Maintenance Window")).
* **DC Connectivity Failure:** Sends a notification if the WMI Controller used for syncing Directory Services for User Awareness failed (see [Configuring the Windows Server for Directory Services](/v1/docs/configuring-the-windows-server-for-directory-services "Configuring the Windows Server for Directory Services") ).

  > Note:
  >
  > Cato generates a DC connectivity failure alert once an hour. So it's possible that a single failure alert can indicate many DC connectivity failure events.
* **Directory Services Sync:** Sends a notification when a Directory Services sync event occurs.

  You can limit it to sending notifications only for certain types of Directory Services Sync events and statuses. The default setting is to send notifications only when a scheduled Directory Services Sync failed.
* **Data Export:** Data is exported from the Cato Management Application, such as a CSV file of all sites in the account.
* **Account Access:** A request from your managing partner to access your account has been submitted or approved.
* **Hardware and Shipping:** After purchasing hardware, reminders are sent if you have not yet provided the [required shipping details](/v1/docs/monitoring-socket-shipping "Managing Shipping for Sockets and Accessories").

### PoP Status Notifications

The System Notifications page also lets you configure notifications for PoP incidents and maintenance. You can receive updates for an individual PoP or all PoPs in a country to help your team prepare for maintenance and follow incidents through resolution. These notifications are in line with the updates published on the public Cato Networks Services Status page ([status.catonetworks.com](http://status.catonetworks.com)).

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/System Notifications Page 2(1).png)

## Understanding License Notifications

License notifications use different activities depending on the notification type. Review both the activity and the account where it is configured to understand who receives an email.

### License Updated Notifications

Configure **License Updated** in the customer account under **Accounts > System Notifications**. This activity covers the following notifications:

* A license is added, removed, or modified.
* The account expiration date changes.
* The account lifecycle changes between Trial, Commercial, Locked, or Disabled.
* A bandwidth license is allocated to a site in the old licensing model.
* The account is about to expire.
* A trial license is about to expire.

The customer account's notification configuration determines its recipients. These emails also include active admins from the managing parent account hierarchy as BCC recipients. These BCC copies are sent independently of the partner account's **Managed Account License** settings.

> Note:
>
> Changing the recipients or disabling **Managed Account License** in the partner account does not stop these BCC copies of **License Updated** emails.

### Managed Account License Notifications

**Managed Account License** is a separate activity for explicitly generated partner alerts, such as burst usage and floating-license activation. To configure these alerts, open the partner account and go to **Accounts > System Notifications**. Review the activity's enabled status and selected recipients. The default recipient is the **All Admins** mailing list.

For a customer account that does not manage other accounts, you do not need to enable **Managed Account License** in the customer account for the partner to receive notifications. Changing this setting in the customer account does not control alerts configured in the partner account or the BCC copies described above.

Burst usage and floating-license activation can generate notifications through **Managed Account License** for the parent partner account and **License Updated** for the customer account. These are specific notification flows. Do not assume that every license change triggers both activities or that both accounts will receive a notification.

Both activities default to **All Admins**, so their email recipients can appear identical even though the notification settings and delivery routes differ. If you receive an unexpected license email, check the account and notification type identified in the message. If you need help identifying the delivery route, contact Support and include the email and relevant account details.

## Configuring System Notifications

By default, all the activities in the **System Notifications** page are enabled to send notifications to all the admins in the Cato Management Application (the **All Admins** mailing list). You can disable notifications or, for each activity, choose to send a notification to a different item.

The different items you can choose are:

* **Subscription Group** (for more information on Subscription Groups, see [Creating Subscription Groups](/v1/docs/creating-subscription-groups "Creating Subscription Groups"))
* **Mailing List** (You can click **New** to create a new mailing list, for more information, see [Working with Mailing Lists](/v1/docs/working-with-mailing-lists "Working with Mailing Lists"))
* **Webhook** (For more information, see [Sending CMA Notifications via Webhooks](/v1/docs/sending-cma-notifications-via-webhooks))

For more about the Directory Services Sync notifications, see below [Configuring System Notifications for Directory Services Sync](/v1/docs/account-level-alerts-and-system-notifications#configuring-system-notifications-for-directory-services-sync).

**To configure system notifications:**

1. From the navigation menu, click **Accounts > System Notifications**.
2. Click the **Activity** that generates the notification. The **Edit System Notification** panel opens.
3. Use the slider ![toggle.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/27754222691997.png) to enable (green) or disable (gray) the notification.
4. (Optionally) Configure any additional settings available for the selected activity. For Directory Services Sync, see [Configuring System Notifications for Directory Services Sync](/docs/account-level-alerts-and-system-notifications#configuring-system-notifications-for-directory-services-sync) below.
5. Select which **Subscription Group**, **Mailing list** or **Webhook** receives this notification.
6. Click **Apply**. The settings are changed.
7. Click **Save**. The system notifications are configured for your account.

### Configuring System Notifications for Directory Services Sync

You can configure the LDAP Directory Services Sync activity to only send notifications for specific sync types and sync actions.

* Sync Types

  + **Scheduled:** Sends a notification for daily scheduled syncs, verify that in **Directory Services** > **Connection Settings**, the **Daily sync Directory Service Groups and Users (User Awareness)** and/or **Daily synchronize SDP users** options are enabled. By default, these options are enabled in the Cato Management Application.
  + **Sync:** Sends a notification when a sync is manually initiated by clicking **Sync Now** in **Access > Directory Services**.
  + **Any:** Sends a notification when any Sync type is initiated.
* Sync Actions - sends notifications for the following sync results:

  + **Failed:** An error or issue caused the Directory Services sync to fail. You can find more information in **Monitoring > Events**.
  + **Succeeded:** Directory Services successfully completed the sync.
  + **Any:** Any Directory Services sync action.
  + **Succeeded with warning:** Directory Services partially syncs (for example, if there are issues with the first or last name of an SDP user).

**To configure system notifications for Directory Services Sync:**

1. From **Activity**, click **Directory Services Sync**. The **Edit System Notification** panel opens.
2. Use the slider ![toggle.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/27754222691997.png) to enable (green) or disable (gray) the notification.
3. From the **Sync Type** drop-down menu, select the sync type that generates a notification.
4. From the **Action** drop-down menu, select the action that generates a notification.
5. Select which **Subscription Group**, **Mailing list** or **Webhook** receives this notification.
6. Click **Apply**. The settings are changed.
7. Click **Save**. The Directory Services Sync notifications are saved.

## Configuring PoP Status Page Notifications

Configure Status Page notifications for an individual PoP or all PoPs in a country. You receive updates from the initial announcement through incident resolution or maintenance completion. When you configure a notification for a country, you receive notifications for all PoPs in that country.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Status Page Notifications.png)

**To configure a PoP Status Page notification:**

1. From the navigation menu, click **Accounts > System Notifications**.
2. Select the **Status Page Notifications** tab.
3. Click **New**. The **Add Status Page Notification** panel opens.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Add Status Page Notification Panel.png)

4. Use the slider to enable (green) or disable (gray) the notification.
5. Select which **Subscription Group**, **Mailing list** or **Webhook** receives this notification.
6. Click **Save**. The notification is configured and added to the table.