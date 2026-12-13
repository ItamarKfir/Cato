## Issue

When attempting to connect with RDP to a physical server or appliance, the session is established properly but the screen freezes or only shows black (as seen below):

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(321).png)

## Environment

The problem occurs for Windows users that are using the default utility for RDP, mainly Windows 10 users, while using the RDP protocol to destinations in the network (not hosted in the cloud).

## Troubleshooting

The first step is to check if following issues exist, then you can continue to the solution (below):

1. First, make sure that none of the **WAN Firewall** rules that block RDP traffic.
2. Try to access a local resource using RDP (any device connected to your WAN that is NOT cloud based) and confirm that the screen freezes.

## Solution

Cato has a known issue with Windows 10 and its default older RDP utility, some of the TCP traffic isn't 100% transmitted through Cato's DTLS tunnel.

We recommend as a best practice to use the most up-to-date RDP application from the Microsoft store. (this solves the issue) 

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(322).png)