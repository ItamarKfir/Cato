> **Note:** This is an Early Availability (EA) feature that is only available for limited release. For more information, contact your Cato Networks representative or send an email to [ea@catonetworks.com](mailto:ea@catonetworks.com).

## Overview

You can retain your existing public IP addresses when you move traffic to the Cato Cloud using Bring Your Own IP (BYOIP). You control when Cato advertises or withdraws each provisioned range, so you can coordinate when its addresses become reachable through Internet routing. Use the BYOIP page to manage your ranges and view their individual IP addresses.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/BYOIP Page Customer(2).png)

## Use Case - Retain Allowlisted IP Addresses When Migrating to Cato

ExampleCorp is migrating its Internet traffic to Cato. Its Microsoft Entra Conditional Access policies restrict access to Microsoft 365 to the company’s existing public IP range. The IT team adds its company-owned range to Cato and configures Network Rules to use the existing addresses for egress. This lets ExampleCorp migrate traffic without updating the IP ranges in its Conditional Access policies.

## Use Case - Retain the Public IP Address of an Inbound Service

ExampleCorp’s business partners upload order files to its SFTP server using a fixed public IP address. When migrating the server’s site to Cato, the IT team adds its company-owned public IP range to Cato and configures Remote Port Forwarding to forward traffic from the existing public address to the server. Partners can continue using the same destination IP address without updating their connection settings.

## Prerequisites

* You must own the public IP range or have authorization to use it with Cato.

## Adding a BYOIP Range

Add the range and its PoP settings to submit a provisioning request. Cato reserves the individual IP addresses in the range for the account that adds it.

If you are adding the range to a public Cato PoP, authorize Cato to advertise it using one of these methods:

* Letter of Authorization (LOA): Download the template from CMA, complete and sign it, and upload it as a PDF when you add the range. Cato reviews the document before starting provisioning
* Route Origin Authorization (ROA): Create an ROA through your Regional Internet Registry for the range, authorizing Cato's ASN, AS13150, to originate it. If you submit the range without uploading an LOA, Cato automatically validates the ROA. You do not upload a ROA to CMA or separately notify Cato that you created it

Adding a range does not immediately make it available for Internet traffic. Cato processes provisioning and advertisement requests asynchronously. Wait for each request to complete before continuing with actions that depend on it.

### Selecting the PoP Type

You can add a range to a Cato public PoP or a Private PoP. The CMA identifies public PoPs as **System** PoPs. Select the PoP type and location where you want to use the range. If you are adding the range to a Private PoP, you can also configure **BGP Communities** by entering community values or selecting an available community profile for your routing requirements. The LOA upload section is displayed only for public PoPs.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Add BYOIP Range Panel.png)

**To add a BYOIP range:**

1. From the navigation menu, click **Network > BYOIP**.
2. Click **New**. The **Add BYOIP Range** panel opens.
3. Under **General**, enter a **Description** for the range.
4. Under **PoP Location**, configure the following settings:

   * In **Select PoP Type**, select **System** for a public PoP or **Private** for a Private PoP
   * In **Primary PoP Location**, select the PoP location for the range
5. Under **BYOIP Range**, enter your public IP range in CIDR notation.
6. For a public PoP, choose an authorization method:

   * To use an LOA, expand **LOA**, click **Download LOA Template**, and upload the completed, signed document as a PDF
   * To use a ROA, configure it with your registry to authorize AS13150 for your range before submitting the request, and leave the LOA upload empty
7. For a Private PoP, configure **BGP Communities** if required. Enter community values or select an available community profile.
8. Click **Apply**.

The range appears with the **Pending provisioning** status while Cato processes the request. For a public PoP, Cato reviews an uploaded LOA before provisioning starts, or automatically validates the configured ROA if no LOA is uploaded.

When provisioning completes, the status changes to **Provisioned**. The range is configured in Cato but is not yet advertised.

## Understanding Range Statuses

The **Status** column shows the current stage of the range lifecycle. The following table explains the statuses.  
**Notes:** Available actions depend on the current status. For example, you can advertise a range with the **Provisioned** or **Withdraw** status.

| Status | Meaning |
| --- | --- |
| **Pending provisioning** | The request to add the range is awaiting authorization validation or provisioning |
| **Failed provisioning** | The request failed. Cato also uses this status when it rejects an uploaded LOA |
| **Provisioned** | The range is configured in Cato and has not yet been advertised |
| **Pending advertised** | The advertisement request is being processed |
| **Advertised** | Cato has completed the advertisement request for the range |
| **Pending withdraw** | The withdrawal request is being processed |
| **Withdraw** | Advertisement has been withdrawn and the range remains configured in Cato |
| **Pending deprovisioning** | The request to delete the range and its associated IP entries is being processed.  After deprovisioning completes, the range is removed from the page. It does not remain in the table with a completed deprovisioning status. |

## Advertising a Range

Advertise a provisioned range to make it reachable through Internet routing. IP allocation and policy configuration are separate from advertisement: an IP can be present in your account before its range is advertised.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/Advertise Range.png)

**To advertise a range:**

1. From the navigation menu, click **Network > BYOIP**.
2. Locate a range with the **Provisioned** or **Withdraw** status.
3. Open the range's actions menu and select **Advertise**.
4. Confirm the advertisement request.

The range enters the pending advertisement state. Refresh the page to view the updated status. When the request completes, the status changes to **Advertised**.

## Viewing BYOIP Range Addresses

You can view the individual IP addresses in a range from the **BYOIP** page.

**To view the IP addresses in a range:**

1. From the navigation menu, click **Network > BYOIP**.
2. In the row of the range, click its **Total IPs** value, or open the actions menu and select **Manage IPs**. The IP panel opens showing the addresses.

## Using BYOIP Addresses in Network Configurations

Use a BYOIP address allocated to your account in the applicable Network Rules or Remote Port Forwarding configuration. Make sure the range is advertised to make its IP addresses reachable over the Internet. Provisioning the range alone does not make the addresses reachable through Cato.

* To egress selected traffic with a BYOIP address, configure the **NAT** routing method in a Network Rule and select the address under **Allocated IPs**. See [How to Configure a Network Rule to Egress Traffic](https://knowledge.catonetworks.com/docs/en/how-to-configure-a-network-rule-to-egress-traffic).
* To forward inbound traffic to an internal host, select the address as the **External IP** in a Remote Port Forwarding rule. See [Configuring Remote Port Forwarding for the Account](https://knowledge.catonetworks.com/docs/en/configuring-remote-port-forwarding-for-the-account).

## Withdrawing a Range

Withdraw a range to stop its Internet advertisement while retaining the range and its configuration in Cato. After withdrawal, you can advertise the range again or request its deletion.

> **Warning!**
>
> Withdrawing a range interrupts Internet traffic that uses its IP addresses. CMA allows withdrawal even when these addresses are used in Network Rules or Remote Port Forwarding configurations. Withdrawal does not remove these configurations.

**To withdraw a range:**

1. From the navigation menu, click **Network > BYOIP**.
2. Locate a range with the **Advertised** status.
3. Open the range's actions menu and select **Withdraw**.
4. Confirm the withdrawal request.

The status changes to **Pending withdraw**. When the request completes, the status changes to **Withdraw**.

## Deleting a Range

Delete a range when you no longer want to manage it in Cato. Deletion starts deprovisioning and removes the range and its associated allocated IP entries when the request completes.

Before deleting an advertised range, withdraw it and wait for the **Withdraw** status.

**To delete a range:**

1. From the navigation menu, click **Network > BYOIP**.
2. Locate the range with the **Provisioned** or **Withdraw** status.
3. Open the range's actions menu and select **Delete**.
4. Confirm the deletion request.

The range enters **Pending deprovisioning**. When the request completes, the range and its associated IP entries are removed.

## Related Articles

* [Allocating IP Addresses for the Account](https://knowledge.catonetworks.com/docs/en/allocating-ip-addresses-for-the-account)
* [How to Configure a Network Rule to Egress Traffic](https://knowledge.catonetworks.com/docs/en/how-to-configure-a-network-rule-to-egress-traffic)
* [Configuring Remote Port Forwarding for the Account](https://knowledge.catonetworks.com/docs/en/configuring-remote-port-forwarding-for-the-account)