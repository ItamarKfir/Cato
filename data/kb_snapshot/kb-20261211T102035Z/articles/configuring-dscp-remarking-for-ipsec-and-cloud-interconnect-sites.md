## Overview

Use DSCP remarking to extend your Cato bandwidth priorities to downstream networks so routers and providers can prioritize traffic according to the priorities you configure in Cato. DSCP remarking lets the Cato PoP set a DSCP value on downstream traffic it sends toward your IPsec and Cloud Interconnect sites. You map each bandwidth priority to a DSCP value, so the priorities you define in Cato are carried in the packets themselves. Routers and provider networks can then enforce the same QoS policy for end-to-end consistency.

You can configure DSCP remarking in the account-level bandwidth management settings, and also in site-level settings when overriding the account values is required. The account-level configuration applies to every supported site that does not have overriding values configured.

This is a recommended workflow for configuring DSCP remarking:

1. Configure your [account-level bandwidth management profiles](https://knowledge.catonetworks.com/docs/configuring-bandwidth-management-profiles) and [site-level overrides](https://knowledge.catonetworks.com/docs/overriding-bandwidth-management-profiles-for-a-site).
2. For each profile on the account-level, configure DSCP remarking values.
3. Configure site-level DSCP remarking values only for sites with providers that require different mappings.

### How Cato DSCP Remarking Works

The Cato PoP marks downstream traffic with the DSCP value you map to its bandwidth priority. The site connection type determines which IP headers the PoP marks and where routers and providers can use those markings to prioritize traffic.

For IPsec sites, the PoP marks the inner IP header. You can optionally also mark the outer IP header with the same DSCP value so devices along the tunnel path can prioritize the encrypted traffic. The inner header retains its marking after decryption, allowing the network behind the tunnel endpoint to apply QoS even if a provider along the tunnel path rewrites or clears the outer header’s DSCP value.

For Cloud Interconnect sites, traffic has a single IP header. The PoP marks this header before handing the traffic to the provider, allowing the provider to prioritize traffic according to your DSCP mappings.

![Where the DSCP value is written, for IPsec and Cloud Interconnect sites](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/base64-converted-image-1796221921640.png)

### Supported Site Types

* DSCP remarking is supported for IPsec and Cloud Interconnect sites. Socket sites are not supported.

## Configuring DSCP Remarking for the Account

Use the account Bandwidth Management page to define DSCP remarking values in existing bandwidth management profiles. Account-level values apply to every supported site that does not have overriding settings. Multiple profiles can have the same DSCP value.

For IPsec sites, the PoP marks the inner IP header whenever a DSCP value is configured. You can also mark the outer IP header with the same value. To decide whether to enable this option, consider where QoS is applied:

* Leave outer IP header marking disabled if the tunnel endpoint passes decrypted traffic to the network that applies QoS. That network uses the DSCP value in the inner IP header.
* Enable outer IP header marking if a device along the tunnel path applies QoS to encrypted traffic, for example when the tunnel runs directly from the PoP to a provider’s CE router.

**Note**: Outer IP header marking is not available for Cloud Interconnect sites.

This is an example mapping of bandwidth profiles to DSCP remarking values. Your priorities and your provider’s classes may differ.

| Bandwidth priority | Traffic | DSCP Remarking |
| --- | --- | --- |
| P10 | Voice | EF (46) |
| P20 | Video conferencing | AF41 (34) |
| P30 | Business-critical apps | AF31 (26) |
| P40 | General business traffic | AF21 (18) |
| P255 (Default) | Everything else | None (Default) |

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/DSPC Remarking(4).png)

**To configure DSCP remarking for the account:**

1. From the navigation menu, click **Network > Bandwidth Management**.

2. Click in the row of the priority you want to mark.The **Edit Bandwidth** panel opens..

* The default priority P255 can’t be edited.

3. In **DSCP Remarking**, select a value from the dropdown list.

* Values are shown as Class (Decimal), for example **EF (46)**, from lowest to highest. The **None (Default)** option leaves the packet’s DSCP as is. To force a value of 0, select CS0 (0).  
  **Note:** **None** turns remarking off for that priority. **CS0 (0)** actively rewrites the value to 0, which clears markings set upstream.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/DSPC Edit Bandwidth panel(1).png)

4. (IPsec sites only): Optionally select **Apply the same DSCP value to the outer IP header**.
5. Click **Apply** and then click **Save**. The DSCP settings are saved to the profile and appear in the **DSCP Remarking** column.

## Overriding DSCP Values for a Site

Configure site-level DSCP remarking values for sites with providers that require different mapping, for example, when it sits behind a provider with its own DSCP plan.

**To override DSCP values for a site:**

1. From the navigation menu, click **Network > Sites** and select the site.
2. From the navigation menu, click **Site Configuration > Bandwidth Management**.
3. Click on the priority you wish to override. The **Edit Bandwidth** panel opens.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/DSCP Site Override.png)

4. Set the **Override** slider to enable.
5. In **DSCP Remarking**, select a value from the dropdown list.  
   Values are shown as Class (Decimal), for example **EF (46)**, from lowest to highest. The **None (Default)** option leaves the packet’s DSCP as is. To force a value of 0, select CS0 (0).  
   **Note:** **None** turns remarking off for that priority. **CS0 (0)** actively rewrites the value to 0, which clears markings set upstream.

6. (IPsec sites only): Optionally select **Apply the same DSCP value to the outer IP header**.
7. Click **Apply** and then click **Save**. The DSCP settings are saved to the profile and appear in the **DSCP Remarking** column.

## Notes and Limitations

* Only traffic the Cato PoP sends toward the site is marked. Upstream traffic from the site keeps whatever marking it has.
* Cato assigns priorities with Bandwidth Management as before. It doesn’t read incoming DSCP values to classify traffic, and QoS inside the Cato Cloud is unchanged.
* For IPsec sites, marking only the outer header isn’t supported.
* Providers on the path between the PoP and the site may rewrite or clear the outer header’s DSCP. The inner header isn’t affected.
* Until a new flow is classified, its first packets may carry the highest priority’s DSCP value. Later packets carry the value for the flow’s actual priority.
* Cato marks its own tunnel system traffic with CS6 (48).