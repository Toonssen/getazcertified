---
question: |-
  You have two ExpressRoute circuits that both use the Standard SKU. The circuit named er-sfo is in the United States and connects the San Francisco office. The circuit named er-lon is in the United Kingdom and connects the London office. The circuits are in different geopolitical regions and were created at different peering locations. Private peering is configured on both circuits.

  You need to let the two offices exchange data directly over the circuits by using ExpressRoute Global Reach.

  Select the answer that completes the following statement.

  "Before you can link the circuits, you must ____."
documentation:
  - title: "ExpressRoute Global Reach"
    url: "https://learn.microsoft.com/en-us/azure/expressroute/expressroute-global-reach"
  - title: "Configure Global Reach"
    url: "https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-set-global-reach"
  - title: "Virtual network peering"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview"
skill_area: "expressroute"
study_guide: "2026-07-27"
archetype: "complete-statement"
---

- [x] upgrade both circuits to the Premium SKU
  > Linking circuits across geopolitical regions calls for Premium SKU circuits. These two are Standard and sit in the United States and the United Kingdom, so they have to be upgraded first.
- [ ] enable Microsoft peering on both circuits
  > Global Reach is configured between the private peering of the two circuits, and private peering is already in place on both. Microsoft peering isn't listed as a prerequisite on the configuration page.
- [ ] move er-lon to the same peering location as er-sfo
  > The circuits need to be created at different peering locations to be linked, so moving one to the other's location would work against the requirement.
- [ ] create a virtual network peering between the virtual networks of the two circuits
  > Virtual network peering connects virtual networks in Azure. It doesn't link on-premises networks through their circuits, which is what Global Reach does.
