# Cato Support Agent Answers

Generated: `2026-12-13T19:42:56.190476+00:00`
Model: `gemini-3.5-flash-lite`
KB snapshot: `kb-20261211T102035Z`
Index version: `kb-20261211T102035Z-76ecaf086499ddbc`
Questions: 35

## Q01

**Question**: What is the effective MTU over the Socket-to-PoP DTLS tunnel, and what does the Socket do with an oversized WAN packet that has the DF bit set?

**Answer**

DTLS overhead reduces the effective MTU over the Socket-to-PoP tunnel to 1383 bytes. When the Do Not Fragment (DF) bit is set on an oversized WAN packet, the Socket handles it by sending an ICMP Fragmentation Needed message back to the sender with the acceptable MTU size (1383 bytes), prompting the client to fragment the packet accordingly.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `socket-mtu-and-dtls-tunnels` â€” DF Set
- `socket-mtu-and-dtls-tunnels` â€” DF Not Set
- `socket-mtu-and-dtls-tunnels` â€” MTU Behavior with Multiple Active WAN Links
- `socket-mtu-and-dtls-tunnels` â€” Overview
- `socket-mtu-and-dtls-tunnels` â€” Socket LAN Ports and Jumbo Frames

**Retrieval top results**
- 1. `socket-mtu-and-dtls-tunnels` â€” RRF `0.016666666666666666`
- 2. `socket-mtu-and-dtls-tunnels` â€” RRF `0.01639344262295082`
- 3. `socket-mtu-and-dtls-tunnels` â€” RRF `0.016129032258064516`
- 4. `socket-mtu-and-dtls-tunnels` â€” RRF `0.015873015873015872`
- 5. `socket-mtu-and-dtls-tunnels` â€” RRF `0.015625`

**Latency**: 5074.97 ms wall; 4567.37 ms model
**Model usage**: 11896 input + 1309 output = 13205 tokens; estimated cost `$0.006841`
**Trace**: `answers-q01-dc5b814a16` / `96dde68d-bc14-4306-a5d7-deda26feb81a`

## Q02

**Question**: Do Cato Sockets support jumbo frames on LAN ports? What happens to a 9000-byte frame received on a LAN port?

**Answer**

Cato Sockets do not support jumbo frames on LAN ports. When a 9000-byte frame (or any packet larger than 1500 bytes) is received on a LAN port, the Socket inspects the Do Not Fragment (DF) bit:

* If the DF bit is not set, the Socket accepts the packet and fragments it to comply with the 1500-byte limit.
* If the DF bit is set, the Socket drops the packet and sends an ICMP Fragmentation Needed message back to the sender.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `socket-mtu-and-dtls-tunnels` â€” Socket LAN Ports and Jumbo Frames
- `supported-socket-transceivers-and-usb-ethernet-adapters` â€” X1500 and X1600 Sockets Support USB Ethernet Adapters
- `faq-x1700-socket-hardware-update-x1700b`
- `exchanging-socket-ports` â€” Overview
- `pop-locations-supporting-10gbps`

**Retrieval top results**
- 1. `socket-mtu-and-dtls-tunnels` â€” RRF `0.016666666666666666`
- 2. `supported-socket-transceivers-and-usb-ethernet-adapters` â€” RRF `0.01639344262295082`
- 3. `faq-x1700-socket-hardware-update-x1700b` â€” RRF `0.016129032258064516`
- 4. `exchanging-socket-ports` â€” RRF `0.015873015873015872`
- 5. `pop-locations-supporting-10gbps` â€” RRF `0.015625`

**Latency**: 5622.05 ms wall; 5164.64 ms model
**Model usage**: 13814 input + 1602 output = 15416 tokens; estimated cost `$0.008149`
**Trace**: `answers-q02-3d8135c536` / `14c31e59-2af2-497a-bea2-be54dcd91ba6`

## Q03

**Question**: A Socket site has two active WAN links with discovered MTUs of 1450 and 1383 bytes. Which MTU is used downstream, and do passive links affect it?

**Answer**

For a Socket site with multiple active WAN links, the Cato PoP applies the lowest discovered MTU across all downstream tunnels to ensure consistent delivery. With discovered MTUs of 1450 bytes and 1383 bytes, the downstream MTU used is 1383 bytes. Passive WAN links do not influence the MTU used for active tunnels.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `socket-mtu-and-dtls-tunnels` â€” MTU Behavior with Multiple Active WAN Links
- `cato-socket-link-sla-architecture` â€” Active/Active Site Behavior
- `cato-socket-link-sla-architecture` â€” Behavior by Site Deployment Type
- `part-1-the-socket-interfaces-and-precedence` â€” Working with More Than Two Links
- `cato-socket-link-sla-architecture` â€” Active/Passive Site Behavior

**Retrieval top results**
- 1. `socket-mtu-and-dtls-tunnels` â€” RRF `0.016666666666666666`
- 2. `cato-socket-link-sla-architecture` â€” RRF `0.01639344262295082`
- 3. `cato-socket-link-sla-architecture` â€” RRF `0.016129032258064516`
- 4. `part-1-the-socket-interfaces-and-precedence` â€” RRF `0.015873015873015872`
- 5. `cato-socket-link-sla-architecture` â€” RRF `0.015625`

**Latency**: 5253.27 ms wall; 4793.57 ms model
**Model usage**: 12527 input + 1340 output = 13867 tokens; estimated cost `$0.007108`
**Trace**: `answers-q03-7673cfe4eb` / `227cf456-bcfd-4992-bfc1-74f9d16092ee`

## Q04

**Question**: What are the default BGP Hold Time and keep-alive interval for a Cato site, and what happens if the two neighbors are configured with different Hold Times?

**Answer**

Here are the default BGP timer values and behavior for Cato sites:

* **Default Hold Time:** The default setting for a Cato site is 60 seconds.
* **Default Keep-alive Interval:** The default keep-alive interval for a Cato site is 20 seconds (recommended to be 1/3 of the Hold Time).
* **Mismatched Hold Times:** If the neighbors have different Hold Time values, the smallest value is used for the pair. Both neighbors always use the same Hold Time value. Additionally, if the keep-alive interval value is smaller than the Hold Time value for the BGP neighbor, a new keep-alive interval that is 1/3 the Hold Time value for the BGP neighbor is used.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `configuring-bgp-neighbors-for-a-cato-socket` â€” Advanced BGP Settings
- `configuring-bgp-neighbors-for-a-cato-socket` â€” Advanced BGP Settings
- `configuring-bgp-neighbors-for-an-ipsec-connection` â€” Advanced BGP Settings
- `configuring-bgp-neighbors-for-an-ipsec-connection` â€” Advanced BGP Settings
- `using-bgp-in-the-cato-cloud` â€” Catoâ€™s BGP Components

**Retrieval top results**
- 1. `configuring-bgp-neighbors-for-a-cato-socket` â€” RRF `0.016666666666666666`
- 2. `configuring-bgp-neighbors-for-a-cato-socket` â€” RRF `0.01639344262295082`
- 3. `configuring-bgp-neighbors-for-an-ipsec-connection` â€” RRF `0.016129032258064516`
- 4. `configuring-bgp-neighbors-for-an-ipsec-connection` â€” RRF `0.015873015873015872`
- 5. `using-bgp-in-the-cato-cloud` â€” RRF `0.015625`

**Latency**: 6530.55 ms wall; 6070.17 ms model
**Model usage**: 14208 input + 2007 output = 16215 tokens; estimated cost `$0.009280`
**Trace**: `answers-q04-d8db3ed9cd` / `f30eb2fa-83db-4d1f-b9b1-3f1dc407cbf8`

## Q05

**Question**: How many BGP routes can a Socket accept from a neighbor before the session is affected, and what are the two recommended ways to reduce the advertised routes?

**Answer**

The retrieved public knowledge base documentation does not specify a hard numerical maximum for the number of BGP routes a Cato Socket can accept before a session is affected, nor does it list two specific recommended methods solely for reducing advertised routes from a neighbor. However, the documentation notes that BGP filtering (using Accept Lists or Drop Lists under Site Settings > BGP) can limit dynamic route propagation and control accepted routes.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `configuring-bgp-neighbors-for-a-cato-socket` â€” Overview
- `configuring-bgp-neighbors-for-a-cato-socket` â€” Defining a BGP Neighbor
- `configuring-bgp-neighbors-for-an-ipsec-connection` â€” Defining a BGP Neighbor
- `working-with-bgp-summary-routes` â€” Configuring BGP Summary Routes
- `working-with-bgp-filtering` â€” Configuring BGP for a site
- `socket-version-25-0-release-notes` â€” Known Limitations
- `working-with-bgp-summary-routes` â€” BGP Summary Routes Use Cases
- `product-update-oct-30th-2023` â€” New Features & Enhancements
- `socket-version-27-0-release-notes` â€” New Features & Updates
- `product-update-oct-23rd-2023` â€” New Features & Enhancements
- `working-with-bgp-summary-routes` â€” Understanding BGP Summary Routes

**Retrieval top results**
- 1. `configuring-bgp-neighbors-for-a-cato-socket` â€” RRF `0.016666666666666666`
- 2. `configuring-bgp-neighbors-for-a-cato-socket` â€” RRF `0.01639344262295082`
- 3. `configuring-bgp-neighbors-for-an-ipsec-connection` â€” RRF `0.016129032258064516`
- 4. `working-with-bgp-summary-routes` â€” RRF `0.015873015873015872`
- 5. `working-with-bgp-filtering` â€” RRF `0.015625`

**Latency**: 7468.73 ms wall; 6435.76 ms model
**Model usage**: 29946 input + 1171 output = 31117 tokens; estimated cost `$0.011911`
**Trace**: `answers-q05-32e3aa011a` / `ca267ae3-70c0-4555-a10a-89d3ceb09504`

## Q06

**Question**: Which prerequisites and limits apply to BGP summary routes on Socket sites?

**Answer**

* For Socket sites, BGP summary routes require Socket version 19.x or higher.
* The CIDR range for a BGP summary route must be between /8 and /30.
* You can configure a maximum of 256 summary routes per BGP peer.
* You can configure up to 5 communities per summary route.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `working-with-bgp-summary-routes` â€” Prerequisites for Using BGP Summary Routes
- `working-with-bgp-summary-routes` â€” Configuring BGP Summary Routes
- `understanding-bgp-configuration-changes-for-socket-sites` â€” Related Articles
- `configuring-bgp-neighbors-for-a-cato-socket` â€” Defining a BGP Neighbor
- `understanding-bgp-configuration-changes-for-socket-sites` â€” BGP Reset Behavior by Configuration Change

**Retrieval top results**
- 1. `working-with-bgp-summary-routes` â€” RRF `0.016666666666666666`
- 2. `working-with-bgp-summary-routes` â€” RRF `0.01639344262295082`
- 3. `understanding-bgp-configuration-changes-for-socket-sites` â€” RRF `0.016129032258064516`
- 4. `configuring-bgp-neighbors-for-a-cato-socket` â€” RRF `0.015873015873015872`
- 5. `understanding-bgp-configuration-changes-for-socket-sites` â€” RRF `0.015625`

**Latency**: 5733.04 ms wall; 5264.99 ms model
**Model usage**: 13344 input + 1740 output = 15084 tokens; estimated cost `$0.008353`
**Trace**: `answers-q06-81b27f69cc` / `9cdc7ccc-3485-4805-af6b-d54619f003bc`

## Q07

**Question**: What are the default BFD timers Cato recommends for an IPsec site versus a Cloud Interconnect site, and what must you do after changing BFD timers?

**Answer**

- **IPsec Sites:** The default BFD values are 1000 ms transmit, 1000 ms receive, and a multiplier of 5.
- **Cloud Interconnect Sites:** The default BFD values are 500 ms transmit, 500 ms receive, and a multiplier of 3.
- **Required Post-Change Step:** After modifying the BFD timers, you must disable and then enable the BFD session for the new timers to take effect. If you do not reset the BFD session, your changes will be ignored.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `configuring-ipsec-ikev1-sites` â€” Configuring an IPsec IKEv1 Site
- `configuring-bfd-for-bgp-neighbors` â€” Using BFD for IPsec Sites
- `configuring-ipsec-ikev1-sites` â€” Configuring an IPsec IKEv1 Site
- `recommendations-for-ipsec-connections` â€” Overview
- `configuring-bfd-for-bgp-neighbors` â€” Use Case
- `configuring-bfd-for-bgp-neighbors` â€” Using BFD for Cloud Interconnect Sites
- `cloud-interconnect-for-gcp-public-cloud` â€” LAN Monitoring
- `configuring-bfd-for-bgp-neighbors` â€” Known Limitations
- `cloud-interconnect-for-aws-public-cloud` â€” LAN Monitoring

**Retrieval top results**
- 1. `configuring-ipsec-ikev1-sites` â€” RRF `0.016666666666666666`
- 2. `configuring-bfd-for-bgp-neighbors` â€” RRF `0.01639344262295082`
- 3. `configuring-ipsec-ikev1-sites` â€” RRF `0.016129032258064516`
- 4. `recommendations-for-ipsec-connections` â€” RRF `0.015873015873015872`
- 5. `configuring-bfd-for-bgp-neighbors` â€” RRF `0.015625`

**Latency**: 7681.35 ms wall; 6803.76 ms model
**Model usage**: 21013 input + 2107 output = 23120 tokens; estimated cost `$0.011571`
**Trace**: `answers-q07-faa7b535e9` / `1991678b-f915-4151-9b99-e836aa18782c`

## Q08

**Question**: On which site types does Cato support active BFD for BGP neighbors, and which UDP port does multi-hop BFD use?

**Answer**

Cato supports BFD for BGP neighbors on IPsec and Cloud Interconnect sites. BFD in passive mode is supported for all sites (including Sockets and vSockets), but active / multi-hop BFD is not supported for multi-hop BGP sessions at Socket sites. For multi-hop BFD sessions, Cato uses UDP port 4784.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `using-bgp-in-the-cato-cloud` â€” Before You Begin Using BGP
- `configuring-bfd-for-bgp-neighbors` â€” Overview
- `using-bgp-in-the-cato-cloud` â€” Catoâ€™s BGP Components
- `using-bgp-in-the-cato-cloud` â€” Catoâ€™s BGP Components
- `configuring-bfd-for-bgp-neighbors` â€” Understanding BFD for BGP Enabled Sites

**Retrieval top results**
- 1. `using-bgp-in-the-cato-cloud` â€” RRF `0.016666666666666666`
- 2. `configuring-bfd-for-bgp-neighbors` â€” RRF `0.01639344262295082`
- 3. `using-bgp-in-the-cato-cloud` â€” RRF `0.016129032258064516`
- 4. `using-bgp-in-the-cato-cloud` â€” RRF `0.015873015873015872`
- 5. `configuring-bfd-for-bgp-neighbors` â€” RRF `0.015625`

**Latency**: 4748.14 ms wall; 4262.93 ms model
**Model usage**: 14024 input + 1166 output = 15190 tokens; estimated cost `$0.007122`
**Trace**: `answers-q08-54882ab0d3` / `b9e6766f-c684-401c-8765-d2fb6a22413d`

## Q09

**Question**: A BGP session shows Disconnected. Which CMA views does the playbook use to find the disconnect reason and to verify the route table?

**Answer**

- To find the reason for the BGP session disconnection, use the Cato Management Application's Events page (Home > Events) and select the preset BGP peers disconnected to view disconnect error codes.
- To verify the route table and check for learned dynamic routes, use the Cato Management Application's routing table view (Monitoring > Routing Table) and filter by the site name.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-bgp-session-disconnected` â€” Showing BGP routes
- `xops-network-playbook-bgp-session-disconnected` â€” Clarify BGP Session Disconnection Reason
- `xops-network-playbook-bgp-session-disconnected` â€” Ensuring all prefixes received
- `xops-network-playbook-bgp-session-disconnected` â€” Step 1 - Verifying that the BGP Session is Disconnected
- `xops-network-playbook-bgp-session-disconnected` â€” Step 2 - Troubleshooting the BGP Disconnected Status

**Retrieval top results**
- 1. `xops-network-playbook-bgp-session-disconnected` â€” RRF `0.016666666666666666`
- 2. `xops-network-playbook-bgp-session-disconnected` â€” RRF `0.01639344262295082`
- 3. `xops-network-playbook-bgp-session-disconnected` â€” RRF `0.016129032258064516`
- 4. `xops-network-playbook-bgp-session-disconnected` â€” RRF `0.015873015873015872`
- 5. `xops-network-playbook-bgp-session-disconnected` â€” RRF `0.015625`

**Latency**: 5953.2 ms wall; 5493.83 ms model
**Model usage**: 11960 input + 1475 output = 13435 tokens; estimated cost `$0.007275`
**Trace**: `answers-q09-1a86061300` / `7c413259-4df6-49e6-a4a7-7099fd5c720b`

## Q10

**Question**: An IPsec IKEv2 site logs NO_PROPOSAL_CHOSEN. What does it mean and how do you find exactly which parameters are being proposed?

**Answer**

The NO_PROPOSAL_CHOSEN error in IPsec IKEv2 timeline logs occurs when there is a mismatch between the security parameters configured on the Cato Management Application and those on your peer firewall. To confirm exactly which parameters are being proposed, download the PCAP file and inspect the IKE_AUTH message containing the CHILD_SAproposal; within the Security Association payload, review the Transform Payload to see the Encryption, Integrity, PFS (DH group), and other attributes offered by the peer proposing the CHILD_SA.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-ipsec-phase2-failure` â€” No Proposal Chosen
- `xops-network-playbook-ipsec-phase2-failure` â€” Review Tunnel Timeline
- `troubleshooting-ipsec-connectivity` â€” Timeline Log Failure Connectivity Messages
- `cato-cloud-to-fortigate-via-ha-ipsec-tunnels` â€” IKEv2 Site â€“ Configuring Cato IPsec IKEv2 Responder-Only with FortiGate
- `configuring-sites-with-ipsec-connections` â€” Selecting the IPsec IKEv1 Connection Type

**Retrieval top results**
- 1. `xops-network-playbook-ipsec-phase2-failure` â€” RRF `0.016666666666666666`
- 2. `xops-network-playbook-ipsec-phase2-failure` â€” RRF `0.01639344262295082`
- 3. `troubleshooting-ipsec-connectivity` â€” RRF `0.016129032258064516`
- 4. `cato-cloud-to-fortigate-via-ha-ipsec-tunnels` â€” RRF `0.015873015873015872`
- 5. `configuring-sites-with-ipsec-connections` â€” RRF `0.015625`

**Latency**: 6020.05 ms wall; 5526.16 ms model
**Model usage**: 13856 input + 1755 output = 15611 tokens; estimated cost `$0.008544`
**Trace**: `answers-q10-3085e86251` / `0c329d8d-8b06-4076-8436-5f3b5c64f09e`

## Q11

**Question**: Why does a Cisco ASA return TS_UNACCEPTABLE to a Cato IPsec proposal, and how can it be fixed?

**Answer**

**What I found** â€” The Cisco ASA returns TS_UNACCEPTABLE during IPsec Phase 2 negotiation because Cato sends multiple traffic selectors (TS) in the same TS payload in accordance with RFC 7295, whereas Cisco ASAs only support a single TS in each child SA.

**Likely cause** â€” A mismatch in traffic selector handling where the Cisco ASA rejects multi-selector proposals sent by Cato.

**Recommended next steps** â€” Enable the advanced configuration option 'IKEv2 Send Single TS per payload' in the Cato Management Application under Site > Advanced Configuration.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-ipsec-phase2-failure` â€” TS UNACCEPTABLE
- `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check` â€” Issue
- `ipsec-site-connectivity-troubleshooting` â€” Resolving IPsec configuration mismatch
- `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check` â€” Solution
- `xops-network-playbook-ipsec-phase2-failure` â€” No Proposal Chosen

**Retrieval top results**
- 1. `xops-network-playbook-ipsec-phase2-failure` â€” RRF `0.016666666666666666`
- 2. `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check` â€” RRF `0.01639344262295082`
- 3. `ipsec-site-connectivity-troubleshooting` â€” RRF `0.016129032258064516`
- 4. `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check` â€” RRF `0.015873015873015872`
- 5. `xops-network-playbook-ipsec-phase2-failure` â€” RRF `0.015625`

**Latency**: 5139.52 ms wall; 4682.89 ms model
**Model usage**: 13728 input + 1380 output = 15108 tokens; estimated cost `$0.007568`
**Trace**: `answers-q11-3846573bfe` / `132b770e-93d5-453c-88e5-04fa2c105879`

## Q12

**Question**: Which IPsec encryption algorithms does Cato recommend for sites with 100 Mbps or more, and why?

**Answer**

For IPsec sites with a bandwidth of 100 Mbps or more, Cato recommends using only the AES 128 GCM-16 or AES 256 GCM-16 algorithms. GCM encryption is more efficient and scalable than CBC, enabling better performance and reliability for high-throughput encrypted traffic in the Cato Cloud.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `cato-cloud-thresholds-and-limits` â€” Supported Encryption Algorithms Based on IPsec Site Bandwidth
- `recommendations-for-ipsec-connections` â€” Selecting Specific Encryption Algorithms
- `configuring-ipsec-ikev2-sites` â€” Prerequisites
- `cato-cloud-thresholds-and-limits` â€” Throughput for IPsec and Cloud Interconnect Sites
- `configuring-sites-with-ipsec-connections` â€” Configuring the VPN Tunnels

**Retrieval top results**
- 1. `cato-cloud-thresholds-and-limits` â€” RRF `0.016666666666666666`
- 2. `recommendations-for-ipsec-connections` â€” RRF `0.01639344262295082`
- 3. `configuring-ipsec-ikev2-sites` â€” RRF `0.016129032258064516`
- 4. `cato-cloud-thresholds-and-limits` â€” RRF `0.015873015873015872`
- 5. `configuring-sites-with-ipsec-connections` â€” RRF `0.015625`

**Latency**: 4989.68 ms wall; 4504.52 ms model
**Model usage**: 12403 input + 1260 output = 13663 tokens; estimated cost `$0.006871`
**Trace**: `answers-q12-92d3cc2ba5` / `e4dd0350-e61c-4371-b8c2-87b7754b0f13`

## Q13

**Question**: Why does Cato recommend selecting 'Initiate connection by Cato' for IKEv2 sites?

**Answer**

Cato recommends selecting the 'Initiate connection by Cato' option for IKEv2 sites for the following reasons:

* **Faster Negotiation and Minimized Downtime:** Edge devices are often configured with long delays between reconnect attempts. When remote edge devices initiate the connection, the VPN negotiation process can take a significant amount of time. In contrast, when Cato initiates the connection, the negotiation happens much faster and minimizes downtime.
* **Gateway Configuration:** Remote VPN gateways may not be configured to initiate connections themselves.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `recommendations-for-ipsec-connections` â€” Use Cato as a Connection Initiator
- `configuring-sites-with-ipsec-connections` â€” Selecting the IPsec IKEv1 Connection Type
- `configuring-sites-with-ipsec-connections` â€” Configuring IKEv2 Settings
- `cato-ipsec-guide-ikev1-vs-ikev2` â€” Switching from IKEv1 to IKEv2 in the Cato Management Application
- `selecting-the-connection-type-for-a-site` â€” Which IPsec Connection Type Do I Use?

**Retrieval top results**
- 1. `recommendations-for-ipsec-connections` â€” RRF `0.016666666666666666`
- 2. `configuring-sites-with-ipsec-connections` â€” RRF `0.01639344262295082`
- 3. `configuring-sites-with-ipsec-connections` â€” RRF `0.016129032258064516`
- 4. `cato-ipsec-guide-ikev1-vs-ikev2` â€” RRF `0.015873015873015872`
- 5. `selecting-the-connection-type-for-a-site` â€” RRF `0.015625`

**Latency**: 5522.86 ms wall; 5046.45 ms model
**Model usage**: 12986 input + 1533 output = 14519 tokens; estimated cost `$0.007728`
**Trace**: `answers-q13-7577c54bd9` / `112323bd-f05f-40c9-949d-e41b897c1cda`

## Q14

**Question**: What is the maximum length of the IPsec pre-shared key, and what is lost when a site's Connection Type is changed from IKEv1 to IKEv2?

**Answer**

Here are the details regarding IPsec pre-shared keys and connection type changes:

* **Maximum PSK Length:** You may set the IPsec shared secret (PSK) up to 64 characters for both IKEv1 and IKEv2 sites.
* **Impact of Changing Connection Type:** When you change a site's Connection Type from IKEv1 to IKEv2 in the Cato Management Application, the site's Native Range and other configured networks are lost.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `cato-ipsec-guide-ikev1-vs-ikev2` â€” Similarities Between IKEv2 and IKEv1
- `cato-ipsec-guide-ikev1-vs-ikev2` â€” Switching from IKEv1 to IKEv2 in the Cato Management Application
- `recommendations-for-ipsec-connections` â€” Using IKEv1 or IKEv2
- `configuring-ipsec-ikev1-sites` â€” Configuring an IPsec IKEv1 Site
- `configuring-ipsec-ikev2-sites` â€” Known Limitations

**Retrieval top results**
- 1. `cato-ipsec-guide-ikev1-vs-ikev2` â€” RRF `0.016666666666666666`
- 2. `cato-ipsec-guide-ikev1-vs-ikev2` â€” RRF `0.01639344262295082`
- 3. `recommendations-for-ipsec-connections` â€” RRF `0.016129032258064516`
- 4. `configuring-ipsec-ikev1-sites` â€” RRF `0.015873015873015872`
- 5. `configuring-ipsec-ikev2-sites` â€” RRF `0.015625`

**Latency**: 5249.53 ms wall; 4759.39 ms model
**Model usage**: 13153 input + 1436 output = 14589 tokens; estimated cost `$0.007536`
**Trace**: `answers-q14-85a17bbafe` / `82d2d2ed-8a7c-41c5-9f66-2c72ea32fe38`

## Q15

**Question**: A tunnel to Azure comes up but fails at rekey. What Azure behaviour around PFS/DH groups explains this?

**Answer**

**What I found**
- Azure handles PFS differently depending on whether it is the initiator or responder for a Child SA (ESP SA). When acting as the initiator, Azure does not send a DH group by default, whereas when acting as the responder, Azure accepts a DH group from the peer.

**Likely cause**
- If a DH group is configured under the Auth Message Parameter in the Cato Management Application and Azure attempts to create an ESP SA using the CREATE_CHILD_SA exchange (acting as initiator), Cato responds with "No proposal chosen" and the SA fails to establish during rekeying.

**Recommended next steps**
- Set the DH group to **None** in the **Auth Message Parameter** section of the IKEv2 site configuration, OR configure a custom policy in Azure that specifies the same PFS group as the DH group configured in the Cato Management Application.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `recommendations-for-ipsec-connections` â€” Default IPsec Connectivity Settings for Cloud Providers
- `recommendations-for-ipsec-connections` â€” Selecting a Suitable Diffie-Helman Group
- `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” Creating Active-Active Tunnels between the Virtual Network Gateway and the Cato PoP
- `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” Overview
- `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” Creating a Single Tunnel between the Virtual Network Gateway and your PoP

**Retrieval top results**
- 1. `recommendations-for-ipsec-connections` â€” RRF `0.016666666666666666`
- 2. `recommendations-for-ipsec-connections` â€” RRF `0.01639344262295082`
- 3. `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” RRF `0.016129032258064516`
- 4. `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” RRF `0.015873015873015872`
- 5. `setting-up-a-cato-ipsec-tunnel-to-your-azure-virtual-network-gateway` â€” RRF `0.015625`

**Latency**: 5930.74 ms wall; 5469.38 ms model
**Model usage**: 14568 input + 1750 output = 16318 tokens; estimated cost `$0.008745`
**Trace**: `answers-q15-67581bea59` / `ecb61f3d-7785-4ea5-a0eb-8311e70a5ef3`

## Q16

**Question**: What are the requirements for enabling IP Overlapping between sites, and what is the default Cato system range?

**Answer**

The requirements for enabling IP Overlapping and the default Cato system range are:

* **Requirements for IP Overlapping:**
  - The account must NOT use Static Range Translation.
  - One range must be smaller and fully contained within the other range.
  - All Sockets in the account must be version 6.1 or higher.
  - Each site must have a unique IP address for its Native Range (no duplicate Native Range IPs between different sites).
  - The IP range for remote access users or the Cato system range cannot be contained within an overlapping range.

* **Default Cato System Range:**
  - The default Cato system range is 10.254.254.0/24.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `configuring-your-account-to-support-ip-overlapping` â€” Requirements for IP Overlapping
- `configuring-your-account-to-support-ip-overlapping` â€” Overview of IP Overlapping and the Cato Cloud
- `troubleshooting-scenarios-for-issues-with-the-cato-client` â€” Cato Client IP Range Conflicts with Local Network
- `working-with-the-cato-system-range` â€” Reserved IPs in The System Range
- `configuring-network-ranges-for-a-site` â€” Creating a Network Range for a Local Network

**Retrieval top results**
- 1. `configuring-your-account-to-support-ip-overlapping` â€” RRF `0.016666666666666666`
- 2. `configuring-your-account-to-support-ip-overlapping` â€” RRF `0.01639344262295082`
- 3. `troubleshooting-scenarios-for-issues-with-the-cato-client` â€” RRF `0.016129032258064516`
- 4. `working-with-the-cato-system-range` â€” RRF `0.015873015873015872`
- 5. `configuring-network-ranges-for-a-site` â€” RRF `0.015625`

**Latency**: 5261.98 ms wall; 4802.73 ms model
**Model usage**: 12991 input + 1359 output = 14350 tokens; estimated cost `$0.007295`
**Trace**: `answers-q16-3a7fddbe18` / `db686799-1f5b-411e-94ce-5af9dbe671f2`

## Q17

**Question**: Which alternate UDP port can DTLS tunnels use, when is it recommended, and what are the version prerequisites?

**Answer**

Here are the details regarding alternate DTLS UDP ports for Cato Sockets and Clients:

* **Alternate UDP Port:** Cato lets you configure UDP port 1337 as a preferred DTLS port for Socket and Client traffic to improve connectivity in locations with restrictive network controls or packet loss.
* **Recommendation Criteria:** Cato recommends configuring this alternate UDP port as a best practice for accounts with Socket sites and Client users located in China.
* **Version Prerequisites:** The version prerequisites are Socket v26 and higher for Socket sites, and Windows Client v6.4 and higher for Client traffic.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” Overview
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” Prerequisites
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic`
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” Configuring the Alternate DTLS UDP Port
- `cato-socket-connection-prerequisites-and-known-limitations` â€” Article Changelog

**Retrieval top results**
- 1. `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” RRF `0.016666666666666666`
- 2. `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” RRF `0.01639344262295082`
- 3. `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” RRF `0.016129032258064516`
- 4. `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` â€” RRF `0.015873015873015872`
- 5. `cato-socket-connection-prerequisites-and-known-limitations` â€” RRF `0.015625`

**Latency**: 5512.63 ms wall; 5051.15 ms model
**Model usage**: 12330 input + 1601 output = 13931 tokens; estimated cost `$0.007702`
**Trace**: `answers-q17-065873ffa7` / `424b739a-f54a-402a-9022-3c78bdb18f83`

## Q18

**Question**: Why might throughput drop for a Socket placed behind a third-party firewall, and what is the recommended fix?

**Answer**

**What I found**
- A third-party firewall placed in front of a Cato Socket often has UDP Flooding protection enabled by default.
- This protection can limit traffic sent over Cato DTLS tunnels passing through the firewall.

**Likely cause**
- The third-party firewall's UDP Flooding protection throttles or drops UDP packets associated with the Cato DTLS tunnel, resulting in reduced throughput.

**Recommended next steps**
- Disable the UDP Flooding protection in your third-party firewall.
- Run a speed test to compare the impact of this protection on your network throughput.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `performance-troubleshooting-socket-behind-a-third-party-firewall` â€” Challenge
- `performance-troubleshooting-socket-behind-a-third-party-firewall` â€” Solution
- `performance-issues-for-socket-sites-troubleshooting` â€” Socket Resources Limitations
- `troubleshooting-socket-site-packet-loss` â€” **2. Cato discarded**
- `performance-issues-for-socket-sites-troubleshooting` â€” Troubleshooting the Issue

**Retrieval top results**
- 1. `performance-troubleshooting-socket-behind-a-third-party-firewall` â€” RRF `0.016666666666666666`
- 2. `performance-troubleshooting-socket-behind-a-third-party-firewall` â€” RRF `0.01639344262295082`
- 3. `performance-issues-for-socket-sites-troubleshooting` â€” RRF `0.016129032258064516`
- 4. `troubleshooting-socket-site-packet-loss` â€” RRF `0.015873015873015872`
- 5. `performance-issues-for-socket-sites-troubleshooting` â€” RRF `0.015625`

**Latency**: 4943.76 ms wall; 4477.51 ms model
**Model usage**: 12517 input + 1250 output = 13767 tokens; estimated cost `$0.006880`
**Trace**: `answers-q18-e85de00e46` / `4f7dba7d-d919-4312-8e33-ce3c9dfdfea1`

## Q19

**Question**: How does the secondary Socket decide to take over in a Socket HA pair, and what does it do right after taking over?

**Answer**

In a Cato Socket HA pair, the secondary (Standby) Socket continuously monitors the primary (Master) Socket by listening for periodic keepalive messages sent over the designated interface.

* **Failover Decision:** The secondary Socket decides to take over and changes its HA state to Master after three seconds of missed HA keepalive messages from the primary Socket.
* **Immediate Actions After Takeover:**
  * The secondary Socket begins handling site traffic, and the Cato Cloud transfers traffic flows to the WAN links on the secondary Socket.
  * The secondary Socket sends a Gratuitous ARP (GARP) message to the LAN networks to speed up Layer 2 convergence.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `what-is-socket-ha` â€” Understanding Socket High Availability and Failover
- `what-is-socket-ha` â€” Sample Socket HA Failover
- `what-is-socket-ha` â€” Understanding Socket High Availability and Failover
- `understanding-cato-s-managed-socket-upgrade-service` â€” Socket HA Upgrade Process
- `what-is-socket-ha` â€” Failover due to Keepalive Failure

**Retrieval top results**
- 1. `what-is-socket-ha` â€” RRF `0.016666666666666666`
- 2. `what-is-socket-ha` â€” RRF `0.01639344262295082`
- 3. `what-is-socket-ha` â€” RRF `0.016129032258064516`
- 4. `understanding-cato-s-managed-socket-upgrade-service` â€” RRF `0.015873015873015872`
- 5. `what-is-socket-ha` â€” RRF `0.015625`

**Latency**: 6756.53 ms wall; 6273.67 ms model
**Model usage**: 13799 input + 2236 output = 16035 tokens; estimated cost `$0.009730`
**Trace**: `answers-q19-4d7c9a421b` / `1289c9bc-1e48-4070-b2a2-c71ba61fa698`

## Q20

**Question**: What is an HA split-brain condition, how do you recognise it in CMA, and which Socket carries traffic while it lasts?

**Answer**

Here are the details regarding the HA split-brain condition, how to recognize it in CMA, and traffic behavior:

* **What an HA split-brain condition is:** A split-brain condition occurs when both Sockets have the Master role at the same time, typically caused by a LAN connectivity problem between the Sockets that prevents HA keepalive messages from reaching the secondary Socket.
* **How to recognize it in CMA:** In the Cato Management Application under **Network > Sites > [Site] > Site Configuration > Socket**, you can identify a split-brain condition by the following indicators:
  - Both the primary and secondary Sockets display the status **Master**.
  - The **Keepalive** condition shows as **Failed**.
  - The overall HA **Status** displays as **NOT READY**.
* **Which Socket carries traffic while it lasts:** Only the **secondary Socket** handles the traffic for the site during a split-brain condition:
  - **Downstream traffic (PoP to site):** The PoP detects that the secondary Socket is now the Master and sets the preferred metric for the secondary Socket tunnels.
  - **Upstream traffic (site to PoP):** The secondary Socket sends a GARP message to the LAN to update ARP and MAC tables, routing upstream traffic exclusively to itself.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `what-is-socket-ha` â€” Socket HA and Split-Brain Condition
- `what-is-socket-ha` â€” Dedicated Port for the HA Keepalive Traffic
- `using-sockets-in-an-ha-deployment` â€” Showing the High Availability Information and Status
- `configuring-ha-for-azure-vsockets` â€” Showing the High Availability Information and Status
- `what-is-socket-ha` â€” Sample Socket HA Failover

**Retrieval top results**
- 1. `what-is-socket-ha` â€” RRF `0.016666666666666666`
- 2. `what-is-socket-ha` â€” RRF `0.01639344262295082`
- 3. `using-sockets-in-an-ha-deployment` â€” RRF `0.016129032258064516`
- 4. `configuring-ha-for-azure-vsockets` â€” RRF `0.015873015873015872`
- 5. `what-is-socket-ha` â€” RRF `0.015625`

**Latency**: 6262.01 ms wall; 5795.74 ms model
**Model usage**: 12889 input + 1857 output = 14746 tokens; estimated cost `$0.008509`
**Trace**: `answers-q20-e6214456c9` / `f514596c-de93-4073-8010-a6d6fff3caf4`

## Q21

**Question**: Can an X1600 and an X1600 LTE Socket form an HA pair? What about X1500 and X1500B?

**Answer**

Here are the answers regarding Cato Socket High Availability (HA) pair compatibility:

* **X1600 and X1600 LTE Sockets:** No, an X1600 and an X1600 LTE Socket cannot form an HA pair. Socket HA sites require two Sockets with the exact same Socket type, and different Socket types are not supported together.
* **X1500 and X1500B Sockets:** Yes, any two Socket X1500 A, B, or C models can be used together in the same HA site.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `what-is-socket-ha` â€” Socket High Availability and Different Socket Models
- `x1600-socket-wifi-faq`
- `faq-x1700-socket-hardware-update-x1700b`
- `what-is-socket-ha`
- `cato-socket-connection-prerequisites-and-known-limitations` â€” Socket X1600 and Socket X1600 LTE

**Retrieval top results**
- 1. `what-is-socket-ha` â€” RRF `0.016666666666666666`
- 2. `x1600-socket-wifi-faq` â€” RRF `0.01639344262295082`
- 3. `faq-x1700-socket-hardware-update-x1700b` â€” RRF `0.016129032258064516`
- 4. `what-is-socket-ha` â€” RRF `0.015873015873015872`
- 5. `cato-socket-connection-prerequisites-and-known-limitations` â€” RRF `0.015625`

**Latency**: 5283.08 ms wall; 4812.13 ms model
**Model usage**: 13725 input + 1376 output = 15101 tokens; estimated cost `$0.007557`
**Trace**: `answers-q21-f20eb8c938` / `933af76a-084b-4d48-a512-92ed9fcb2f70`

## Q22

**Question**: What are the prerequisites for triggering a manual HA failover from CMA, and what status is expected about two minutes later?

**Answer**

Before triggering a manual high availability (HA) failover from the CMA, ensure that both Sockets are running Socket version 24 or higher and that the HA state is Ready in the CMA. Approximately 120 seconds after triggering the failover, the CMA displays the status Not Ready (In HA Failover), and both Sockets will appear as Master, indicating the Secondary Socket has taken ownership.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `manually-activate-socket-ha-failover` â€” Overview
- `manually-activate-socket-ha-failover` â€” How Manual Failover Works
- `manually-activate-socket-ha-failover` â€” Prerequisites
- `product-updates-november-10-2025` â€” New Features & Enhancements
- `configuring-ipsec-ikev2-sites` â€” IPsec Sites with Multiple Active Tunnels

**Retrieval top results**
- 1. `manually-activate-socket-ha-failover` â€” RRF `0.016666666666666666`
- 2. `manually-activate-socket-ha-failover` â€” RRF `0.01639344262295082`
- 3. `manually-activate-socket-ha-failover` â€” RRF `0.016129032258064516`
- 4. `product-updates-november-10-2025` â€” RRF `0.015873015873015872`
- 5. `configuring-ipsec-ikev2-sites` â€” RRF `0.015625`

**Latency**: 5000.98 ms wall; 4505.52 ms model
**Model usage**: 11831 input + 1293 output = 13124 tokens; estimated cost `$0.006782`
**Trace**: `answers-q22-09aece7747` / `7e6e7213-aa20-4fe3-981d-d49e7bb6bdb6`

## Q23

**Question**: Which conditions generate an 'HA Not Ready' connectivity event, and when is 'HA Ready' generated afterwards?

**Answer**

**What I found** -- Retrieved public KB documentation regarding connectivity event triggers for Cato Socket High Availability (HA).

**Likely cause** -- These events track role and connectivity synchronization states across an HA Socket pair.

**Recommended next steps** -- Review the specific event generation conditions below:
- **HA Not Ready**: Generated when there is a failover in an HA configuration where the original secondary Socket reports as primary and the original primary Socket is disconnected, or when both Sockets in an HA configuration report as the primary Socket for 30 seconds.
- **HA Ready**: Generated when one Socket in an HA configuration reports as the primary Socket, and the other reports as secondary, for 30 seconds following an HA Not Ready event.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-ha-status-is-not-ready` â€” Overview
- `socket-ha-status-troubleshooting` â€” Possible Causes
- `xops-network-playbook-ha-status-is-not-ready` â€” Step 1 - Verifying that HA Status is Not Ready
- `xops-network-playbook-ha-status-is-not-ready` â€” Raising cases to Cato Support
- `monitoring-your-site-with-connectivity-events` â€” Overview of Connectivity Event Types

**Retrieval top results**
- 1. `xops-network-playbook-ha-status-is-not-ready` â€” RRF `0.016666666666666666`
- 2. `socket-ha-status-troubleshooting` â€” RRF `0.01639344262295082`
- 3. `xops-network-playbook-ha-status-is-not-ready` â€” RRF `0.016129032258064516`
- 4. `xops-network-playbook-ha-status-is-not-ready` â€” RRF `0.015873015873015872`
- 5. `monitoring-your-site-with-connectivity-events` â€” RRF `0.015625`

**Latency**: 5377.02 ms wall; 4893.17 ms model
**Model usage**: 12425 input + 1307 output = 13732 tokens; estimated cost `$0.006995`
**Trace**: `answers-q23-3584240e78` / `db1d6894-373e-45b8-a4bd-1ed0fc734a40`

## Q24

**Question**: After how long is a 'Disconnected' connectivity event generated for an active link, and after how long is 'Connected' generated?

**Answer**

For an active link (precedence 1) connected to a Cato PoP, the connectivity event thresholds are:

* **Disconnected event:** Generated if the tunnel to the PoP is disconnected for more than 2.5 minutes.
* **Connected event:** Generated after a tunnel is connected to the PoP for 30 seconds.

*(Note: If the tunnel is disconnected for less than 2.5 minutes and then reconnects, a single Reconnected event is generated instead of separate Disconnected and Connected events.)*

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `understanding-socket-connectivity-event-message-fields` â€” Overview
- `monitoring-your-site-with-connectivity-events` â€” Overview of Connectivity Event Types
- `working-with-link-health-rules` â€” Configuring a Connectivity Health Rule
- `reviewing-site-operations-stories` â€” Site Operations Story Indications
- `monitoring-your-site-with-connectivity-events` â€” Overview of Connectivity Event Types

**Retrieval top results**
- 1. `understanding-socket-connectivity-event-message-fields` â€” RRF `0.016666666666666666`
- 2. `monitoring-your-site-with-connectivity-events` â€” RRF `0.01639344262295082`
- 3. `working-with-link-health-rules` â€” RRF `0.016129032258064516`
- 4. `reviewing-site-operations-stories` â€” RRF `0.015873015873015872`
- 5. `monitoring-your-site-with-connectivity-events` â€” RRF `0.015625`

**Latency**: 5060.52 ms wall; 4598.93 ms model
**Model usage**: 13665 input + 1276 output = 14941 tokens; estimated cost `$0.007289`
**Trace**: `answers-q24-d7522f22a3` / `3ddcfc77-3223-4359-bf83-a8622f9da9e5`

## Q25

**Question**: When all active links have unacceptable SLA, how does the Socket evaluate moving to another PoP, and how long does the evaluation take?

**Answer**

**What I found** - The Cato Socket uses real-time SLA metrics (such as packet loss, latency, and jitter) measured inside the DTLS tunnel between the Socket and the PoP to evaluate connection quality, validated jointly by the Socket and PoP backbone telemetry.

**Likely cause** - When all active WAN links experience an unacceptable SLA that cannot be resolved locally (such as by activating secondary/backup links), the Socket initiates a sequence to evaluate and connect to an alternative PoP.

**Recommended next steps** -
- Review the site's Connection SLA settings in the Cato Management Application under **Network** > **Site** > **Site Configuration** > **Connection SLA** to ensure thresholds are appropriate for your underlay.
- Use Network Analytics and the Events page (filtering for site reconnection events) to monitor whether the Socket is triggering re-optimizations to different PoPs due to SLA threshold breaches.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `understanding-acceptable-and-unacceptable-sla-for-sites` â€” Overview
- `cato-socket-link-sla-architecture` â€” Active/Passive Link Evaluation with Smart SLA
- `cato-socket-link-sla-architecture` â€” Behavior by Site Deployment Type
- `cato-socket-link-sla-architecture` â€” Active/Active Site Behavior
- `configuring-the-connection-sla-settings-for-active-passive-socket-sites` â€” Overview
- `configuring-the-connection-sla-settings-for-active-passive-socket-sites` â€” Using Cato Smart SLA
- `understanding-acceptable-and-unacceptable-sla-for-sites` â€” Example of Connecting to a Different PoP for Unacceptable Connectivity SLA
- `understanding-acceptable-and-unacceptable-sla-for-sites` â€” Reconnecting to the Original PoP
- `socket-site-tunnel-connectivity-troubleshooting` â€” Troubleshoot Unexpected PoP Selection
- `cato-socket-link-sla-architecture` â€” Socket and PoP Harmony
- `socket-site-tunnel-connectivity-troubleshooting` â€” Troubleshoot Unexpected PoP Selection

**Retrieval top results**
- 1. `understanding-acceptable-and-unacceptable-sla-for-sites` â€” RRF `0.016666666666666666`
- 2. `cato-socket-link-sla-architecture` â€” RRF `0.01639344262295082`
- 3. `cato-socket-link-sla-architecture` â€” RRF `0.016129032258064516`
- 4. `cato-socket-link-sla-architecture` â€” RRF `0.015873015873015872`
- 5. `configuring-the-connection-sla-settings-for-active-passive-socket-sites` â€” RRF `0.015625`

**Latency**: 9062.1 ms wall; 8067.04 ms model
**Model usage**: 28258 input + 2016 output = 30274 tokens; estimated cost `$0.013517`
**Trace**: `answers-q25-e612cfed75` / `6a424c9a-0b15-45c8-aca4-9f4fbad9e5a6`

## Q26

**Question**: What does Last Mile Monitoring probe by default, how many probes can a rule carry, and what is the default probe interval?

**Answer**

Here are the details regarding Last Mile Monitoring default probes, rule limits, and intervals:

* **Default Probes:** You have predefined probes to several destinations by default, with some located in China and others globally.
* **Probes per Rule:** You can assign up to 5 probes for each rule (no more than 5 probes).
* **Default Probe Interval:** The default interval for sending probes is 60 seconds.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `last-mile-monitoring-probes-and-connectivity` â€” Probes
- `last-mile-monitoring-probes-and-connectivity` â€” Define a Probe
- `last-mile-monitoring-probes-and-connectivity` â€” Configuring the Last Mile Monitoring Probe Policy
- `last-mile-monitoring-probes-and-connectivity` â€” Enabling the Last Mile Monitoring Probes Policy
- `last-mile-monitoring-probes-and-connectivity` â€” Configure a Last Mile Monitoring Policy Rule

**Retrieval top results**
- 1. `last-mile-monitoring-probes-and-connectivity` â€” RRF `0.016666666666666666`
- 2. `last-mile-monitoring-probes-and-connectivity` â€” RRF `0.01639344262295082`
- 3. `last-mile-monitoring-probes-and-connectivity` â€” RRF `0.016129032258064516`
- 4. `last-mile-monitoring-probes-and-connectivity` â€” RRF `0.015873015873015872`
- 5. `last-mile-monitoring-probes-and-connectivity` â€” RRF `0.015625`

**Latency**: 5511.63 ms wall; 5007.2 ms model
**Model usage**: 12742 input + 1610 output = 14352 tokens; estimated cost `$0.007848`
**Trace**: `answers-q26-58bb716f75` / `558654a1-1977-4b74-8c5b-7cdb8a03ff85`

## Q27

**Question**: Which KPIs can a Link Quality rule monitor, and what should you export from a Link Quality SLA story to raise a case with the ISP?

**Answer**

Here are the details regarding Link Quality rule KPIs and story data exports:

* **Monitored KPIs:** Each Link Quality rule can monitor one or more of the following thresholds: Packet Loss, Jitter, Latency, and Congestion.
* **ISP Case Exports:** For Site Operations stories with the **Link quality SLA** indication, you can export **Traceroute and ICMP test results** via the story drill-down page (using the **Actions** menu and selecting **Export data to ISP template**) to share diagnostic data with third parties such as your ISP.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-link-quality-sla` â€” Overview
- `xops-network-playbook-link-quality-sla` â€” Step 1 - Verifying the Link Quality Is Impacted
- `xops-network-playbook-link-quality-sla` â€” Reviewing Site Network Analytics
- `retrieving-diagnostic-data-with-site-operations-story-actions` â€” Retrieving and Exporting Traceroute and ICMP Results
- `understanding-the-azure-protection-mechanism-related-to-azure-sites` â€” What should customers do if they experience similar issues?

**Retrieval top results**
- 1. `xops-network-playbook-link-quality-sla` â€” RRF `0.016666666666666666`
- 2. `xops-network-playbook-link-quality-sla` â€” RRF `0.01639344262295082`
- 3. `xops-network-playbook-link-quality-sla` â€” RRF `0.016129032258064516`
- 4. `retrieving-diagnostic-data-with-site-operations-story-actions` â€” RRF `0.015873015873015872`
- 5. `understanding-the-azure-protection-mechanism-related-to-azure-sites` â€” RRF `0.015625`

**Latency**: 5084.19 ms wall; 4592.31 ms model
**Model usage**: 13178 input + 1267 output = 14445 tokens; estimated cost `$0.007121`
**Trace**: `answers-q27-846023fefe` / `49711355-7554-415d-a5a5-44990e038bf3`

## Q28

**Question**: After a Socket upgrade the site is down and events show 'No open tunnel after grace time'. How long is the grace period, and what must be done before rebooting the Socket?

**Answer**

To investigate safely, I need one more detail: which site is affected? Available sites: Austin Office (S-1007-01), Lyon Office (S-1007-02). Please choose the site by name or ID; Iâ€™ll keep the current issue context and then check its verified telemetry.

**Action**: `needs_info`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `socket-upgrade-failure-troubleshooting` â€” Tunnel Fails to Establish after an Upgrade
- `socket-upgrade-failure-troubleshooting` â€” Tunnel is Established After an Upgrade Failure
- `xops-network-playbook-socket-offline-after-upgrade` â€” Step 1 - verify that the Site is Disconnected
- `configuring-the-socket-upgrade-maintenance-window` â€” Configuring the Maintenance Window for the Account
- `manually-upgrading-a-socket` â€” Manually Rolling Back a Socket Upgrade
- `socket-upgrade-failure-troubleshooting` â€” Resolving Inaccessible Socket after an Upgrade
- `xops-network-playbook-socket-offline-after-upgrade` â€” Step 3 - Resolving Socket Inaccessible after an upgrade
- `socket-upgrade-failure-troubleshooting` â€” Resolving Inaccessible Socket after an Upgrade
- `socket-upgrade-failure-troubleshooting` â€” Symptoms
- `socket-upgrade-failure-troubleshooting` â€” Initial Upgrade Failure

**Retrieval top results**
- 1. `socket-upgrade-failure-troubleshooting` â€” RRF `0.016666666666666666`
- 2. `socket-upgrade-failure-troubleshooting` â€” RRF `0.01639344262295082`
- 3. `xops-network-playbook-socket-offline-after-upgrade` â€” RRF `0.016129032258064516`
- 4. `configuring-the-socket-upgrade-maintenance-window` â€” RRF `0.015873015873015872`
- 5. `manually-upgrading-a-socket` â€” RRF `0.015625`

**Latency**: 6331.66 ms wall; 5396.59 ms model
**Model usage**: 18227 input + 1295 output = 19522 tokens; estimated cost `$0.008706`
**Trace**: `answers-q28-5656017d2d` / `276335a0-c707-4342-945f-014ffd4bc3a9`

## Q29

**Question**: What connectivity requirement about upstream TLS inspection applies to Socket upgrades, and which ports must be connected for a gradual upgrade on an X1700?

**Answer**

Here are the connectivity and port requirements for Socket upgrades:

* **Upstream TLS Inspection Requirement:** HTTPS traffic originating from the Socket's WAN IP address must be excluded from SSL/TLS inspection performed by any upstream device. If an upstream device performs TLS inspection on this traffic, the upgrade process will fail. Note that a site configuration where a Socket is located directly behind another Socket is not supported.
* **Gradual/Scheduled Upgrade Port Requirements for X1700:** For gradual or scheduled upgrades on an X1700 Socket, either **Port 1** or **Port 9** (if available with the network card add-on) must be connected to the Cato Cloud.

Traffic matching a TLS Inspection bypass is excluded from Anti-Malware scanning, so keep the exception narrowly scoped and verify that unrelated traffic remains inspected.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `connectivity-requirements-for-socket-upgrades` â€” Connectivity Requirements
- `product-update-december-26th-2022` â€” New Features & Enhancements
- `understanding-packet-flow-with-cato-space-architecture` â€” TLS Inspection
- `explaining-the-cato-tcp-acceleration-and-best-practices` â€” TCP Proxy and TLS Inspection
- `best-practices-for-tls-inspection` â€” Enabling TLS Inspection to Improve Security
- `connectivity-requirements-for-socket-upgrades` â€” Socket Port Requirements
- `exchanging-socket-ports` â€” Socket Ports Destinations for the X1700 Socket
- `socket-x1700-deployment-guide` â€” X1700 Socket Network Card Add-On
- `connectivity-requirements-for-socket-upgrades`
- `socket-x1700-deployment-guide` â€” Connecting the X1700 Socket to the Cato Cloud
- `testing-tls-inspection-in-the-cato-cloud` â€” Bypassing Traffic from TLS Inspection
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Environment
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Scenario 3: Firewall rules with Block or Prompt actions
- `configuring-tls-inspection-policy-for-the-account` â€” Adding Rules to Customize the TLS Inspection Policy
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Understanding the Behavior

**Retrieval top results**
- 1. `connectivity-requirements-for-socket-upgrades` â€” RRF `0.016666666666666666`
- 2. `product-update-december-26th-2022` â€” RRF `0.01639344262295082`
- 3. `understanding-packet-flow-with-cato-space-architecture` â€” RRF `0.016129032258064516`
- 4. `explaining-the-cato-tcp-acceleration-and-best-practices` â€” RRF `0.015873015873015872`
- 5. `best-practices-for-tls-inspection` â€” RRF `0.015625`

**Latency**: 8582.68 ms wall; 7633.58 ms model
**Model usage**: 30233 input + 2164 output = 32397 tokens; estimated cost `$0.014480`
**Trace**: `answers-q29-041418b8e4` / `6bfcfb5a-7f34-467b-9d5a-f4a9be313781`

## Q30

**Question**: A pinned banking app breaks with TLS inspection on. What does Cato recommend, and which operating systems are bypassed from TLS inspection automatically?

**Answer**

- Cato recommends configuring specific TLS Inspection policy rules to bypass certificate-pinned applications (such as banking apps) that reject Cato-issued certificates due to hardcoded certificate validation or custom trust stores.
- By default, TLS Inspection is automatically bypassed for Android (due to certificate pinning issues), Linux, and unknown operating systems.

Traffic matching a TLS Inspection bypass is excluded from Anti-Malware scanning, so keep the exception narrowly scoped and verify that unrelated traffic remains inspected.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `using-the-tls-inspection-configuration-wizard` â€” Understanding the Recommended Rules
- `configuring-tls-inspection-policy-for-the-account` â€” Overview of the Cato TLS Inspection Policy
- `configuring-tls-inspection-policy-for-the-account` â€” Cato Default Bypass Rules for Applications
- `best-practices-for-tls-inspection` â€” Enabling TLS Inspection
- `fixing-tls-inspection-issues-for-claude-code` â€” Issue

**Retrieval top results**
- 1. `using-the-tls-inspection-configuration-wizard` â€” RRF `0.016666666666666666`
- 2. `configuring-tls-inspection-policy-for-the-account` â€” RRF `0.01639344262295082`
- 3. `configuring-tls-inspection-policy-for-the-account` â€” RRF `0.016129032258064516`
- 4. `best-practices-for-tls-inspection` â€” RRF `0.015873015873015872`
- 5. `fixing-tls-inspection-issues-for-claude-code` â€” RRF `0.015625`

**Latency**: 6084.75 ms wall; 5585.62 ms model
**Model usage**: 12831 input + 1271 output = 14102 tokens; estimated cost `$0.007027`
**Trace**: `answers-q30-2e7a2ed9c7` / `3d00959f-f72d-4bcc-a2d3-fc34267d640c`

## Q31

**Question**: Users see certificate warnings when opening blocked HTTPS sites even though TLS inspection is disabled. Why, and what fixes it?

**Answer**

**What I found** - When HTTPS traffic matches a Firewall rule with a **Prompt** or **Block** action, Cato acts as a man-in-the-middle to serve the block/prompt page even if tenant TLS Inspection is disabled. This internal system-level interception is required because HTTPS traffic is encrypted and cannot generate a standard HTTP block page directly, causing events to reflect TLS inspection.

**Likely cause** - Users see browser certificate warnings (such as *â€œconnection not secureâ€*) because the Cato root certificate is not installed or trusted on the client endpoints or browsers when the PoP injects the block page.

**Recommended next steps** - Install the Cato Root Certificate on all user computers and browsers using GPO/MDM so that the block pages are trusted without warnings.

Traffic matching a TLS Inspection bypass is excluded from Anti-Malware scanning, so keep the exception narrowly scoped and verify that unrelated traffic remains inspected.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `tls-inspection-troubleshooting` â€” Troubleshooting Browser Certificate Warning
- `accessing-an-untrusted-website-is-blocked-even-though-tls-inspection-is-disabled` â€” Troubleshooting
- `certificate-warnings-with-blocked-https-websites`
- `testing-tls-inspection-in-the-cato-cloud` â€” Overview of Enabling and Deploying TLS Inspection
- `testing-tls-inspection-in-the-cato-cloud` â€” Bypassing Traffic from TLS Inspection
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Environment
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Scenario 3: Firewall rules with Block or Prompt actions
- `configuring-tls-inspection-policy-for-the-account` â€” Adding Rules to Customize the TLS Inspection Policy
- `tlsi-tls-inspection-traffic-inspected-despite-being-disabled-bypassed` â€” Understanding the Behavior

**Retrieval top results**
- 1. `tls-inspection-troubleshooting` â€” RRF `0.016666666666666666`
- 2. `accessing-an-untrusted-website-is-blocked-even-though-tls-inspection-is-disabled` â€” RRF `0.01639344262295082`
- 3. `certificate-warnings-with-blocked-https-websites` â€” RRF `0.016129032258064516`
- 4. `testing-tls-inspection-in-the-cato-cloud` â€” RRF `0.015873015873015872`
- 5. `testing-tls-inspection-in-the-cato-cloud` â€” RRF `0.015625`

**Latency**: 8828.76 ms wall; 8064.48 ms model
**Model usage**: 22750 input + 2692 output = 25442 tokens; estimated cost `$0.013555`
**Trace**: `answers-q31-15f9fc2e87` / `8a81b4b0-be05-4382-a4e2-01f877ede18d`

## Q32

**Question**: How do IPS allowlist rules differ from firewall rules in matching, and how can a rule be created directly from a block event?

**Answer**

**What I found**
- All matching IPS allowlist rules are applied to traffic, whereas the ordered firewall rulebase stops and applies only the first matching rule.
- If a connection matches multiple IPS allowlist rules, each matching rule generates a separate event.
- You can create an IPS allowlist rule directly from an event in Event Discovery by clicking the signature ID link.

**Likely cause**
- The difference in rule evaluation stems from the architectural design where the IPS allowlist rulebase evaluates all rules to allowlist signatures across matching criteria, while standard firewall rulebases evaluate sequentially top-to-down for the first match.

**Recommended next steps**
- Navigate to **Home > Events** and select the **IPS** preset from the drop-down menu.
- Locate and expand the event for the blocked traffic.
- Click the link for the **signature id** to open the **New Allow List** panel, review the pre-populated settings, and click **Save** to add it to the IPS allowlist rulebase under **Security > IPS**.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `allowlisting-ips-signatures` â€” Working with the IPS Allowlist Rulebase
- `allowlisting-ips-signatures` â€” Creating an IPS Allowlist Rule from a Block Event
- `recommendations-for-internet-and-wan-firewall-policies` â€” Recommended Rules for an Allowlist Internet Firewall
- `recommendations-for-internet-and-wan-firewall-policies` â€” Planning the Firewall Security Policy
- `allowlisting-ips-signatures` â€” Overview of IPS Allowlisting

**Retrieval top results**
- 1. `allowlisting-ips-signatures` â€” RRF `0.016666666666666666`
- 2. `allowlisting-ips-signatures` â€” RRF `0.01639344262295082`
- 3. `recommendations-for-internet-and-wan-firewall-policies` â€” RRF `0.016129032258064516`
- 4. `recommendations-for-internet-and-wan-firewall-policies` â€” RRF `0.015873015873015872`
- 5. `allowlisting-ips-signatures` â€” RRF `0.015625`

**Latency**: 5951.75 ms wall; 5409.21 ms model
**Model usage**: 13016 input + 1679 output = 14695 tokens; estimated cost `$0.008102`
**Trace**: `answers-q32-e01b607ddc` / `e710dbe8-c90e-4d61-9a12-1bcb35c46628`

## Q33

**Question**: How many egress public IPs are included in an account's default license, and what does Cato recommend for VoIP egress rules?

**Answer**

By default, Cato accounts include three Cato-allocated public IPs (subject to change without notification). For VoIP egress rules, Cato recommends the following best practices: configure only ONE egress IP address in the network rule, and enable the Preferred IP for SIP Traffic advanced setting (under Resources > Advanced Configuration) so that VoIP and SIP traffic always use the same egress IP address.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `working-with-cato-license-types` â€” Understanding the IPs Section
- `network-rule-evaluation-troubleshooting` â€” Troubleshooting Incorrect Public Source IP
- `how-to-configure-a-network-rule-to-egress-traffic` â€” Allocating IPs for your Account
- `how-to-configure-a-network-rule-to-egress-traffic` â€” Multiple Egress IPs
- `what-are-the-cato-bandwidth-management-profiles` â€” Overview of Policy-Based Routing (PBR)
- `how-to-integrate-ringcentral-with-cato-networks` â€” Enable Preferred IP for SIP Traffic
- `how-to-integrate-ringcentral-with-cato-networks` â€” Configuring a Network Rule
- `part-3-the-socket-traffic-prioritization-and-qos` â€” Managing Bandwidth with Cato QoS
- `network-rule-evaluation-troubleshooting` â€” Egress PoP Selection Change
- `how-to-integrate-ringcentral-with-cato-networks` â€” Configuring Bandwidth (BW) Management
- `network-rule-evaluation-troubleshooting` â€” Troubleshooting Incorrect Public Source IP
- `how-to-configure-a-network-rule-to-egress-traffic` â€” Using Egress IPs for VoIP Traffic
- `voip-troubleshooting` â€” Resolving Discovered Issues
- `working-with-advanced-configuration-for-the-account` â€” Using the Same (Preferred) Egress IP Address for VoIP and SIP Traffic
- `voip-troubleshooting` â€” Cannot Make Outgoing Calls

**Retrieval top results**
- 1. `working-with-cato-license-types` â€” RRF `0.016666666666666666`
- 2. `network-rule-evaluation-troubleshooting` â€” RRF `0.01639344262295082`
- 3. `how-to-configure-a-network-rule-to-egress-traffic` â€” RRF `0.016129032258064516`
- 4. `how-to-configure-a-network-rule-to-egress-traffic` â€” RRF `0.015873015873015872`
- 5. `what-are-the-cato-bandwidth-management-profiles` â€” RRF `0.015625`

**Latency**: 8295.92 ms wall; 7241.03 ms model
**Model usage**: 29339 input + 1856 output = 31195 tokens; estimated cost `$0.013442`
**Trace**: `answers-q33-10b41b1a4a` / `a1dd0ffa-9886-4cac-8e10-9196be4999fb`

## Q34

**Question**: How long is a Cato MFA token valid, and when does Cato ask for the code again on a trusted device?

**Answer**

Cato MFA token validity and trusted device re-authentication behavior work according to the following rules:

* **Token Validity Window:** Cato MFA tokens are based on 30-second time windows. To ensure usability and account for a window that has just passed, Cato provides a grace period of approximately 3 and a half minutes.
* **Configuring Validity Duration:** Admins can configure the MFA token validity period in the Cato Management Application under Access > Authentication > User Authentication (or for individual users) using days or hours, or they can select 'Always Prompt'.
* **Trusted Device Prompts:** If a user selects the 'Don't ask me again on this device/computer' option when connecting via the Cato Client, MFA is not required for the duration of the Token Validity setting (supporting up to 30 days).
* **Re-authentication Triggers:** Cato will re-prompt for an MFA code if the token validity duration expires, if the user did not select the trusted device option, or upon geolocation changes to a different country.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `how-cato-mfa-and-expiration-mechanism-works`
- `managing-sdp-clients-with-the-cato-user-portal` â€” Working with Trusted Devices
- `configuring-the-authentication-policy-for-cato-clients` â€” Configuring the Authentication Policy for All Users
- `understanding-expiring-session-for-users`
- `configuring-the-authentication-policy-for-cato-clients` â€” Configuring the Authentication Policy for All Users

**Retrieval top results**
- 1. `how-cato-mfa-and-expiration-mechanism-works` â€” RRF `0.016666666666666666`
- 2. `managing-sdp-clients-with-the-cato-user-portal` â€” RRF `0.01639344262295082`
- 3. `configuring-the-authentication-policy-for-cato-clients` â€” RRF `0.016129032258064516`
- 4. `understanding-expiring-session-for-users` â€” RRF `0.015873015873015872`
- 5. `configuring-the-authentication-policy-for-cato-clients` â€” RRF `0.015625`

**Latency**: 7567.6 ms wall; 7057.4 ms model
**Model usage**: 14937 input + 2551 output = 17488 tokens; estimated cost `$0.010859`
**Trace**: `answers-q34-304d7fb906` / `688f1f76-18b4-4f9f-801d-4900279cb377`

## Q35

**Question**: Scheduled SCIM provisioning failed overnight. What are the playbook's three troubleshooting moves?

**Answer**

The SCIM provisioning troubleshooting playbook outlines the following key steps: 1) Performing on-demand provisioning from your IdP platform (such as Azure AD or Okta) to determine if the failure is isolated or persistent, 2) Reviewing recent configuration changes in the Cato Audit Trail by filtering the Domain model type or checking IdP provisioning logs, and 3) Utilizing Story Drill-down and checking Cato status or provider interruptions if maintenance activities coincided with the sync time.

**Action**: `auto_resolve`

**Citations**
- `Docs/support_agent_home_task/data/tickets/accounts.csv`
- `sites.json`
- `Docs/support_agent_home_task/data/tickets/tickets.jsonl`
- `xops-network-playbook-scim-provisioning-failed`
- `xops-network-playbook-scim-provisioning-failed` â€” Step 2 - Troubleshooting SCIM Sync Failure
- `xops-network-playbook-scim-provisioning-failed` â€” Raising Cases to Cato Support
- `xops-network-playbook-scim-provisioning-failed` â€” Perform On-Demand Provisioning
- `xops-network-playbook-scim-provisioning-failed` â€” Step 1 - Verifying the SCIM Sync Failed
- `xops-network-playbook-scim-provisioning-failed` â€” Reviewing Changes in Audit Trail
- `xops-network-playbook-scim-provisioning-failed` â€” Using the Story Drill-down

**Retrieval top results**
- 1. `xops-network-playbook-scim-provisioning-failed` â€” RRF `0.016666666666666666`
- 2. `xops-network-playbook-scim-provisioning-failed` â€” RRF `0.01639344262295082`
- 3. `xops-network-playbook-scim-provisioning-failed` â€” RRF `0.016129032258064516`
- 4. `xops-network-playbook-scim-provisioning-failed` â€” RRF `0.015873015873015872`
- 5. `xops-network-playbook-scim-provisioning-failed` â€” RRF `0.015625`

**Latency**: 7178.98 ms wall; 6232.2 ms model
**Model usage**: 21083 input + 1197 output = 22280 tokens; estimated cost `$0.009317`
**Trace**: `answers-q35-fbfb12d18d` / `7c1a4d35-5001-44f3-8d9f-5bf70bb8a720`
