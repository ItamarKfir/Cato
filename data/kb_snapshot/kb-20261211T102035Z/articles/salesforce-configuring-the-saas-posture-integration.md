## Overview

SaaS Posture integrations provide visibility into the configuration and security posture of your connected SaaS applications. Cato continuously reviews the application settings and compares them to the recommended posture defined by Cato’s research team. This helps identify misconfigurations that can increase risk, such as authentication settings, third-party integrations, and data-sharing controls.

Posture data appears in the [Cloud Apps Dashboard](/v1/docs/using-the-applications-dashboard), where you can view posture scores and the highest-severity findings across connected applications. You can review each posture check from the Posture page, including the issue details, status, and remediation action required to pass the check.

For more information, see [Reviewing the Security Posture of Your SaaS Applications.](https://knowledge.catonetworks.com/v1/docs/understanding-the-security-posture-of-your-saas-applications)

To configure the SaaS Posture integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A CASB license is required for SaaS Posture integrations.

## Configuring the Salesforce Integration

To configure the Salesforce integration, set up an External Client App in Salesforce and create a connector in the CMA.

### Prerequisites

* You must enable API access in your Salesforce account

### Step 1: Configure the Integration in your Salesforce Tenant

Create an integration user, assign the required permissions, and configure an External Client App for OAuth 2.0 client credentials.

**To configure the Salesforce integration:**

Complete the following steps to configure the Salesforce integration:

**Create an Integration User and assign the required permission set:**

1. In your Salesforce tenant, open **Setup** byclicking on the gear icon in the top right of the screen.
2. Search for **Users** and open the **Users** page
3. Click **New User** and add these details:

   * **User License:** Salesforce
   * **Profile:** Standard User
4. Click **Save**.
5. In the **Setup** search, search for **Permission Sets** and click **New.**
6. Add a label and click **Save**.
7. Open **System Permissions**, click **Edit**, and enable these permissions:

   * API Enabled
   * API Only Users
   * View Setup and Configuration
   * Customize Application
   * View all External Client Apps
8. Under **Object Settings**, grant **Read** access for these objects.

   * Allowed Email Domain
   * Email Services Function
9. Open **Manage Assignments > Add Assignment** and assign the permission set to the integration user.

**Create a new external client app:**

1. In your Salesforce tenant, open **Setup** byclicking on the gear icon in the top right of the screen.
2. Search for **External Client App Manager**.
3. Click **New External Client App**.
4. In the **Basic Information** section, add these details:

   * **External Client App Name:** `Cato SaaS Posture`
   * **Contact Email:** An admin email address (Salesforce sends identity-verification codes here)
   * **Distribution State:** Local
5. Expand the **API (Enable OAuth Settings)** section and configure:

   * **Enable OAuth:** Check the checkbox
   * **Callback URL:** `https://cc.catonetworks.com/redirect/cas/salesforce/callback`
   * **Selected OAuth Scopes:** Select Manage user data via APIs (api)
   * **Flow Enablement**: Select **Enable Client Credentials Flow**
6. Click **Create**.
7. Open **Policies > Edit** and configure these settings.

   * **Plugin Policies > Permitted Users**: Select **Admin approved users are pre-authorized**
   * **App Policies > Select Permission Sets**: Select the permission set you created above
   * **OAuth Flows and External Client App Enhancements**: Select **Enable Client Credentials Flow**
   * **Run As (Username)**: Enter the integration user's Salesforce username
8. Click **Save**.

**Retrieve the Consumer Key and Consumer Secret:**

1. On the External Client App detail page of the app you created, open the **Settings** tab.
2. Open **OAuth Settings > App Settings > Consumer Key and Secret**.
3. Verify your identity if prompted.
4. Copy and save the **Consumer Key** and **Consumer Secret** so they can be entered into the CMA.

**Identify the Base URL:**

1. Go to **Setup > Company Settings > My Domain**.

   Copy and save the **Current My Domain URL** so it can be entered into the CMA.

   Use this URL as the Base URL, including `https://`. For example, `https://yourcompany.my.salesforce.com`.

   For a sandbox, use its My Domain URL, such as `https://yourcompany--sandboxname.sandbox.my.salesforce.com`.

### Step 2: Create the API Connector in the CMA

After you have set up an integration with the required application, add the details in the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations.**
2. Click the **Configured Integrations** tab.
3. Click **New**.  
   The **New Integration** panel opens.
4. For **SaaS Application**, select **Salesforce**.
5. In the **Capability** drop-down, select **SaaS Posture**.
6. Configure these settings.

   * **Authentication**: Select **OAuth2 Client Credentials**
   * **Name**: Enter a name for the integration
   * **Description**: Optionally, enter a description
   * **Consumer Key**: Enter the Consumer Key you saved in Step 1
   * **Consumer Secret**: Enter the Consumer Secret you saved in Step 1
   * **Base URL**: Enter the My Domain URL you saved in Step 1
7. Click **Save**.

In the **Integrated Apps** table, confirm that the connector status is **Connected**.