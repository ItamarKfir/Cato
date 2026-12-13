## Overview

Agentic Threat Prevention stops multi-stage attacks, including autonomous, AI-driven attacks, by applying controls that reduce the attack surface and block the attacker's next step.

It combines real-time detection of suspicious activity sequences with AI agents that reason over your network's activity. When it identifies suspicious behavior, it automatically applies temporary controls to the impacted host, enforced inline in the Cato PoPs.

With Agentic Threat Prevention, you can:

* Stop multi-stage and AI-driven attacks before they progress, with protection adapted to your environment
* Reduce the attack surface automatically, without manual intervention
* Enforce controls on host traffic that passes through Cato PoPs
* Stay in control, with full visibility into every control applied and when it expires

## Understanding the Threat of Frontier AI

AI agents can now plan, execute, and adapt multi-stage attack chains on their own, from reconnaissance through lateral movement to exfiltration. They speed up vulnerability discovery, tailor tactics in real time to evade defenses, and run attacks at growing speed and scale.

AI helps attackers discover vulnerabilities and find ways into your network faster and at lower cost. Once inside, they still rely on established tools and protocols to explore the network, move laterally, establish remote access, or exfiltrate data. AI accelerates these actions, but their underlying methods remain largely unchanged. Agentic Threat Prevention targets this post-exploitation activity, using context to identify suspicious behavior and restrict the actions an attacker needs to progress.

Agentic attacks introduce three challenges:

* Machine speed: Attacks execute and progress faster than human-driven response workflows can react
* Adaptability: AI-driven attackers iterate continuously, changing tactics after each failed attempt until they find a path that succeeds
* Autonomy: Attack chains plan and execute without a human in the loop

Agentic Threat Prevention focuses on post-exploitation activity. It uses environment-specific context to identify emerging attack paths and applies controls to block subsequent attack steps.

## How Agentic Threat Prevention Protects Your Network

Agentic Threat Prevention identifies suspicious activity, applies controls that restrict an attacker’s next steps, and enforces those controls on host connections through Cato PoPs.

![Three stages of Agentic Threat Prevention, highlighting detection of previously unseen attack paths.](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/agentic-threat-prevention-three-stages-v2.png)

### 1. Contextual Detection

Agentic Threat Prevention combines two complementary detection layers to identify known suspicious attack sequences and uncover previously unseen attack paths:

* Real-Time Context Prevention provides immediate detection of known suspicious attack sequences. It applies controls when activity both matches a known sequence and deviates from the host’s baseline.
* Agentic analysis uses AI agents powered by a frontier large language model (LLM) to identify suspicious chains of activity, including previously unseen attack paths. The agents regularly review network flow metadata and security signals, correlate activity across users, hosts, sites, applications, and other entities, and compare it with historical patterns.

The agents use each host’s baseline to evaluate activity sequences, timing, first-seen events, and signals from multiple security engines in context. For example, downloading a binary file may be normal for an IT administrator but suspicious for a user with no history of that behavior.

The layers reinforce each other. Cato Research validates suspicious patterns identified through agentic analysis and creates detection signatures that expand Real-Time Context Prevention’s coverage.

### 2. Attack Surface Reduction

When either detection method identifies suspicious behavior, Agentic Threat Prevention automatically applies temporary, dynamic controls to the host. These controls restrict the services, actions, or access paths an attacker needs to progress, based on Cato Research’s analysis of breach scenarios.

Both detection methods can apply additional controls as they identify further suspicious activity. Controls can be adjusted or removed as behavior changes, and each control has an expiration time. You can review expiration times on the **Agentic Threats** page and in Agentic Threat Prevention events.

### 3. Real-Time Enforcement

Cato PoPs enforce active controls inline on host connections as traffic passes through the Cato network. When a host attempts an action restricted by an active control, the connection is blocked and recorded as a mitigated threat.

To investigate suspicious behavior, review applied controls, and identify blocked actions, see [Monitoring Agentic Threat Prevention](https://knowledge.catonetworks.com/docs/monitoring-agentic-threat-prevention).

Block events triggered by Agentic Threat Prevention also contribute to the user’s risk score. For more information, see [Understanding the User Risk Level](https://knowledge.catonetworks.com/docs/understanding-the-user-risk-level).

## Use Case - Stopping an Attack Before Remote Access

In this example, an employee at Company ABC installed what looked like a productivity tool. In the background, the tool scanned internal resources, queried applications the user had never accessed, and prepared the host for persistent remote access. This activity was unusual for the user and had never occurred on the host.

Agentic Threat Prevention flagged the activity as suspicious behavior and applied controls to the host, restricting connections made by remote-access tools such as AnyDesk. When the tool then tried to connect, the connection was blocked and recorded as a mitigated threat. Without remote access, the attack stopped before further tools, payloads, or instructions could be delivered. No manual intervention was needed.

## How Agentic Threat Prevention Complements Existing Security Engines

Cato’s existing security engines detect malicious actions and traffic and enforce the corresponding protections. Agentic Threat Prevention builds context across multiple traffic flows and security events to identify suspicious sequences of activity. It uses this context to apply controls that restrict the actions an attacker needs to progress.

|  | Existing security engines | Agentic Threat Prevention |
| --- | --- | --- |
| Detection context | Individual actions or traffic flows | Related activity across multiple traffic flows and security events |
| Question asked | Is this action malicious? | Is this host's activity suspicious enough to require restricting its access? |
| Response | Block the malicious action | Restrict the actions an attacker would need next, such as remote-access tools, remote execution, or exfiltration tools |
| Scope | Every connection that matches | Only the suspicious host, and only the next attack step |

### Limiting the Scope of Controls

Agentic Threat Prevention applies controls to hosts with suspicious activity to restrict subsequent attack steps. When a host attempts an action restricted by an active control, the action is blocked and recorded as a mitigated threat. The host's controls can then be tightened further.

## License Requirements

* For Cato customers with an Advanced Threat Prevention license active from before August 2026, Agentic Threat Prevention is included until that license expires.
* For other Cato customers, Agentic Threat Prevention requires both of the following:

  + An Agentic Threat Prevention license
  + Either a Threat Prevention or Advanced Threat Prevention license