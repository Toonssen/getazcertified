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
  > Service health is the personalized part: it filters to the services and regions you use and sends planned-maintenance notices, along with outage and advisory news, through the alerts you set up.
- [ ] Azure status
  > Azure status is a global view of all Azure services in all regions, so it isn't filtered to what your company runs.
- [ ] Azure Advisor
  > Advisor analyzes how your resources are configured and used and recommends improvements in five categories (reliability, security, performance, cost, operational excellence); it gives recommendations, not maintenance notices.
- [ ] Resource health
  > Resource health reports the health of individual resources, such as one VM, rather than notices that cover everything you run.
