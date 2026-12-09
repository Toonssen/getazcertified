---
question: |-
  Your company wants users to complete multi-factor authentication when they sign in from an IP address outside the office network.

  Which Azure feature should you use to create this rule?
documentation:
  - title: "Conditional Access overview"
    url: "https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview"
  - title: "What is Azure RBAC?"
    url: "https://learn.microsoft.com/en-us/azure/role-based-access-control/overview"
skill_area: "identity-security"
study_guide: "2026-07-20"
archetype: "best-choice"
---

- [x] Microsoft Entra Conditional Access
  > Conditional Access policies are if-then statements: if a sign-in matches conditions such as an IP location, then the user must complete an action such as multi-factor authentication.
- [ ] Azure role-based access control (Azure RBAC)
  > Azure RBAC is an authorization system: role assignments decide which actions a user can take on Azure resources, which is a different job from setting sign-in requirements.
- [ ] Microsoft Entra ID Protection
  > ID Protection contributes risk detection signals that Conditional Access takes in. Conditional Access is the policy engine that makes the decision.
- [ ] Microsoft Defender for Cloud Apps
  > The Conditional Access page lists this service as one of its signal sources. It monitors app access and sessions in real time, but it is a signal for the policy engine, not the policy engine itself.
