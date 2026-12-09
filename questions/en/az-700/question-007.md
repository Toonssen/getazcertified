---
question: |-
  You are designing hosting for a public HTTPS web application named app-retail. The application runs in two Azure regions, West Europe and East US, behind separate regional endpoints.

  You must meet the following requirements:

  - Users are sent to a healthy region, and a failed region is detected and bypassed faster than DNS caching allows.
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
  > Front Door is a global entry point for web applications, in front of both regions. Caching and fast failover are listed among its Layer-7 capabilities, which matches the failover and caching requirements.
- [ ] Azure Traffic Manager
  > Traffic Manager works through DNS, so it balances at the domain level and doesn't handle the traffic itself. DNS caching delays failover, and it gives you no Layer-7 features such as caching.
- [ ] Azure Application Gateway
  > Application Gateway is a regional service. The page says that routing to back ends in several regions makes one region a single point of failure and adds latency, and it lists caching and fast failover with Front Door, not Application Gateway.
- [ ] Azure Load Balancer
  > Load Balancer works at Layer 4, on TCP and UDP traffic. It has a cross-region topology but doesn't offer the HTTP(S)-layer features the scenario asks for, such as edge caching.
