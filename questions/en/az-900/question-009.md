---
question: |-
  Your company wants to make sure that new Azure resources are deployed to approved regions only, whoever creates them.

  Which Azure feature should you use?
documentation:
  - title: "Azure Policy overview"
    url: "https://learn.microsoft.com/en-us/azure/governance/policy/overview"
  - title: "Resource locks"
    url: "https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources"
  - title: "Azure Advisor overview"
    url: "https://learn.microsoft.com/en-us/azure/advisor/advisor-overview"
skill_area: "governance-compliance"
study_guide: "2026-07-20"
archetype: "fact-recall"
---

- [x] Azure Policy
  > Azure Policy enforces organizational standards, and restricting resources to allowed locations is a typical use. It applies the rule regardless of who made the change or what permissions they hold.
- [ ] Resource lock
  > A lock protects an existing subscription, resource group or resource from accidental deletion or modification. It doesn't control which regions new resources go to.
- [ ] Azure role-based access control (Azure RBAC)
  > Azure RBAC manages what users can do at different scopes. The requirement here is about the resource's location, not about the user's role.
- [ ] Azure Advisor
  > Advisor analyzes your resources and recommends improvements for cost, performance, reliability and security. It gives advice and doesn't enforce a rule on deployments.
