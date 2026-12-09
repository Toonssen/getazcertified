---
question: |-
  You have a virtual network named vnet-hub in North Europe. On-premises servers reach vnet-hub over a site-to-site VPN connection. You also have a general-purpose v2 storage account named stkestrelfiles01 in North Europe.

  On-premises applications must read blobs in stkestrelfiles01 by using a private IP address from vnet-hub. You must not add the public IP addresses of the on-premises network to the storage account firewall.

  What should you configure?
documentation:
  - title: "What is a private endpoint?"
    url: "https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview"
  - title: "Virtual network service endpoints"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-service-endpoints-overview"
  - title: "Network security groups"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview"
skill_area: "private-link"
study_guide: "2026-07-27"
archetype: "best-choice"
---

- [x] A private endpoint for the blob sub-resource in vnet-hub, with a private DNS zone for the storage account
  > A private endpoint is a network interface with a private IP address from your virtual network, and it can be reached from on-premises environments over VPN or ExpressRoute. The storage account name has to resolve to that private address, which is often done with a private DNS zone. Blob access needs a private endpoint that targets the blob sub-resource.
- [ ] A Microsoft.Storage service endpoint on a subnet of vnet-hub, plus a virtual network rule on the storage account
  > Service endpoints are enabled on subnets and serve traffic from resources in those subnets. They can't be used for traffic from on-premises services to Azure services.
- [ ] A Microsoft.Storage service endpoint on a subnet of vnet-hub, plus storage firewall rules for the public NAT IP addresses of the on-premises network
  > Adding the public (typically NAT) addresses of the on-premises network is the documented way to let on-premises traffic reach a service-endpoint-secured resource. It relies on public IP address entries in the storage firewall, and it doesn't give the traffic a private IP address, so both requirements are broken.
- [ ] A service endpoint policy that lists stkestrelfiles01, applied to a subnet of vnet-hub
  > Service endpoint policies filter traffic that leaves a virtual network toward Azure services over service endpoints. They restrict where that traffic may go and don't create a route from on-premises to the storage account.
- [ ] A network security group outbound rule that uses the Storage service tag
  > A service tag stands for a group of IP address prefixes of an Azure service. A rule built on it filters traffic, but it doesn't give the storage account a private IP address in vnet-hub.
