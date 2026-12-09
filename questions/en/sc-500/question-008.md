---
question: |-
  You have an Azure subscription that contains a resource group named rg-ai. rg-ai holds several Azure AI Services resources that accept both resource keys and Microsoft Entra ID tokens.

  You need to enforce that Azure AI Services resources in rg-ai have local authentication disabled, so that only Microsoft Entra authentication is accepted. You must use one configuration for the whole resource group, without changing each resource individually.

  What should you do?
documentation:
  - title: "Disable local authentication"
    url: "https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth"
skill_area: "ai-security"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] Assign the built-in disable local authentication policy to rg-ai
  > The page names an Azure Policy for disabling local authentication and says to set it at subscription or resource group level to enforce it for a group of services. One assignment at rg-ai covers the group.
- [ ] Run Set-AzCognitiveServicesAccount on each resource in rg-ai
  > The cmdlet with -DisableLocalAuth $true is shown for an individual resource. Using it here means touching every resource in rg-ai, which the requirement rules out.
- [ ] Deploy a Bicep file that sets disableLocalAuth to true
  > The page presents the disableLocalAuth property for creating an account with Bicep or an ARM template. It's a setting on a single account, not one configuration for the group.
- [ ] Assign an Azure role to the apps that call the resources
  > Microsoft Entra authentication is already available on these resources. Giving roles to apps doesn't disable key access, which is the step that enforces Entra authentication.
