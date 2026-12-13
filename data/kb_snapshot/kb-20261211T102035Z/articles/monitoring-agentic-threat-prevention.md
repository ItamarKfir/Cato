## Overview

Agentic Threat Prevention identifies suspicious activity, applies temporary controls to reduce the attack surface, and enforces those controls inline on host connections through Cato PoPs. You can investigate the suspicious behavior, review the controls applied to each host, and identify which restricted actions were blocked. For more information, see [What is Agentic Threat Prevention?](https://knowledge.catonetworks.com/docs/what-is-agent-threat-prevention)

The **Agentic Threats** page lets you monitor activity at each stage of the prevention flow. The page summarizes suspicious behaviors, applied controls, and mitigated threats per host across your environment. Its widgets help you understand what the agent detected, why it responded, and which protections were enforced.

## Monitoring Tasks

* Review suspicious behaviors the AI agents identified, and the reasoning and context behind each detection, including an AI summary of activity on each host
* Track the dynamic controls currently enforced and those that were adjusted or removed as behavior changed
* Understand the threats that were mitigated and their potential impact on your environment

## Understanding How Agentic Threat Prevention Works

Use the three stages of Agentic Threat Prevention to understand how suspicious activity leads to applied controls and blocked actions:

* Contextual detection: Review **Suspicious Behavior** to investigate detections and identify the hosts involved
* Attack surface reduction: Review **Activated Controls** to see which restrictions apply to a host and whether controls are active or expired
* Real-time enforcement: Review **Mitigated Threats** to identify restricted actions that were blocked

AI agents continuously analyze activity for suspicious patterns. Cato PoPs enforce active controls inline on host connections.

For details about the detection methods and how controls are applied, see [What is Agentic Threat Prevention?](https://knowledge.catonetworks.com/docs/what-is-agent-threat-prevention)

## Getting Started with the Agentic Threats Page

The **Agentic Threats** pagelets you monitor activity at each stage of the prevention flow. It consists of three key components:

* **Animation and Summary Table:** The animation illustrates each stage of the prevention flow and shows the number of actions and impacted hosts at that stage. Clicking each stage of the prevention flow filters the summary table to data specific to that stage. The table then displays an overview of the suspicious behavior or actions taken by Agentic Threat Prevention.
* **Details Panel:** Select an entity in the Summary Table to open the details panel. The panel provides additional information about the entity, including an AI-generated summary of the activity detected on the host.
* **Sankey Diagram:** Shows how hosts progress through each stage of the prevention flow. The diagram provides context for each host by showing the preceding detection or control and the resulting outcome.

### Use Case - Investigating a Mitigated Attack

Company ABC’s security team notices mitigated threat activity on the **Agentic Threats** page. An analyst uses the prevention flow animation to see how Agentic Threat Prevention identified suspicious behavior, applied controls, and blocked the threat before it could progress.

The analyst selects the impacted host to open the Details panel. The AI-generated summary explains the suspicious activity, the reasoning behind the detection, the controls applied, and the threat that was mitigated. The timeline helps the administrator review the sequence of events and understand how the activity developed.

To investigate further, the analyst uses the Sankey diagram to trace the host through each stage of the prevention flow. This provides a complete view of the relationship between the suspicious behavior, the activated controls, and the outcome. Within minutes, the analyst understands what the agent detected, why it responded, which protections were enforced, and whether the threat was neutralized. This reduces investigation time while preserving the context and audit trail required for administrative review.

### Accessing the Agentic Threats Page

In the navigation menu, under **General**, select **Agentic Threats**.

### Understanding the Animation and Summary Table

The animation illustrates the actions taken by Agentic Threat Prevention across your network. Use the animation to understand where activity appears in the prevention flow

![Agentic Threats animation and prevention flow summary.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-animation-2026-11.png)

* **AI Findings:** This section displays the reasoning for the AI agent as it monitors behaviors on hosts in your network
* **Prevention Flow:** Displays the volume of activity and the number of hosts impacted at each stage of the prevention flow
* **Suspicious Behavior:** The number of times Agentic Threat Prevention identified suspicious activity using Real-Time Context Prevention or agentic analysis
* **Activated Controls:** The number of times automatic controls have been applied to restrict risky actions on hosts to prevent an attack from progressing. The host count reflects only hosts with active controls.
* **Mitigated Threats:** The number of times a risky action was taken and blocked in real time to mitigate threats.
* **Block/Monitor:** Based on your configuration, the number of times an action was blocked or monitored. For more information, see [Managing Agentic Threat Prevention](https://knowledge.catonetworks.com/docs/managing-dynamic-prevention).

In the example above, the AI agent identified four suspicious behaviors across 15 hosts. It activated 24 controls on those hosts, with three hosts with active controls. Among the hosts with active controls, the agent mitigated three threats across two hosts, while one host remains protected with no threats detected yet.

Clicking each stage of the prevention flow filters the summary table to data specific to that stage. The table then displays an overview of the suspicious behavior or actions taken by Agentic Threat Prevention. Use the summary table to review impacted behaviors, controls, threats, and hosts

#### Summary Table - Suspicious Behavior

![Suspicious Behavior summary table.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-suspicious-behavior-2026-11.png)

* **Suspicious Behavior Tab:** Displays the behaviors considered suspicious
* **Hosts With Suspicious Behavior Tab:** Displays the hosts the suspicious behavior was detected on. Clicking on a host opens the panel

#### Summary Table - Activated Controls

![Activated Controls summary table showing active and expired controls.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-activated-controls-2026-11.png)

* **Controls Tab:** Displays the controls that the agent has applied, the suspicious behavior the control detected, and the current status of the controls. Clicking on a suspicious behavior or host control status opens the panel. In the example above, the Rclone Download control was applied because of the two observed suspicious behaviors across 15 hosts. That control expired on 14 of those hosts and is still active on 1
* **Hosts With Active Controls Tab:** Displays the hosts that have active controls applied to them. Clicking on a host opens the panel

#### Summary Table - Mitigated Threats

![Mitigated Threats summary table.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-mitigated-threats-2026-11.png)

* **Threats Tab:** Lists the mitigated threats and shows how many hosts were impacted by each threat
* **Hosts with Mitigated Threats Tab:** Lists the hosts where Agentic Threat Prevention mitigated one or more threats

### Understanding the Details Panel

Selecting a link in a Summary table opens the Details panel with related information. From the **Suspicious Behavior** table, you can review the controls applied in response. From the **Activated Controls** table, you can review the suspicious behavior that triggered each control.

The Details panel is primarily used to investigate hosts. Select a host in a Summary table to open the panel, which contains three tabs:

#### Host Details

A high-level summary of the host, including an AI-generated summary. This is a natural language description with rich context of what Agentic Threat Prevention identified, which controls it applied, and, when relevant, which threats it mitigated:

![Host Details with AI-generated activity summary.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-host-details-2026-11.png)

#### Timeline

The timeline of activity on the host:

![Host activity timeline.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-timeline-2026-11.png)

#### Agentic Threat Prevention

Shows how the attack progressed through each stage of the prevention flow. Select a stage to update the table with the corresponding information.

![Agentic Threat Prevention flow for a host.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-host-prevention-flow-2026-11.png)

Select the **Activated Controls** stage to review controls applied to the host, including those that are no longer active. Check **Control Status** to see each control’s current state. Hover over an active control’s status to view its expiration date and time. Control duration varies by type.

![Controls Applied table showing Control Status and an expiration tooltip.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-control-status-2026-11.png)

### Understanding the Sankey Diagram

![Sankey summary of suspicious behavior, controls, and mitigated threats across hosts.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/atp-sankey-diagram-2026-11.png)

The Sankey diagram summarizes suspicious behavior, applied controls, and mitigated threats across hosts in your environment. Its connecting paths show how groups of hosts progress through the prevention flow. Select a stage to view the corresponding details in the table.

You can also view this summary as a table and follow links to open the Details Panel for further investigation.