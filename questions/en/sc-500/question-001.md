---
question: |-
  You have an Azure key vault named kv-payments that stores the secrets for a payment application.

  Soft delete is on for kv-payments, and the vault was created with a retention period of 7 days. Two administrators hold the Key Vault Purge Operator role. All other settings are the defaults.

  You need to ensure that a deleted secret can't be purged until its retention period has passed, even by an administrator who holds the purge permission.

  What should you do?
documentation:
  - title: "Azure Key Vault soft-delete"
    url: "https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview"
skill_area: "key-vault"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] Enable purge protection on kv-payments
  > With purge protection on, a deleted vault or object stays in the deleted state until the retention period ends, and it can still be recovered during that time. This holds for administrators with the purge permission as well.
- [ ] Assign an Azure Policy definition that enforces soft delete on kv-payments
  > Soft delete is already on here, and it can't be turned off once enabled. Deleting a secret is still a two-step process, so an administrator who may purge can still remove a soft-deleted secret early.
- [ ] Change the retention period of kv-payments to 90 days
  > The retention period is set when the vault is created and can't be changed afterwards.
- [ ] Limit the Key Vault Purge Operator role to a single administrator
  > Fewer people can purge, but the remaining administrator still holds the purge permission. Purge protection is the stated exception to who may purge, so a role assignment change doesn't meet the requirement.
