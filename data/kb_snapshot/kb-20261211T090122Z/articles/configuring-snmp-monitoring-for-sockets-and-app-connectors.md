## Overview

Simple Network Management Protocol (SNMP) lets third-party network monitoring platforms retrieve information from network devices. You can configure SNMP monitoring in the Cato Management Application (CMA) and connect your monitoring platform to Cato Sockets and vSockets. This lets you view Cato device health and interface statistics alongside routers, switches, and other devices in platforms such as SolarWinds, PRTG, or OpenNMS.

The monitoring platform acts as the SNMP manager. Each monitored Cato appliance runs an SNMP agent that responds to requests initiated through read-only SNMPv3 polling with authentication and encryption.

You configure one SNMP profile for the account and enable it for the sites you want to monitor. Your monitoring platform then retrieves data directly from each monitored Socket.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/SNMP page1.png)

### Use Cases

* Monitor CPU and memory usage across branch Sockets to identify devices approaching resource limits.
* Track LAN and WAN interface status and traffic utilization alongside other network equipment in your monitoring dashboard.
* Investigate increasing interface errors or discarded packets when troubleshooting degraded application performance.

## Prerequisites

* Socket v28.0.25303 or higher
* Your monitoring platform must support SNMPv3 with the authPriv security level, SHA-256 authentication, and AES-128 privacy (encryption).
* The monitoring server must have network connectivity to the polling address of the monitored appliance. Allow UDP port 161 along the polling path, including any applicable firewall rules or cloud security groups.

The following capabilities and limitations apply:

| Capability | Support |
| --- | --- |
| Read operations | GET, GETNEXT, GETBULK, and walks using these read operations. |
| Write operations | SNMP SET is not supported. SNMP cannot be used to change Socket configuration. |
| Traps and informs | Not supported. The monitoring platform must poll the appliance to retrieve information. |

## Understanding How Sockets Are Polled

Configure the monitoring platform to poll each Socket using that Socket's own LAN IP address. This applies both when the monitoring server is on the Socket's local network and when it reaches a Socket at another site through the Cato Cloud.

For example, a monitoring server at Site A monitors the Socket at Site B by sending SNMP requests to the LAN IP address of the Socket at Site B. The requests travel through the Cato Cloud, and the Socket at Site B returns its own data. The Socket at Site A forwards the traffic along the network path.

> **Note:** Use the target Socket's LAN IP as the polling destination, including for requests sent over the WAN. Do not use its WAN IP or the LAN IP of a different Socket as the target.

### Locating the Socket LAN IP

For a single-Socket site, in the Networks page for the site, locate the Local IP of the Native network range. Use this address as the polling destination when adding the Socket to your SNMP monitoring platform. For more information about network ranges, see [Configuring Network Ranges for a Site](/v1/docs/configuring-network-ranges-for-a-site).

### Polling an HA Site

In Socket HA deployments, both the primary and secondary Sockets respond to SNMP polling as separate appliances. Each Socket is polled using its management IP address and returns its own interface statistics.

To locate these addresses, go to the Socket page for the site, and under **High Availability Configurations** locate the **Primary Management IP** and **Secondary Management IP**.

Use each address as the polling destination when adding the corresponding Socket to your SNMP monitoring platform. Add the primary and secondary Sockets as separate monitored devices.

**Note:** Counters can reset after a reboot, upgrade, or HA failover. Configure your monitoring platform to handle counter resets so that they do not appear as sudden traffic spikes.

## Configuring SNMP in the CMA

First create the account SNMP profile, and then enable SNMP for the required sites.

### Configuring the SNMP Profile

The profile defines the credentials used by the monitoring platform to authenticate to the Sockets. The display name identifies the profile in the CMA, and the username is the SNMP identity that must match in your monitoring platform.

Security level, auth protocol, and privacy protocol are not configurable.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Configure SNMP panel.png)

**To configure the SNMP profile:**

1. From the navigation menu, click **Network > SNMP**.
2. In the **SNMP Configuration** section, click **New**. The **Configure SNMP** panel opens.
3. Enter a **Display Name** for the profile.
4. Enter the **Username** that your monitoring platform will use for SNMP requests.
5. Enter the **Auth Password** for SHA-256 authentication and the **Privacy Password** for AES-128 encryption. Each password must contain at least eight characters.
6. Enter a **Description**.
7. Click **Save**. The SNMP profile is created for the account.

Saved passwords are not displayed when you reopen the profile. To replace a password, use **Edit Password** for the relevant field. If you change the profile's username or passwords, update the matching credentials in your monitoring platform for all devices using that profile.

### Enabling SNMP for Sites

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/SNMP set sites panel.png)

**To enable SNMP for Socket sites:**

1. From the navigation menu, click **Network > SNMP.**
2. In the **SNMP Enabled Sites** section, click **Set Sites**. The **Set Sites** panel opens.
3. From the **Site** dropdown, select the sites you want to monitor. Only Sockets running v28 or higher appear.
4. Click **Save**. The sites appear on the **SNMP Enabled Sites** list.

After the configuration reaches the Socket, it can respond to requests using the account profile. Configure the matching credentials and polling targets in your monitoring platform as described below.

## Configuring Your Monitoring Platform

Configure the SNMPv3 credentials in your monitoring platform to match the profile in the CMA. The field names depend on the platform.

| Monitoring-platform setting | Value |
| --- | --- |
| SNMP version | SNMPv3 |
| Security level | Authentication and privacy (authPriv) |
| Username or security name | The Username configured in the CMA profile |
| Authentication protocol | SHA-256 |
| Authentication password or passphrase | The Auth Password configured in the CMA profile |
| Privacy or encryption protocol | AES-128 (AES-CFB-128) |
| Privacy password or passphrase | The Privacy Password configured in the CMA profile |
| Polling destination for a single-Socket site | That Socket's LAN IP address |
| Transport and port | UDP/161 |

Add a separate polling target for each Socket you want to monitor, and associate the matching SNMPv3 credentials with each target.

Run the platform's SNMP discovery or credential test to retrieve device and interface information. Refer to your monitoring platform's documentation for adding nodes, selecting a polling interval, and configuring dashboards and alerts.

## Cato MIB File and Supported OIDs

SNMP provides monitoring data from the following standard and Cato-specific MIB areas:

* **System:** Device identity and location, SNMP agent uptime, and registered MIB capabilities.
* **Interfaces:** LAN/WAN interface details, status, MTU, speed, and traffic counters.
* **IPv4 Addresses:** Interface IPv4 addresses and subnet masks.
* **Host Resources:** Per-core CPU load and physical RAM information.
* **IF-MIB Extensions:** Interface names and aliases, high-capacity byte and packet counters, and additional interface properties.
* **Cato Private MIB:** Socket identity and health, interface details, and tunnel/PoP information.

For the complete supported OID list, object-specific limitations, and the Cato MIB file download, see [SNMP MIB Files and Supported OIDs](/v1/docs/snmp-mib-files-and-supported-oids).

---