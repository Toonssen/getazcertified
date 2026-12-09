---
question: |-
  You have an Azure SQL database named sqldb-hr01. The table dbo.Employees contains a column named NationalId that holds national ID numbers.

  The client application only looks up an employee by an exact NationalId value. The database administrators and the cloud operators who manage sqldb-hr01 must not be able to read the NationalId values in plaintext. The encryption keys must be stored outside the database system.

  What should you use to protect the NationalId column?
documentation:
  - title: "Always Encrypted"
    url: "https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/always-encrypted-database-engine?view=sql-server-ver17"
  - title: "Transparent data encryption (TDE)"
    url: "https://learn.microsoft.com/en-us/azure/azure-sql/database/transparent-data-encryption-tde-overview"
  - title: "Dynamic data masking"
    url: "https://learn.microsoft.com/en-us/azure/azure-sql/database/dynamic-data-masking-overview"
skill_area: "database-security"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] Always Encrypted with deterministic encryption and Key Vault
  > The client application encrypts the data, and the keys are never exposed to the Database Engine, so database administrators and cloud operators can't view the values. The column master key can sit in Azure Key Vault, outside the database system. Deterministic encryption allows point lookups, which is all the application does.
- [ ] Transparent data encryption with a service-managed protector
  > TDE encrypts data at rest and protects against offline threats. Each page is decrypted when it's read into memory, so the engine works with decrypted data, which doesn't keep the values from people who can query the database. The default protector is a built-in certificate kept by the service.
- [ ] Transparent data encryption with a protector in Azure Key Vault
  > A customer-managed TDE protector does live in Key Vault, outside the database. The protector only guards the database encryption key, though, and TDE is still encryption at rest with pages decrypted when read into memory.
- [ ] Dynamic data masking with a custom text mask on NationalId
  > Masking hides the value in query results and leaves the stored data unchanged. Users with administrative rights, such as the server admin, the Microsoft Entra admin and db_owner members, see the original data without a mask.
