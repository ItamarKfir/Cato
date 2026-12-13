This article summarizes features, enhancements, and bug fixes for macOS Clients.

In addition, it also lists the known limitations.

Admins and users can easily download the Client from the [Client download portal](https://clientdownload.catonetworks.com/) without requiring authentication.

For more information about the requirements to implement Cato's remote access in your organization, see [Preparing to Install the Cato Client](/v1/docs/preparing-to-install-the-cato-client "Preparing to Install the Cato Client").

## macOS Client v6.6

Starting the week of November 30, 2026, we are rolling out macOS Client version 6.6. This version includes stability improvements and bug fixes.

### Bug Fixes

| ID | Description | Severity |
| --- | --- | --- |
| 229954 | Fixed an issue where duplicate Client instances launched during an upgrade and stopped Digital Experience Monitoring (DEM) data collection until the Client or Mac restarted | Critical |
| 223368 | Fixed a Client crash that could occur during shutdown while recovering from a switch from dock Ethernet to Wi-Fi or a sleep/wake transition | High |
| 223371 | Fixed an issue where the VPN could fail to reconnect and the Client could exit unexpectedly after switching from dock Ethernet to Wi-Fi or during sleep/wake transitions | High |

## macOS Client v6.3.1

* Starting the week of November 2, 2026, we are rolling out macOS Client version 6.3.1. This version contains:

  + Cap how many times users can postpone a Client upgrade in User Managed mode, keeping Client versions up to date while users still choose when to upgrade
  + Cover employees working in the office with user education notifications, so they receive a Client notification from wherever they connect
  + The Client can run network diagnostics to help troubleshoot connectivity issues
  + We updated the [OPSWAT OESIS framework](https://www.opswat.com/products/endpoint-security-sdk/device-compliance) used by the Client to version 4.3.6028
  + Support for new [installation parameters](/v1/docs/deploy-the-cato-client-with-intune-macos) for automatic authentication (newUserLoginEmail and subdomain) and Always On (initialAlwaysOn)

### Bug Fixes

| ID | Description | Severity |
| --- | --- | --- |
| 211124, 205408 | Fixed issues that prevented the Client’s device checks from identifying Bitdefender antivirus and matching Patch Management | High |
| 211101 | Fixed a reconnect and authentication loop | High |
| 218962 | Fixed low-confidence sessions being incorrectly dropped during token expiry or split-tunnel updates | High |
| 218999 | Fixed an issue that caused incorrect DNS routing in Office Mode with DNS Relay is enabled | High |

## macOS Client v6.1.1

Starting Sept. 27, 2026, we are rolling out macOS Client version 6.1.1. This version contains:

* Support for macOS Golden Gate (v27)

### Bug Fixes

| ID | Description | Severity |
| --- | --- | --- |
| 206226 | Fixed an issue where, on devices running macOS 27 Golden Gate, some Device Posture checks failed | Medium |

## macOS Client v6.1

Starting Aug. 30, 2026, we are rolling out macOS Client version 6.1. This version contains:

### Enhancements:

* Improved certificate validation process for DTLS tunnel connections
* Prevent installation of the Client on unsupported versions. This includes any macOS version before macOS 14 (Sonoma).
* Automatic reconnection through a better network interface if one becomes available

### Bug Fixes

| ID | Description | Severity |
| --- | --- | --- |
| 206226 | Fixed an issue where the Client could crash when retrieving the active user | Critical |
| 191891 | Fixed an issue where users could connect to invalid PoPs | Critical |
| 198931 | Fixed an issue where the Client did not connect after startup when Always-On was enabled | Critical |

## macOS Client v6.0.1

Starting June 29, 2026, we are rolling out macOS Client version 6.0.1. This version contains:

| ID | Description | Severity |
| --- | --- | --- |
| 180049 | Fixed an issue where the Client could crash when DEM is in use | Critical |
| 88259 | Fixed an issue where access could be denied due to an unexpected Device Posture detection failure | Critical |
| 177500 | Fixed an issue where Client was unable to detect Iru, formerly Kandji, for Device Posture checks | High |

## macOS Client 5.13.1

Starting June 21, we are rolling out macOS Client version 5.13.1.

* macOS Client v5.13.1 (build 11418) includes a security patch

### Bug Fixes

macOS Client v5.13.1 includes the following bug fix:

| ID | Description | Severity |
| --- | --- | --- |
| 182301 | Fixed an issue with the installation process | Critical |

## macOS Client v5.13

Starting May 3, 2026, we are rolling out macOS Client version 5.13. This version includes:

* The tray icon highlights whether the Client has secure Private access, secure Internet access, or both
* Quicker detection of Wi-Fi network changes

### Bug Fixes

macOS Client v5.13 includes the following bug fixes:

| ID | Description | Severity |
| --- | --- | --- |
| 176907 | Fixed an issue where the Client could crash with a SIGTRAP error when the device entered sleep mode | Critical |
| 128683 | Fixed an issue where the macOS Client could become unresponsive during authentication when using an external browser | Critical |
| 162721 | Fixed an issue where the Client Connectivity policy did not function as expected when device posture checks for registry keys were in use. | Critical |
| 167767 | Fixed an issue that caused increased battery consumption during Client operation | High |
| 172284 | Fix an issue of intermittent disconnections related to DNS resolution flow | High |
| 174502 | Fixed an issue where Device Posture updates were delayed and did not match the correct rules | High |

## macOS Client v5.11

Starting February 15, 2026, we are rolling out macOS Client version 5.11. This version includes:

* Bug fixes
* Known limitation

### Bug Fixes

macOS Client v5.11 includes the following bug fixes:

| ID | Description | Severity |
| --- | --- | --- |
| 154781 | Fixed an issue where connection establishment was stuck in authentication when private access expired during sleep and in other scenarios. | Critical |
| 143420 | Fixed an issue where Device Posture checks based on Admin selection only did not take effect when the client was behind a socket (on site). | Critical |
| 122465 | Fixed an issue where user re-authentication was not working with the embedded browser. | Critical |
| 155183 | Fixed an issue where the device posture checks for anti malware was not able to detect Symantec Endpoint Protection | High |
| 148819 | Fixed an issue of client crash related to Always On configuration change. | High |
| 129065 | Fixed an issue where the Client crashed during large files transfers | High |
| 140636 | Fixed an issue where the user name or host names was missing in events for remote users | Medium |

#### Known Limitations

* In some cases, when a user tries to authenticate with SSO after a private access session expires, an empty webpage briefly appears.

## macOS Client v5.10.6

Starting November 2, 2025, we are rolling out macOS Client version 5.10.6. This version includes:

* Support for a fully silent installation, including EULA suppression
* Stability improvements
* Security updates
* Bug fixes

### Bug Fixes

macOS Client v5.10.6 includes the following bug fixes:

| ID | Description | Severity |
| --- | --- | --- |
| 143943 | Fixed an issue where SDP remote users not behind a socket would be erroneously identified as being on an office network. | Critical |
| 148645 | Fixed an issue where the clients were not sending DEM data when connected through office mode. | High |
| 143501 | Fixed an issue where Clients that connected to a different PoP during maintenance continued to connect to that PoP even after the maintenance was completed. | Critical |

## macOS Client v5.10.5

Starting October 5, 2025, we are rolling out macOS Client version 5.10.5. This version includes:

* Support for macOS Tahoe 26.
* Stability improvements
* Security updates
* Bug fixes

### Bug Fixes

macOS Client v5.10.5 includes the following bug fixes:

| ID | Description | Severity |
| --- | --- | --- |
| 144198 | User reauthentication was not working for customers using the embedded browser | Critical |

### Known Limitations

There are no known limitations for macOS Client 5.10.5.

## Known Limitations for macOS Client 5.10.5

This section lists known limitations that apply to all the macOS Client version 5.10.5:

* As a result of these limitations, we do not recommend installing macOS Sequoia (version 15) on devices running Client version 5.7 and lower.

  + On macOS Sequoia (version 15), on the **Settings** page of the Client, if you click **Download logs**, the logs are not downloaded
  + On macOS Sequoia (version 15), after connecting and minimizing the Client, it cannot be opened
* On devices running macOS Sonoma (v14), start minimized is not supported. If Always-On is enabled the Client opens after the device boots.
* If you downgrade the Client to v5.3, it may become unresponsive. To resolve this issue, restart the Client from the Application folder or Launchpad.
* If you downgrade the Client to v5.3, users other than the last connected user are removed
* With Always-On enabled, after a device wakes up or connects to a network, if Zoom is installed on the device, the Zoom app may open a pop up with a connection error. To resolve this issue, restart Zoom.
* If you manually install the VPN Profile and have Device Certificate checks included in the Device Posture Profile, a pop up is displayed requesting the keychain password.
* If you upgrade the Client with an MDM, pop ups are sometimes displayed requesting permission to allow the installation of system extensions and the VPN configuration.

  To prevent this issue, you can first distribute the permissions for DMG extension and the VPN payload, then distribute the Clients to the macOS hosts.
* Connecting to Cato is only supported from within the Client.  Connecting from **System Preferences > Network** (or from macOS Ventura **System Settings > VPN**) on the device is not supported.
* After a device wakes up from sleep, the Client may accidentally show a message that the upgrade failed. No action is required, a few minutes after closing the message the Client automatically attempts to upgrade again.
* SDP users cannot disable office mode.
* On devices running macOS 27 Golden Gate, some Device Posture checks fail
* When a macOS device enters sleep mode, the Cato Client may disconnect from the VPN after a few minutes of inactivity. This behavior affects background connectivity and may interrupt services that rely on persistent VPN access.

  + This can impact apps, such as if the macOS device receives an incoming Microsoft Teams call while the device is in sleep mode and the Cato Client is disconnected. The Teams call may disconnect when the Client automatically reconnects to the network.
* This Client version uses the 85.255.31.1 IP address as part of the infrastructure to support Single Sign-On (SSO)

  + Make sure that this IP address is NOT blocked by any third-party anti-malware software
* For accounts that use Azure Conditional Access, please set the **Browser Authentication** to **External Browser** (Access > Client Access > Authentication) For more information about Browser Authentication, see [Configuring the Authentication Policy for Cato Clients](/v1/docs/configuring-the-authentication-policy-for-cato-clients "Configuring the Authentication Policy for Cato Clients")
* For macOS devices with the Symantec Web Security Service (WSS) agent installed, we do not currently support installing the WSS agent and the macOS Client on the same device
* Uploading a local split-tunnel file to the Client is not supported. You can use the global split-tunnel settings in the Cato Management Application
* For OneLogin SSO, we recommend that you use the internal in-Client browser. When Browser Authentication is set to External Browser, if the browser window or tab is closed, the end-user can't authenticate to OneLogin
* In some cases, this version might experience problems with these configurations:

  + Azure Conditional Access
  + Proxy configuration
  + For accounts that use a third-party proxy, make sure to whitelist the following items (for both HTTP and HTTPS):

    - IP address - 85.255.31.1
    - URL - sso.ias.catonetworks.com