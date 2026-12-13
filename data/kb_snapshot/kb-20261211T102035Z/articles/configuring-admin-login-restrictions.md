## Overview

The Login Restrictions page helps you secure admin access to the Cato Management Application (CMA). You can control authentication methods, restrict access by IP address, and manage password expiration and administrator sessions. These settings help reduce the risk of unauthorized access and limit exposure from unattended sessions.

## Understanding Admin Login Restriction Configurations

The Admin Login restrictions are managed from the **Account > Login Restrictions** page

### Login Authentication Method for Cato Management Application

Use the **Login Authentication Method for Cato Management Application** section to select how administrators authenticate to the CMA. If you have configured an SSO provider, you can allow single sign-on (SSO), user credentials, or both, according to your organization’s authentication requirements.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(300).png)

**To manage admin login authentication methods for the CMA:**

1. From the navigation menu, select  **Account > Login Restrictions.**
2. Select your required authentication menthod(s).
3. Click **Save**.

### Setting Login Restrictions for Admins

You can require all administrators to only log from specific IP addresses.

For accounts that use egress IP addresses (NATed IPs), you can allow admins to log in from these IP addresses. If you enable the checkbox to ​**Also** **allow logins from the NATed IPs**​​, you must specify the IPs in the ​**Allowed Login IPs​​** area. Otherwise, the admins will be access the CMA from any IP.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(301).png)

**To configure admin** **login restrictions****:**

1. From the navigation menu, select **Account >** **Login Restrictions**.
2. To only allow admins to log in to the CMA from specific IP addresses:

   1. In the **Login Restrictions** **for Cato Management Application** section, in **Allowed Login IPs**, enter the IP address to allow.
   2. Click the add icon.

      The IP address is added to the Allowed Login IPs list.
   3. To remove an allowed IP address, select the IP address and then click the delete icon.
3. (**Optional**) To allow admins to log in from a translated IP, select **Also allow logins from the NATed IPs**.
4. Click **Save**.

### Setting a Password Expiration

Use **Password Expiration** to define how long administrator passwords remain valid. Requiring periodic password changes helps you align administrator access with your organization’s password policy. Minimum expiration time is 14 days.Maximum expiration time is 730 days.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(302).png)

**To set a password expiration:**

1. From the navigation menu, select **Account >** **Login Restrictions**.
2. Configure the password expiry time (in days).
3. Click **Save**.

### Configuring the Maximum Concurrent Sessions

Use **Maximum Concurrent Sessions per Admin** to limit the number of sessions each administrator can have open at the same time. Once an administrator reaches the limit, the CMA denies additional sign-in attempts until an existing session is signed out or expires.

By default, the number of concurrent sessions is unlimited. Leave this field empty to retain unlimited sessions.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(303).png)

**To configure the maximum concurrent sessions:**

1. From the navigation menu, select **Account >** **Login Restrictions**.
2. Set the number of allowed concurrent sessions.
3. Click **Save**.

### Configuring Session Timeout

Use **Admin Session Timeout** to define the number of minutes of inactivity before the CMA automatically signs an administrator out. After the session times out, the administrator must sign in again. This configuration applies to authentication with SSO or username & password.. This setting helps reduce the risk of unauthorized access through an unattended session.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(304).png)

Before the admin is signed out, a pop-up window is displayed with a warning to the admin that their session is about to expire.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(299).png)

**To configure session timeout:**

1. From the navigation menu, select **Account >** **Login Restrictions**.
2. In the **Admin Session Timeout (minutes)** section, set the required number of minutes of inactivity.
3. Click **Save**.

### Automatically Disable Inactive Admin Accounts

Admin accounts can be automatically disabled after a configurable period without a successful login. This reduces the risk of dormant accounts being compromised. If you enable this option, you can exclude specific admin accounts from being disabled.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(316).png)

**To automatically disable inactive admin accounts:**

1. From the navigation menu, select **Account >** **Login Restrictions**.
2. In the **Automatically disable inactive admins** section, select the check box.
3. Set the number of days of inactivity before an account is disabled.
4. Click **Save**.

**To exclude an admin account from being automatically disabled:**

1. From the navigation menu, select **Account > Administrators**.
2. Select the admin you want to exclude.
3. Select the **Exempt from automatic disabling due to inactivity** check box.
4. Click **Save**