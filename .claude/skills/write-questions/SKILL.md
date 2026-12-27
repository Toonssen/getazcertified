---
name: write-questions
description: Use when asked to write, draft or generate new practice questions for a certification in this repo (e.g. "write 5 AZ-104 questions on storage", "draft questions from these Learn pages"). Plans from the cert's blueprint, drafts from the given sources at the cert's difficulty level, runs every gate, has an independent reviewer score each question, and stops before the PR for the maintainer's review.
---

# Write questions

A pipeline for new questions that follow [`docs/question-style/exam-writing-rules.md`](../../../docs/question-style/exam-writing-rules.md)
and the cert's style guide. Read both before starting, plus [`questions/README.md`](../../../questions/README.md)
for the file format.

**Inputs** (ask only for what's missing): the cert id, how many questions, and optionally a skill area and sources
(Learn URLs, local files). Without a skill area, the blueprint step picks one.

Keep everything for a run in `.claude/local/runs/<YYYY-MM-DD>-<cert>-<slug>/` (gitignored): `plan.md`,
`sources.md`, `drafts/`, `gates.txt`, `review.md`. A run that dies can resume from these files.

## 0. New certification (only if `questions/certs/<cert>.json` doesn't exist)

1. Add the registry file, copied from [`az-104.json`](../../../questions/certs/az-104.json) and filled in from
   **today's** study guide page: exam code, title, one-sentence description, `level`, study-guide date, skill groups with
   weights and skill areas, a free colour slot and an icon the checker allows. When it goes live, add it to the exam list in
   `.github/ISSUE_TEMPLATE/new-question.yml`. If the page has no "skills measured as of" date, use its last-updated date and say so
   in the hand-off. Take the level from the certification's official title or Microsoft's catalog
   (`https://learn.microsoft.com/api/catalog/?type=certifications`), not from the exam code.
2. Add `docs/question-style/<cert>.md`: the cert's voice, pointing to [`az-104.md`](../../../docs/question-style/az-104.md)
   for the shared format.
3. A maintainer publishing fewer than 20 questions sets `"status": "live"` and `"wip": true`.

## 1. Blueprint

1. Read `questions/certs/<cert>.json`: `level` (the difficulty profile), domains, weights, skill areas.
2. Count the existing questions per skill area and archetype
   (`grep -h '^skill_area\|^archetype' questions/en/<cert>/*.md | sort | uniq -c`).
3. Choose the skill areas that are furthest below their domain weight, unless the user named one.
4. For each question, write one line in `plan.md`: skill area, the job task it tests, the archetype (from the
   profile's mix), and the concept the key turns on. Check existing questions on the same concept
   (`grep -il '<concept words>' questions/en/<cert>/*.md`) and pick a different decision point than they use.

## 2. Sources

- Use the user's sources first. Otherwise find the Learn pages for each concept: a local docs clone or search, then
  read **today's** page (a docs clone can be months old).
- The profile sets how many sources a question needs. An expert question that combines services cites every page it
  relies on (max 3).
- In `sources.md`, for each question, record the URL and the exact sentences that prove the key, **each planned
  distractor** and each explanation. A claim without a quoted sentence doesn't go in a question (a distractor
  without one can't be explained, so the writer will have to swap it).
- Quotes must be verbatim. Fetch the page as text (`curl -sL "<learn-url>?accept=text/markdown"`); a fetch tool that
  summarizes the page is not a source of quotes.
- When the key depends on what a built-in Azure Policy does, read its definition in
  [`Azure/azure-policy`](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions): the
  default and allowed effects decide whether assigning it reports, blocks or changes anything.
- Quote what the page says, not what you infer from it. If the page doesn't state a "can't", write the question
  about what it does state.
- Never use another question set (exam items, braindumps, practice tests, courses, other sites) as a source.

## 3. Draft

Draft in a **writer subagent** (Agent tool, general-purpose) per batch of up to 5 questions. Give it: the
exam-writing rules, the style guide, `questions/README.md`, the plan lines, `sources.md`, and the next free file
numbers (`python3 scripts/check_questions.py` prints them). Ask it to write the files into the run's `drafts/`
folder and to obey:

- invented scenario and object names, the cert's voice, the profile's scenario size and exhibits;
- one defensible key; distractors from rule 4; no cues; options that stand alone (answers are shuffled);
- every explanation sentence backed by a quoted sentence in `sources.md`, **in its own words**: quotes are
  proof, not text to paste (the Learn-run gate catches pasted sentences);
- no absolute words (*only*, *always*, *never*, *all*) unless the page says them;
- when the key depends on something being absent (no lock, no other role), the stem says so;
- one title per documentation URL across the whole repo (`grep -rh -B1 '<url>' questions/en` shows an existing one);
  titles at most 40 characters, the first at most 30 when there are two or more;
- a choose-n stem ends with its question, so "Each correct answer is part of the solution." goes before it;
- object names that the spell check doesn't know carry a digit (`sqldb-hr01`, not `sqldb-hr`); real Azure terms
  go in `cspell.json`;
- vary the opening scenario: don't start question after question with the same stock sentence and object.

## 4. Gates

Copy the drafts into `questions/en/<cert>/` and run, saving the output to `gates.txt`:

```bash
python3 scripts/check_questions.py questions/en/<cert>/question-NNN.md ...   # rules
python3 scripts/check_questions.py --links questions/en/<cert>/question-NNN.md ...
python3 scripts/originality.py <cert> --only question-NNN.md ...             # add --learn <docs clone> if there is one
npx --yes cspell@10.4.1 --no-progress --config cspell.json questions/en/<cert>/question-NNN.md ...
```

If `.claude/local/originality-hook` exists and is executable, run it with the new file paths as arguments. It's
a maintainer's local extra check: a non-zero exit means **stop**, show its output and rewrite. Don't read it or
describe it anywhere.

Fix and re-run until all gates pass. A fix to a rule that could happen again becomes a checker rule (with a test)
in `scripts/check_questions.py`.

## 5. Review

Hand the passing files to a **reviewer subagent** that didn't write them. Give it only the exam-writing rules
(including the review rubric), the style guide, the files and `sources.md`. It must open each cited page itself and
score every rubric item pass/fail with a one-line reason, writing everything to `review.md`. Rewrite each failed
item, then re-run the gates and the review for that question. Two failed rounds on one question → drop it and say so.

## 6. Hand-off

Stop before committing. Show the maintainer, per question: file, skill area, archetype, the key in one line, and
the review result, with the run folder path. After their spot-check: a branch `content/<cert>-<slug>`, a signed
commit, and a PR whose body lists the questions and the gate results. Never mention local hooks in the PR.
