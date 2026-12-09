---
question: |-
  A network security group named nsg-web is associated with the subnet snet-web. No network security group is associated with any network interface, and no security admin rules apply to snet-web.

  The following table shows the inbound security rules of nsg-web.

  A client with the IP address 198.51.100.20 sends a TCP request to port 443 on a virtual machine in snet-web.

  Which rule decides what happens to the request?
documentation:
  - title: "Network security groups"
    url: "https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview"
skill_area: "nsg-asg"
study_guide: "2026-07-27"
archetype: "exhibit-select"
---

```text
Priority  Name                          Port   Protocol  Source            Action
200       Deny-Branch-Block             443    TCP       198.51.100.0/24   Deny
300       Allow-Web-HTTPS               443    TCP       Any               Allow
310       Allow-RDP-Admin               3389   TCP       10.9.0.0/16       Allow
65000     AllowVnetInBound              Any    Any       VirtualNetwork    Allow
65001     AllowAzureLoadBalancerInBound Any    Any       AzureLoadBalancer Allow
65500     DenyAllInBound                Any    Any       Any               Deny
```

- [x] Deny-Branch-Block
  > Rules are checked in priority order, lowest number first. The request matches priority 200 on protocol, port and source address, so processing stops there and the request is denied.
- [ ] Allow-Web-HTTPS
  > This rule also matches the request, but it has a higher number than the deny rule. Once a rule matches, processing stops, so priority 300 doesn't get evaluated.
- [ ] Allow-RDP-Admin
  > Rules are evaluated on protocol, port, source and destination. This rule is for port 3389 and a different source range, so a request to port 443 doesn't match it.
- [ ] AllowVnetInBound
  > This is a default rule, and default rules have the highest numbers, so they are checked after the custom rules. The request is already decided at priority 200.
- [ ] DenyAllInBound
  > This default rule sits at the end of the list, at 65500. A custom rule with a lower number matches the request first, so this one isn't reached.
