## Overview

This article lists example mappings between Cato fields and Splunk Common Information Model (CIM) fields for the supported data models. Use this reference to understand how Cato data is normalized for Splunk searches, dashboards, and detections.

For more information, see [Configuring the Cato Technology Add-on for Splunk Integration](/v1/docs/configuring-the-cato-technology-add-on-for-splunk-integration "Configuring the Cato Technology Add-on for Splunk Integration (EA)")

## Network Traffic

|  |  |  |  |
| --- | --- | --- | --- |
| Cato Field | CIM Field | Source | Splunk CIM Description |
| action | action | Events / Flows | The action taken by the network device |
| application\_name | app | Events / Flows | The application protocol of the traffic |
| dest\_ip | dest | Events / Flows | The IP address of the destination |
| dest\_port | dest\_port | Events / Flows | The destination port of the network traffic |
| direction | direction | Events / Flows | The direction of the network traffic, such as inbound or outbound |
| downstream | bytes\_in | Flows | The number of bytes received (inbound) |
| duration | duration | Flows | The amount of time in seconds for the completion of the network event |
| ip\_protocol | transport | Flows | The OSI layer 4 (Transport) protocol, such as TCP or UDP |
| Ipv4 | protocol | Events / Flows | The OSI layer 3 (Network) protocol, such as IPv4 or IPv6 |
| pop\_name | dvc | Events / Flows | The device that reported the traffic event |
| src\_ip | src | Events / Flows | The IP address of the device that originated the network event |
| src\_port | src\_port | Events / Flows | The source port of the network traffic |
| traffic\_direction | direction | Flows | The direction of the network traffic, such as inbound or outbound |
| upstream | bytes\_out | Flows | The number of bytes sent (outbound) |
| user\_name | user | Events / Flows | The user that requested the traffic flow |
| Static: “Cato Networks” | vendor | Events / Flows | The vendor of the product generating the network event |
| Static: “Cato SASE” | vendor\_product | Events / Flows | The product name of the vendor’s network device |
| downstream + upstream | bytes | Flows | The total number of bytes transferred (in and out) |

## Intrusion Detection

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action taken by the intrusion prevention system |
| application\_name | app | Events | The application protocol of the traffic |
| dest\_country | dest\_country | Events | The country associated with the destination IP address |
| dest\_ip | dest | Events | The IP address of the destination |
| dest\_port | dest\_port | Events | The destination port of the network traffic |
| dest\_site\_name | dest\_zone | Events | The name of the destination zone |
| pop\_name | dvc | Events | The device that detected the intrusion event |
| src\_country | src\_country | Events | The country associated with the source IP address |
| src\_ip | src | Events | The IP address of the device that originated the intrusion event |
| src\_port | src\_port | Events | The source port of the network traffic |
| src\_site\_name | src\_zone | Events | The name of the source zone |
| threat\_name | signature | Events | The name of the intrusion detected on the client (the src), such as PlugAndPlay\_BO and the traffic was denied |
| threat\_type | category | Events | The category of the intrusion detected on the client (the src), such as extrusion policy violation |
| url | url | Events | The URL associated with the intrusion event |
| user\_name | user | Events | The user involved with the intrusion detection event |
| signature\_id | signature\_id | Events | The ID or version of the signature |
| Conditional: “network” for all events mapped here | ids\_type | Events | The type of IDS that generated the event, such as network-based or host-based |
| Ipv4 | protocol | Events | The OSI layer 3 (Network) protocol |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the intrusion detection event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s intrusion detection software |

## Network Resolution (DNS)

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action taken by the DNS server or security device |
| application\_name | app | Events | The application that initiated the DNS query |
| dest\_ip | dest | Events | The IP address of the DNS server |
| dns\_query | query | Events | The domain name that was queried |
| dns\_record\_type | record\_type | Events | The DNS resource record type, such as A, AAAA, CNAME, PTR |
| pop\_name | dvc | Events | The device that processed the DNS query |
| src\_ip | src | Events | The IP address of the device that originated the DNS query |
| user\_name | user | Events | The user that initiated the DNS query |
| Ipv4 | protocol | Events | The OSI layer 3 (Network) protocol |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the DNS event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s DNS security software |

## Web

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action taken by the web proxy or security device |
| application\_name | app | Events | The application that generated the web traffic |
| categories | category | Events | The category of the web request, such as search engines, news, or shopping |
| dest\_ip | dest | Events | The IP address of the web server |
| dest\_port | dest\_port | Events | The destination port of the network traffic |
| http\_request\_method | http\_method | Events | The HTTP method used in the web request |
| http\_response\_code | status | Events | The HTTP response status code |
| ip\_protocol | transport | Events | The OSI layer 4 (Transport) protocol |
| pop\_name | dvc | Events | The device that processed the web request |
| referer\_url | http\_referrer | Events | The HTTP referrer used in the web request |
| request\_size | bytes\_in | Events | The number of bytes received by the web server |
| response\_size | bytes\_out | Events | The number of bytes sent by the web server |
| src\_ip | src | Events | The IP address of the client that accessed the web server |
| src\_port | src\_port | Events | The source port of the network traffic |
| transaction\_size | bytes | Events | The total number of bytes transferred |
| url | url | Events | The URL of the web request |
| user\_agent | http\_user\_agent | Events | The user agent string of the client |
| user\_name | user | Events | The user that accessed the web server |
| Ipv4 | protocol | Events | The OSI layer 3 (Network) protocol |
| N/A | cookie | Events | The cookie file recorded in the event |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the web event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s web security software |

## Authentication

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action taken by the authentication system |
| application\_name | app | Events | The application that was accessed |
| auth\_method | authentication\_method | Events | The authentication method used, such as LDAP, RADIUS, or local |
| dest\_ip | dest | Events | The IP address of the authentication server |
| failure\_reason | reason\_id | Events | The reason for the authentication failure |
| pop\_name | dvc | Events | The device that processed the authentication request |
| src\_ip | src | Events | The IP address of the device that initiated the authentication attempt |
| user\_agent | user\_agent | Events | The user agent string of the client |
| user\_name | src\_user | Events | The user that initiated the authentication attempt |
| user\_name | user | Events | The user that attempted to authenticate |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the authentication event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s authentication system |

## Malware

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action taken by the malware detection system |
| application\_name | app | Events | The application involved in the malware event |
| dest\_ip | dest | Events | The IP address of the destination |
| file\_hash | file\_hash | Events | The hash of the file involved in the malware event |
| file\_name | file\_name | Events | The name of the file involved in the malware event |
| file\_size | file\_size | Events | The size of the file involved in the malware event |
| full\_path\_url | file\_path | Events | The path of the file involved in the malware event |
| pop\_name | dvc | Events | The device that detected the malware |
| src\_ip | src | Events | The IP address of the device where the malware was detected |
| threat\_name | signature | Events | The name of the malware infection detected on the client (the src) |
| threat\_type | category | Events | The category of the malware detected on the client (the src) |
| user\_name | user | Events | The user involved with the malware event |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the malware event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s malware detection software |

## Change (Account Management)

| Cato Field | CIM Field | Source | Splunk CIM Description |
| --- | --- | --- | --- |
| action | action | Events | The action performed on the resource |
| admin\_email | src\_user\_email | Events | The email address of the user that initiated the change |
| event\_sub\_type | command | Events | The command that initiated the change |
| pop\_name | dvc | Events | The device where the change was observed |
| user\_id | object\_id | Events | The ID of the object that was changed |
| user\_name | object | Events | The object that was changed |
| user\_name | src\_user | Events | The user that initiated the change |
| user\_name | user | Events | The user that performed the change |
| Conditional: “user” or “admin” | object\_category | Events | The category of the object that was changed |
| Static: “AAA” | change\_type | Events | The type of change, such as filesystem or AAA (authentication, authorization, and accounting). |
| Static: “Cato Management Application” | dest | Events | The destination of the change |
| Static: “Cato Networks” | vendor | Events | The vendor of the product generating the change event |
| Static: “Cato SASE” | vendor\_product | Events | The product name of the vendor’s change management system |
| Static: “success” | status | Events | The status of the change |