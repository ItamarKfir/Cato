This article explains how to configure the Microsoft Intune connector for Device Inventory data and Device Posture checks.

## Overview

To enhance device intelligence, you can integrate Intune’s device metadata with Cato’s device discovery for the IoT/OT Security service. Metadata from both platforms is merged, creating unified device profiles that enhance visibility and classification.

The combined view appears on the **Home > Devices > Inventory** tab and helps improve identification of both managed and unmanaged assets. With more accurate and complete device data, you can make better-informed security decisions across your network. For more information on Device Inventory, see [What is Device Inventory?](/v1/docs/what-is-device-inventory "What is Device Inventory?").  
**Note:** Device Inventory requires an IoT/OT Security license.

The integration also provides Intune compliance states for Device Posture checks. You can use these checks to enforce access policies based on whether devices meet your organization’s Intune compliance requirements. For more information, see [Configuring Intune MDM Compliance Checks for Device Posture](/v1/docs/configuring-intune-mdm-compliance-checks-for-device-posture "Configuring Intune MDM Compliance Checks for Device Posture").

You can configure the Microsoft Intune connector using either of these authentication methods:

* **Consent-based authentication** – Create or select a Microsoft 365 parent connector, and then authorize the Microsoft Intune connector.
* **Authentication using application credentials** – Provide a tenant ID, client ID, and client secret from Microsoft Entra ID. This method does not require a Microsoft 365 parent connector.

## Configuring the Intune Integration

Follow the procedure for the authentication method you want to use.

### Prerequisites

* An IoT/OT license is required to view data in the Device Inventory
* You must have one of the following Microsoft licenses:

  + Microsoft 365 E5 license
  + Microsoft 365 E3 license with E5 Compliance add-on
  + Microsoft 365 E3 license with E5 eDiscovery and Audit add-on
  + Office 365 E5 license
* To add a connector, you must have editor permission for **Integrations** (in the **Resources** section). For more information, see [Managing Admin Roles Using RBAC](/v1/docs/managing-admin-roles-using-rbac "Managing Admin Roles Using RBAC").

### Configuring Consent-Based Authentication

Configure a Microsoft 365 parent connector, and then create the Microsoft Intune connector using consent-based authentication. If a parent connector is already configured, go to [Step 2](/docs/microsoft-intune-configuring-the-device-management-integration#step-2-create-the-microsoft-intune-connector).

#### Step 1: Create the Microsoft 365 Parent Connector

First, configure the MS Tenant integration as the parent connector. This connector can be used for all Microsoft integrations. If you have already created the parent connector, go to step 2.

**To create the MS Tenant integration:**

1. From the navigation menu, select **Resources > Integrations** and click the **Configured Integrations** tab.
2. Click **New**. The **New Integration** panel opens.
3. In the **New Integration** panel, select the **MS Tenant (Configure a new MS Tenant)** app.

   ![New_Microsoft_365_Connector.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/31557283271069.png)
4. Enter the **Connector Name**.
5. Click **Authorize and Save**.

   A new browser tab opens to the Microsoft 365 app.
6. In the new browser tab, authenticate to the Microsoft 365 app:

   1. Select the Microsoft account for the Microsoft 365 app.

      Otherwise, there may be a Microsoft authentication error.
   2. Enter the password for the app and approve it.
   3. **Accept** the permissions to let Cato access the Microsoft 365 app.
   4. The screen shows that you have successfully applied the permissions for the app.

      ![Success_Connector_Permissions.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/29877465275677.png)

      You can close the browser tab and return to the Cato Management Application.
7. The Microsoft 365 SaaS application is added to the **Integrated Apps** tab.

#### Step 2: Create the Microsoft Intune Connector

After you have set up the Microsoft 365 Parent Connector, create the Microsoft Intune connector.

**To create the Microsoft Intune connector:**

1. From the navigation menu, click **Resources > Integrations**.
2. Click the **Configured Integrations** tab.
3. Click **New**.

   The **New Integration** panel opens.
4. Under **Integration**, select **Microsoft Intune**.
5. Under **Auth**, select **Consent authentication for Microsoft Intune**.
6. Select the **Microsoft Primary Tenant** that was created in Step 1.
7. Enter a **Name** for the connector.
8. (Optional) Add a description.
9. Click **Save**.

   The CMA connects to the vendor.
10. Click **Authorize**.

    ![image-20250826-133358.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/29877454175773.png)

    A Microsoft permissions screen will appear listing the required permissions for this connector.

    **Note:** You may be required to log in to continue to the next step.
11. Review the requested permissions and click **Accept**.

    ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/34221267134237.png)
12. The connector is visible on the **Configured Integrations** tab with a **Connected** status.

### Configuring Application Credential-Based Authentication

Configure the Microsoft Intune connector using application credentials from your Microsoft Entra ID environment. Provide a tenant ID, client ID, and client secret from Microsoft Entra ID.

This method does not require a Microsoft 365 parent connector.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Intune Application Credentials Authentication.png)

**To configure the Microsoft Intune connector using application credentials:**

1. From the navigation menu, select **Resources > Integrations**.
2. Click the **Configured Integrations** tab.
3. Click **New**. The **New Integration** panel opens.
4. Under **Integration**, select **Microsoft Intune**.
5. Under **Auth**, select **Client credentials authentication for Microsoft Intune**.
6. Enter a **Name** for the connector.
7. (Optional) Enter a **Description**.
8. Enter the following values from your Microsoft Entra ID environment:

   * **Tenant ID**
   * **Client ID**
   * **Client Secret**
9. Click **Save**. The Microsoft Intune connector appears on the **Configured Integrations** tab.