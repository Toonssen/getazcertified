---
question: |-
  You have an Azure Application Gateway named agw-shop that uses the Standard_v2 SKU. It has one public IP address and listens on port 443.

  You need to host the sites shop.kestrel-freight.example and portal.kestrel-freight.example on agw-shop. Each site must be served by a different set of backend servers, and both sites must keep using the existing public IP address and port 443.

  What should you configure on agw-shop?
documentation:
  - title: "Application Gateway multi-site"
    url: "https://learn.microsoft.com/en-us/azure/application-gateway/multiple-site-overview"
  - title: "URL path-based routing"
    url: "https://learn.microsoft.com/en-us/azure/application-gateway/url-route-overview"
skill_area: "application-gateway"
study_guide: "2026-07-27"
archetype: "best-choice"
---

- [x] One multi-site listener per host name, each routed by a rule to a separate backend pool
  > A multi-site listener matches on the host name in the request, so several sites can share the gateway's public IP address and port 443. Each listener's rule can point at a different backend pool, which gives every site its own servers.
- [ ] One listener with a path-based rule that maps `/shop/*` and `/portal/*` to the two backend pools
  > Path-based routing chooses a backend pool from the URL path of the request. Here the two sites differ by host name, so a path rule does not separate them.
- [ ] One multi-site listener for `*.kestrel-freight.example` with a single routing rule to one backend pool
  > A wildcard host name lets one listener match many host names, but the requests for every matching name follow the rule of that listener to the same backend pool. The two sites would end up on the same servers.
- [ ] A second application gateway with its own public IP address for portal.kestrel-freight.example
  > A single gateway can host more than 100 sites, so a second gateway isn't needed. It would also add a public IP address, which the requirements rule out.
