---
question: |-
  You have an Azure storage account named stfin01. The storage account has the configuration shown in the following exhibit.

  A security engineer holds an Azure role that includes the generateUserDelegationKey action. The engineer also holds the Storage Blob Data Reader role on stfin01. The engineer creates a shared access signature (SAS) for the container named reports. The SAS is signed with a user delegation key, grants read permission and hasn't expired. A client app sends a request to read a blob in reports by using this SAS.

  For the following statement, select Yes if the statement is true. Otherwise, select No.

  "The request to read the blob succeeds."
documentation:
  - title: "Prevent Shared Key authorization"
    url: "https://learn.microsoft.com/en-us/azure/storage/common/shared-key-authorization-prevent"
skill_area: "storage-security"
study_guide: "2026-11-30"
archetype: "exhibit-statement"
---

```text
Storage account: stfin01
  Allow storage account key access:    Disabled
  Allow Blob anonymous access:         Disabled
  Minimum TLS version:                 Version 1.2
```

- [x] Yes
  > A user delegation SAS is authorized with Microsoft Entra ID, and Blob Storage permits a request that uses one even when the AllowSharedKeyAccess property is false. The page also recommends this type of SAS where possible.
- [ ] No
  > Turning off account key access blocks requests authorized with Shared Key. That covers a service SAS and an account SAS, because both rely on Shared Key. A user delegation SAS relies on Microsoft Entra ID instead, so the disabled key access setting doesn't reject it.
