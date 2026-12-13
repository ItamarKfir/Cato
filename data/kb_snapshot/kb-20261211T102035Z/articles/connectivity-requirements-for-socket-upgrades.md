The Socket upgrade process requires connectivity to specific Socket ports on the Cato Cloud to correctly update to new Socket versions. Otherwise, the new version doesn't install correctly, and the Socket rolls back to an earlier version.

## Socket Port Requirements

There are different connectivity requirements for an initial upgrade for factory reset or newly registered Sockets and for gradual upgrades (regular Socket upgrades during a maintenance window).

* For initial upgrades, connect the following ports to the Cato Cloud:

  + X1500 – WAN1 or Port 3 (WAN)
  + X1600 – Port 1
  + X1700 – Port 1

    > Important:
    >
    > If you have an add-on card, make sure that you do the following before connecting the card:
    >
    > 1. Ensure that you have connectivity to the Cato Cloud via Port 1 and only then, power off your Socket.
    > 2. Connect the add-on card.
    > 3. Power on your Socket.
* For gradual/scheduled Socket upgrades, connect the following ports to the Cato Cloud:

  + X1500 – Any WAN port (for Socket versions 14.0 and higher)

    - For Socket versions 13.x and lower, WAN1 or port 3 (WAN) must be connected
  + X1600 – Any WAN port
  + X1700 – Port 1 or Port 9 (available with the add-on card)

## Connectivity Requirements

* HTTPS traffic from the Socket's WAN IP address must be excluded from SSL/TLS inspection performed by a device in the upstream direction (otherwise the upgrade process fails)

  This means that you can't have a site configuration where a Socket is located behind another Socket
* For scheduled upgrades, keep the Socket connected to the internet during the 10-minute grace period after it switches to the new version. During this period, the Socket checks connectivity and service health. If the checks fail, the Socket rolls back to the previous version. For details about the checks, see [Socket Upgrade Failure Troubleshooting](https://knowledge.catonetworks.com/docs/socket-upgrade-failure-troubleshooting#troubleshooting-failures-after-the-upgrade).