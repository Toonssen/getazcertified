---
question: |-
  You have an Azure Firewall on the Standard tier in a virtual network named vnet-work. The firewall uses classic rules and its rule collections are empty. The virtual network has the subnets AzureFirewallSubnet and snet-work, and virtual machines run in snet-work.

  The virtual machines in snet-work must reach the fully qualified domain name updates.kestrel-freight.example over HTTPS through the firewall. Other internet destinations must stay blocked.

  Each correct answer presents part of the solution.

  Which two actions should you perform?
documentation:
  - title: "Deploy Azure Firewall (portal)"
    url: "https://learn.microsoft.com/en-us/azure/firewall/tutorial-firewall-deploy-portal"
  - title: "Firewall rule processing logic"
    url: "https://learn.microsoft.com/en-us/azure/firewall/rule-processing"
skill_area: "azure-firewall"
study_guide: "2026-07-27"
archetype: "choose-n"
---

- [x] Associate snet-work with a route table that sends 0.0.0.0/0 to the firewall as a virtual appliance
  > Traffic is subject to the firewall rules when you route it to the firewall. A default route to 0.0.0.0/0 with the firewall's private IP address as the virtual appliance next hop, on the workload subnet, does that.
- [x] Add an application rule collection that allows HTTPS from snet-work to the FQDN
  > Application rules are where the FQDNs that a subnet may reach are defined. Without an allow rule the firewall denies the traffic, and the rule opens just this destination.
- [ ] Associate AzureFirewallSubnet with a route table that sends 0.0.0.0/0 to the firewall
  > Routing the firewall subnet to the firewall isn't part of this setup. The tutorial says no extra user defined route is needed for the AzureFirewallSubnet range, because it might result in dropped connections, and it tells you to select only the workload subnet for the route table.
- [ ] Add a network rule collection that allows TCP port 443 to any destination
  > Network rules match on address, protocol and port, while application rules are where the FQDNs a subnet may reach are defined. A rule for TCP 443 to any destination would open HTTPS to every internet site, so other destinations wouldn't stay blocked.
