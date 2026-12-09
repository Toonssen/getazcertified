---
question: |-
  A Windows Server jump host named jump-ops01 runs in a subnet named snet-app. The network security group named NSG-App is associated with snet-app. No other network security group and no Azure Virtual Network Manager rule applies to jump-ops01.

  NSG-App has the custom inbound rules shown in the following exhibit. The default rules are unchanged.

  Which sources can open a new Remote Desktop (TCP 3389) connection to jump-ops01?
documentation:
  - title: "Network security groups"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview"
  - title: "Azure service tags overview"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview"
skill_area: "network-security"
study_guide: "2026-11-30"
archetype: "exhibit-select"
---

```text
Priority  Name         Port  Protocol  Source           Destination  Action
100       Allow-RDP    3389  TCP       203.0.113.0/24   Any          Allow
200       Deny-RDP     3389  TCP       Internet         Any          Deny
300       Allow-HTTPS  443   TCP       Any              Any          Allow
```

- [x] Sources in 203.0.113.0/24 and in the virtual network
  > Rule 100 matches the 203.0.113.0/24 range, and processing stops at the first match. The Internet tag stands for address space outside the virtual network, so rule 200 doesn't catch virtual network sources. Rule 300 is for port 443. Those sources reach the default AllowVNetInBound rule at 65000, ahead of DenyAllInbound at 65500.
- [ ] Sources in 203.0.113.0/24, and no other source
  > This misses the default AllowVNetInBound rule. Traffic from inside the virtual network matches no custom rule for port 3389, so it reaches that default rule and is allowed.
- [ ] Sources in the virtual network, and no other source
  > Rule 100 has a lower number than the other custom rules, so it's processed before them, and it allows the 203.0.113.0/24 range. That range is therefore allowed as well.
- [ ] Any source on the internet, 203.0.113.0/24 included
  > Rule 200 denies RDP from the Internet tag. Custom rules are processed before the default rules, so internet sources outside the range in rule 100 match rule 200 and are denied.
