---
question: |-
  You have an Azure subscription that contains two peered virtual networks named vnet-app and vnet-data. Both virtual networks contain virtual machines and no other resources, and each virtual machine has one network interface.

  Virtual machines in either virtual network must resolve the names of the virtual machines in the other virtual network. The solution must not require you to create DNS records manually.

  What should you do?
documentation:
  - title: "Private DNS autoregistration"
    url: "https://learn.microsoft.com/en-us/azure/dns/private-dns-autoregistration"
  - title: "Private DNS virtual network links"
    url: "https://learn.microsoft.com/en-us/azure/dns/private-dns-virtual-network-links"
  - title: "Manage virtual network peering"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-manage-peering"
skill_area: "name-resolution"
study_guide: "2026-07-27"
archetype: "best-choice"
---

- [x] Create one private DNS zone and link both virtual networks to it with autoregistration enabled
  > With autoregistration enabled on a link, a record is created for each virtual machine in that virtual network. A private DNS zone can have several registration virtual networks, so records from both networks land in the one zone that both networks can query.
- [ ] Create one private DNS zone, link vnet-app with autoregistration, and link vnet-data without autoregistration
  > A link without autoregistration makes vnet-data a resolution virtual network. Its machines can query the zone, but no records are created for them, so machines in vnet-app can't resolve the names in vnet-data.
- [ ] Use the default Azure name resolution across the virtual network peering
  > Default Azure name resolution doesn't work between peered virtual networks. Resolving names across them takes a private DNS zone or a DNS server of your own.
- [ ] Create one private DNS zone, link both virtual networks to it without autoregistration, and add A records for the machines
  > Linking as resolution virtual networks does let machines query the zone, and manual records can be created in it. This design breaks the requirement, because it relies on creating the records by hand.
