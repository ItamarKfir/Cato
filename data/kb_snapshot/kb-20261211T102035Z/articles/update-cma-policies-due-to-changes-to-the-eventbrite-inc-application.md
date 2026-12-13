> Note:
>
> Updated rollout date to December 6, 2026

In the [App Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog), the Eventbrite, Inc. application is currently a member of the **Media Streams** and **Social** categories. Starting from December 6, 2026, we are updating the categories of Eventbrite, Inc.: removing it from the **Media Streams** and **Social** categories and adding it to the **Entertainment** category.

This change means that Eventbrite, Inc. will:

* No longer be matched by rules that reference the **Media Streams** category
* No longer be matched by rules that reference the **Social** category
* Now be matched by rules that reference the **Entertainment** category

This update changes how the [Application Control](https://knowledge.catonetworks.com/docs/managing-the-application-control-policy), [Data Control](https://knowledge.catonetworks.com/docs/creating-the-data-control-policy), [File Control](https://knowledge.catonetworks.com/docs/creating-file-control-rules-in-the-application-control-policy), [Internet Firewall](https://knowledge.catonetworks.com/docs/managing-the-internet-firewall-policy), [TLS Inspection](https://knowledge.catonetworks.com/docs/configuring-tls-inspection-policy-for-the-account), and [WAN Firewall](https://knowledge.catonetworks.com/docs/managing-the-wan-firewall-policy) policies apply to Eventbrite, Inc. traffic for rules that contain the **Media Streams** category or the **Social** category or the **Entertainment** category.

To ensure Eventbrite, Inc. traffic is controlled to meet your requirements, you must review rules in the policies above before December 6, 2026.

**Note:** [Content updates to the Cato PoPs](https://knowledge.catonetworks.com/v1/docs/understanding-rollout-to-the-cato-cloud#updating-the-cato-cloud) are gradually rolled out to the PoPs over two weeks.

## What is the Impact to my Account?

Starting from December 6, 2026:

* Eventbrite, Inc. will be removed from the **Media Streams** and **Social** categories and added to the **Entertainment** category
* Rules that match on the **Media Streams** category will stop applying to Eventbrite, Inc.
* Rules that match on the **Social** category will stop applying to Eventbrite, Inc.
* Rules that match on the **Entertainment** category will begin applying to Eventbrite, Inc.

For example, a rule that blocks the **Entertainment** category will start blocking Eventbrite, Inc. traffic.

## What Updates do I Need to Make to My Account?

You need to review the Application Control, Data Control, File Control, Internet Firewall, TLS Inspection, and WAN Firewall policies and identify rules that contain:

* The **Media Streams** category — starting from December 6, 2026, this rule will no longer apply to Eventbrite, Inc.
* The **Social** category — starting from December 6, 2026, this rule will no longer apply to Eventbrite, Inc.
* The **Entertainment** category — starting from December 6, 2026, this rule will apply to Eventbrite, Inc.

Please use the [Cato Ask AI agent](https://knowledge.catonetworks.com/docs/what-is-cato-s-ask-ai-agent) in the CMA to help identify rules, objects, and entities that are impacted by this change. AI can make mistakes, and we recommend that you also validate that there is no impact to traffic flows. You can copy and paste the following prompt into Ask AI:

---

> Eventbrite, Inc.'s App Catalog categories are changing: it will be removed from Media Streams and Social and added to Entertainment.
>
> Please review my existing policies and identify how this change will affect them. Look for rules referencing any of the mentioned apps or categories. Look in all policy types.
>
> For each affected policy and rule:
>
> * Explain why the rule will be impacted.
> * Specify exactly what change, if any, I should make to the rule.
> * Explain the expected behavior after the change.
>
> Please review all of my policies and rules so that no potential impact is missed. If a rule does not require any changes, no action is needed.