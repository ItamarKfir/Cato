This article explains how to view and analyze third-party interconnected apps used in your environment to quickly assess their security posture.

## Overview

Third-party applications, extensions, and plugins can introduce significant risk to corporate SaaS environments. These integrations often request broad permissions and are frequently installed without security oversight, creating visibility gaps and expanding the attack surface.

Using integrations with SaaS provider APIs, the **Interconnected Apps** page, in the **Cloud Apps** dashboard, provides comprehensive visibility and risk insights into third-party plugins connected to sanctioned business-critical applications. With this visibility, you can maintain an up-to-date inventory of interconnected apps and plugins, the users who have used them, assess associated risks, and identify unauthorized integrations or integrations with overly permissive permissions. This enables effective governance and control of your SaaS attack surface.

To provide visibility into the third-party apps interconnected with a business-critical app, a connector is required. For a list of supported SaaS apps and an explanation of how to configure the connector, see [Interconnected Apps Connectors](https://knowledge.catonetworks.com/docs/interconnected-apps-connectors).

A CASB license is required for the Interconnected Apps page. For more information about purchasing a CASB license, please contact your Cato representative.

### Understanding Interconnected Apps within SaaS Security

Interconnected Apps are one part of SaaS Security. For more information about how they work with Application Control, Interconnected Apps, and SaaS Events, see [What is SaaS Security?](/v1/docs/what-is-saas-security)

### Use Case: Identifying High-Risk or Unauthorized Interconnected Apps

A security analyst needs to ensure that only approved third-party plugins are connected to corporate Slack. End users may install plugins without a security review, potentially granting excessive permissions or introducing security risks. Using the Plugin Inventory, the analyst identified 30 users using an unsanctioned plugin with a high risk level and overly permissive permissions. The analyst contacts the users and requests that they remove the risky plugin to reduce the attack surface.

## Viewing Interconnected Apps

You can view information about the interconnected apps within your account on the Cloud Apps Dashboard, on the **Interconnected Apps** and **Overview** pages.

### Getting Started with the Interconnected Apps Page

The **Interconnected Apps** page is part of the **Inventory** tab on the **Cloud** **Apps Dashboard** and displays a list of apps integrated with SaaS applications.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(291).png)

### Accessing the Interconnected Apps Page

To access the **Interconnected Apps** page, navigate to **Security > Cloud Apps**. On the **Inventory** page, click **Interconnected Apps**.

### Understanding the Summary Section

This table explains the widgets in the Summary section.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(292).png)

| Name | Description |
| --- | --- |
| Interconnected Apps | Number of plugins integrated with SaaS applications |
| Risky Interconnected Apps | Number of risky plugins integrated with SaaS applications |
| Users | Number of users using plugins |
| Integrations | Number of integrations created with SaaS applications to monitor plugins |

### Understanding the Plugins Table

The Plugins table displays information about each plugin.

For detailed information about a plugin, including its granted permissions and the users who have installed or used it, click the plugin name to open the **Plugin Quick View** panel.

![Pluginquickview.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/33644433151645.png)

### Viewing the Top Risky Interconnected Apps Widget

In the Cloud Apps dashboard, in addition to the **Inventory** tab, the **Overview** pagecontains the **Top Risky Interconnected Apps** widget. This is a visual display of the Interconnected Apps connected to a sanctioned app.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(293).png)

The widget highlights the risk level of each interconnected app, clicking on an Interconnected app opens the **Plugin Quick View** panel.   
The full-screen view enables you to view all the interconnected apps for the application.

## Reviewing Posture Checks for Interconnected App

Dedicated SaaS posture checks flag interconnected apps with excessive permissions to business-critical applications. Failed checks appear on the **Posture** page with the other SaaS posture checks.