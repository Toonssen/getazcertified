---
question: |-
  You are designing hosting for a public HTTPS web application named app-retail. The application runs in two Azure regions, West Europe and East US, behind separate regional endpoints.

  You must meet the following requirements:

  - If a region fails, users are moved to the healthy region without waiting for cached DNS records to expire.
  - Product images are cached at the edge, close to the users.
  - The solution works at the HTTP(S) layer across both regions.

  Which service should you use as the entry point for app-retail?
documentation:
  - title: "Azure Front Door overview"
    url: "https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview"
  - title: "Load balancing options"
    url: "https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/load-balancing-overview"
skill_area: "front-door"
study_guide: "2026-07-27"
archetype: "best-choice"
---

- [x] Azure Front Door
  > Front Door is a global entry point for web applications, so it can sit in front of both regions. It works at Layer 7 and provides fast failover and caching, which covers all three requirements.
- [ ] Azure Traffic Manager
  > Traffic Manager uses DNS to send clients to an endpoint, so the traffic doesn't pass through it. Cached DNS answers can delay failover, and Traffic Manager has no Layer-7 features such as caching.
- [ ] Azure Application Gateway
  > Application Gateway is a regional service. One gateway routing to both regions would be a single point of failure in its own region and would add latency for traffic that has to pass through it to the other one. Global failover with edge caching is what Front Door is for.
- [ ] Azure Load Balancer
  > Load Balancer works at Layer 4, on TCP and UDP traffic. It has a cross-region topology but doesn't offer the HTTP(S)-layer features the scenario asks for, such as edge caching.
