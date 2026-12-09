---
question: |-
  Your company uses a software as a service (SaaS) application that is hosted in Azure.

  Which task remains the responsibility of your company?
documentation:
  - title: "Shared responsibility in the cloud"
    url: "https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility"
skill_area: "cloud-computing"
study_guide: "2026-07-20"
archetype: "fact-recall"
---

- [x] Managing which users can access your data
  > The customer keeps responsibility for data, accounts and access management whatever the deployment type, SaaS included.
- [ ] Applying security updates to the operating system
  > In the shared responsibility matrix, the operating system is managed by Microsoft for SaaS. The customer manages it in on-premises and IaaS setups.
- [ ] Maintaining the hardware that hosts the application
  > Physical hosts are the provider's duty in SaaS, as they are in IaaS and PaaS.
- [ ] Securing the physical datacenter buildings
  > Physical security of the datacenter belongs to Microsoft once the workload runs in the cloud.
