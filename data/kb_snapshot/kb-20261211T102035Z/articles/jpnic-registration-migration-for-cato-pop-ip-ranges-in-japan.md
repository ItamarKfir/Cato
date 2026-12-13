## Overview

Some destination firewalls use JPNIC registration information to determine whether a source IP address is associated with Japan. These firewalls can block traffic from Cato PoPs located in Japan when the source IP range is not registered as Japanese in JPNIC. To address this issue, Cato is migrating the registration of the IP ranges listed below from APNIC to JPNIC.

## Migrating PoP Locations and IP Ranges

Cato will migrate the IP range registrations in phases, with each phase limited to selected PoPs and IP ranges. This approach allows other PoPs in the same city and IP ranges to help minimize the impact on sites and users if an issue is encountered. For example, in Osaka, the initial phase includes one range from each of the two PoPs, with their remaining ranges migrated in the next phase.

The table below lists the PoP locations and IP ranges for each phase.

| Registration | PoP location | IP ranges |
| --- | --- | --- |
| **APNIC** | Tokyo DC4 | `150.195.219.0/24` |
| **APNIC** | Osaka DC1 | `113.30.131.0/24` |
| Osaka DC2 | `113.30.141.0/24`  `140.82.207.0/24` |
| **APNIC** | Osaka DC1 | `150.195.210.0/24` `150.195.212.0/24` |
| Osaka DC2 | `150.195.211.0/24` `202.75.243.0/24` |
| **APNIC** | Tokyo DC1 | `113.30.138.0/24` |
| Tokyo DC2 | `103.203.222.0/24` |
| **APNIC** | Tokyo DC1 | `123.253.154.0/24` `150.195.208.0/24` |
| Tokyo DC2 | `113.30.128.0/24` `150.195.209.0/24` |
| **APNIC** | Tokyo DC3 | `113.30.134.0/24` `123.253.152.0/24` `150.195.220.0/24` |
| Sapporo | `150.195.221.0/24` |
| **APNIC** | Tokyo DC1 | `150.195.218.0/24` |
| Tokyo DC4 | `150.195.222.0/24` |