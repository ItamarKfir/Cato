## Overview

SDP users are assigned an internal Cato ID as part of the Cato Management Application and Cato’s APIs. To support upcoming features and enhancements, Cato is creating new internal IDs for SDP users.

Starting on June 4, 2023, we are assigning a new internal ID to each SDP user. It’s possible that these new IDs will have an impact on API scripts and queries for SDP users that are hard-coded for the previous IDs.

We recommend that you review the API scripts and make sure that they aren’t hard-coded to use the existing internal ID for SDP users.

## What Changes Do We Need to Make?

Review the scripts and settings for Cato’s API queries and make sure that they are not using the internal ID for SDP users.

Customers that created long term SDP user analytics with the entityLookup and/or accountSnapshot APIs might use the SDP user IDs. Customers that use the eventsFeed API are not impacted.

## What Is the Impact to My Account?

After June 4, 2023, dashboards or historical analytics that are hard-coded for the previous internal IDs for SDP users may experience issues or might not behave as expected.

These are the API types that are changing:

* [AccountMetrics](https://api.catonetworks.com/documentation/#definition-AccountMetrics) (id)
* [AccountSnapshot](https://api.catonetworks.com/documentation/#definition-AccountSnapshot) (id)
* [AppStatsFieldName](https://api.catonetworks.com/documentation/#definition-AppStatsFieldName) (src\_site\_id & dest\_site\_id)
* [Entity](https://api.catonetworks.com/documentation/#definition-Entity) (id)

  + Type = vpnUser
* [EventFieldName](https://api.catonetworks.com/documentation/#definition-EventFieldName) (src\_site\_id & src\_or\_dest\_site\_id)

## Who Do I Talk to If I Have Questions?

Please contact [Support](https://support.catonetworks.com/hc/en-us/requests/new "https://support.catonetworks.com/hc/en-us/requests/new").