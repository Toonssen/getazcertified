---
question: |-
  You have an Azure subscription that contains an Azure App Service app named app-orders and a key vault named kv-orders. kv-orders uses the Azure role-based access control (Azure RBAC) permission model and contains a secret named SqlPassword.

  You need to configure app-orders to read SqlPassword through a Key Vault reference in its application settings. No secret value may be stored in the code or in the app configuration.

  Solution: You enable the system-assigned managed identity of app-orders. You assign the Key Vault Reader role to that identity at the scope of kv-orders.

  Does this meet the goal?
documentation:
  - title: "Key Vault references"
    url: "https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references"
  - title: "Key Vault RBAC guide"
    url: "https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide"
skill_area: "app-platform-security"
study_guide: "2026-11-30"
archetype: "goal-solution"
---

- [x] No
  > Key Vault Reader grants access to the metadata of a vault and its objects, not to secret contents. For a vault that uses Azure RBAC, the identity needs a role that reads secret contents, such as Key Vault Secrets User. With Reader, the reference doesn't resolve and the app receives the reference string instead of the value.
- [ ] Yes
  > The managed identity is the right way to avoid storing a secret, because Key Vault references use the system-assigned identity by default. The role is the problem: Key Vault Reader can't read the secret value itself.
