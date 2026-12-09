---
question: |-
  You have an Azure subscription that contains two virtual networks named vnet-hub and vnet-spoke. vnet-hub contains a route-based VPN gateway named vgw-hub, which uses a SKU other than Basic and has a working site-to-site connection to the on-premises network. vnet-spoke has no gateway of its own.

  The virtual network peerings between vnet-hub and vnet-spoke have the settings shown in the following exhibit. Both peerings have the status Connected.

  For the following statement, select Yes if the statement is true. Otherwise, select No.

  "Virtual machines in vnet-spoke can use vgw-hub to reach the on-premises network."
documentation:
  - title: "Manage virtual network peering"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-manage-peering"
  - title: "VPN gateway transit for peering"
    url: "https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-peering-gateway-transit"
skill_area: "vnet-routing"
study_guide: "2026-07-27"
archetype: "exhibit-statement"
---

```text
Peering        Local VNet   Allow access   Allow forwarded traffic   Allow gateway transit   Use remote gateway
hub-to-spoke   vnet-hub     Enabled        Enabled                   Enabled                 Disabled
spoke-to-hub   vnet-spoke   Enabled        Enabled                   Disabled                Disabled
```

- [x] No
  > Using the gateway of a peered virtual network is a setting on the peering of the virtual network that wants to use it. The spoke-to-hub peering has Use remote gateway set to Disabled, so vnet-spoke doesn't use vgw-hub.
- [ ] Yes
  > Allow gateway transit on hub-to-spoke lets vnet-hub offer its gateway, but that is a separate setting on the other peering. vnet-spoke must also select the option to use the remote gateway, and the exhibit shows it as Disabled.
