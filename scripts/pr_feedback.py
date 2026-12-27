#!/usr/bin/env python3
"""PR feedback bot, stage 2: one sticky comment + labels on a pull request after the ci workflow ran, and the
`contribution-gate` commit status.

    python3 scripts/pr_feedback.py <artifact-dir>        (in .github/workflows/pr-feedback.yml, GH_TOKEN set)

Runs from main in a workflow_run job (write token), never on pull-request code. Stage 1 (ci.yml, job `questions`) ran on
the PR's code and left an artifact: pr.txt (PR number), report.json (scripts/check_questions.py --report) and
spelling.txt (cspell) and originality.txt (scripts/originality.py). All of that is untrusted:
- the PR number is only used after the API confirms that PR's head is the commit the ci run checked;
- labels come from the PR's file list as the API returns it, from a fixed allowlist (cert:<id> only if that label exists);
- report text is shown inside a code fence longer than any backtick run in it, capped in count and length, so it
  can't format, mention or link anything.

The gate (required by the "Protect main" ruleset) exists because a pull_request run uses the PR's own ci.yml and scripts,
so a fork could make its own checks pass. It trusts nothing from that run: main's code reads the PR's file list and the
question files from the API, allows a fork to add or change question files only, and runs main's checker on them as data.
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import check_questions as cq

MARKER = "<!-- pr-feedback -->"
API = "https://api.github.com"
MAX_ITEMS = 40
MAX_ITEM_CHARS = 600
MAX_FILE_BYTES = 512 * 1024
FIRST_TIME = {"FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"}
CERT_ID_RE = re.compile(r"[a-z]{2,4}-\d{3}")
QUESTION_RE = re.compile(r"questions/en/([a-z]{2,4}-\d{3})/question-\d+\.md")
CONTENT_PREFIXES = ("questions/", "docs/question-style/", "cspell.json", "CONTRIBUTING.md")
# What every contributor promises: the PR template and the question form use exactly these lines (tested), and ci.yml
# (job `questions`) looks for the start of both.
STATEMENTS = (
    "The scenario is my own, written from Microsoft Learn. It is not from a real exam, braindump, course, book or other site, and not from memory of one",
    "I have the right to share this and agree to publish it under GPL-3.0",
)
GATE = "contribution-gate"
FORK_PATH_RE = re.compile(r"questions/en/[a-z]{2,4}-[0-9]{3}/question-[0-9]{3}\.md")  # same as fork= in ci.yml
MAX_PR_FILES = 50
MAX_NEW_FIRST_TIME = 5  # more new questions than this in a first PR gets the `large-batch` label (dumps come in bulk)


def labels_for(files: list[dict], existing: set[str]) -> list[str]:
    """Labels from the PR's changed files (API objects with filename/status)."""
    labels: set[str] = set()
    for f in files:
        name, status = f.get("filename", ""), f.get("status", "")
        if name.startswith(CONTENT_PREFIXES):
            labels.add("content")
        m = QUESTION_RE.fullmatch(name)
        if m:
            labels.add("new-question" if status == "added" else "reword")
            labels.add(f"cert:{m.group(1)}")
        m = re.fullmatch(r"questions/certs/([a-z0-9-]+)\.json", name)
        if m and CERT_ID_RE.fullmatch(m.group(1)):
            labels.add("certification")
            labels.add(f"cert:{m.group(1)}")
        if name.startswith(("app/", "site/")):
            labels.add("site")
        if name in ("app/package.json", "app/package-lock.json"):
            labels.add("deps")
    return sorted(l for l in labels if not l.startswith("cert:") or l in existing)


def statement_ticked(body: object) -> bool:
    """Both promises ticked, word for word (an edited promise is no promise)."""
    if not isinstance(body, str):
        return False
    lines = {line.strip() for line in body.splitlines()}
    return all(any(f"{b} [{x}] {s}" in lines for b in "-*" for x in "xX") for s in STATEMENTS)


def is_fork(pr: dict) -> bool:
    """Anything but a branch of this repo; a deleted fork (repo null) counts as a fork."""
    head = ((pr.get("head") or {}).get("repo") or {}).get("full_name")
    base = ((pr.get("base") or {}).get("repo") or {}).get("full_name")
    return not head or head != base


def gate(gh, pr: dict, files: list[dict]) -> str | None:
    """None when the PR may be merged as far as the gate is concerned, else the reason (shown in the commit status)."""
    if not is_fork(pr):
        return None
    if len(files) != pr.get("changed_files") or not 0 < len(files) <= MAX_PR_FILES:
        return f"Please keep a pull request to at most {MAX_PR_FILES} question files"
    for f in files:
        if not FORK_PATH_RE.fullmatch(f.get("filename", "")):
            return "Forks can change question files only; open an issue for anything else"
        if f.get("status") not in ("added", "modified"):
            return "Forks can add or change questions, not delete or rename them"
    if not statement_ticked(pr.get("body")):
        return "Tick both boxes in the pull request description"
    for f in files:
        # The base repo serves the PR's commits too. A symlink or submodule comes back with another type.
        got = gh.call("GET", f"/contents/{f['filename']}?ref={pr['head']['sha']}") or {}
        if got.get("type") != "file" or got.get("encoding") != "base64" or got.get("size", MAX_FILE_BYTES) >= MAX_FILE_BYTES:
            return "A question must be a regular text file"
        try:
            text = base64.b64decode(got["content"]).decode("utf-8")
        except ValueError:
            return "A question must be a regular text file"
        path = cq.ROOT / f["filename"]
        if path.parent.name not in cq.CERTS:
            return "Unknown certification; propose it in an issue first"
        if cq.check_source(text, path)[1]:
            return f"{path.parent.name}/{path.name} breaks the question rules; see the bot's comment"
    return None


def new_questions(files: list[dict]) -> int:
    return sum(1 for f in files if QUESTION_RE.fullmatch(f.get("filename", "")) and f.get("status") == "added")


def asks_for(files: list[dict], pr: dict) -> list[str]:
    """What a fork PR still has to do before review: the originality statement, and splitting a big first batch."""
    if not is_fork(pr):
        return []  # a maintainer's branch
    asks = []
    if any(QUESTION_RE.fullmatch(f.get("filename", "")) for f in files) and not statement_ticked(pr.get("body")):
        asks.append(
            "Please tick **both boxes** in the pull request description: that the scenario is your own, and that you agree "
            "to GPL-3.0 (edit the description, put an `x` in each box and leave the text as it is). If the boxes are gone, "
            "copy them back in:\n\n  ```text\n" + "".join(f"  - [ ] {s}\n" for s in STATEMENTS) + "  ```\n\n  We only publish original questions, never real exam "
            "items, braindumps or another site's questions: see "
            "[CONTENT_POLICY.md](https://github.com/Toonssen/getazcertified/blob/main/CONTENT_POLICY.md). "
            "The `questions` check turns green once they're ticked."
        )
    if pr.get("author_association") in FIRST_TIME and new_questions(files) > MAX_NEW_FIRST_TIME:
        asks.append(
            f"This first pull request adds {new_questions(files)} questions. Could you split it into pull requests of "
            f"at most {MAX_NEW_FIRST_TIME}? Smaller batches get a careful review sooner."
        )
    return asks


def touches_content(files: list[dict]) -> bool:
    return any(f.get("filename", "").startswith(CONTENT_PREFIXES) for f in files)


def clean(item: object) -> str:
    """One line of untrusted text: no control characters, capped."""
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(item)).strip()
    return text if len(text) <= MAX_ITEM_CHARS else text[: MAX_ITEM_CHARS - 1] + "…"


def fenced(lines: list[str]) -> str:
    """A code block that its content can't close: the fence is longer than any run of backticks inside."""
    longest = max((len(r) for line in lines for r in re.findall(r"`+", line)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n" + "\n".join(lines) + f"\n{fence}"


def capped(items: list[str]) -> list[str]:
    out = [clean(i) for i in items[:MAX_ITEMS]]
    if len(items) > MAX_ITEMS:
        out.append(f"… and {len(items) - MAX_ITEMS} more (see the checks)")
    return out


def render(
    report: dict | None,
    spelling: list[str],
    conclusion: str,
    first_time: bool,
    run_url: str,
    certs: set[str] | None = None,
    other_failed: list[str] | None = None,
    asks: list[str] | None = None,
) -> str:
    """The comment. certs: show next numbers only for these (the PR's); other_failed: failed jobs besides `questions`."""
    parts = [MARKER]
    if first_time:
        parts.append(
            "👋 Thanks for your first contribution to getazcertified! The checks below run on every push; "
            "a maintainer reviews the content once they pass. Guide: "
            "[CONTRIBUTING.md](https://github.com/Toonssen/getazcertified/blob/main/CONTRIBUTING.md)."
        )
    problems: list[str] = []
    warnings: list[str] = []
    nexts: dict = {}
    if report is not None:
        for f in report.get("files", [])[:1000]:
            for p in f.get("problems", [])[:20]:
                problems.append(f"{f.get('file', '?')}: {p}")
        problems += [str(p) for p in report.get("other_problems", [])[:1000]]
        warnings = [str(w) for w in report.get("warnings", [])[:20]]
        nexts = report.get("next_numbers", {}) if isinstance(report.get("next_numbers"), dict) else {}

    if asks:
        parts.append("### ✋ Before review\n\n" + "\n".join(f"- {a}" for a in asks))
    if report is None and not other_failed:
        parts.append(f"### ⚠️ The question checks didn't finish\nSee [the checks]({run_url}) for what went wrong.")
    elif problems or spelling:
        parts.append("### ❌ Some things to fix")
        if problems:
            parts.append("Question rules (also shown inline under *Files changed*):\n\n" + fenced(capped(problems)))
        if spelling:
            parts.append(
                "Spelling: is it a typo? Please fix it. Is it a real Azure term? Leave it, we'll add it to the dictionary.\n\n"
                + fenced(capped(spelling))
            )
        parts.append("Edit the file in this pull request to fix them; the checks run again and this comment updates.")
    if other_failed:
        hint = (
            " `check` fails when a pull request from a fork changes anything but question files; "
            "for the rest please open an issue."
            if "check" in other_failed else ""
        )
        parts.append(f"Also failed: {', '.join(f'`{j}`' for j in other_failed)} (see [the checks]({run_url})).{hint}")
    elif report is not None and not (problems or spelling):
        if conclusion != "success" and not asks:
            parts.append(f"### ⚠️ The question rules pass, but another check failed\nSee [the checks]({run_url}).")
        else:
            parts.append("### ✅ All checks passed\nA maintainer will review the content (correct, original, clear, fair).")
    if warnings:
        parts.append("For the maintainer (no action needed):\n\n" + fenced(capped(warnings)))
    good = {
        c: n for c, n in nexts.items()
        if isinstance(c, str) and CERT_ID_RE.fullmatch(c) and isinstance(n, int) and 0 < n < 1000
        and (not certs or c in certs)
    }
    if good:
        parts.append(
            "Next free file name: "
            + ", ".join(f"`questions/en/{c}/question-{n:03d}.md`" for c, n in sorted(good.items()))
        )
    parts.append(f"<sub>[Checks]({run_url}) · updated for every push</sub>")
    return "\n\n".join(parts)


def read_small(path: Path) -> str | None:
    if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
        return None
    return path.read_text(encoding="utf-8", errors="replace")


class GitHub:
    def __init__(self, repo: str, token: str):
        self.repo, self.token = repo, token

    def call(self, method: str, path: str, body: dict | None = None):
        req = urllib.request.Request(
            f"{API}/repos/{self.repo}{path}",
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "getazcertified-pr-feedback",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        return json.loads(data) if data else None

    def pages(self, path: str, limit: int = 5) -> list:
        out: list = []
        for page in range(1, limit + 1):
            sep = "&" if "?" in path else "?"
            batch = self.call("GET", f"{path}{sep}per_page=100&page={page}")
            out += batch
            if len(batch) < 100:
                break
        return out


def run(gh, event: dict, artifact: Path, log=print) -> str:
    wr = event.get("workflow_run") or {}
    if wr.get("event") != "pull_request":
        return "skip: not a pull_request run"
    raw = (read_small(artifact / "pr.txt") or "").strip()
    if not re.fullmatch(r"\d{1,7}", raw):
        return "skip: no PR number in the artifact"
    number = int(raw)
    pr = gh.call("GET", f"/pulls/{number}")
    if pr.get("state") != "open" or pr.get("head", {}).get("sha") != wr.get("head_sha"):
        return f"skip: PR #{number} is closed or has moved on from {wr.get('head_sha')}"
    files = gh.pages(f"/pulls/{number}/files", limit=3)
    sha = pr["head"]["sha"]
    try:
        refusal = gate(gh, pr, files)
    except Exception as e:  # fail closed: an unexpected answer or bug must never leave the gate open
        log(f"gate error: {type(e).__name__}")
        refusal = "The gate could not check this pull request; a maintainer will look"
    gh.call("POST", f"/statuses/{sha}", {
        "state": "failure" if refusal else "success", "context": GATE,
        "description": (refusal or "Only allowed changes")[:140],
    })
    existing = {l["name"] for l in gh.pages("/labels", limit=3)}
    labels = labels_for(files, existing)
    if pr.get("author_association") in FIRST_TIME and new_questions(files) > MAX_NEW_FIRST_TIME and "large-batch" in existing:
        labels.append("large-batch")
    if labels:
        gh.call("POST", f"/issues/{number}/labels", {"labels": labels})

    comments = gh.pages(f"/issues/{number}/comments", limit=5)
    mine = next(
        (c for c in comments if c.get("user", {}).get("login") == "github-actions[bot]" and c.get("body", "").startswith(MARKER)),
        None,
    )
    if not touches_content(files) and mine is None:
        return f"PR #{number}: labels {labels}, no question changes, no comment"

    report = None
    text = read_small(artifact / "report.json")
    if text:
        try:
            report = json.loads(text)
            if not isinstance(report, dict):
                report = None
        except ValueError:
            report = None
    spelling = [l for l in (read_small(artifact / "spelling.txt") or "").splitlines() if l.strip()]
    near = [l.strip() for l in (read_small(artifact / "originality.txt") or "").splitlines() if l.startswith("  ")]
    if near and report is not None:
        report.setdefault("other_problems", [])
        if isinstance(report["other_problems"], list):
            report["other_problems"] += [f"very close to an existing question ({l}); write a new scenario" for l in near]
    certs = {m.group(1) for f in files if (m := re.match(r"questions/(?:en|certs)/([a-z]{2,4}-\d{3})", f.get("filename", "")))}
    other_failed: list[str] = []
    run_id = wr.get("id")
    if isinstance(run_id, int):
        jobs = gh.call("GET", f"/actions/runs/{run_id}/jobs?per_page=50") or {}
        other_failed = sorted(
            clean(j.get("name", "?")) for j in jobs.get("jobs", [])
            if j.get("conclusion") == "failure" and j.get("name") != "questions"
        )
    body = render(
        report,
        spelling,
        str(wr.get("conclusion")),
        pr.get("author_association") in FIRST_TIME,
        str(wr.get("html_url", "")),
        certs,
        other_failed,
        asks_for(files, pr),
    )
    if mine:
        gh.call("PATCH", f"/issues/comments/{mine['id']}", {"body": body})
    else:
        gh.call("POST", f"/issues/{number}/comments", {"body": body})
    return f"PR #{number}: labels {labels}, comment {'updated' if mine else 'posted'}"


def main(argv: list[str]) -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    gh = GitHub(os.environ["GITHUB_REPOSITORY"], os.environ["GH_TOKEN"])
    try:
        print(run(gh, event, Path(argv[1])))
    except urllib.error.HTTPError as e:
        print(f"::error::GitHub API {e.code} on {e.url}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
