# Contributing to getazcertified

Thanks for helping! You need a free GitHub account and a browser. Nothing to install.

## Add a question

1. **[Open the form](https://github.com/Toonssen/getazcertified/issues/new?template=new-question.yml).**
2. **Fill it in**, using a [Microsoft Learn](https://learn.microsoft.com/en-us/azure/) page as your source.
3. **Tick the two boxes and submit.**

A bot replies within a few minutes: ready for review, or what to fix. To fix something, edit your form; it's checked again.

**No idea what to write about?** Pick a [starter topic](https://github.com/Toonssen/getazcertified/labels/good%20first%20issue). Any exam is welcome: AZ-104,
AZ-700, AZ-900 and SC-500. The last three are still small, so they need you most.

## Three rules, no exceptions

1. **Your own work.** Never send in a question from a real exam (not even from memory), a braindump, a course, a book or
   another site. Invent your own situation and names. Why: [CONTENT_POLICY.md](CONTENT_POLICY.md).
2. **Backed by Microsoft Learn.** The page you link must prove your answer and your explanations.
3. **Explain every answer**, the wrong ones too. That's where people learn.

What you send in is public at once, and you agree to publish it under [GPL-3.0](LICENSE).

## Other ways to help

| I want to... | Do this |
|---|---|
| Report a wrong or unclear question | Click **Report** on the question on getazcertified.com, or [use this form](https://github.com/Toonssen/getazcertified/issues/new?template=question-problem.yml) |
| Suggest a topic | [Suggest a topic](https://github.com/Toonssen/getazcertified/issues/new?template=question-topic.yml) |
| Ask for another exam | [Propose a certification](https://github.com/Toonssen/getazcertified/issues/new?template=certification.yml) |
| Report a website bug, or an idea | [Website form](https://github.com/Toonssen/getazcertified/issues/new?template=site-bug.yml) |
| Report suspected exam content | Email us, please not in public: [how](CONTENT_POLICY.md#report-suspected-exam-content) |

## What happens next

1. The bot checks the form of your question.
2. A maintainer checks that it's correct, original, clear and fair. Expect a first reply within 3 days and a decision
   within a week.
3. Once accepted, it goes live on getazcertified.com with the next release.

---

## For GitHub users: pull requests

Prefer editing files? You can, for question files only (`questions/en/<exam>/question-NNN.md`). Anything else: please
open an issue.

### Improve or reword a question

Click **Improve** on the question in the [question browser](https://getazcertified.com/en/questions/az-104). Edit the
file, choose **Propose changes**, then **Create pull request**. Say why, and keep the file name: people's progress is
tied to it.

### Write one as a file

Use this for several right answers, Yes/No questions or a table; the form can't do those. Add
`questions/en/<exam>/question-NNN.md` with the next free number (the bot tells you which):

````markdown
---
question: |-
  You have an Azure subscription that contains a storage account named st1.

  You need to ensure that users can access st1 only from a virtual network named VNet1.

  What should you configure?
documentation:
  - title: "Storage firewall and network access"
    url: "https://learn.microsoft.com/en-us/azure/storage/common/storage-network-security"
skill_area: "storage-access"
study_guide: "2026-04-17"
archetype: "best-choice"
---

- [x] A virtual network rule on st1 for VNet1, with public network access limited to selected networks
  > With access limited to selected networks, only the listed networks reach st1. VNet1's subnet needs the
  > Microsoft.Storage service endpoint for the rule.
- [ ] A shared access signature for VNet1
  > A SAS grants access to anyone who holds it, wherever they connect from.
- [ ] A private DNS zone for st1
  > DNS only resolves names; it doesn't block access from other networks.
````

- `skill_area` and `study_guide` come from the exam's file in [`questions/certs/`](questions/certs).
- The full format is in [`questions/README.md`](questions/README.md); how a good question reads is in the
  [writing rules](docs/question-style/exam-writing-rules.md).
- **Tick both boxes in the pull request description**, or the checks fail.

The first time, a maintainer has to start the checks for you. Problems show up on your changes and in a comment. Fix them
in the same pull request and the checks run again.

getazcertified is not affiliated with or endorsed by Microsoft.
