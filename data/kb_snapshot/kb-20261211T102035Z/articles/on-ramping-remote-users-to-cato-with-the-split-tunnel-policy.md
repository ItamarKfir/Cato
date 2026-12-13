## Overview

The Cato Client routes remote user traffic to the Cato Cloud for inspection and enforcement of your security and segmentation policies. Some deployment scenarios require that the Client only routes selected traffic to Cato, while other traffic goes directly to the Internet. The Split Tunnel policy gives you the flexibility to adopt Cato for all remote user traffic or introduce specific security capabilities while continuing to use your existing networking and security solutions.

## Controlling Traffic Routing and Security

Use these settings in the Split Tunnel policy to define which traffic is inspected in the Cato Cloud:

* Connection mode: Route traffic across all ports and protocols to Cato, or route only web traffic (DNS, HTTP, and HTTPS) using the Web-only connection mode
* Routing policy: Define the behavior for the rule

  + Route all traffic to Cato and define the specific exclusions
  + Explicitly define which traffic is routed to Cato
* Routing exceptions: Define the exceptions based on:

  + DNS - how queries for specified DNS suffixes are resolved.
  + Destinations - how traffic to specified applications, domains, FQDNs, or IP ranges is routed

For more information, see [Routing with the Cato Client (Split Tunnel Policy)](https://knowledge.catonetworks.com/v1/docs/routing-with-the-cato-client-split-tunnel-policy) and [Including and Excluding Traffic for the Split Tunnel Policy](/v1/docs/including-and-excluding-traffic-for-the-split-tunnel-policy).

## Sample Deployment Use Cases

* Apply a consistent security policy to remote users accessing the Internet or Private Apps, and define specific traffic exceptions that bypass Cato
* Secure Internet traffic with Cato while using a third-party SD-WAN or VPN for private application traffic
* Secure private application traffic with Cato while using a third-party secure web gateway (SWG) for Internet security
* Route only traffic to specific AI applications through Cato to enforce AI Security policies

## Adapting Routing to the Source Network

The Client dynamically applies different Split Tunnel configurations as users move between networks, based on the Split Tunnel policy conditions, such as the source network. Managed Networks let you apply different routing policies inside and outside the office. For example, route all traffic through Cato when users work from home, and only selected traffic when they connect to an office network protected by an existing security solution. The Client automatically switches configurations as users move between these networks.

For networks where the existing solution handles all traffic, the Trusted Networks option automatically suspends Always-On enforcement and lets the Client remain disconnected from Cato.

## Windows and macOS Capabilities

For more information about platform-specific features, see [Access Features per Client OS and Version](/v1/docs/access-features-per-client-os-and-version).