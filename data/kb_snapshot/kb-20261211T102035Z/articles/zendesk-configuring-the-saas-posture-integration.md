## Overview

SaaS Posture integrations provide visibility into the configuration and security posture of your connected SaaS applications. Cato continuously reviews the application settings and compares them to the recommended posture defined by Cato’s research team. This helps identify misconfigurations that can increase risk, such as authentication settings, third-party integrations, and data-sharing controls.

Posture data appears in the [Cloud Apps Dashboard](/v1/docs/using-the-applications-dashboard), where you can view posture scores and the highest-severity findings across connected applications. You can review each posture check from the Posture page, including the issue details, status, and remediation action required to pass the check.

For more information, see [Reviewing the Security Posture of Your SaaS Applications.](https://knowledge.catonetworks.com/v1/docs/understanding-the-security-posture-of-your-saas-applications)

To configure the SaaS Posture integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A CASB license is required for SaaS Posture integrations.

## Configuring the Zendesk Integration

To configure the Zendesk integration, create an OAuth client in Zendesk and enter its credentials in the CMA.

#### Prerequisites

* Zendesk Enterprise plan
* A Zendesk instance
* A Zendesk administrator account for that instance

The OAuth client acts on behalf of the Zendesk administrator who creates it.

#### Step 1: Configure the Integration in the Zendesk Admin Center

Create a confidential OAuth client and copy its credentials for use in the CMA.

**To configure the Zendesk integration:**

1. Sign in to `https://<your_tenant>.zendesk.com` as a Zendesk administrator and open **Admin Center**.
2. Go to **Apps and integrations > APIs > OAuth clients** and click **Add OAuth client**.
3. Configure the OAuth client.

   * **Name**. Enter a name, for example, `Cato Networks`.
   * **Description** and **Company**. Enter a description and company name if applicable.
   * **Identifier**. Use the generated identifier or enter your own.
   * **Client kind**. Select **Confidential**.
   * **Redirect URLs**. Leave this field empty.
   * **Allowed scopes**. Leave this field empty to allow all scopes, or include `read` if you restrict scopes.
4. Click **Save** to generate the **Secret**.
5. Copy and save the **Identifier** and **Secret** so they can be entered into the CMA.   
   Zendesk displays the full secret only once.
6. Click **Save** again to finish creating the OAuth client.

### Step 2: Create the API Connector in the CMA

Use the OAuth client credentials from step 1 to connect Zendesk to the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations.**
2. Click the **Configured Integrations** tab.
3. Click **New**.  
   The **New Integration** panel opens.
4. Select **Zendesk** as the **SaaS Application**.
5. In the **Capability** drop-down, select **SaaS Posture**.
6. Select **OAuth2 client credentials for Zendesk**.
7. Enter the connector details.

   * Enter a **Name** for the connector
   * **(Optional)** Enter a **Description**
   * **Instance URL** is your Zendesk subdomain URL, such as `https://<yourcompany>.zendesk.com`
   * For **Client ID**, the Identifier of the OAuth client
   * For **Client Secret**, enter the Zendesk OAuth client secret from step 1
8. Click **Save**.

The app is visible on the **Integrated Apps** table with a **Connected** status.