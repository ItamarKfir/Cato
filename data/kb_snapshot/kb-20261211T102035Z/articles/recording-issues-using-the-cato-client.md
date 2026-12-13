This article explains how to use the Cato Client to record issues to help Cato Support troubleshoot the issues.

## Overview

Sometimes users experience issues while using the Client and Cato needs the logs to help understand and resolve the issue. The Client Self Service tool records data on the device while the user replicates the issue. The logs from this recording can then be provided to the Support team. By receiving only the data from the period when the issue was replicated, the Support team can quickly identify the exact issue reducing the need for additional questions. The recording can last for up to five minutes.

### Use Case - Supporting Troubleshooting

A user tries to connect to the network from the Client, however cannot progress past the authentication stage. To help review and troubleshoot the issue, the user starts the recording on the Client and then replicates the issue. The self service tool records the device data and then saves it to logs which are uploaded to the Cato Support team to investigate.

The logs show that the device does have the required certificate to match the Client Connectivity Policy. The admin can now resolve the issue and install the certificate.

### Prerequisites

* Supported on Windows and macOS Clients.
* While recording, the Client must have internet access to upload logs to Cato Support

### Clearing Cache

For users authenticating with a browser embedded in the Client, clearing the cache and cookies could help resolve issues with authenticating.

To clear cookies, click **Clear Cache** and try again to connect.

**Note:** The **Clear Cache** option is not available when the Client is configured to [authenticate with an external browser](/v1/docs/configuring-the-authentication-policy-for-cato-clients).

### Recording Issues with the Cato Client

Users can record Client issues and upload or send the logs to the Cato Support team.

**To record an issue:**

![client_recording_support.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/29380750374685.jpeg)

1. From the Client, on the **Support** screen, click **Record Issue**.
2. In the **Record Client Issues** pop-up window, click **Start Recording**.
3. Replicate the issue on the Windows device.
4. On the **Support** screen, click **Stop Recording**.
5. Send the log files to the Cato Support team.

   The user can send the logs to the Cato Support team as follows:

   * **Upload the logs** - In the **Recording is Ready** pop-up window, click **Send Logs to Support**. Once the logs are uploaded, the user is provided with a reference ID. Send this ID in a ticket to the Support team as a reference to your logs.
   * **Download the logs** - In the **Recording is Ready** pop-up window, click the file link. Once the logs are downloaded, the user can email the file to their admin to provide in a ticket to the Support team.

   ![Recording_complete.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/29380736353181.png)

### When to Use Record Client Issues or Send Device Logs

The Cato Client provides two options for sending troubleshooting information to Support: **Record Client Issues** and **Send Device Logs to Support**.

Choose the option based on whether the issue must be reproduced to capture useful diagnostic data. If Support needs to see what happens when the issue occurs, use Record Client Issues. Otherwise, use Send Device Logs to Support.

#### Record Client Issues

Use [**Record Client Issues**](/v1/docs/recording-issues-using-the-cato-client) when the issue must be captured while it is occurring. Start the recording, reproduce the issue, and then stop the recording.

Use this option for issues such as:

* Connectivity to resources
* Connectivity to the Cato Cloud
* Session establishment or stability
* Office Mode issues
* Authentication or login issues

Recording the issue captures diagnostic data from the time the problem occurs.

#### Send Device Logs to Support

Use [**Send Device Logs to Support**](/v1/docs/collecting-client-logs) when reproducing the issue is not required.

Use this option for issues such as:

* General Client behavior
* Configuration-related investigations
* Feature validation
* Other non-connectivity issues

This option sends the existing Client logs directly to Support for analysis.