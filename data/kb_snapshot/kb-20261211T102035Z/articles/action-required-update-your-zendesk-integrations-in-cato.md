### Action Required: Update Your Zendesk Integrations in Cato

Zendesk is [retiring Support API tokens](https://support.zendesk.com/hc/en-us/articles/10851263566234-Announcing-the-removal-of-API-tokens-as-an-authentication-method-for-API-requests) and will permanently deactivate all remaining tokens. Cato will end support for this authentication method on January 31, 2027.

This change affects App Activities, Interconnected Apps, and SaaS Posture connectors that authenticate with a Zendesk admin email and API token. To keep Zendesk data flowing to Cato, create a new connector that uses OAuth 2.0 client credentials for Zendesk for each affected integration.

### What Is the Impact to My Account?

After January 31, 2027, Cato will stop receiving new data from existing Zendesk connectors. Depending on which connectors are affected, you’ll lose the following visibility.

* App Activities – No visibility into new Zendesk audit events and ticket activity, including comments, status changes, and added attachments. This makes it harder to investigate suspicious activity.

* Interconnected Apps – No up-to-date visibility into which apps can access Zendesk, who authorized them, and what permissions they have. This makes it harder to identify apps with excessive access.

* SaaS Posture – Cato will stop assessing your Zendesk security settings. You’ll stop receiving new findings and remediation guidance for misconfigurations that could expose your data.

### What Action Do I Need to Take?

Before January 31, 2027, create a replacement connector with OAuth 2.0 Client Credentials for Zendesk for each affected Zendesk integration in the CMA. After the replacement connector shows Connected, delete the existing connector that uses an API token. 

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(319).png)

For more information on how to configure the new connector, see the following articles:

* [Configuring the App Activities Integration](https://knowledge.catonetworks.com/docs/zendesk-configuring-the-app-activities-integration)
* [Configuring the Interconnected Apps Integration](https://knowledge.catonetworks.com/docs/zendesk-configuring-the-interconnected-apps-integration)
* [Configuring the SaaS Posture Integration](https://knowledge.catonetworks.com/docs/zendesk-configuring-the-saas-posture-integration)

### For More Information

For questions about configuring Zendesk integrations, use the [Cato Knowledge AI assistant](https://knowledge.catonetworks.com/v1/docs/what-is-cato-s-ask-ai-agent) in the CMA.

[Show me the Ask AI Workspace in the CMA](https://externallink.cc.catonetworks.com/#/account/me/aiWorkspace).