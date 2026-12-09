---
question: |-
  Your company needs a private connection between its on-premises network and Azure. The traffic must not travel over the public internet.

  Which Azure networking option should you use?
documentation:
  - title: "ExpressRoute overview"
    url: "https://learn.microsoft.com/en-us/azure/expressroute/expressroute-introduction"
  - title: "About Azure VPN Gateway"
    url: "https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpngateways"
  - title: "Virtual network peering"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview"
skill_area: "compute-networking"
study_guide: "2026-07-20"
archetype: "best-choice"
---

- [x] Azure ExpressRoute
  > The traffic travels over a private connection arranged through a connectivity provider, so it doesn't cross the public internet.
- [ ] Azure VPN Gateway with a site-to-site connection
  > This is an encrypted IPsec/IKE tunnel to an on-premises VPN device, and the VPN Gateway page describes it as carrying traffic over the public Internet.
- [ ] Azure VPN Gateway with a point-to-site connection
  > Point-to-site is aimed at remote users connecting to a virtual network, such as from home, and the VPN Gateway page lists it among the connection types that use the public Internet.
- [ ] Azure virtual network peering
  > Peering links Azure virtual networks to each other. It isn't the service for connecting an on-premises network to Azure.
