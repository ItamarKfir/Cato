This article explains how to use the **Posture** page to assess policies and settings in your account, review compliance with Cato’s recommendations, and investigate checks and findings.

## Overview

Cato provides recommended Posture checks and AI-based insights to help you configure policies and features for an optimized, stable, and secure network. Checks assess your account configurations against Cato’s recommendations. Checks are also mapped to compliance frameworks to help you identify configuration gaps and prioritize improvements based on their compliance impact.

The **Posture Check Catalog** lists available checks. You can customize the catalog to control which checks are included in your account assessment.

The **Posture** page contains two tabs:

* **Overview**: Review your account score, score trends, compliance framework coverage, failed checks, and adoption of recommended features
* **Checks**: Filter and group checks or findings, review their compliance mappings, and open the details and recommended actions for an individual check or finding

Some policies include a Posture Recommendation Wizard to simplify creating or updating policies. For more information, see [Understanding Cato Autonomous Policies](/v1/docs/understanding-cato-autonomous-policies).

Checks run automatically every 24 hours. You can rerun some checks immediately by clicking the refresh button; other checks rerun when a policy is updated. To see when a check last ran, open its details.

You can review posture-related events, including score changes and the addition of checks, on the **Events** page. For more information, see [Analyzing Events in Your Network](/v1/docs/analyzing-events-in-your-network).

## Customizing Checks for Your Account

If checks are not relevant to your environment, you can disable them to exclude them from the **Account Score**. In the **Posture Check Catalog**, you can enable or disable individual checks or entire categories, such as **Application Control**. This helps you focus on relevant recommendations and ensures that the score reflects the checks that apply to your account.

> Note:
>
> You must have an Editor role or higher to customize Posture checks. For more information, see [Managing Admin Roles Using RBAC](/v1/docs/managing-admin-roles-using-rbac).

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(265).png)

**To customize which Posture checks run:**

1. From the navigation menu, select **Resources > Posture Check Catalog**.
2. In the **Enable** column, enable or disable the relevant categories or checks. Use the arrow next to a category to expand it and change individual checks.
3. Click **Save**.

## Reviewing the Compliance Level of Your Account

Use the **Overview** tab to assess your account posture, then use the **Checks** tab to investigate the checks and findings that require attention.

**To view the Posture page:**

* From the navigation menu, select **Home > Posture**.

### Understanding How the Account Score Is Calculated

The **Account Score** measures your progress in meeting Posture recommendations. A higher score indicates a lower identified risk level.

Each check has a weight that reflects its potential impact on your organization. The weight combines three factors:

* **Area Criticality (50%)**: How critical the area protected by the check is, such as Security, Access, Network, or Setup
* **Blast Radius (30%)**: How widely a failure can affect your organization, such as the entire account or specific rules
* **Findings (20%)**: The number and severity of findings associated with the check

The account score is calculated as:

Account Score = (Total weight of passed checks / Total weight of all checks included in the assessment) × 100

The **Score Potential Increase** column on the **Checks** tab shows how much your **Account Score** can increase if you update your configuration so that a failed check passes.

### Reviewing Your Posture with Ask AI

You can use Ask AI to review account posture, investigate score changes, and understand how to improve compliance. Ask natural-language questions about current and historical account data to analyze trends. For more information, see [What is Cato’s Ask AI Agent](/v1/docs/what-is-cato-s-ask-ai-agent).

For example, you can ask:

* Why did my score change recently?
* What changed between April 1 and May 1?
* What should I fix today to improve my posture?
* How do I best fix this check?
* What happened recently to this check, and who made the change?
* Show me all disabled or muted posture checks.

### Understanding the Overview Tab

On the **Overview** tab, select **Account Posture** to review recommendations for your Cato account configurations. Select **SaaS Security** to review the posture of connected SaaS applications. For more information about SaaS Security, see [Reviewing the Security Posture of Your SaaS Applications (SSPM)](/v1/docs/understanding-the-security-posture-of-your-saas-applications).

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(266).png)

The **Account Posture** view includes the following widgets:

* **Account Score**: Your overall rating for adherence to Cato’s recommendations, together with the number of passed and failed checks. The score uses weighted checks that account for importance and severity. When comparison data is available, the widget benchmarks your account against companies in your industry, or across industries if industry data is unavailable. You can also share feedback to recommend a check, request an enhancement, or correct your industry.
* **Score Over Time**: Changes in the account score and scores for individual areas. Use the checkboxes to select which scores to display and the time range control to select the period.
* **Score Breakdown**: The score and number of checks for each area, such as **Security**, **Network**, **Access**, and **Setup**. Use the dropdown or click an area to review a more granular breakdown.
* **Compliance Score**: The number of passed checks out of the total checks mapped to each compliance framework. Use this widget to identify gaps in the Cato configurations associated with a framework.
* **TOP 10 Failed Checks**: Failed checks listed by severity, with their finding counts. Use the area dropdown to focus on a specific area.
* **Adoption**: Progress for the checks associated with adopting recommended Cato features. Use the widget’s link to open the corresponding filtered checks in the table.

> Note:
>
> Cato’s best practices support your compliance efforts and provide general guidance. They should not be relied upon as legal advice.

### Understanding the Checks Tab

The **Checks** tab provides a detailed view of checks and their findings. A check evaluates a configuration against a recommendation. A finding identifies an entity evaluated by a check, such as a firewall rule, service, or site.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/image(267).png)

#### Reviewing the Summary Bar

The summary bar at the top of the **Checks** tab includes:

* **Score**: The posture score and a trend chart.
* **Total Checks**: The total number of checks and a breakdown by status, including passed, failed, and dismissed checks.
* **Failed Checks By Severity**: The number of failed checks, broken down by severity.
* **Adoption**: Progress for adoption-related checks. In the SaaS Security view, adoption relates to connected SaaS applications.

#### Selecting Checks or Findings

Use the selectors above the table to choose the scope:

* **All**: Account Posture checks and available SaaS Security checks.
* **Account Posture Checks**: Checks for your Cato account configurations.
* **SaaS Security Checks**: Checks for configurations in connected SaaS applications.

Use the **Checks** and **Findings** controls above the table to switch between one row per check and one row per finding. The **Findings** view lets you investigate individual entities across checks without opening each check separately.

#### Filtering and Grouping Checks and Findings

Use filters to focus on the checks or findings that need attention. You can filter by status, area, category, severity, or compliance framework. For example, set **Status** to **Failed** to investigate failures, or select a compliance framework to review the checks mapped to it. Labels let you focus on checks for specific use cases.

**To filter the table:**

1. From the navigation menu, select **Home > Posture**, and open the **Checks** tab.
2. Select **All**, **Account Posture Checks**, or **SaaS Security Checks**, and choose the **Checks** or **Findings** table view.
3. Click **Filter** and define the field, operator, and value. Add filters as needed to narrow the results.
4. To remove an individual filter, click the **X** on its filter chip. To clear the filters, click the **X** at the right of the filter bar.

You can save a filtered view as a preset and use **Select Preset** to reuse it.

Use **Group By** to organize results, including by compliance framework to review the associated checks in a hierarchy. Click a column heading to change the sort order. Use the column selector at the right of the table header to choose which columns to display.

#### Explanation of the Posture Fields

The fields depend on whether you are viewing checks or findings:

* **Name**: The name of the check in the **Checks** view, or the entity associated with the finding in the **Findings** view.
* **Check Name**: In the **Findings** view, the check associated with the finding.
* **Area**: The area of the Cato Management Application (CMA), such as **Security** or **Network**.
* **Category**: A more specific grouping within an area, such as **LAN Firewall** or **Data Loss Prevention**.
* **Compliance**: The compliance frameworks mapped to a check, including **ISO 27001:2022**, **NIST SP 800-53 Rev. 5**, and **GDPR**. If a check maps to more frameworks than are displayed, hover over the additional-framework indicator, such as **+2**, to view the other frameworks. The **Findings** view also displays the frameworks associated with each finding’s check.
* **Labels**: Labels associated with the check, such as labels for specific use cases. Compliance frameworks appear in the separate **Compliance** column.
* **Findings (failed / total)**: In the **Checks** view, the number of failed findings out of the total findings associated with the check. For example, **2 / 2** indicates that both findings failed.
* **Severity**: The severity of the check or finding. Check severities include **High**, **Medium**, **Low**, and **Informational**. Higher-severity checks have more weight in the account score. Informational checks do not affect the score.
* **Status**: The result of the check or finding, such as **Passed** or **Failed**. Use status filters to focus on the results you want to investigate.

### Viewing the Posture Check Details

On the **Checks** tab, select the **Checks** table view and click a check to open the **Posture Check Review** panel. The panel includes:

* **Details**: The status, description, recommended action, relevant labels, severity, and information about the latest check.
* **Industry Comparison**: The pass rate of other companies in your industry, when comparison data is available.
* **Comments**: A history of status changes and a place to add comments.
* **Link to the policy**: Opens the relevant configuration page so you can address the recommendation.
* **Findings**: Entities associated with the check, such as rule names or site IDs.
* **Guide me**: Uses Ask AI to provide step-by-step instructions for implementing the check. For more information, see [What is Cato’s Ask AI Agent](/v1/docs/what-is-cato-s-ask-ai-agent).
* **Review & Resolve**: Opens the relevant policy page with the Posture Recommendation Wizard. This button is disabled for checks that the wizard cannot resolve.

### Investigating a Finding

Open an individual finding to review the affected entity and the recommended action.

**To investigate a finding from the Checks tab:**

1. From the navigation menu, select **Home > Posture**, and open the **Checks** tab.
2. Select the relevant scope and click **Findings** above the table.
3. Filter the table as needed and click a finding.

   The **Posture Finding Review** panel opens.
4. Review the finding’s **Status**, **Severity**, and **Last Updated** information.
5. Under **Finding Overview**, review the **Entity**, **Entity Type**, **Check Name**, and associated labels. Click **View** next to the check name to review the related check.
6. Review **Recommended Action**. Use the configuration link, such as **Go to LAN Firewall**, to open the relevant page and address the finding.
7. Use **Comments** to review the finding’s history or add a comment.

Use the previous and next arrows at the top of the panel to move between findings. The position indicator shows the current finding’s position in the list.

### Muting or Excluding a Posture Check or Finding

If a check or finding is not relevant to your environment, you can exclude it from the [account score](/docs/reviewing-posture-checks-for-your-account#understanding-the-overview-widgets). Mute a check or finding temporarily, disable a check in the catalog, or dismiss an individual finding.

#### Muting a Posture Check

You can mute a check for 30 days. During this period, it is excluded from the account score.

**To mute a Posture check:**

1. From the navigation menu, select **Home > Posture**, and open the **Checks** tab.
2. In the **Checks** table view, click the check to open the **Posture Check Review** panel.
3. Click the three-dot menu and select **Mute for 30 days**.

#### Excluding a Posture Check

Disable a check that does not apply to your account, such as a DLP check if you do not use Cato DLP. Disabled checks are excluded from the account score.

**To exclude a Posture check:**

1. From the navigation menu, select **Resources > Posture Check Catalog**.
2. Expand the relevant category and disable the check.
3. Click **Save**.

#### Muting or Excluding a Specific Finding

You can mute a specific finding for 30 days or dismiss it to exclude it from the account score.

**To mute or exclude a finding:**

1. From the navigation menu, select **Home > Posture**, and open the **Checks** tab.
2. In the **Checks** table view, click the check associated with the finding.

   The **Posture Check Review** panel opens.
3. Open the check’s **Findings** tab and click the three-dot menu for the relevant finding.
4. Select **Mute for 30 days** to exclude it temporarily, or **Dismiss** to dismiss it.

**To restore a finding:**

1. Disable the associated check in the **Posture Check Catalog**, save the change, then enable the check and save again.

> Note:
>
> For some checks, the remediation wizard combines multiple findings in one rule, such as a rule that blocks risky categories. To pass the check while excluding one finding, remove that item from the rule and apply the rule. Then return to the **Posture** page and dismiss the remaining finding.

## Known Limitations

* For **TLS Inspection > Inspect Recommended Destination** checks, create a separate TLS Inspection rule for each destination.