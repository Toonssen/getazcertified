---
question: |-
  You have an Azure subscription that contains a resource group named rg-prod. A developer named dev.ines needs to manage the resources in rg-prod from time to time.

  The solution must meet the following requirements:

  - Ines must have the Contributor role on rg-prod only when she needs it.
  - A designated approver must approve each use of the role.
  - Ines must have no more privileges than needed to do her tasks.

  What should you do?
documentation:
  - title: "What is Privileged Identity Management?"
    url: "https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-configure"
skill_area: "entra-access"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] In Privileged Identity Management, make Ines eligible for Contributor on rg-prod and require approval to activate the role
  > An eligible assignment gives no access until she activates the role, and activation can require approval from designated approvers. That gives time-based, just-in-time access that an approver signs off each time.
- [ ] Assign Contributor on rg-prod to Ines as a permanent active assignment and run an access review every quarter
  > A permanent active assignment is usable at any moment without any action. An access review checks later whether the access is still needed, so it neither limits when the role is used nor asks for approval.
- [ ] Assign Contributor on rg-prod to Ines as a time-bound active assignment that ends after 6 months
  > A time-bound active assignment can be used at any moment between its start and end dates. Nobody activates it or approves it, so the role isn't limited to when she needs it.
- [ ] In Privileged Identity Management, make Ines eligible for Contributor on rg-prod and require multi-factor authentication to activate the role
  > Requiring multi-factor authentication and requiring approval are separate settings. With only the MFA check, Ines can activate the role without any approval from a designated approver.
