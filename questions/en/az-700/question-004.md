---
question: |-
  You have an Azure virtual network named vnet-branch. vnet-branch contains a VPN gateway named vgw-branch that uses the Basic SKU and a policy-based VPN type. vgw-branch has a working site-to-site connection to an on-premises VPN device.

  You need to add a point-to-site configuration to vnet-branch. The configuration requires a route-based gateway.

  What should you do?
documentation:
  - title: "VPN gateway settings"
    url: "https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings"
  - title: "About gateway SKUs"
    url: "https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus"
skill_area: "site-to-site-vpn"
study_guide: "2026-07-27"
archetype: "best-choice"
---

- [x] Delete vgw-branch and create a new route-based VPN gateway
  > A policy-based gateway can't be converted to route-based. You delete the existing gateway and create a new one with the route-based VPN type, which also supports point-to-site.
- [ ] Change the VPN type of vgw-branch to route-based
  > A policy-based gateway can't be converted to route-based, so changing the type in place isn't possible.
- [ ] Delete vgw-branch and create a new policy-based VPN gateway with point-to-site enabled
  > The gateway SKUs page lists policy-based VPN on the Basic SKU as having no point-to-site support. A new policy-based gateway would still lack the route-based type that the configuration requires.
- [ ] Enable active-active mode on vgw-branch
  > Active-active mode lets both gateway instances establish site-to-site tunnels, which is about redundancy. It doesn't change the VPN type of the gateway.
