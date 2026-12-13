## Overview

SaaS Posture checks continuously evaluate the configuration and security settings of your SaaS applications. Each of the numerous applications used by your organization introduces its own configuration risks, for example, authentication settings, third-party integrations, and data-sharing controls. Misconfigurations can expose risk, even when access to the application itself is tightly controlled. SaaS Posture checks address this by providing visibility into how SaaS applications are configured and identifying where those configurations do not follow security best practices. You can assess configurations against industry benchmarks for Salesforce (Security Benchmark for Salesforce (SBS)), and against CIS Benchmarks for Microsoft 365 and Google Workspace. For GenAI applications, such as ChatGPT Enterprise, checks evaluate the admin-level settings of your workspace.

SaaS Posture checks are configured by creating a connector between Cato and the SaaS application. After creating the connector, the current posture of the connected SaaS application is compared with the recommended posture defined by Cato’s research team. This helps identify vulnerabilities in the configuration of the application. For a full list of supported applications, see [SaaS Posture Connectors](https://knowledge.catonetworks.com/docs/saas-posture-connectors).

Posture data for each application is available in the Cloud Apps dashboard. This provides a summary of posture scores and highlights the highest-severity findings across connected applications. You can review each posture check from the Posture page. Each check includes details about the issue, its status, and the remediation action required to pass the check.

SaaS Posture checks require a CASB license.

### Understanding SaaS Posture Checks within SaaS Security

SaaS posture checks are one part of SaaS Security. For more information about how they work with Application Control, Interconnected Apps, and SaaS Events, see [What is SaaS Security?](/v1/docs/what-is-saas-security)

### Use Case

A Salesforce administrator manages a Salesforce tenant that contains sensitive customer information, sales opportunities, and business data. While the security team uses CASB controls to monitor user activity and enforce access policies, they also need to ensure that Salesforce is configured according to security best practices.

After creating a Salesforce connector, the security team reviews the Salesforce posture in the Cato Management Application. They identify several failed checks, such as users who are not required to use multi-factor authentication, overly permissive administrator roles, and security settings that do not align with recommended configurations. From the Posture page, they review each failed check and follow the remediation guidance.

This helps reduce risk in the Salesforce environment without manually auditing every security setting.

## Viewing Posture Checks

A summary of SaaS Posture checks can be viewed from the Cloud Apps dashboard. This provides a high-level view of SaaS posture findings across connected applications. For more information, see [Using the Cloud Apps Dashboard.](/v1/docs/using-the-applications-dashboard)

On the **Posture** page, the **SaaS Security** tab displays each posture check. Each check includes its status, severity, related findings, and remediation guidance. This helps security teams understand what failed and how to resolve it.

For more information on reviewing Posture checks, see [Reviewing Posture Checks for Your Account.](/v1/docs/reviewing-posture-checks-for-your-account)

When Cato detects a configuration change that causes a previously passing check to fail, the change is shown as posture drift. Posture drift is detected in the audit logs collected by the App Activities connector, therefore the application also needs an App Activities connector. For more information, see [Detecting and Remediating Posture Drift](/v1/docs/detecting-and-remediating-posture-drift).

**Note:** SaaS Security checks do not contribute to the **Account Score**.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(15).png)

The posture checks are divided into these security domains:

* **Application Access:** Checks related to how users and services access SaaS applications. These checks help identify risky access paths, broad permissions, or access that is not aligned with security policy.
* **Authentication:** Help verify that strong authentication methods are configured. For example, they can identify gaps in MFA enforcement or other login security settings.
* **Configuration Governance:** Checks related to the overall configuration of the SaaS application. These checks help identify settings that do not follow recommended security practices.
* **Data Protection:** Checks related to protecting sensitive data in SaaS applications. These checks help identify settings that may expose data or allow unnecessary access.
* **Identity and Access:** Checks related to the relationship between identities, privileges, and access rights. These checks help identify excessive permissions, stale access, or privileged access concerns.

## Understanding Benchmark Labels

Each check can include a label for the benchmark it maps to, for example, a CIS Benchmark. The Posture Score by Label widget in the Cloud Apps Dashboard shows the pass rate for each label. You can view the label in the **Label** column on the **Home > Posture** page.