---
question: |-
  Your company runs an online shop on Azure. During a yearly sale, the shop adds virtual machine instances to handle more visitors. After the sale, the extra instances are removed.

  Which cloud capability does this describe?
documentation:
  - title: "Availability and scalability"
    url: "https://learn.microsoft.com/en-us/training/modules/describe-benefits-use-cloud-services/2-high-availability-scalability-cloud"
  - title: "Reliability and predictability"
    url: "https://learn.microsoft.com/en-us/training/modules/describe-benefits-use-cloud-services/3-reliability-predictability-cloud"
skill_area: "cloud-benefits"
study_guide: "2026-07-20"
archetype: "best-choice"
---

- [x] Horizontal scaling
  > Horizontal scaling changes the number of resources. Adding virtual machines for the peak (scale out) and removing them afterwards (scale in) matches this, and the consumption-based model means the removed instances stop costing money.
- [ ] Vertical scaling
  > Vertical scaling gives an existing resource more or less capacity, such as extra CPUs or RAM on a virtual machine. The scenario changes the number of machines instead.
- [ ] High availability
  > High availability is about keeping a service up despite disruptions, backed by uptime guarantees in service-level agreements. It doesn't describe adjusting capacity to demand.
- [ ] Reliability
  > Reliability is the ability of a system to recover from failures and keep working. The shop is responding to demand, not to a failure.
