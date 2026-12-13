In the [App Catalog](https://knowledge.catonetworks.com/docs/using-the-app-catalog), the CargoAi application will be added to the **Generative AI Tools** and **Business Operations AI** categories.

This update changes how the [Internet Firewall](https://knowledge.catonetworks.com/docs/managing-the-internet-firewall-policy) and [Application Control](https://knowledge.catonetworks.com/docs/managing-the-application-control-policy) policies apply to CargoAi traffic for rules that contain the **Generative AI Tools** category or the **Business Operations AI** category.

To ensure CargoAi traffic is controlled to meet your requirements, review rules in the policies above before December 6, 2026.

**Note:** [Content updates to the Cato PoPs](https://knowledge.catonetworks.com/v1/docs/understanding-rollout-to-the-cato-cloud#updating-the-cato-cloud) are gradually rolled out to the PoPs over two weeks.

## What is the Impact to my Account?

Starting from December 6, 2026:

* CargoAi is added to the **Generative AI Tools** and **Business Operations AI** categories.
* A rule that matches either category starts matching CargoAi, including booking, tracking, and wallet traffic.

For example, a rule that blocks the **Generative AI Tools** category will start blocking CargoAi traffic.

## What Updates do I Need to Make to My Account?

Review the Internet Firewall and Application Control policies and identify rules that contain:

* The **Generative AI Tools** category — starting from December 6, 2026, this rule will apply to CargoAi
* The **Business Operations AI** category — starting from December 6, 2026, this rule will apply to CargoAi

If CargoAi should stay available, add an explicit allow rule for CargoAi above a broader block rule on those categories.

Please use the [Cato Ask AI agent](https://knowledge.catonetworks.com/docs/what-is-cato-s-ask-ai-agent) in the CMA to help identify rules that are impacted by this change. AI can make mistakes, and we recommend that you also validate that there is no impact to traffic flows. You can copy and paste the following prompt into Ask AI:

---

> CargoAi will be added to the Generative AI Tools and Business Operations AI categories. Please review my existing policies and identify how this change will affect them. For each affected policy and rule, explain why the rule will be impacted, what change if any I should make, and the expected behavior after the change.