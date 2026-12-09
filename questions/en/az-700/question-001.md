---
question: |-
  You have an Azure virtual network named vnet-batch. The virtual network contains a subnet named snet-batch that uses the address range 10.20.4.0/28.

  You plan to deploy virtual machines to snet-batch. Each virtual machine has one network interface with one private IP address. No other resource, such as a gateway, a private endpoint, or a load balancer, uses snet-batch.

  What is the maximum number of virtual machines that you can deploy to snet-batch?
documentation:
  - title: "Azure Virtual Network FAQ"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-faq"
skill_area: "ip-addressing"
study_guide: "2026-07-27"
archetype: "calculate"
---

- [x] 11
  > A /28 range holds 16 addresses. Azure keeps the first four addresses and the last address of a subnet for itself, which is five addresses in total, so 16 minus 5 leaves 11 addresses for network interfaces. Each virtual machine needs one.
- [ ] 14
  > This answer removes just the network and broadcast addresses. Azure also reserves the addresses used for the default gateway and for the Azure DNS mapping.
- [ ] 12
  > This answer removes just the first four addresses. The last address of the subnet is reserved as well, so five addresses are unavailable.
- [ ] 16
  > A /28 range has 16 addresses, but Azure reserves five of them in a subnet, so you can't give 16 addresses to network interfaces.
