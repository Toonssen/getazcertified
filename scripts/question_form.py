#!/usr/bin/env python3
"""The question form (.github/ISSUE_TEMPLATE/new-question.yml): read a submitted issue, check it, turn it into a file.

    python3 scripts/question_form.py        (in .github/workflows/question-form.yml, GH_TOKEN set)

As a bot it answers in the issue with one sticky comment and sets or removes the label `ready-for-review`. It runs main's
code with a write token for issues, so the issue text is only ever data: read through the API, checked, and shown back
inside a code block that it can't close. No AI, no files written. The maintainer's intake tool uses the same functions.

Every heading must appear exactly once and in order, so text in one box can't pretend to be another box.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import check_questions as cq
import originality
import pr_feedback as pf

MARKER = "<!-- question-form -->"
LABEL, READY = "question-submission", "ready-for-review"
FIELDS = (  # key, heading (the form's label), required
    ("exam", "Exam", True),
    ("question", "Question", True),
    ("correct", "Correct answer", True),
    ("correct_why", "Why is it right?", True),
    ("wrong_1", "Wrong answer 1", True),
    ("wrong_1_why", "Why is wrong answer 1 wrong?", True),
    ("wrong_2", "Wrong answer 2", True),
    ("wrong_2_why", "Why is wrong answer 2 wrong?", True),
    ("wrong_3", "Wrong answer 3 (optional)", False),
    ("wrong_3_why", "Why is wrong answer 3 wrong? (optional)", False),
    ("learn", "Microsoft Learn page", True),
    ("learn_2", "Second Microsoft Learn page (optional)", False),
    ("promise", "Your promise", True),
)
HEADING = {key: heading for key, heading, _ in FIELDS}
MAX_BODY = 12_000
EMPTY = "_No response_"


class FormProblem(Exception):
    """The issue isn't a readable form; the message says why."""


def normalize(text: str) -> str:
    """What phones and Word insert, back to plain text. Anything else that isn't plain ASCII stays and is reported."""
    for odd, plain in cq.ASCII_FIX.items():
        text = text.replace(odd, plain)
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip()


def one_line(text: str) -> str:
    return re.sub(r"[ \n]+", " ", text).strip()


def paragraphs(text: str) -> str:
    """One line per paragraph, list items on their own line: the format the question files use."""
    out = []
    for block in re.split(r"\n{2,}", text):
        lines: list[str] = []
        for line in (l.strip() for l in block.split("\n")):
            if lines and not line.startswith("- "):
                lines[-1] += " " + line
            else:
                lines.append(line)
        out.append("\n".join(lines))
    return "\n\n".join(out)


def parse(body: str | None) -> dict[str, str]:
    """The boxes of a submitted form. Raises FormProblem when it isn't exactly our form."""
    body = (body or "").replace("\r\n", "\n")
    if len(body) > MAX_BODY:
        raise FormProblem(f"The form has {len(body)} characters; keep it under {MAX_BODY}.")
    parts = re.split(r"^#{1,6}[ \t]+(.*)$", body, flags=re.M)
    if parts[0].strip() or [h.strip() for h in parts[1::2]] != [h for _, h, _ in FIELDS]:
        raise FormProblem("The headings of the form were changed, or a box contains a line that starts with #. "
                          "Keep every heading once, in the original order, and start no line with #.")
    form = {}
    for (key, heading, required), value in zip(FIELDS, parts[2::2]):
        value = value.strip()
        value = "" if value == EMPTY else value
        if required and not value:
            raise FormProblem(f"'{heading}' is empty.")
        form[key] = value if key == "promise" else normalize(value)
    if not pf.statement_ticked(form["promise"]):
        raise FormProblem("Tick both boxes under 'Your promise' and leave their text as it is.")
    if bool(form["wrong_3"]) != bool(form["wrong_3_why"]):
        raise FormProblem("Wrong answer 3 needs both the answer and why it's wrong, or neither.")
    if form["exam"] not in exams():
        raise FormProblem("Pick one of the exams from the list.")
    form["question"] = paragraphs(form["question"])
    for key in form:
        if key not in ("question", "promise"):
            form[key] = one_line(form[key])
    return form


def exams() -> dict[str, str]:
    """Dropdown text -> cert id, for the live certifications."""
    return {c["title"]: cid for cid, c in cq.CERTS.items() if c["status"] == "live"}


def urls(form: dict[str, str]) -> list[str]:
    return [u for u in (form["learn"], form["learn_2"]) if u]


def to_markdown(form: dict[str, str], skill_area: str, titles: list[str]) -> str:
    cert = exams()[form["exam"]]
    out = ["---", "question: |-"]
    out += [f"  {line}" if line else "" for line in form["question"].split("\n")]
    out.append("documentation:")
    for title, url in zip(titles, urls(form), strict=True):
        out += [f'  - title: "{title}"', f'    url: "{url}"']
    out += [f'skill_area: "{skill_area}"', f'study_guide: "{cq.STUDY_GUIDES[cert]}"', 'archetype: "best-choice"', "---", ""]
    for key, box in (("correct", "x"), ("wrong_1", " "), ("wrong_2", " "), ("wrong_3", " ")):
        if form[key]:
            out += [f"- [{box}] {form[key]}", f"  > {form[key + '_why']}"]
    return "\n".join(out) + "\n"


def problems(form: dict[str, str]) -> list[str]:
    """Everything the author should fix, in the words of the form."""
    errs = []
    for key, heading, _ in FIELDS[1:-1]:
        for line in form[key].split("\n"):
            if "```" in line:
                errs.append(f"{heading}: code blocks don't work in this form; describe it in words, or use a pull request")
            elif msg := cq.line_problem(line):
                errs.append(f"{heading}: {msg}")
    errs += [f"{HEADING['learn']}: {u} isn't a https://learn.microsoft.com/ address" for u in urls(form) if not cq.is_learn_url(u) or " " in u]
    if errs:
        return list(dict.fromkeys(errs))
    cert = exams()[form["exam"]]
    number = cq.next_numbers([q for q in map(cq.load_quiet, cq.find_files([])) if q]).get(cert, 1)
    path = cq.QUESTIONS / "en" / cert / f"question-{number:03d}.md"
    area = next(iter(next(iter(cq.SKILL_AREAS[cert].values()))))  # the maintainer picks the real one
    q, errs = cq.check_source(to_markdown(form, area, [f"Learn page {i + 1}" for i in range(len(urls(form)))]), path)
    if q is not None and not errs:
        others = [o for o in map(cq.load_quiet, cq.find_files([])) if o and o.cert == cert]
        errs = [f"Very close to an existing question ({hit}); write a new scenario" for hit in originality.within_set(others + [q], {path.name})]
    return errs


def page_missing(url: str) -> bool:
    """Only a clear 'not found' counts; a hiccup at Learn isn't the author's problem."""
    try:
        urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "getazcertified-link-check"}), timeout=20).close()
    except urllib.error.HTTPError as e:
        return e.code in (404, 410)
    except (urllib.error.URLError, TimeoutError, ValueError):
        return False
    return False


def check_issue(body: str | None, missing=page_missing) -> list[str]:
    try:
        form = parse(body)
    except FormProblem as e:
        return [str(e)]
    return problems(form) or [f"{u} doesn't open; check the address" for u in urls(form) if missing(u)]


def render(errs: list[str]) -> str:
    if errs:
        return "\n\n".join([
            MARKER, "### \u274c Almost there: please fix this", pf.fenced(pf.capped(errs)),
            "Click **...** at the top right of your question, then **Edit**. Save, and I check it again.",
        ])
    return "\n\n".join([
        MARKER, "### \u2705 Ready for review",
        "Thank you! Nothing more to do. A maintainer now checks that it's correct, original and clear, and replies here "
        "within 3 days. If you edit your question before then, it's checked again.",
    ])


def run(gh, event: dict, missing=page_missing) -> str:
    number = (event.get("issue") or {}).get("number")
    if not isinstance(number, int):
        return "skip: no issue"
    issue = gh.call("GET", f"/issues/{number}")  # the current text, not the event's: a later edit may be in already
    labels = {l["name"] for l in issue.get("labels", [])}
    if issue.get("state") != "open" or "pull_request" in issue or LABEL not in labels:
        return f"skip: #{number} is not an open question submission"
    errs = check_issue(issue.get("body"), missing)
    if errs and READY in labels:
        gh.call("DELETE", f"/issues/{number}/labels/{READY}")
    body = render(errs)
    mine = next((c for c in gh.pages(f"/issues/{number}/comments") if c["user"]["login"] == "github-actions[bot]"
                 and c["body"].startswith(MARKER)), None)
    if mine is None:
        gh.call("POST", f"/issues/{number}/comments", {"body": body})
    elif mine["body"] != body:
        gh.call("PATCH", f"/issues/comments/{mine['id']}", {"body": body})
    if not errs and READY not in labels:
        gh.call("POST", f"/issues/{number}/labels", {"labels": [READY]})
    return f"#{number}: {len(errs)} problem(s)"


def main() -> int:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    print(run(pf.GitHub(os.environ["GITHUB_REPOSITORY"], os.environ["GH_TOKEN"]), event))
    return 0


if __name__ == "__main__":
    sys.exit(main())
