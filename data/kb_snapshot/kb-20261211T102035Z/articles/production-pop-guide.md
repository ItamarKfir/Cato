This article lists the public IP ranges for the PoP locations in the Cato Cloud and the geo-localized ranges for countries that currently don't have a PoP. For your convenience, you can download the PoP Location and IP Range data attached to this article in a CSV file. Please click **Follow** to automatically receive email notifications for updates to this article.

Each /24 CIDR block includes addresses from .0 through .255. For example, 192.0.2.0/24 represents 192.0.2.0–192.0.2.255.

**Note:** The CSV file does not include PoP locations that are limited availability or coming soon.

We recommend that you add the IP ranges owned by Cato Networks to the relevant ACL (see the following section) to allow traffic to the Cato Cloud. You can also choose to add IP ranges to specific PoP locations as detailed below [IP Ranges per PoP Location](/v1/docs/production-pop-guide#h_01KR91A9XF7HQ89RMJKXG7JSTG).

Occasionally, specific IP addresses within the IP range are reserved and aren't available.

## IP Ranges Owned by Cato Networks

The PoP location IP ranges are within the following ranges that are owned by Cato Networks:

* 45.62.176.0/20
* 85.255.16.0/20
* 103.203.220.0/22
* 113.30.128.0/20
* 123.253.152.0/22
* 140.82.192.0/20
* 149.20.192.0/20
* 150.195.192.0/20
* 150.195.208.0/20
* 159.117.224.0/19
* 185.114.120.0/22
* 199.27.32.0/19
* 202.75.240.0/21
* 209.206.0.0/19
* 216.194.96.0/20
* 216.205.112.0/20
* 216.252.176.0/20

### IP Ranges Used by Cato Networks

Cato uses these IP ranges for the following PoP locations:

* 41.137.164.49/29 (Casablanca, MA)
* 116.51.18.152/29 (Singapore, SG)
* 121.78.34.64/26 (Seoul, KR)

### IP Ranges Used by Cato Networks in China

Cato uses these IP ranges for PoP locations in China:

* 43.250.146.128/26
* 101.36.65.64/26
* 103.40.175.32/27
* 103.61.189.0/27
* 103.61.191.0/27
* 103.197.0.32/27
* 103.203.220.0/24
* 106.39.250.192/26
* 111.202.125.0/25
* 112.95.31.0/26
* 114.94.9.0/26
* 114.94.55.192/26
* 116.238.242.0/26
* 119.147.8.0/26
* 123.108.88.32/27
* 123.108.89.32/27
* 124.88.46.0/26
* 140.207.250.192/26
* 183.36.38.64/26
* 202.75.242.0/24
* 203.131.253.208/29
* 211.95.36.128/26
* 211.95.135.128/26

## IP Ranges per PoP Location

This section lists the IP ranges for each PoP location in the Cato Cloud.

When Cato adds a new PoP location to the Cato Cloud or a new range to an existing PoP location, it will be listed as *Coming soon*. A comment will be added to this article for coming soon announcements and when the PoP location or range is in production.

### Asia, Australia, Oceania (Pacific)

| **PoP Location** | **IP Range** |
| --- | --- |
| Auckland, NZ | 140.82.204.0/24 |
| Bangkok, TH | 140.82.194.0/24  113.30.130.0/24 |
| Beijing, CN | 101.36.65.64 - 101.36.65.127  103.197.0.32 - 103.197.0.63  106.39.250.192 - 106.39.250.254  111.202.125.1 - 111.202.125.127  123.108.89.32 - 123.108.89.63 |
| Brisbane, AU | 113.30.139.0/24 |
| Chennai, IN | 113.30.132.0/24  140.82.202.0/24 |
| Ho Chi Minh City, VN | 140.82.198.0/24 |
| Hong Kong, HK | 103.203.220.0/24  103.203.223.0/24  203.131.253.208 - 203.131.253.215  202.75.242.0/24 |
| Jakarta, ID | 140.82.200.0/24 |
| Kuala Lumpur, MY | 140.82.192.0/24 |
| Manila, PH | 123.253.155.0/24  124.105.152.64 - 124.105.152.71  140.82.199.0/24 |
| Melbourne, AU | 113.30.140.0/24  140.82.206.0/24 |
| Mumbai, IN | 113.30.136.0/24  123.253.153.0/24  140.82.201.0/24 |
| New Delhi, IN | 202.75.240.0/24 |
| Osaka, JP | 113.30.131.0/24  113.30.141.0/24  140.82.207.0/24  150.195.210.0/24  150.195.211.0/24  150.195.212.0/24  202.75.243.0/24 |
| Perth, AU | 140.82.196.0/24 |
| Sapporo, JP | 150.195.221.0/24 |
| Seoul, KR | 113.30.133.0/24  121.78.34.64 - 121.78.34.127  140.82.205.0/24 |
| Shanghai, CN | 43.250.146.128 - 43.250.146.191  103.40.175.32 - 103.40.175.63  103.61.189.1 - 103.61.189.31  114.94.9.1 - 114.94.9.63  114.94.55.192 - 114.94.55.254  116.238.242.1 - 116.238.242.62  140.207.250.192 - 140.207.250.254  211.95.36.129 - 211.95.36.190 |
| Shenzhen, CN | 103.61.191.1 - 103.61.191.31  112.95.31.1 - 112.95.31.62  119.147.8.1 - 119.147.8.63  123.108.88.32 - 123.108.88.63  183.36.38.65 - 183.36.38.126  211.95.135.128 - 211.95.135.191 |
| Singapore, SG | 103.203.221.0/24  113.30.135.0/24  116.51.18.152 - 116.51.18.159  140.82.203.0/24  150.195.214.0/24 |
| Sydney, AU | 140.82.195.0/24  202.75.244.0/24 |
| Taipei, TW | 140.82.193.0/24  202.75.246.0/24 |
| Tokyo, JP | 103.203.222.0/24  113.30.128.0/24  113.30.134.0/24  113.30.138.0/24  123.253.152.0/24  123.253.154.0/24  150.195.208.0/24  150.195.209.0/24  150.195.218.0/24  150.195.219.0/24  150.195.220.0/24  150.195.222.0/24 |
| Urumqi, CN | 124.88.46.1 - 124.88.46.63 |

### Americas

| **PoP Location** | **IP Range** |
| --- | --- |
| Anchorage, AK | 199.27.49.0/24 |
| Ashburn, VA | 45.62.176.0/24  45.62.184.0/24  45.62.185.0/24  149.20.197.0/24  149.20.199.0/24  150.195.205.0/24  150.195.206.0/24  199.27.40.0/24  199.27.54.0/24  216.194.103.0/24 |
| Atlanta, GA | 45.62.188.0/24  149.20.196.0/24  199.27.48.0/24  216.205.113.0/24 |
| Austin, TX | 150.195.199.0/24 |
| Bogota, CO | 216.194.111.0/24 |
| Boston, MA | 149.20.200.0/24  199.27.58.0/24  216.205.119.0/24 |
| Buenos Aires, AR | 150.195.196.0/24  199.27.41.0/24 |
| Calgary, CAN | 45.62.190.0/24 |
| Charlotte, NC | 149.20.205.0/24  199.27.39.0/24 |
| Chicago, IL | 45.62.178.0/24  149.20.202.0/24  150.195.204.0/24  199.27.51.0/24  216.194.104.0/24  216.205.127.0/24 |
| Cincinnati, OH | 199.27.35.0/24  216.194.98.0/24 |
| Dallas, TX | 45.62.179.0/24  149.20.195.0/24  216.194.105.0/24  216.205.125.0/24 |
| Denver, CO | 45.62.182.0/24  150.195.203.0/24  199.27.56.0/24 |
| Detroit, MI | 149.20.198.0/24  199.27.55.0/24  216.205.116.0/24 |
| Fortaleza, BR | 216.205.114.0/24 |
| Honolulu, HI | 216.205.120.0/24 |
| Houston, TX | 149.20.201.0/24  199.27.33.0/24 |
| Kansas City, MO | 216.205.112.0/24 |
| Las Vegas, NV | 149.20.194.0/24  216.205.118.0/24 |
| Lima, PER | 149.20.207.0/24  199.27.45.0/24 |
| Los Angeles, CA | 45.62.177.0/24  149.20.203.0/24  150.195.201.0/24  199.27.32.0/24  199.27.53.0/24  216.194.106.0/24  216.205.115.0/24 |
| Mexico City, MEX | 149.20.192.0/24  189.206.87.104 - 189.206.87.111 |
| Miami, FL | 45.62.181.0/24  45.62.191.0/24  150.195.202.0/24  199.27.59.0/24 |
| Minneapolis, MN | 216.194.97.0/24  216.205.117.0/24 |
| Monterrey | 216.194.102.0/24 |
| Montreal, CAN | 150.195.193.0/24 |
| New York, NY | 45.62.183.0/24  45.62.186.0/24  149.20.204.0/24  150.195.207.0/24  199.27.50.0/24  216.205.126.0/24 |
| Phoenix, AZ | 150.195.194.0/24  199.27.47.0/24 |
| Portland, OR | 199.27.34.0/24  216.194.99.0/24 |
| Quito, ECU | 216.194.100.0/24 |
| Salt Lake City, UT | 150.195.198.0/24 |
| San Jose, CR | 216.194.101.0/24 |
| Santa Clara, CA | 45.62.187.0/24  199.27.52.0/24  216.194.108.0/24 |
| Santiago, CHL | 149.20.193.0/24 |
| São Paulo, BRA | 149.20.206.0/24  199.27.57.0/24 |
| Seattle, WA | 45.62.180.0/24  199.27.38.0/24  216.194.107.0/24 |
| Toronto, CAN | 45.62.189.0/24  199.27.36.0/24 |
| Vancouver, CAN | 150.195.200.0/24 |

### Europe, Middle East, Africa

| **PoP Location** | **IP Range** |
| --- | --- |
| Amsterdam, NL | 85.255.20.0/24  85.255.31.0/24  159.117.241.0/24  185.114.122.0/24  216.252.186.0/24 |
| Brussels, BE | 209.206.1.0/24  216.252.189.0/24 |
| Bucharest, RO | 209.206.11.0/24  209.206.20.0/24  209.206.27.0/24 |
| Cape Town, ZA | 159.117.232.0/24 |
| Casablanca, MA | 41.137.164.48 - 41.137.164.55  150.195.215.0/24 |
| Copenhagen, DK | 159.117.237.0/24  209.206.6.0/24 |
| Dubai, UAE | 140.82.197.0/24  150.195.216.0/24  202.75.245.0/24 |
| Dublin, IE | 85.255.23.0/24  209.206.12.0/24 |
| Frankfurt, DE | 85.255.19.0/24  85.255.28.0/24  85.255.29.0/24  159.117.236.0/24  185.114.121.0/24  209.206.29.16 - 209.206.29.31  216.252.180.0/24 |
| Helsinki, FI | 209.206.7.0/24 |
| Johannesburg, SA | 209.206.31.0/24 |
| Lagos, NG | 216.252.185.0/24 |
| Lisbon, PT | 159.117.242.0/24 |
| London, UK | 85.255.16.0/24  85.255.26.0/24  85.255.27.0/24  159.117.244.0/24  159.117.250.0/24  185.114.123.0/24  216.252.191.0/24 |
| Madrid, ES | 209.206.9.0/24  209.206.19.0/24  209.206.24.0/24  216.252.188.0/24 |
| Manchester, UK | 85.255.17.0/24  159.117.243.0/24  216.252.178.0/24 |
| Marseille, FR | 85.255.24.0/24  159.117.225.0/24  159.117.239.0/24  159.117.251.0/24  216.252.182.0/24 |
| Milan, IT | 159.117.227.0/24  209.206.4.0/24  209.206.13.0/24  216.252.177.0/24 |
| Munich, DE | 85.255.18.0/24  *159.117.248.0/24 (coming soon)*  209.206.23.0/24 |
| Nairobi, KE | 85.255.25.0/24 |
| Oslo, NO | 85.255.22.0/24 |
| Paris, FR | 85.255.30.0/24  159.117.224.0/24  159.117.234.0/24  159.117.240.0/24  159.117.245.0/24  159.117.247.0/24  *159.117.249.0/24 (coming soon)*  209.206.8.0/24  216.252.179.0/24  216.252.190.0/24 |
| Prague, CZ | 209.206.2.0/24  209.206.3.0/24  209.206.5.0/24  209.206.10.0/24  209.206.22.0/24 |
| Rome, IT | 216.252.176.0/24 |
| Stockholm, SE | 209.206.17.0/24  209.206.21.0/24  209.206.25.0/24 |
| Tel Aviv, IL | 185.114.120.0/24  185.127.10.131 - 185.127.10.132  216.252.187.0/24 |
| Vienna, AT | 209.206.0.0/24  216.252.184.0/24 |
| Warsaw, PL | 209.206.18.0/24 |
| Zurich, CH | 159.117.226.0/24  209.206.26.0/24 |

## Geo-Localized IPs

The following table lists IP ranges that you can use to configure a 3rd-party solution for geo-location settings for a country, even though there is no Cato PoP there. The **Serviced Through** column shows which PoP services the traffic. For example, you can use the range 216.194.96.1 - 216.194.96.15 for the localization of the Bahamas, and the traffic uses the Miami PoP.

| **IP Location** | **IP Range** | **Serviced Through** |
| --- | --- | --- |
| Albania | 216.252.183.1 - 216.252.183.15 | Milan |
| Azerbaijan | 209.206.29.128 – 209.206.29.159 | Frankfurt |
| The Bahamas | 45.62.191.48 - 45.62.191.63  216.194.96.1 - 216.194.96.15 | Miami |
| Bahrain | 113.30.129.1 - 113.30.129.31 | Dubai |
| Belize | 216.194.96.64 - 216.194.96.79 | Miami |
| Benin | 85.255.21.209 - 85.255.21.222 | Paris |
| Bosnia and Herzegovina | 209.206.22.128 - 209.206.22.159 | Prague |
| Bulgaria | 209.206.2.0/24 | Prague |
| Burkina Faso | 85.255.21.225 - 85.255.21.238 | Paris |
| Cameroon | 85.255.21.177 - 85.255.21.190 | Paris |
| Cayman Islands | 45.62.191.80 - 45.62.191.95 | Miami |
| Côte d'Ivoire | 85.255.21.193 - 85.255.21.206 | Paris |
| Croatia | 209.206.3.1 - 209.206.3.127 | Prague |
| Cyprus | 209.206.4.0/24 | Milan |
| Denmark | 209.206.17.128 - 209.206.17.254 | Stockholm |
| Egypt | 216.252.183.32 - 216.252.183.63 | Milan |
| El Salvador | 216.194.96.112 - 216.194.96.127 | Miami |
| Estonia | 159.117.235.32 - 159.117.235.63 | Helsinki |
| Gibraltar | 209.206.9.0/24 | Madrid |
| Greece | 209.206.10.0/24 | Prague |
| Guatemala | 216.194.96.128 - 216.194.96.143 | Miami |
| Haiti | 216.194.96.176 - 216.194.96.191 | Miami |
| Honduras | 216.194.96.96 - 216.194.96.111 | Miami |
| Hungary | 209.206.11.0/24 | Bucharest |
| Iceland | 209.206.12.129 - 209.206.12.250 | Dublin |
| Kazakhstan | 159.117.235.1 - 159.117.235.31 | Helsinki |
| Kuwait | 113.30.129.32 - 113.30.129.63 | Dubai |
| Lithuania | 209.206.15.0/24 | Warsaw |
| Luxembourg | 209.206.16.1 - 209.206.16.191 | Frankfurt |
| Mali | 85.255.21.113 - 85.255.21.126 | Paris |
| Martinique | 45.62.191.160 - 45.62.191.175 | Miami |
| Nicaragua | 216.194.96.80 - 216.194.96.95 | Miami |
| Niger | 85.255.21.81 - 85.255.21.94 | Paris |
| Nigeria | 85.255.21.145 - 85.255.21.158 | Paris |
| North Macedonia | 209.206.29.96 - 209.206.29.111 | Frankfurt |
| Norway | 209.206.17.1 - 209.206.17.127 | Stockholm |
| Oman | 113.30.129.64 - 113.30.129.95 | Dubai |
| Pakistan | 113.30.129.160 - 113.30.129.191 | Dubai |
| Panama | 216.194.96.48 - 216.194.96.63 | Miami |
| Paraguay | 150.195.192.1 - 150.195.192.15 | Santiago |
| Portugal | 209.206.19.0/24 | Madrid |
| Qatar | 113.30.129.96 - 113.30.129.127 | Dubai |
| Russia | 209.206.21.0/24 | Stockholm |
| Saudi Arabia | 113.30.129.128 - 113.30.129.159 | Dubai |
| Senegal | 85.255.21.241 - 85.255.21.254 | Paris |
| Serbia | 209.206.29.1 - 209.206.29.31 | Frankfurt |
| Slovakia | 209.206.22.1 - 209.206.22.127 | Prague |
| Slovenia | 209.206.3.128 - 209.206.3.254 | Prague |
| Tunisia | 85.255.21.1 - 85.255.21.14 | Paris |
| Turkey | 209.206.27.0/24 | Bucharest |
| Uruguay | 216.205.124.1 - 216.205.124.21 | Sao Paulo |
| Venezuela | 216.194.96.32 - 216.194.96.47 | Miami |
| (British) Virgin Islands | 45.62.191.32 - 45.62.191.47 | Miami |

The file, including the Cato public geo-location IP addresses, is available to download in CSV format from this [link](https://geoipfeed.catonetworks.com/cato_ip2geo_feed.csv).