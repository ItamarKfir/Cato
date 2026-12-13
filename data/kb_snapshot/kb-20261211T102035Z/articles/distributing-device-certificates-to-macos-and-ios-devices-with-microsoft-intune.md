This article explains how to distribute device certificates used for device checks to macOS and iOS devices using Microsoft Intune.

> **Note**: This article is based on Intune versions up to November 2026. For troubleshooting, please contact Microsoft support.

## Overview

You can distribute your corporate self-signed certificates to macOS and iOS devices in your network using Microsoft Intune as your MDM. This streamlines the distribution of device certificates across devices. By managing certificate distribution through an MDM, you can centrally control certificate deployment, ensuring robust security measures are consistently enforced.

To distribute certificates to macOS and iOS devices using Microsoft Intune, first create a profile with the certificate in Apple Configurator and then distribute the profile with Microsoft Intune.

### Prerequisites

* The device certificate is distributed before the Client is installed on a device
* You must have administrator permissions for the macOS device

  **Note**: users with root permissions on the device can export the certificate and the private key; we highly recommend that IT admins restrict it
* The certificate file must be in a PFX (p12) format
* You must know the password protecting the key (required to install the certificate)
* The certificate ‘issuer’ must match the signing certificate that is uploaded in the Cato Management Application
* Certificates have a maximum allowed size of 2048 bytes. Certificates larger than this size will be ignored

## Distributing Device Certificates to macOS and iOS Devices with Microsoft Intune

Follow these steps to distribute device certificates to macOS and iOS devices:

* Step 1: Create an Apple Configurator profile
* Step 2: Enable the certificate payload
* Step 3: Enable the VPN payload (this is only required on iOS devices and macOS Client v5.3 and below)
* Step 4: Distribute the profile with Microsoft Intune

### Step 1: Creating an Apple Configurator Profile

If you do not have Apple Configurator, it can be downloaded from the App Store.

![Screenshot_2024-03-18_at_11_34_43.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24218256880925(1).png)

**To create an Apple Configurator Profile:**

1. In Apple Configurator, click **File > New Profile**.
2. A new configuration profile document window appears.
3. Enter a profile name.

### Step 2: Enabling the Certificate Payload

Upload the required certificate to the new profile.

![Certificate_intune.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24218265143069(1).png)

**To enable the certificate payload:**

1. In Apple Configurator, from the navigation menu, click **Certificates**.
2. Click **Configure**.
3. Choose the certificate you want to distribute.
4. (Optional) Enter the certificate Password.

### Step 3: Enabling the VPN Payload

This step is only required for distributing certificates to iOS devices or macOS devices with Client version v5.3 and below.

![VPN_intune.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24218235382941(1).png)

**To enable the VPN Payload:**

1. In Apple Configurator, from the navigation menu, click **VPN**.
2. Click **Configure**.
3. Configure the following settings:

   * **Connection Name:** Choose a name for the connection
   * **Connection Type:** Custom SSL
   * **Identifier:**

     + For macOS:  com.catonetworks.mac.CatoClient
     + For iOS:  CatoNetworks.CatoVPN
   * **Server:** vpn.catonetworks.net
   * **Account:** Add your account name. For example: CatoNetworksAccount

     + For iOS Clients v5.6 and higher, without [Per App VPN](/v1/docs/deploy-a-per-app-vpn-with-intune-for-ios) configured: set the account as **CatoClientVPN**
     + For iOS Clients v5.8 and higher, with [Per App VPN](/v1/docs/deploy-a-per-app-vpn-with-intune-for-ios) configured: use your account name
   * **ProviderBundle Identifier:**

     **Note:** Use the identifier exactly as written below (including the misspelling of extension on the iOS identifier):

     + For macOS:  com.catonetworks.mac.CatoClient.CatoClientSysExtension
     + For iOS:  CatoNetworks.CatoVPN.CatoVPNNEExtenstion
   * **Provider Designated Requirement:** empty
   * **User Authentication:** Certificate
   * **Provider Type:** Packet Tunnel
   * **Credential:** Select the certificate you uploaded in step 1
   * **Proxy Setup:** None
4. Click **File > Save**.

### 

**Optional Step: (macOS) Allow the Cato Client to use the certificate’s private key**

When a configuration profile installs a certificate on macOS, only Apple processes can use its private key by default. Each time the Cato Client tries to connect, macOS shows a keychain prompt. To prevent this, you can add a key to the profile file:

1. Open the .mobileconfig file in a text editor.
2. Find the dict where `PayloadType` is `com.apple.security.pkcs12` and add these keys under it:

   `<key>AllowAllAppsAccess</key>`

   `<true/>`

   `<key>KeyIsExtractable</key>`

   `<false/>`
3. Save the file and check that it’s valid by running this in Terminal: `plutil -lint <ProfileName>.mobileconfig`

### Step 4: Distributing the Profile

Use Microsoft Intune to distribute the profile you created in Apple Configurator.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(314).png)

**To distribute the profile:**

1. In Microsoft Intune, from the navigation menu, navigate to **Devices > Apple Mobile or macOS > Configuration**.
2. Click **Create > New Policy**.
3. From the **Profile type** drop-down, select **Templates**.
4. Select the **Custom** template and click **Create**.

   A custom template is created.
5. On the **Basics** tab, choose a name for the profile and click **Next**.
6. On the **Configuration settings** tab, choose a **configuration profile file**.
7. Upload the profile you created in Apple Configurator and click **Next**.
8. Configure the Scope tags and Assignments of the configuration profile.
9. Review and create the configuration profile.