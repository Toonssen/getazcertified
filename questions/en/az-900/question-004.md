---
question: |-
  Your company must keep its data inside a single Azure region because of data residency rules. You want the application to keep running if one availability zone in that region has an outage.

  What should you do?
documentation:
  - title: "What are availability zones?"
    url: "https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview"
  - title: "Azure region pairs"
    url: "https://learn.microsoft.com/en-us/azure/reliability/regions-paired"
skill_area: "core-architecture"
study_guide: "2026-07-20"
archetype: "best-choice"
---

- [x] Deploy the resources zone redundant across availability zones
  > Resources spread over several zones survive the outage of one zone, because zones have independent power, cooling, and networking. The data stays in the region, which satisfies the residency rule.
- [ ] Deploy the resources zonal in one availability zone you select
  > A zonal deployment sits in one zone, and zonal deployments don't automatically give resilience to an outage of that zone.
- [ ] Deploy the resources with no availability zone configuration
  > Such a deployment without a zone choice may land in any zone, and you don't choose which. If the affected zone is the one hosting it, the application can have downtime.
- [ ] Deploy the resources to the region and rely on its region pair
  > Deploying to a region that has a pair doesn't by itself add resilience, failover, or disaster recovery.
