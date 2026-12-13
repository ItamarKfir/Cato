## Overview

Configure OpenAI’s certificate pinning exceptions on company-managed ChatGPT apps to allow the Cato Cloud to inspect their encrypted traffic.

ChatGPT apps use certificate pinning, which restricts the certificates which they accept. Installing the Cato root certificate makes the device trust Cato, but some apps also need a separate configuration to accept it. OpenAI provides a separate configuration that you distribute through an MDM.

This article explains the deployment workflow and the Cato configuration. For OpenAI's requirements and MDM instructions, see section 6 of [Corporate Network Controls in ChatGPT Enterprise](https://help.openai.com/en/articles/20001323-corporate-network-controls-in-chatgpt-enterprise).

Deploying a certificate pinning exception allows the app to accept the Cato root certificate, but does not automatically enable TLS inspection. To enable TLS inspection for ChatGPT, you must ensure that global TLS bypass rules for ChatGPT are disabled and appropriate TLS inspection policies are configured.

### Prerequisites

Contact Cato Support to prepare the default TLS Inspection rules for your account.

## Deploy the Certificate Configuration

Configure both device trust and the ChatGPT app's certificate pin exceptions before inspecting app traffic.

**To deploy the certificate configuration:**

1. Install the Cato root certificate as a trusted root certificate on the managed devices. Follow the certificate installation guidance in [Configuring TLS Inspection Policy for the Account](https://knowledge.catonetworks.com/docs/en/configuring-tls-inspection-policy-for-the-account).
2. Go to Open AI’s documentation for [Corporate Network Controls in ChatGPT Enterprise](https://help.openai.com/en/articles/20001323-corporate-network-controls-in-chatgpt-enterprise).
3. In section 6, deployment instructions in step 1 above to configure certificate pin exceptions for the certificate used by Cato TLS Inspection.
4. Distribute the configuration through an MDM and confirm that the target devices receive it.

## Configure the Cato TLS Inspection Policy

Create rules to inspect the appropriate traffic with TLS Inspection.

**To configure the TLS Inspection policy:**

1. From the navigation menu, select **Security > TLS Inspection**.
2. Make sure TLS Inspection is enabled.
3. Review your policy so the intended ChatGPT app traffic matches an **Inspect** action. Check for custom **Bypass** rules that match the same traffic.
4. If changes are required, follow [Configuring TLS Inspection Policy for the Account](https://knowledge.catonetworks.com/docs/en/configuring-tls-inspection-policy-for-the-account) to save and publish the policy.

If the app cannot connect or its traffic remains bypassed, contact Cato Support. For general diagnostic guidance, see [TLS Inspection Troubleshooting](https://knowledge.catonetworks.com/docs/tls-inspection-troubleshooting).

## Confirming TLS Inspection for ChatGPT Apps

Test the configuration on a managed device before expanding the deployment. Open the ChatGPT app and confirm that you can sign in and use its required features.

Check the corresponding events in CMA. The **TLS Inspection** field shows `1` for inspected traffic and `0` for bypassed traffic. Confirm inspection for app traffic, even if the app connects successfully.