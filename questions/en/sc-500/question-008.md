---
question: |-
  You have an Azure subscription that contains a resource group named rg-ai. Several teams deploy Azure AI Services resources to rg-ai by using different tools.

  You need to ensure that a request to create or update an Azure AI Services resource in rg-ai fails if the resource would still allow local authentication with keys.

  What should you do?
documentation:
  - title: "Disable local authentication"
    url: "https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth"
  - title: "Built-in policies for Foundry Tools"
    url: "https://learn.microsoft.com/en-us/azure/ai-services/policy-reference"
  - title: "Azure Policy effect basics"
    url: "https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-basics"
skill_area: "ai-security"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] Assign the built-in disable local authentication policy to rg-ai with the Deny effect
  > This built-in policy offers the Deny effect and can be assigned to a resource group. With Deny, a request to create or update a resource that breaks the rule is stopped before the resource provider acts on it.
- [ ] Assign the built-in disable local authentication policy to rg-ai with the Audit effect
  > With Audit, a resource that breaks the rule is still created and is reported as non-compliant. A resource with key access can therefore get into rg-ai.
- [ ] Give each team a Bicep file that sets the disableLocalAuth property to true
  > The property turns off local authentication for the account that the template creates. Nothing makes a team use the file, so other deployments can still leave keys enabled.
- [ ] Run Set-AzCognitiveServicesAccount with -DisableLocalAuth $true on each resource in rg-ai
  > The cmdlet changes one existing resource at a time. It doesn't reject later requests that create or update a resource with local authentication enabled.
