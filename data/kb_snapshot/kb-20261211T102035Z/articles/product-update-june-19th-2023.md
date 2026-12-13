## New Features & Enhancements

* **Security Update - IPS Protection for MOVEit Vulnerability:** On June 9th, 2023, Cato deployed a protection for the IPS service to protect against an exploit leveraging CVE-2023-34362 found in Progress MOVEit software. (See this [blog post](https://www.catonetworks.com/blog/cato-protects-against-moveit-vulnerability-cve-2023-34362/ "https://www.google.com/url?sa=t&rct=j&q=&esrc=s&source=web&cd=&cad=rja&uact=8&ved=2ahUKEwj-q_Hz48z_AhUKuaQKHdE9C_8QFnoECBgQAQ&url=https%3A%2F%2Fwww.catonetworks.com%2Fblog%2Fcato-protects-against-moveit-vulnerability-cve-2023-34362%2F&usg=AOvVaw05MSM7xvMvgWC9Zf_1Aqx3&opi=89978449") for more information).
* **Anti-Malware Protection Now Includes Encrypted Files:**We enhanced the [Anti-Malware](/v1/docs/configuring-the-anti-malware-policy "/v1/docs/configuring-the-anti-malware-policy") service with the ability to identify and block downloads of encrypted files. This helps secure your organization by preventing users from downloading malicious files disguised as legitimate encrypted files, which is a common technique in ransomware and other cyber attacks.

  + When the Anti-Malware service identifies an encrypted file, it returns a verdict of **Encrypted**

    - Anti-Malware rules set for **All Files** now also include the verdict of **Encrypted**, and block or allow all files that match the rule
    - Previously, Anti-Malware verdicts included **Suspicious** and **Malicious**
  + You can configure an Anti-Malware rule to allow downloading **Encrypted** files to meet the needs of your users
* **Improved Troubleshooting for TLS Inspection:**To help resolve issues related to [TLS Inspection](/v1/docs/configuring-tls-inspection-policy-for-the-account "/v1/docs/configuring-tls-inspection-policy-for-the-account"), we added these enhancements to help understand and resolve untrusted server certificate related issues:

  + Events now include a new field with a better explanation for these issues
  + The **Block/Prompt** page now shows users more information about these issues for them to communicate to you
* **accountMetrics API Supports Specific Sites or SDP Users:**We added an optional **scope** field to the accountMetrics API, which lets you specifically query sites (SCOPE\_SITES) or SDP users (SCOPE\_SDP\_USERS).

  + There is no impact or change to existing queries
  + We recommend that you use this field to avoid potential inconsistencies where specific site and SDP user IDs are provided for a single API query
* **Upcoming Change to eventsFeed Cato API - Ending Support for the Fields Format:** As of July 16th, 2023 Cato will stop supporting the **fields** format for the eventsFeed read-only Cato API.

  + The **fields** format is functionally compatible with the **fieldsMap** or **flatFields** formats
  + No changes or impact to **fieldsMap** or **flatFields** formats
  + We recommend using the **fieldsMap** format for eventsFeed API calls

## PoP Announcements

* **Osaka, Japan:**A second Cato PoP is now available in Osaka.