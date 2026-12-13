Salesforce is [retiring the OAuth 2.0](https://help.salesforce.com/s/articleView?id=005461279) username-password flow, also known as the password grant, for connected apps. Cato will end support for this authentication method on January 31, 2027.

This change impacts the App Activities, Interconnected Apps, and SaaS Posture connectors that use Salesforce username-password authentication. To keep Salesforce data flowing to Cato, you need to create a new connector that uses OAuth2 authentication for Salesforce for each affected integration.

### What Is the Impact to My Account?

After January 31, 2027, Cato will stop receiving Salesforce data from any connector that still uses username-password authentication. Depending on which connectors are affected, you’ll lose the following visibility:

* App Activities – No visibility into new user and admin activity in Salesforce, making it harder to investigate suspicious behavior.

* Interconnected Apps – No up-to-date visibility into which third-party apps can access Salesforce data and what permissions they have. This makes it harder to identify integrations with excessive access to customer data.

* SaaS Posture – Cato will stop assessing your Salesforce security settings. You’ll stop receiving new findings and remediation guidance for misconfigurations that could expose your data.

### What Action Do I Need to Take?

Before January 31, 2027, create a replacement connector with OAuth2 authentication for Salesforce for each affected Salesforce integration in the CMA. After the replacement connector shows Connected, delete the existing username-password connector. 

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(320).png)

For more information on how to configure the new connector, see the following articles:

* [Configuring the App Activities Integration](https://knowledge.catonetworks.com/docs/salesforce-configuring-the-app-activities-integration)
* [Configuring the Interconnected Apps Integration](https://knowledge.catonetworks.com/docs/salesforce-configuring-the-interconnected-apps-integration)
* [Configuring the SaaS Posture Integration](https://knowledge.catonetworks.com/docs/salesforce-configuring-the-saas-posture-integration)

### For More Information

For questions about configuring Salesforce integrations, use the [Cato Knowledge AI assistant](https://knowledge.catonetworks.com/v1/docs/what-is-cato-s-ask-ai-agent) in the CMA.

[Show me the Ask AI Workspace in the CMA](https://externallink.cc.catonetworks.com/#/account/me/aiWorkspace).