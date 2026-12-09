---
question: |-
  Your company must keep compliance records in a blob container for several years. The records are rarely read, waiting hours for a retrieval is acceptable, and storage cost must be as low as possible.

  Which access tier should you use?
documentation:
  - title: "Blob access tiers"
    url: "https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview"
skill_area: "storage-services"
study_guide: "2026-07-20"
archetype: "best-choice"
---

- [x] Archive tier
  > This is an offline tier for rarely used data where waiting hours is fine. It has the lowest storage cost of the tiers, in exchange for higher retrieval cost and latency.
- [ ] Hot tier
  > The hot tier suits data that is read or changed often, and it has the highest storage cost. That is the opposite of what the records need.
- [ ] Cool tier
  > The cool tier costs less to store than hot and is meant for infrequently used data, but its storage price is higher than archive. Since hours of latency are acceptable, paying more for storage than in archive buys nothing here.
- [ ] Cold tier
  > The cold tier is for rarely used data that still needs fast retrieval, so you would pay more for storage than in archive while gaining a speed the records don't need.
