# Maintaining getazcertified

How contributions are handled, written down so contributors know what to expect and so it stays consistent. Short on
purpose; [CONTRIBUTING.md](CONTRIBUTING.md) is the contributor's side.

## The routine

Submitted text is written by strangers. Read it on github.com or in the review file, and never hand it to an AI session
that has tools: no `gh issue view` or `gh pr diff` on outside work in Claude Code. Use `infra/intake.py` (private dev repo)
instead: it prints numbers and pass/fail only.

1. `infra/intake.py list`: which forms are ready.
2. `infra/intake.py review 120` (a pull request: `review --pr 121`). It runs every check and asks an AI without tools,
   memory or files for a second opinion.
3. **Open the review file it names and decide yourself**, with the checklist under "Reviewing a question". The AI can be
   wrong or fooled; it never counts as approval.
4. `infra/intake.py accept 120:storage-access`: one signed pull request, several forms at once if you like. It refuses a
   form that was edited after the review.
5. Merge when the checks are green, approve the deploy, then bring dev up to date with `infra/sync-from-prod.sh`.

To turn a form down, reply (texts under "Replies") and close it.

## Response times

| | Target |
|---|---|
| First reply on an issue or pull request | within 3 days |
| Decision (merge, changes requested, or declined) | within a week of the checks passing |

A quick "Thanks, I'll look at this on the weekend" counts as a reply. Nothing is closed automatically for being quiet.

## Starting the checks for a first-time contributor

Forms need no click. For pull requests, GitHub holds the workflows of someone without a merged PR until you click
**Approve and run workflows** on the PR, on **every push**. If they pushed several commits within seconds, GitHub
sometimes creates no checks for the newest commit
(seen 2026-11-26), and no button shows up. Close and reopen the PR: that starts the checks for the latest commit.

## What a stranger can't get around

A pull request runs its own copy of `ci.yml` and the scripts, so its green checks prove little. The commit status
**`contribution-gate`** is set by `pr-feedback.yml` from main's code: a fork may only add or change question files, with
both promises ticked and main's checker satisfied. The "Protect main" ruleset requires it. If it's missing, re-run `ci`.

`question-form.yml` answers forms. Anyone can start it by opening an issue, so the rules below hold for it too: main's code
only, the text is data, and no AI.

## Changing the workflows: the feedback bot

`pr-feedback.yml` greets first-timers, comments and labels on every pull request, also from forks. It runs on
`workflow_run` (after `ci`) with a write token, so it carries the same risk as `pull_request_target`: a stranger's pull
request starts a job that can write to this repo. It is safe only because it runs **main's code** and treats the `ci`
artifact as data. Keep it that way:

- Never check out or run the pull request's code in it (no `ref:` other than `main`, no `npm install`, build or test,
  no script taken from the artifact). Anything that needs the PR's code belongs in `ci.yml` (`pull_request`, read-only).
- Treat everything from the artifact and the PR (title, branch name, report text) as untrusted: read it from files or
  `$GITHUB_EVENT_PATH`, never put it into `${{ }}` inside `run:`, and re-check it against the API like
  `scripts/pr_feedback.py` does.
- No `pull_request_target` anywhere. If something needs write access on fork PRs, add it to `scripts/pr_feedback.py`.

Run the dev repo's `infra/audit-prod-repo.sh` before merging any workflow change.

## Reviewing a question

The checks already cover the format, links, spelling and numbering. The review is about the content:

- [ ] **Correct**: the marked answer is right *today*, according to the cited Learn page(s).
- [ ] **Backed**: every explanation follows from a cited page (open them; don't trust memory).
- [ ] **Original**: an own scenario, not a copied or rebuilt exam item, course or other site's question. Red flags:
  exam item-type wording the checker missed, oddly specific numbers or trivia that the cited Learn page doesn't
  contain, a `large-batch` first PR, a brand-new account, a PR that also loosens `check_exam_fingerprints`. Before
  merging a new question, search the web for one distinctive sentence of it in quotes; a hit on a dump or practice
  site means "Looks copied" below.
- [ ] **Clear**: one reading only; the stem says how many answers to pick; names and numbers are consistent.
- [ ] **Fair distractors**: wrong answers are plausible, and each explanation says why it's wrong.
- [ ] **Fits the set**: right `skill_area`; not a near-duplicate of an existing question.

A reword PR: the meaning stays the same (or the PR says why the facts changed), and the file name stays (it's the
question's id).

## Merging

- Squash merge. The contributor stays the author and shows up on the site's contributors list.
- Small fixes (a typo, a title): suggest them with GitHub's "Suggested change" so the contributor can apply them in one
  click, or push to their branch if they allowed edits, rather than asking for another round.
- A new certification stays `draft` until it has at least 20 questions over its skill groups. Going `live` is a
  maintainer PR that also adds its skill-area table to `questions/README.md`.
  Exception: `"status": "live"` with `"wip": true` publishes fewer than 20 questions, marked as work in progress on
  the catalog card. The checker skips the 20-question rule and the README table for it; drop `wip` (and add the table)
  once the cert reaches 20 questions.
- Certification files are maintainer-only: outsiders propose an exam in an issue, and a maintainer adds it by PR (the
  `write-questions` skill, step 0). Add the new exam to the form's list too; a test fails until you do.
- Several maintainer PRs that build on each other: chain their bases and link them as a GitHub stack with the
  [`gh stack`](https://github.com/github/gh-stack) extension (`GH_REPO=Toonssen/getazcertified gh stack link 52 53 54`,
  bottom first; it doesn't take `-R`). Linking also runs the checks on every PR in the stack, not just the bottom one.
  Merging the top PR lands the whole stack on main, bottom up; over the API that's
  `PUT /repos/Toonssen/getazcertified/pulls/<top>/merge-async` with `merge_method=squash` and the head `sha`.
  The same call on a lower PR lands that PR and those below it. If main moved (a release landed), rebase every branch
  of the stack onto it and push with `--force-with-lease`.
- A release PR can't share a stack with other PRs: the stack runs each PR's checks against main, so `check` sees the
  release's app/ files in the PR above it and fails it. Merge a release on its own.
- A `deploy` job that stays **queued** with nothing to approve is stuck on GitHub's side (seen 2026-12-09, five
  hours): cancel the run, re-run it, then approve.
- Docs-only PRs (CLAUDE.md, MAINTAINING.md, CONTRIBUTING.md, README.md, .claude/, docs/ except docs/question-style/)
  skip `unit`, `build` and `e2e` (job `changes`); they show as skipped and count as passed.
- A release PR that changes `supabase/migrations/` changes the live database the moment it merges: the Supabase GitHub
  integration applies new migrations to the prod project on push to main, while the site deploy still waits for
  approval. So a migration must work with the site that is live (add columns and tables first, remove old ones in a
  later release), released migration files are never edited (write a new one), and job `database` must be green.
- After every merge to main, check that a `ci` run started for the new commit (`gh run list -R Toonssen/getazcertified
  --branch main`). Once (2026-11-28) a merge started none; `gh workflow run ci.yml -R Toonssen/getazcertified --ref main`
  starts it, and the deploy still waits for approval.

## Replies

Be kind and specific. Thank people, say what happens next, and explain every "no".

**Merged**
> Thanks a lot, @name! Merged. It'll be on getazcertified.com with the next deploy, and you're now on the contributors
> list. 🎉

**Needs changes**
> Thanks for this! It's nearly there: <what and why, with the Learn page>. Edit the file in this PR and the checks run
> again. Shout if anything is unclear.

**Declined**
> Thank you for taking the time. I'm not merging this one because <reason>. <What would be accepted instead, or
> "an issue first next time saves you work">. I hope to see you again!

**Duplicate**
> Thanks! This is already covered by <link>, so I'm closing this one. If yours adds something, please say so and I'll
> reopen it.

**Looks copied from an exam or another site**
> Thanks for contributing. This looks very close to <source or "a real exam item">, and we only take original scenarios
> (CONTRIBUTING › The rules). Could you write a new scenario that tests the same skill? Happy to help.

## Takedown (suspected exam content)

Reports come by email to hello@getazcertified.com (CONTENT_POLICY.md promises: offline within 48 hours).

1. Reply that it's received. Don't quote the content anywhere public. Still an open form? Delete that issue (**Delete
   issue**, not close: the text stays in its edit history) and go to step 4. If it was accepted, delete it as well.
2. Maintainer PR from a branch of this repo deleting the question file(s); title `Remove <id> (content report)`,
   no details in the PR. Merge, approve the deploy; check the question is gone from getazcertified.com.
3. Sync dev (`infra/sync-from-prod.sh`) so a release doesn't bring it back.
4. Reply with what was done. Copied → it stays removed and the author's other questions get a second look.
   Not copied → it may come back, after a reword if that helps.
5. Git history still holds the text. For a formal rights-holder request, rewriting history means switching off the
   "Protect main" ruleset for the force push: robertt's call, and only on such a request.

## Starter issues

Keep a few issues labelled **`good first issue`** + **`help wanted`** open: small, well-described tasks (a topic that
needs a question, with the skill area and the Learn page to start from). When someone comments "I'd like to take
this", assign them and reply within a few days; if it goes quiet for a month, ask kindly before giving it to someone
else.
