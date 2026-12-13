## Issue

Uninstalling or reinstalling the Cato SDP Client on Windows does not automatically remove saved user profiles and cached credentials. When the client is reinstalled, previously configured user profiles persist and reappear.

## Environment

* Windows SDP Client (all versions)

## Solution 1: Via Client UI

*Use this method if the SDP Client is installed and accessible.*

1. Open the **Cato Client**.
2. If connected, click **Disconnect**.
3. Select the user profile/account area to open the **Users** list.
4. Hover over the user profile you want to remove.
5. Click the **Delete** (trash can) icon next to the profile and confirm the deletion.  
   ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(318).png)

**Note on Always-On:** If an **Always-On** policy is enforced on the device, the client cannot be disconnected or profiles removed from the UI without an administrator-provided bypass code / maintenance authorization or disabling the policy in the Cato Management Application (CMA).

## Solution 2: Via Windows Registry & File System (Manual Removal)

*Use this method if the client has already been uninstalled, the UI is inaccessible, or a clean reset is required.*

### Prerequisites

* Administrative privileges on the Windows machine.
* **Anti-Tamper note:** If **Anti-Tamper** is enabled in Protect mode, modifications to Cato registry keys and services are blocked by the Cato driver. Anti-Tamper must be temporarily disabled or put into bypass via CMA / maintenance code before modifying registry keys or stopping the service.

### Step 1: Exit Client and Stop the Service

1. Right-click the Cato Client icon in the Windows system tray and select **Exit** (or end the CatoClient.exe process).
2. Open **Services** (services.msc) as an Administrator.
3. Locate **CatoNetworksVPNService** and click **Stop**.

### Step 2: Delete Saved Credentials from the Registry

The Cato Windows Client stores cached user profiles and credentials in the machine registry:

1. Press Win + R, type regedit, and press **Enter** (open Registry Editor as Administrator).
2. Navigate to: `HKEY_LOCAL_MACHINE\SOFTWARE\CatoNetworksVPN`
3. Locate the DB subkey: `HKEY_LOCAL_MACHINE\SOFTWARE\CatoNetworksVPN\DB` contains the saved credentials and profiles (keyed by Windows User SID).
4. Delete the entire DB subkey to remove all saved SDP user profiles.  
   If multiple Cato accounts were used under the *same* Windows account, they are all bundled inside that single Windows SID binary value.

### Step 3: Reset the last logged-in session state (Optional)

1. To reset the last logged-in session state, delete the subkey:

   `HKEY_LOCAL_MACHINE\SOFTWARE\CatoNetworksVPN\LastUser`

### Step 4: Remove Application Data (Optional)

1. To ensure all local runtime cache and temporary files are cleared, navigate to:  
   C:\ProgramData\CatoNetworks
2. Delete the SDPClient folder:  
   C:\ProgramData\CatoNetworks\SDPClient

### Step 5: Restart the Service and Client

1. Start the **CatoNetworksVPNService** service (or reboot the computer).
2. Launch the **Cato Client**. The client will open in a clean state with no saved user profiles, prompting for initial registration.