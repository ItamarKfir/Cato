This article shows which Access features are supported on the Cato Clients according to the OS and Client version.

**Legend:** **✔** Supported   ✘ Not supported   – Not applicable

| CMA Access Screen | Feature | Windows | macOS | iOS | Android / ChromeOS | Linux | Enterprise  Browser | Browser  Extension |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Directory Services > User Provisioning > Registration Code | [Registration Code](https://knowledge.catonetworks.com/v1/docs/activating-users-with-a-registration-code "Activating Users with a Registration Code") | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Authentication | [Multi Factor Authentication (MFA)](https://knowledge.catonetworks.com/v1/docs/configuring-the-authentication-policy-for-cato-clients "Configuring the Authentication Policy for Cato Clients") | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ | ✘ |
| [Single Sign-On (SSO)](https://knowledge.catonetworks.com/v1/docs/configuring-sso-and-the-subdomain-for-the-account "Configuring SSO and the Subdomain for the Account") | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| [External Browser Authentication](https://knowledge.catonetworks.com/v1/docs/configuring-the-authentication-policy-for-cato-clients "Configuring the Authentication Policy for Cato Clients") | ✔ | ✔ | ✔ | ✔ | ✔ | – | – |
| [Embedded Browser Authentication](https://knowledge.catonetworks.com/v1/docs/configuring-the-authentication-policy-for-cato-clients "Configuring the Authentication Policy for Cato Clients") | ✔ | ✔ | ✔ | ✘ | ✘ | – | – |
| User Awareness | [User Awareness](https://knowledge.catonetworks.com/v1/docs/using-cato-identity-agents-for-user-awareness "Using Cato Identity Agents for User Awareness") | ✔ | ✔ | ✘ | ✘ | ✔ | ✘ | ✘ |
| Always On Policy | [Always On](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") | ✔ | ✔ | ✔ | ✔ | ✘ | ✔ | ✔ |
| [SSO with Always On](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") | ✔ | ✔ | ✔ | ✔ | ✘ | ✔ | ✔ |
| [Connect on Boot](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") | ✔ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ |
| [Enforcing Authentication Behind a Cato Site](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") | ✔ | ✘ | ✘ | ✘ | ✔ | ✔ | ✔ |
| [Temporary Bypass](https://support.catonetworks.com/document/preview/39986#UUID-d70fe0b6-281c-0552-8cbe-3c5dffb9bc8a) (Bypass Code) | ✔ | ✔ | ✔ | ✔ | ✘ | ✘ | ✘ |
| [Temporary Bypass](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") (User Controlled) | ✔ | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ |
| [Client Recovery Mode](https://knowledge.catonetworks.com/v1/docs/protecting-users-with-always-on-security "Protecting Users with Always-On Security") | ✔ | ✔ | ✔ | ✘ | ✘ | – | – |
| Trusted Networks | [Trusted Networks](https://knowledge.catonetworks.com/v1/docs/working-with-managed-networks "Disable Always-On in Designated Trusted Networks") | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ |
| Client Rollout | [Upgrade Policy](https://knowledge.catonetworks.com/v1/docs/managing-the-rollout-of-client-versions-client-upgrade-policy) | ✔ | ✔ | ✘ | ✘ | ✔ | – | – |
| IP Range Allocation Policy | [IP Range](https://knowledge.catonetworks.com/v1/docs/ip-allocation-policy-for-remote-users) | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ |
| Split Tunnel Policy | [LAN Blocking](https://knowledge.catonetworks.com/v1/docs/routing-with-the-cato-client-split-tunnel-policy) | ✔ | ✔  (v6.3.1 and higher) | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Split Tunnel](https://knowledge.catonetworks.com/v1/docs/routing-with-the-cato-client-split-tunnel-policy) | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ | ✘ |
| Split Tunnel Configuration  (All ports and protocols, web-only) | [Managed Network detection](https://knowledge.catonetworks.com/docs/working-with-managed-networks) | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| [DNS traffic routing by DNS suffix](https://knowledge.catonetworks.com/docs/working-with-the-dns-relay-service) | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Destination routing by IP range or CIDR](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy) | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Destination routing by IP-based application](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy) | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Destination routing by FQDN](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy)  ( identifies a specific host, such as `app.example.com`) | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Destination routing by wildcard domain](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy)  (covers a domain and its subdomains) | ✔ | **✔**  (web only) | ✘ | ✘ | ✘ | ✘ | ✘ |
| [Destination routing by domain-based application](https://knowledge.catonetworks.com/docs/including-and-excluding-traffic-for-the-split-tunnel-policy)  (predefined applications instead of maintaining individual destination entries) | ✔ | **✔**  (web only) | ✘ | ✘ | ✘ | ✘ | ✘ |
| Proxy Configuration Policy | [Proxy Configuration File](https://knowledge.catonetworks.com/v1/docs/centralized-management-of-proxy-configuration-proxy-configuration-policy) | ✔ | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ |
| Client Access > SDP User Feedback | [SDP User Feedback](https://knowledge.catonetworks.com/v1/docs/providing-cato-with-remote-user-feedback "Providing Cato With Remote User Feedback") | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| Account > Client | [Contact Support Policy](https://knowledge.catonetworks.com/v1/docs/customizing-the-cato-client) | ✔ | ✔ | ✘ | ✔ | ✘ | – | – |
| Client Connectivity Policy and Device Posture | [Device Checks](https://knowledge.catonetworks.com/v1/docs/creating-device-posture-profiles-and-device-checks#supported-device-checks) (See article for breakdown of supported checks per OS and version) | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ | ✘ |
| [Client Connectivity Policy](https://knowledge.catonetworks.com/v1/docs/configuring-the-client-connectivity-policy "Configuring the Client Connectivity Policy") | ✔ | ✔ | ✔ | ✔ | ✔ | ✘ | ✔ |
| [Remote Internet Security with One Time Authentication](https://knowledge.catonetworks.com/v1/docs/remote-internet-security-with-one-time-authentication "Remote Internet Security with One Time Authentication") | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ |
| MAC Authentication | [MAC Authentication](https://knowledge.catonetworks.com/v1/docs/configuring-access-control-with-mac-address-authentication "Configuring Access Control with MAC Address Authentication") | ✔ | ✔ | ✔ | ✔ | ✔ | – | – |
| Client Access > Pre Login | [Pre Login](https://knowledge.catonetworks.com/v1/docs/using-windows-pre-login-and-the-sdp-client) | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ |
| Client Access > Security Policy Notifications | User Notifications ([App Control](https://knowledge.catonetworks.com/v1/docs/managing-the-application-control-policy "Managing the Application Control Policy") and [Data Control](https://knowledge.catonetworks.com/v1/docs/creating-the-data-control-policy "Creating the Data Control Policy")) | ✔ | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ |
| Access > Single Sign-On | [Authenticate using Windows Credentials](https://knowledge.catonetworks.com/v1/docs/authenticate-users-automatically-with-windows-credentials) | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ |