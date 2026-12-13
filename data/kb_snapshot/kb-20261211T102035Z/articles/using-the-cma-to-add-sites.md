## Overview of Cato Sites

Each site in your account can be classified as one of these site types:

* Branch
* Headquarters
* Cloud Data Center
* Data Center

The site types are used to determine which icon is used for the site in the My Network - Topology window. You can use them to easily identify the key sites in your account. The different site types are not functionally different in the Cato Management Application (CMA) or your network.

For each office location that you connect to the Cato Socket, you must define a site according to the connection type required for the location.

The site definitions include general configuration information, DNS and Hosts settings.

The following table shows the additional feature configurations that are available for each type of site:

| Connection Type | Multiple Active WAN | Bypass | Local Port Forwarding | Networks |
| --- | --- | --- | --- | --- |
| Sockets  X1500, X1600, X1600 LTE, X1700 | Yes | Yes | Yes | Full |
| Azure/AWS/ESX/GCP vSocket | Yes | Yes | Yes | Full |
| Cloud Interconnect | Yes | - | - | Partial |
| IPsec IKEv2 | Yes | - | - | Partial |
| IPsec IKEv1 (Cato-initiated) | No | - | - | Partial |

## Adding a New Site

For each office location you connect to the CMA, you must define a site according to the connection type at the location. In addition, you can configure advanced settings and features.

All of the settings in this window can be edited at a later time.

The LAN Native Range for the site uses the CIDR for the subnet. /32 CIDR blocks aren't supported.

> Note:
>
> If two or more sites in your Cato account use identical IP address ranges, you must enable and configure Static Range Translation as described in [Configuring System Settings for the Account](/v1/docs/configuring-system-settings-for-the-account "Configuring System Settings for the Account").

**To add a new site:**

1. From the navigation menu, click **Network > Sites**.
2. Click **New**. The **Add Site** panel opens.

   ![Add_Site.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/25831719795613.png)
3. Configure the **General** settings for the site:

   1. Enter the **Site Name**.
   2. Select the **Site Type**. This option determines which icon is used for the site in the **Topology** window.
   3. Select the **Connection Type** for the site.
   4. Configure the **Country**, **State**, **Time Zone**, and **City** to set the time frame for the **Maintenance Window** for Socket upgrades.

      If your city is not listed, select the next closest city in the list. This ensures that the closest PoP is automatically selected for best performance.
   5. Select the **Time Zone**.

      For Sockets and vSockets, this setting is used to set the time frame for the Maintenance Window for Socket upgrades.
4. In the **WAN Interface Settings** section, configure the settings for the Sockets:
5. If the site uses a link for the secondary ISP connection, select **Enable WAN2**.
6. For Sockets and vSockets, configure the bandwidth limits for the site:

   1. Enter the values (in Mbps) for the **WAN1 Bandwidth** and **WAN2 Bandwidth** for **Downstream** and **Upstream**.
   2. If necessary, repeat the previous step for the **WAN2 Bandwidth**.
7. In the **LAN Interface Settings** section, configure the LAN **Native Range** for the site.
8. Select the appropriate **License** based on the region.
9. Click **Apply**.

   The new site is added to the account.

## Controlling the Bandwidth for a Site

> Note:
>
> Cato account licenses use one of two models. This article applies to the Enforcement Model only and is not relevant to the [Bursting Model](https://knowledge.catonetworks.com/docs/jan-2027-license-bursting-model) (starting in January 2027). Not sure which license model your account uses? See [Identifying your License Model](https://knowledge.catonetworks.com/docs/identifying-your-license-model).

You can use the CMA to control the maximum upstream and downstream bandwidth from the Cato Cloud to each site. You can set values as whole numbers or include up to one decimal.

Configure the Socket WAN interface bandwidth according to the site’s licensed capacity and the bandwidth you want the site to use.

The bandwidth available from your ISP can differ from the bandwidth configured for a Socket WAN interface. The interface setting limits the bandwidth that the link can use, it does not increase the capacity provided by your ISP. Configure values that do not exceed the available ISP link bandwidth.

For accounts using the Enforcement license, the site license provides the total bandwidth capacity across all active WAN links, separately for upstream and downstream traffic. For example, a 1000 Mbps site license provides up to 1000 Mbps download and 1000 Mbps upload across all active links, rather than 1000 Mbps per active link.

* Active/Active: Configure the bandwidth for each active link so that the combined downstream values and the combined upstream values are within the site’s licensed capacity. For example, with a 1000 Mbps site license and two active links, you can configure each link for 500 Mbps upstream and downstream, provided each ISP link supports these values. You can also use an unequal allocation according to each link’s bandwidth and your site requirements.
* Active/Passive: You can configure both the active and passive links for the full site bandwidth, subject to each ISP link’s bandwidth. For example, with a 1000 Mbps site license, you can configure each link for 1000 Mbps upstream and downstream. The passive link provides replacement capacity after failover and does not add to the site’s licensed capacity.

If a link’s bandwidth is higher than the site’s licensed capacity, traffic that exceeds the site license is discarded. Configuring a higher interface bandwidth does not increase the site’s licensed capacity.

For links that are dedicated to off-cloud or Alt WAN traffic, this is not part of the site bandwidth license, and set the link to the actual last-mile bandwidth.

If your site license includes global and regional bandwidth, use the total bandwidth (global + regional) as the site’s licensed capacity when allocating bandwidth to the links.

For more information, see [Calculating Bandwidth License Capacity](/v1/docs/managing-site-bandwidth-in-licenses#calculating-bandwidth-license-capacity).

For instructions, see [Updating the Socket WAN Interface Bandwidth](/v1/docs/updating-the-socket-wan-interface-bandwidth#updating-the-interface-bandwidth).

You can configure the settings as follows:

Socket sites - Network > {site} > Site Configuration > Socket

IPsec sites - Network > {site} > Site Configuration > IPsec > Primary and Secondary tunnels