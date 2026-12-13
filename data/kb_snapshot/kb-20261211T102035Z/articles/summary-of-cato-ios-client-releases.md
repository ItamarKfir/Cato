This article summarizes the features and enhancements of iOS Clients according to the specific version.

In addition, it also lists the known limitations.

The iOS Client can be downloaded from the App Store (for iOS and iPadOS).

For more information about the requirements to implement Cato's remote access in your organization, see [Preparing to Install the Cato Client](/v1/docs/preparing-to-install-the-cato-client "Preparing to Install the Cato Client").

## iOS Clients

This section summarizes the features and enhancements of iOS Clients.

### iOS Client v5.9.3

During the week of Oct. 25, 2026, the iOS Client version 5.9.3 will be available for download from the App Store. This version includes:

| ID | Description | Severity |
| --- | --- | --- |
| 211135 | Fixed an issue where users who had to switch to another app during SSO login (for example, to approve an MFA push in Microsoft Authenticator) got stuck in a repeating authentication loop | High |
| 212618 | Fixed an issue where the tunnel sometimes disconnected and didn't reconnect automatically after the device woke up from sleep | High |
| 213111 | Fixed an issue  where users on MDM-managed devices with Safari unavailable couldn't authenticate when Force External Browser was enabled, | High |
| 195912 | Fixed an issue where, with Always-On enabled, the Client could stay disconnected after waking from sleep and didn't reconnect automatically | High |

### iOS Client v5.9.2

During the week of Oct. 11, 2026, the iOS Client version 5.9.2 will be available for download from the App Store. This version includes:

#### Resolved Issues v5.9.2

| ID | Description | Severity |
| --- | --- | --- |
| 213779 | Fixed an issue for iOS where, after the device woke from sleep, the Cato Client could get stuck in an unauthenticated state | High |

### iOS Client v5.9

During the week of Aug. 30, 2026, the iOS Client version 5.9 will be available for download from the App Store. This version includes:

* Improved certificate validation process for DTLS tunnel connections
* Prevent installation of the Client on unsupported versions. This includes any iOS version before iOS 17
* Support for iOS v27

#### Resolved Issues v5.9

| ID | Description | Severity |
| --- | --- | --- |
| 196379 | Fixed an issue where canceling external-browser authentication could leave the Client stuck in the authentication process and prevent reopening the identity provider. | High |
| 196178 | Fixed an issue where the Client could remain in **Temporary Disconnect** after the bypass period ended instead of reconnecting automatically. | Medium |

### iOS Client v5.8.2

During the week of May 17, 2026, the iOS Client version 5.8.2 will be available for download from the App Store. This version includes:

#### Resolved Issues v5.8.2

| ID | Description | Severity |
| --- | --- | --- |
| 173903 | Fixed an issue that caused reduced connectivity if Always-On was enabled. | High |
| 169534 | Fixed an issue that prevented the device's default browser from being used for authentication. | High |

### iOS Client v5.8

During the week of March 8, 2026, the iOS Client version 5.8 will be available for download from the App Store. This version includes:

#### Resolved Issues v5.8

| ID | Description | Severity |
| --- | --- | --- |
| 163561 | Fixed a connectivity issue when using in-flight Wi-Fi | Critical |
| 164795 | Fixed an issue where websites could not be accessed when the client was connected after coming back from sleep | High |

### iOS Client v5.7

During the week of January 25, 2026, the iOS Client version 5.7 will be available for download from the App Store. This version includes:

* Support for iOS 26

#### Resolved Issues v5.7

| ID | Description | Severity |
| --- | --- | --- |
| 160069 | Fixed an issue of no device connectivity after device wakes from lock when the Client is in Always-On | Critical |
| 147326 | Fixed an issue where the Client in Always-On reconnection failed after device sleep | Critical |
| 156904 | Fixed an issue of long connection time of an Always-On client after device lock | Critical |
| 155923 | Fixed an issue where MFA was prompted before the client was connected in Always-On mode | Critical |
| 156255 | Fixed an issue of missing WhatsApp notifications while the device was locked and the Client is in Always-On | High |

### iOS Client v5.6.4

During the week of November 16, 2025, the iOS Client version 5.6.4 will be available for download from the App Store. This version includes:

#### Resolved Issues v5.6.4

| ID | Description | Severity |
| --- | --- | --- |
| 152918 | Fixed an issue where the Client could get stuck after exiting sleep mode. | Critical |

### iOS Client v5.6.2

During the week of October 19, 2025, the iOS Client version 5.6.2 will be available for download from the App Store. This version includes:

#### Resolved Issues v5.6.2

| ID | Description | Severity |
| --- | --- | --- |
| 147005 | Fixed an issue where the Client could get stuck after exiting sleep mode.  Issue persisted until 5.6.4 | High |

## Known Limitations for iOS Clients v5.6.2

This section lists known limitations that apply to all iOS Clients version 5.6.2 and higher.

* When a phone enters sleep mode, the Cato Client may disconnect from the VPN after a few minutes of inactivity. This behavior affects background connectivity and may interrupt services that rely on persistent VPN access.

  + This can impact apps, such as if the phone receives an incoming Microsoft Teams call while the phone is in sleep mode and the Cato Client is disconnected. The Teams call may disconnect when the Client automatically reconnects to the network.
* For accounts that use Device Authentication with a certificate, when the iOS device recovers from sleep mode, you need to open the Client (doesn't include Always On)