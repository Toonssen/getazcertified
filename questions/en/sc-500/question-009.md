---
question: |-
  You have an Azure environment that contains three subscriptions with virtual machines, storage accounts and SQL databases. Microsoft Defender for Cloud is enabled on all the subscriptions and uses only the free capabilities.

  The security team wants a view that shows how an attacker could get from a vulnerable virtual machine that is exposed to the internet to a SQL database that stores customer records.

  Which Defender for Cloud plan should you enable on the subscriptions?
documentation:
  - title: "Attack path analysis"
    url: "https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-attack-path"
  - title: "Defender for Cloud overview"
    url: "https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction"
skill_area: "defender-for-cloud"
study_guide: "2026-11-30"
archetype: "best-choice"
---

- [x] Defender CSPM
  > Attack path analysis is a Defender CSPM capability. It builds on the cloud security graph to chain an exposed entry point, the lateral movement available from it and a valuable target, so it can show how the exposed VM leads to the database.
- [ ] Foundational CSPM
  > Foundational CSPM is the free tier, and it covers items such as secure score and centralized policy management. Attack path analysis is listed under the Defender CSPM plan instead.
- [ ] Defender for Servers
  > This plan provides threat detection and advanced defenses for machines. The attack path capabilities belong to Defender CSPM, which can use Defender for Servers vulnerability assessment as one of its inputs.
- [ ] Defender for Storage
  > This plan protects against storage-specific threats such as malware and misuse of shared access signature (SAS) tokens. It doesn't map paths between resources.
- [ ] Defender for Resource Manager
  > This plan monitors resource management operations for unusual and potentially harmful activity. It doesn't build attack paths.
