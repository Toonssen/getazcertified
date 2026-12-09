---
question: |-
  You have an Azure subscription that contains 12 Windows and Linux virtual machines. Each virtual machine is protected by a network security group (NSG). You don't use Azure Firewall.

  A Microsoft Entra group named grp-helpdesk contains the support staff. The helpdesk staff must be able to connect to the virtual machines over RDP and SSH. The management ports must stay closed until a helpdesk member requests access, and each approved request must open the ports for a limited time.

  Each correct answer is part of the solution.

  Which two actions should you perform?
documentation:
  - title: "Just-in-time VM access"
    url: "https://learn.microsoft.com/en-us/azure/defender-for-cloud/just-in-time-access-overview"
  - title: "Defender for Cloud overview"
    url: "https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction"
skill_area: "server-vm-security"
study_guide: "2026-11-30"
archetype: "choose-n"
---

- [x] Enable Defender for Servers Plan 2 on the subscription
  > The just-in-time machine access feature is offered by Defender for Servers Plan 2. It places deny rules for the selected ports in the NSG and opens them for a set time after an approved request.
- [x] Give grp-helpdesk Azure RBAC permissions on the virtual machines
  > When someone requests access, Defender for Servers checks that the requester holds Azure RBAC permissions for that VM. The feature checks for them, so the group needs them.
- [ ] Enable the Defender CSPM plan on the subscription
  > Defender CSPM is listed for posture capabilities such as attack path analysis and the cloud security explorer. The just-in-time feature is not among them.
- [ ] Enable Defender for Resource Manager on the subscription
  > This plan monitors resource management operations for unusual and potentially harmful activity. It doesn't close or open management ports on a virtual machine.
- [ ] Add an NSG rule with priority 100 that allows RDP and SSH from the helpdesk IP address range
  > Where rules already exist for the selected ports, those rules take priority over the deny rules that just-in-time adds. A standing allow rule keeps the ports open, which breaks the requirement that they stay closed until requested.
