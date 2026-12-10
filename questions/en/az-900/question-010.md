---
question: |-
  Your company wants to be told in advance when planned Azure maintenance will affect the workloads it runs. It doesn't want notices about parts of Azure it doesn't use.

  Select the answer that completes the following statement.

  "To receive these notifications, you should use ____."
documentation:
  - title: "What is Azure Service Health?"
    url: "https://learn.microsoft.com/en-us/azure/service-health/overview"
  - title: "Azure Advisor overview"
    url: "https://learn.microsoft.com/en-us/azure/advisor/advisor-overview"
skill_area: "monitoring-tools"
study_guide: "2026-07-20"
archetype: "complete-statement"
---

- [x] Service health
  > Service health, one part of Azure Service Health, is tailored to the services and regions you use. It tells you about planned maintenance as well as outages and health advisories, and the alerts you set up deliver those notices to you.
- [ ] Azure status
  > Azure status shows outages anywhere in Azure, whether or not your company uses the affected service or region, so it doesn't meet the need to leave out unrelated notices.
- [ ] Azure Advisor
  > Advisor analyzes how your resources are configured and used and recommends improvements in five categories (reliability, security, performance, cost, operational excellence); it gives recommendations, not maintenance notices.
- [ ] Resource health
  > Resource health looks at individual resources, such as one particular VM. The advance notice of planned maintenance for the services and regions you use comes from Service health.
