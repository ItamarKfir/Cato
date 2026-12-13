The Cato Client is proprietary software that extends Cato's network and security capabilities to remote users in any location. This article lists the prerequisites and explains how to install the Client.

## Overview

The Cato Client can identify and authenticate users, enforce your network rules, and inspect remote traffic based on security policies. To ensure your users benefit from these features, the Cato Client must be installed on their device. Before you install the Client on any device, ensure that the prerequisites are met and the required processes and URLs are added to the allowlists of your security software. You can then download the Client and install it on an individual device or distribute it with an MDM.

After you install the Client on a device, you can configure features and policies to meet your requirements. Users can authenticate and securely connect to your network. For more information on the Client Connection process, see [Understanding the Cato Client Connection Flow](/v1/docs/understanding-the-cato-client-connection-flow "Understanding the Cato Client Connection Flow").

## Prerequisites for Installing the Cato Client

Before the Client is installed on a device, ensure the following prerequisites are met:

* Install the Client on a device running a [supported operating system](/v1/docs/preparing-to-install-the-cato-client#h_01KE98NZQF4MVB80AZTEDBMY7D).
* IP routing should be disabled before installing the Cato Client and enabled after the installation completes.
* The Cato CA certificate is installed on the device or computer

  + For Windows Clients, the Cato certificate is automatically added to the Windows certificate store and supports the Chrome and Edge browsers

    You can manually install the Cato certificate for other browsers (such as Firefox), or use an MDM to install it with the browser, see [Installing the Cato Certificate on Windows Devices](/v1/docs/installing-the-cato-certificate-on-windows-devices "Installing the Cato Certificate on Windows Devices")
  + For macOS Clients, for organizations that use an MDM, the Cato certificate is automatically installed as part of the CA keychain

    Otherwise, the remote user manually installs the Cato certificate. For more information, see [Installing the Cato Certificate on macOS Devices](/v1/docs/installing-the-cato-certificate-on-macos-devices "Installing the Cato Certificate on macOS Devices").
  + For iOS and Android Clients, the remote user manually installs the Client or use an MDM to install the certificate with the Client. For more information, see [Installing the Cato Certificate on iOS Devices](/v1/docs/installing-the-cato-certificate-on-ios-devices "Installing the Cato Certificate on iOS Devices") or [Installing the Cato Certificate on Android Devices](/v1/docs/installing-the-cato-certificate-on-android-devices "Installing the Cato Certificate on Android Devices").
  + For devices using Firefox, install the Cato CA certificate in Firefox’s certificate manager.
  + The Cato certificate and Client installation files can be downloaded from:

    - The [Client download portal](https://clientdownload.catonetworks.com/) in CER format
    - The **Security > Certificate Management** page in PEM and DER format
* Internet browser requirements:

  + Use an Internet browser that supports SSL (such as Chrome or Edge)
  + For external authentication, make sure that a default browser is configured in the device OS settings
* A PPPoE connection is not used. PPPoE is not supported
* For iOS, Android, and Linux Clients, we recommend that you disable IPv6 on all physical adapters
* IPv6 is supported for [Last Mile Connections](/v1/docs/cato-client-last-mile-support-for-ipv6 "Cato Client Last-Mile Support for IPv6") on Windows and macOS Clients
* Make sure that the IP addresses for PoPs in the Cato Cloud are allowlisted on any firewalls or similar devices

  For a list of the PoP IP ranges, see: [Production PoP Guide](/v1/docs/production-pop-guide "Production PoP Guide")
* The Client uses cipher suites to establish a DTLS handshake with the Cato Cloud. Ensure the device uses one of the [cipher suites that Cato supports](/v1/docs/supported-tls-cipher-suites-for-cato-tls-inspection)
* On Windows devices, IP forwarding is disabled. For more information, see [IP Routing Prevents Windows Client Authentication](/v1/docs/ip-routing-prevents-windows-client-authentication)
* On macOS devices:

  + Full Disk Access permission
  + No other enterprise VPN is running on the device
* If Bandwidth Management is used in your account, we recommend that you give the IP address 10.254.254.1 at least the same priority as any other address you have added
* To receive user notifications, notifications must be enabled on the device. For more information, see [Creating the Data Control Policy](/v1/docs/creating-the-data-control-policy "Creating the Data Control Policy") and [Managing the Application Control Policy](/v1/docs/managing-the-application-control-policy "Managing the Application Control Policy")
* Review the Known Limitations of the Client version. For more information, see [Summary of Cato Client Releases](/v1/docs/summary-of-cato-client-releases)

### Allowlisting Processes and URLs for the Cato Client

For more information about processes and URLs to allowlist for all security endpoint software and solutions, see [Allowlisting Processes and URLs for the Cato Client](/v1/docs/allowlisting-processes-and-urls-for-the-cato-client "Allowlisting Processes and URLs for the Cato Client").

## Minimum Supported Device Operating Systems

The following sections show the operating systems on which you install the Cato Client.

**Notes:**

* Any Client version that is not listed as supported is considered [End of Support](/v1/docs/end-of-support-eos-policy-for-cato-clients)
* The Client does not support operating systems that vendors have declared EoL (End of Life)
* Android EoL is based on the date from which Google no longer provides security updates or patches for a version
* New device OS versions are not supported automatically for all Cato Client versions. Official support begins only after Cato announces which Client versions have been validated and are supported on the new OS version

### Microsoft Windows

The following table shows which Microsoft Windows versions support which versions of the Cato Client. For instructions on installing the Cato Client for Windows, see [Installing the Windows Client](/v1/docs/installing-the-cato-client "Installing the Windows Client").

| **Operating System** | **Minimum Supported Client Version** |
| --- | --- |
| Windows 11 26H2 | v6.16.2 and higher |
| Windows 11 | v5.18 and higher |
| Windows Server 2016  Windows Server 2019  Windows Server 2022  Windows Server 2025 | v5.18 and higher |

### macOS

The following table shows which macOS versions support which versions of the Cato Client. For instructions on installing the Cato Client for macOS, see [Installing the macOS Client](/v1/docs/installing-the-cato-client "Installing the macOS Client").

**Notes:**

* The macOS Client supports Intel and Apple silicon processors
* From November 7, 2026, the minimum macOS version is Sonoma (v14). Upgrade devices running older versions of macOS.

| **Operating System** | **Cato Client Version** |
| --- | --- |
| macOS Golden Gate (version 27) | v6.1.1 and higher |
| macOS Tahoe (version 26) | v5.10.5 and higher |
| macOS Sequoia (version 15) | v5.10.5 and higher |
| macOS Sonoma (version 14) | v5.10.5 |

### iOS and iPadOS

The following table shows which iOS versions support which versions of the Cato Client. For instructions on installing the Cato Client for iOS, see [Installing the iOS and Android Clients](/v1/docs/installing-the-cato-client "Installing the iOS and Android Clients").

| **Operating System** | **Cato Client Version** |
| --- | --- |
| iOS 27.0 and higher | v5.9 and higher |
| iOS 17.0 and higher | v5.9 and higher |
| iOS 16.0 and higher | v5.6.2 and higher |
| iPadOS 15.0 and higher | v5.6.2 and higher |

### Android and Chromebook

The following table shows which Android and Chromebook versions support which versions of the Cato Client. For instructions on installing the Cato Client for iOS, see [Installing the iOS and Android Clients](/v1/docs/installing-the-cato-client "Installing the iOS and Android Clients").

| **Operating System** | **Cato Client Version** |
| --- | --- |
| Android version 8.1 and higher | v5.3 and higher |
| Chromebook (all versions) | v5.3 and higher |

### Linux

Use the requirements for your Linux Client version below. Client v6.0 has different distribution and desktop requirements from earlier Clients. For installation instructions, see [Getting Started with the Linux Client](/v1/docs/getting-started-with-the-linux-client).

Linux Clients are supported for 64-bit OS (X86\_64 and ARM64)

#### Linux Client v6.0

The following environments are supported for Linux Client v6.0. The listed releases have been validated; support for other releases is not implied.

| **Distribution and Release** | **Desktop Environment** |
| --- | --- |
| Ubuntu 26.04.1 LTS | GNOME |
| RHEL 10 (kernel 6.12.0-264.9.1.el10\_3, x86\_64) | GNOME |
| Ubuntu 26.04.1 LTS with kernel 7.0.0-1016-aws on aarch64 | GNOME |

The earlier Client requirements below do not establish support for Client v6.0 on Fedora, CentOS, Debian, Mint, or other systems based only on their glibc version.

#### Linux Client v5.x

The following requirements apply to Client v5.6 and later v5.x releases. The Client and operating system end-of-support policies above still apply.

| **Operating System** | **Cato Client Version** |
| --- | --- |
| Ubuntu v18 and higher  (There is a different Client for each Ubuntu OS version) | v5.6 – v5.8.1 |
| CentOS v9 and higher | v5.6 – v5.8.1 |
| Fedora v36 and higher | v5.6 – v5.8.1 |
| Debian v11 and higher | v5.6 – v5.8.1 |
| Mint v20.3 and higher | v5.6 – v5.8.1 |
| RHEL v8.0 and higher | v5.6 – v5.8.1 |
| Any systems running glibc 2.31 and higher | v5.6 – v5.8.1 |

## Understanding the Next Steps After Installing the Client

When the Client is installed on a device, you can configure features and policies to meet your secure remote access requirements. The Client enforces the features configured in the Cato Management Application. This lets you manage and enforce your requirements and protect your network.

### Understanding Key Client Features and Policies

Here are some key features we recommend you enable. For more information about all the Client features, see the [Access documentation](/v1/docs/access).

* **User Awareness:** [Identify](/v1/docs/using-cato-identity-agents-for-user-awareness "Using Cato Identity Agents for User Awareness") the user signed into the device at any point in time to control user access and monitor user activity
* **Client Connectivity Policy:** To check the [posture](/v1/docs/configuring-the-client-connectivity-policy "Configuring the Client Connectivity Policy") of devices before they connect to the network
* **Always-On Policy:** To ensure all traffic [always](/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") goes through the Cato Cloud and Cato security engines inspect the traffic to ensure it complies with your security policies

#### Analyzing Client Events

You view and analyze data from users connecting with the Client from the [Remote User Dashboard](/v1/docs/using-the-access-overview-page "Using the Access Overview Page").

## Article Changelog

| Date | Description |
| --- | --- |
| Nov 16, 2026 | Added details of the OS requirements for Linux Client v6.0 |
| Oct 21, 2026 | Added support for Windows 11 26H2 to Windows Client v6.16.2 and higher |
| Oct 1, 2026 | Removed end of support Client versions for all OSs |
| Sept 27, 2026 | Added support for:   * macOS Golden Gate (version 27) to macOS Client v6.1.1 and higher * iOS version 27 to iOS Client v5.9 and higher |
| Sept 15, 2026 | Added support for macOS Golden Gate (version 27) to macOS Client v6.1.1 and higher (coming soon) |