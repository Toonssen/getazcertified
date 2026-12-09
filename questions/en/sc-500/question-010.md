---
question: |-
  Your security operations center (SOC) uses Microsoft Sentinel in a workspace named law-sec01. An analytics rule named Detect-Impossible-Travel creates incidents. A tier 2 analyst named Dana specializes in identity incidents.

  The SOC wants every new incident created by Detect-Impossible-Travel to be assigned to Dana and tagged with identity. The solution must minimize administrative effort and must not require a custom workflow.

  Select the answer that completes the following statement.

  "To meet the requirement, you should create ____."
documentation:
  - title: "Sentinel automation rules"
    url: "https://learn.microsoft.com/en-us/azure/sentinel/automate-incident-handling-with-automation-rules"
skill_area: "sentinel"
study_guide: "2026-11-30"
archetype: "complete-statement"
---

- [x] an automation rule that runs when an incident is created
  > Setting the owner and adding a tag are built-in actions of an automation rule, and a condition can limit the rule to incidents from Detect-Impossible-Travel. The rule fires as each incident is created, so nothing custom is needed.
- [ ] a playbook that assigns the owner and adds the tag
  > A playbook is the route for richer responses, such as interacting with outside systems. Owner and tag are already built-in actions of an automation rule, so a playbook adds effort this requirement doesn't need.
- [ ] an analytics rule that groups alerts by account entity
  > Alert grouping decides which alerts end up together in an incident. The page lists assigning an owner and adding a tag as actions of an automation rule, not as part of grouping.
- [ ] a checklist of tasks added to each new incident
  > A task list tells analysts which steps to carry out on an incident. It doesn't set the owner or the tag, although an automation rule is the thing that can add such tasks.
