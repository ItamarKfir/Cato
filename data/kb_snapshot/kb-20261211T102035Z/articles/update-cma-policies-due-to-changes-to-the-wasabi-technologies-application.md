> Note:
>
> Updated rollout date to December 6, 2026

In the [App Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog), the Wasabi Technologies application will be added to the **Online Storage** category. Starting on December 6, 2026, we are adding Wasabi Technologies to the **Online Storage** category.

This change means that Wasabi Technologies will:

* Now be matched by rules that reference the **Online Storage** category

This update changes how the [Application Control](https://knowledge.catonetworks.com/docs/managing-the-application-control-policy), [Data Control](https://knowledge.catonetworks.com/docs/creating-the-data-control-policy), [File Control](https://knowledge.catonetworks.com/docs/creating-file-control-rules-in-the-application-control-policy), [Internet Firewall](https://knowledge.catonetworks.com/docs/managing-the-internet-firewall-policy), and [TLS Inspection](https://knowledge.catonetworks.com/docs/configuring-tls-inspection-policy-for-the-account) policies apply to Wasabi Technologies traffic for rules that contain the **Online Storage** category.

To ensure Wasabi Technologies traffic is controlled to meet your requirements, you must review rules in the policies above before December 6, 2026.

**Note:** [Content updates to the Cato PoPs](https://knowledge.catonetworks.com/v1/docs/understanding-rollout-to-the-cato-cloud#updating-the-cato-cloud) are gradually rolled out to the PoPs over two weeks.

## What is the Impact to my Account?

Starting from December 6, 2026:

* Wasabi Technologies will be added to the **Online Storage** category
* Rules that match on the **Online Storage** category will begin applying to Wasabi Technologies

For example, a rule that blocks the **Online Storage** category will start blocking Wasabi Technologies traffic.

## What Updates do I Need to Make to My Account?

You need to review the Application Control, Data Control, File Control, Internet Firewall, and TLS Inspection policies and identify rules that contain:

* The **Online Storage** category — starting from December 6, 2026, this rule will apply to Wasabi Technologies

Please use the [Cato Ask AI agent](https://knowledge.catonetworks.com/docs/what-is-cato-s-ask-ai-agent) in the CMA to help identify rules, objects, and entities that are impacted by this change. AI can make mistakes, and we recommend that you also validate that there is no impact to traffic flows. You can copy and paste the following prompt into Ask AI:

---

> Wasabi Technologies will be added to the Online Storage category.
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