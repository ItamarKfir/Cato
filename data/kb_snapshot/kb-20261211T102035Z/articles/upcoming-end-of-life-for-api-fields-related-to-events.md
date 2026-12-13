> Note:
>
> This schema change has been delayed. For more information, see [Update to End of Life Announcement for API Fields Related to Events](/v1/docs/update-to-end-of-life-announcement-for-api-fields-related-to-events).

Cato is announcing the End of Life (EoL) of some fields related to events that are used in the `appStats` API query and others. For more information on where these fields are used, see the [Cato Networks GraphQL API Reference.](https://api.catonetworks.com/documentation/#definition-EventFieldName)

The table below shows the impacted fields and an alternative supported field.

Most of these fields will be declared EoL from December 1st, 2024. The `vpn_user_id` field will be declared EoL from September 1st, 2024.

After these dates, the fields will no longer be available in the Cato API

## Fields Declared End of Life

These are the fields that are declared EoL:

|  |  |
| --- | --- |
| **Field Name** | **Alternative Supported Field** |
| application | application\_name application\_id |
| custom\_categories | custom\_category\_id |
| custom\_category | custom\_category\_namecustom\_category\_id |
| dest\_site | dest\_site\_name dest\_site\_id |
| device\_posture\_profiles | device\_posture\_profile |
| parent\_pid | src\_process\_parent\_pid |
| pid | src\_pid |
| process\_path | src\_process\_path |
| rule | rule\_name rule\_id |
| src\_site | src\_site\_name src\_site\_id |
| vpn\_user\_id  Note: EoL Sept. 1 2024 | user\_id |

## What is the Impact to my Account?

After the EoL date, the API fields will no longer be available in the relevant API queries. This can have the following impacts:

* Running an API query with EoL fields will likely return an error. For example, in the `events` query, if you use the `rule` field in a filter, the query will fail and an error will be returned.
* If you have analytics or workflows that rely on these EoL fields, there could be changes in behavior. For example, a SIEM widget doesn't display accurate data.

You can use the alternative fields in the table above to accurately retrieve the relevant data.

## What Changes Do We Need to Make?

If you are using these fields in your automation flows, migrate to the suggested alternative fields before the EoL date.

If you are not using any fields that will be declared EoL, no changes are required and there is no impact on your Cato API queries.

## Who Do I Talk to If I Have Questions?

Please contact [Support](https://support.catonetworks.com/hc/en-us/requests/new).