This article summarizes features and enhancements of Linux Clients.

In addition, it also lists the known limitations.

Admins and users can easily download the Client from the [Client download portal](https://clientdownload.catonetworks.com/) without requiring authentication.

For more information about the requirements to implement Cato's remote access in your organization, see [Preparing to Install the Cato Client](/v1/docs/preparing-to-install-the-cato-client "Preparing to Install the Cato Client").

## Linux Clients

This section summarizes the features and enhancements of Linux Clients:

### Linux Client v6.0.1

During the week of December 6, 2026, we will begin rolling out Linux Client version 6.0.1.

#### Resolved Issues v6.0.1

| ID | Description | Severity |
| --- | --- | --- |
| 224348 | The Client could disrupt local DNS resolution by repeatedly restarting `systemd-resolved` during connections, reconnections, and configuration updates | Critical |

### Linux Client v6.0

Starting the week of November 15, 2026, we are rolling out Linux Client version 6.0. This version includes:

#### Features and Enhancements

* **Graphical interface:** Connect and disconnect, view connection status, and configure the initial PoP and device certificate. The command-line interface remains available
* **Multiple users:** Add and switch between multiple users on the same Linux device
* **Office Mode:** Control Office Mode from the Client settings, and switch users and PoPs while in Office Mode
* **Client logs:** Download Client logs or send them directly to Support from the **Support** screen
* **Diagnostics:** Run diagnostics from the **Support** screen to help troubleshoot connectivity
* **Support information:** View more accurate Client support information in the **Support** screen
* **User notifications:** Improved Client notifications
* **Network status indicators:** View Wi-Fi signal strength and local internet connectivity on the home screen. Hover over an indicator for details
* Updated how the Linux Client handles saved credentials when connecting

#### Resolved Issues v6.0

| ID | Description | Severity |
| --- | --- | --- |
| 190235 | The Client could remain disconnected after a network disruption instead of reconnecting automatically when connectivity returned | High |
| 203430 | The Client could disconnect shortly after the first successful authentication of the day and require another connection attempt | Medium |

#### Usage Notes and Limitations

* Open the graphical interface manually after installation
* Browser authentication uses an external browser. Embedded-browser authentication is not supported
* For Firefox authentication, install the Cato certificate in Firefox's certificate manager to avoid certificate warnings
* The available diagnostic checks depend on whether the Client is connected or disconnected

### Linux Client v5.8.1

Starting Sept 6, 2026, we are rolling out Linux Client version 5.8.1. This version contains the following:

* Improved certificate validation process for DTLS tunnel connections
* Support for ARM64 architecture, expanding compatibility to ARM-based Linux devices and servers.
* Stability improvements, security updates, and bug fixes

#### Resolved Issues v5.8.1

| ID | Description | Severity |
| --- | --- | --- |
| 188257 | Resolved an issue where importing a device certificate on the Linux Client failed when a relative file path was used with the `cato-sdp import-cert` command. | High |

### Linux Client v5.7

Starting April 26, 2026, we are rolling out Linux Client version 5.7. This version contains the following:

| ID | Description | Severity |
| --- | --- | --- |
| 172898 | Fixed an issue where authentication could time out and prevent the browser sign-in window from opening | Critical |
| 160220 | Fixed an issue that impacted the stability of the Cato Client, related to daemon responsiveness and connection failures | High |
| 177067 | Fixed an issue that could cause intermittent disconnections due to client crashes | High |

### Linux Client v5.6

Starting February 15, 2026, we are rolling out Linux Client version 5.6. This version contains the following:

* Client installation package certificate updated

#### Resolved Issues v5.6

| ID | Description | Severity |
| --- | --- | --- |
| 156571 | Fixed an issue where using the --no-office-mode flag could return a (null) error and prevent the client from connecting when placed behind a socket | Medium |