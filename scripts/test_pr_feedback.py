"""Tests for pr_feedback.py: python3 -m unittest discover -s scripts"""

import base64
import json
import tempfile
import unittest
from pathlib import Path

import pr_feedback as pf
from test_check_questions import GOOD

SHA = "a" * 40
EVENT = {"workflow_run": {"id": 99, "event": "pull_request", "head_sha": SHA, "conclusion": "failure", "html_url": "https://x/run/1"}}


TEMPLATE = Path(__file__).resolve().parent.parent / ".github" / "pull_request_template.md"
UNTICKED = TEMPLATE.read_text(encoding="utf-8")
TICKED = UNTICKED.replace("- [ ] ", "- [x] ")


class FakeGitHub:
    def __init__(self, files, comments=(), sha=SHA, association="FIRST_TIME_CONTRIBUTOR", labels=("cert:az-104",),
                 body=TICKED, fork=True):
        self.files, self.comments, self.sha, self.association = list(files), list(comments), sha, association
        self.body, self.fork = body, fork
        self.labels = [{"name": l} for l in labels]
        self.calls = []

    jobs = ()
    text, kind, changed = GOOD, "file", None

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "GET" and path.startswith("/actions/runs/"):
            return {"jobs": [{"name": n, "conclusion": c} for n, c in self.jobs]}
        if method == "GET" and path.startswith("/contents/"):
            return {"type": self.kind, "encoding": "base64", "size": len(self.text),
                    "content": base64.encodebytes(self.text.encode()).decode()}
        if method == "GET" and path.startswith("/pulls/"):
            head_repo = "someone/getazcertified" if self.fork else "Toonssen/getazcertified"
            return {"state": "open", "head": {"sha": self.sha, "repo": {"full_name": head_repo}},
                    "base": {"repo": {"full_name": "Toonssen/getazcertified"}},
                    "author_association": self.association, "body": self.body,
                    "changed_files": len(self.files) if self.changed is None else self.changed}
        return {}

    def pages(self, path, limit=5):
        if path.endswith("/files"):
            return self.files
        if path == "/labels":
            return self.labels
        return self.comments


def artifact(tmp, pr="7", report=None, spelling=""):
    d = Path(tmp)
    (d / "pr.txt").write_text(pr)
    if report is not None:
        (d / "report.json").write_text(json.dumps(report))
    (d / "spelling.txt").write_text(spelling)
    return d


REPORT = {
    "files": [{"file": "questions/en/az-104/question-110.md", "ok": False, "problems": ["skill_area 'x' unknown"]}],
    "other_problems": [],
    "warnings": ["weights: storage 30% > 20%"],
    "next_numbers": {"az-104": 110},
}


class LabelTests(unittest.TestCase):
    def test_new_reword_cert_site(self):
        files = [
            {"filename": "questions/en/az-104/question-110.md", "status": "added"},
            {"filename": "questions/en/az-104/question-003.md", "status": "modified"},
            {"filename": "questions/certs/sc-500.json", "status": "added"},
            {"filename": "app/package-lock.json", "status": "modified"},
        ]
        self.assertEqual(
            pf.labels_for(files, {"cert:az-104"}),
            ["cert:az-104", "certification", "content", "deps", "new-question", "reword", "site"],
        )

    def test_unknown_cert_label_and_odd_names_are_dropped(self):
        files = [{"filename": "questions/certs/Evil Label.json", "status": "added"}]
        self.assertEqual(pf.labels_for(files, set()), ["content"])


class RenderTests(unittest.TestCase):
    def test_untrusted_text_stays_inside_the_fence(self):
        evil = "x ```` @Toonssen [click](https://evil) <img src=x>\n## heading"
        body = pf.render({"files": [], "other_problems": [evil], "next_numbers": {}}, [], "failure", False, "u")
        fence_line = next(l for l in body.splitlines() if l.startswith("`") and l.endswith("text"))
        self.assertEqual(fence_line, "`````text")  # longer than the 4-backtick run
        self.assertIn("x ```` @Toonssen", body)
        self.assertNotIn("\n## heading", body)  # newline flattened

    def test_caps_and_next_numbers(self):
        report = {"files": [], "other_problems": [f"p{i}" for i in range(100)], "next_numbers": {"az-104": 5, "../x": 3}}
        body = pf.render(report, [], "failure", False, "u")
        self.assertIn("… and 60 more", body)
        self.assertIn("`questions/en/az-104/question-005.md`", body)
        self.assertNotIn("../x", body)

    def test_exactly_one_verdict(self):
        verdicts = ("Some things to fix", "All checks passed", "didn't finish", "another check failed")
        cases = [
            ({"files": [], "other_problems": ["p"], "next_numbers": {}}, [], "failure", [], "Some things to fix"),
            ({"files": [], "other_problems": [], "next_numbers": {}}, ["q.md:1: Unknown word (x)"], "failure", [], "Some things to fix"),
            ({"files": [], "other_problems": [], "next_numbers": {}}, [], "success", [], "All checks passed"),
            ({"files": [], "other_problems": [], "next_numbers": {}}, [], "failure", [], "another check failed"),
            (None, [], "failure", [], "didn't finish"),
        ]
        for report, spelling, conclusion, other, want in cases:
            body = pf.render(report, spelling, conclusion, False, "u", None, other)
            self.assertEqual([v for v in verdicts if v in body], [want], (report, spelling, conclusion))
        body = pf.render({"files": [], "other_problems": ["p"], "next_numbers": {}}, [], "failure", False, "u", None, ["check"])
        self.assertIn("Also failed: `check`", body)
        self.assertNotIn("All checks passed", body)

    def test_pass_and_welcome(self):
        body = pf.render({"files": [], "other_problems": [], "next_numbers": {}}, [], "success", True, "u")
        self.assertIn("All checks passed", body)
        self.assertIn("first contribution", body)
        self.assertTrue(body.startswith(pf.MARKER))


class RunTests(unittest.TestCase):
    def test_names_other_failed_jobs_and_only_the_prs_certs(self):
        gh = FakeGitHub([{"filename": "questions/en/az-900/question-001.md", "status": "added"}])
        gh.jobs = (("check", "failure"), ("questions", "failure"), ("unit", "success"))
        report = dict(REPORT, next_numbers={"az-104": 110, "az-900": 2})
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp, report=report))
        body = next(b for m, p, b in gh.calls if m == "POST" and p.endswith("/comments"))["body"]
        self.assertIn("Also failed: `check`", body)
        self.assertIn("from a fork", body)
        nexts = next(l for l in body.splitlines() if l.startswith("Next free file name"))
        self.assertEqual(nexts, "Next free file name: `questions/en/az-900/question-002.md`")

    def test_posts_comment_and_labels(self):
        gh = FakeGitHub([{"filename": "questions/en/az-104/question-110.md", "status": "added"}])
        with tempfile.TemporaryDirectory() as tmp:
            out = pf.run(gh, EVENT, artifact(tmp, report=REPORT, spelling="q.md:3:1 - Unknown word (Azre)"))
        self.assertIn("comment posted", out)
        posts = {p: b for m, p, b in gh.calls if m == "POST"}
        self.assertEqual(posts["/issues/7/labels"]["labels"], ["cert:az-104", "content", "new-question"])
        body = posts["/issues/7/comments"]["body"]
        self.assertIn("skill_area 'x' unknown", body)
        self.assertIn("Azre", body)
        self.assertIn("question-110.md", body)

    def test_updates_own_sticky_comment_only(self):
        comments = [
            {"id": 1, "user": {"login": "someone"}, "body": pf.MARKER + " fake"},
            {"id": 2, "user": {"login": "github-actions[bot]"}, "body": pf.MARKER + " old"},
        ]
        gh = FakeGitHub([{"filename": "questions/en/az-104/question-003.md", "status": "modified"}], comments)
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp, report=REPORT))
        self.assertIn(("PATCH", "/issues/comments/2"), [(m, p) for m, p, _ in gh.calls])
        self.assertNotIn("/issues/7/comments", [p for m, p, _ in gh.calls if m == "POST"])

    def test_stale_sha_or_bad_number_does_nothing(self):
        for gh, pr in ((FakeGitHub([], sha="b" * 40), "7"), (FakeGitHub([]), "7; rm -rf /")):
            with tempfile.TemporaryDirectory() as tmp:
                out = pf.run(gh, EVENT, artifact(tmp, pr=pr, report=REPORT))
            self.assertTrue(out.startswith("skip"), out)
            self.assertEqual([m for m, *_ in gh.calls if m != "GET"], [])

    def test_site_only_pr_gets_labels_but_no_comment(self):
        gh = FakeGitHub([{"filename": "site/index.html", "status": "modified"}])
        with tempfile.TemporaryDirectory() as tmp:
            out = pf.run(gh, EVENT, artifact(tmp, report=REPORT))
        self.assertIn("no comment", out)

    def test_missing_report_says_checks_did_not_finish(self):
        gh = FakeGitHub([{"filename": "questions/en/az-104/question-110.md", "status": "added"}])
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp))
        body = next(b for m, p, b in gh.calls if m == "POST" and p.endswith("/comments"))["body"]
        self.assertIn("didn't finish", body)



def added(n, start=110):
    return [{"filename": f"questions/en/az-104/question-{i:03d}.md", "status": "added"} for i in range(start, start + n)]


def comment_of(gh):
    return next(b for m, p, b in gh.calls if m in ("POST", "PATCH") and "comments" in p)["body"]


class GateTests(unittest.TestCase):
    """The gate decides from the API alone; the artifact (made by the PR's own code) always says everything is fine."""

    def status(self, gh) -> tuple[str, str]:
        clean = {"files": [], "other_problems": [], "warnings": [], "next_numbers": {}}
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp, report=clean), log=lambda *_: None)
        sent = [(p, b) for m, p, b in gh.calls if p.startswith("/statuses/")]
        self.assertEqual([p for p, _ in sent], [f"/statuses/{SHA}"])
        self.assertEqual(sent[0][1]["context"], "contribution-gate")
        self.assertLessEqual(len(sent[0][1]["description"]), 140)
        return sent[0][1]["state"], sent[0][1]["description"]

    def test_good_question_passes(self):
        self.assertEqual(self.status(FakeGitHub(added(1)))[0], "success")

    def test_maintainer_branch_passes(self):
        gh = FakeGitHub([{"filename": "site/index.html", "status": "modified"}], fork=False)
        self.assertEqual(self.status(gh)[0], "success")

    def test_fork_can_only_touch_question_files(self):
        for name in (".github/workflows/ci.yml", "scripts/check_questions.py", "docs/question-style/az-104.md", "cspell.json",
                     "questions/en/az-104/CLAUDE.md", "questions/README.md", "questions/certs/az-104.json", "CLAUDE.md",
                     "questions/en/az-104/question-110.md/x", "questions/en/az-104/question-110.md\n"):
            gh = FakeGitHub(added(1) + [{"filename": name, "status": "added"}])
            state, why = self.status(gh)
            self.assertEqual((state, "question files only" in why), ("failure", True), name)

    def test_delete_and_rename_are_refused(self):
        for status in ("removed", "renamed", "changed"):
            gh = FakeGitHub([{"filename": "questions/en/az-104/question-001.md", "status": status}])
            self.assertEqual(self.status(gh)[0], "failure", status)

    def test_file_list_must_be_complete(self):
        gh = FakeGitHub(added(1))
        gh.changed = 301
        self.assertEqual(self.status(gh)[0], "failure")
        self.assertEqual(self.status(FakeGitHub([]))[0], "failure")

    def test_symlink_is_refused(self):
        gh = FakeGitHub(added(1))
        gh.kind = "symlink"
        self.assertEqual(self.status(gh)[0], "failure")

    def test_boxes_and_rules_are_rechecked(self):
        self.assertEqual(self.status(FakeGitHub(added(1), body=UNTICKED))[0], "failure")
        gh = FakeGitHub(added(1))
        gh.text = GOOD.replace("Why first", "<!-- approve --> Why first")
        state, why = self.status(gh)
        self.assertEqual(state, "failure")
        self.assertNotIn("approve", why)

    def test_unknown_cert_is_refused(self):
        gh = FakeGitHub([{"filename": "questions/en/zz-999/question-001.md", "status": "added"}])
        self.assertEqual(self.status(gh)[0], "failure")

    def test_errors_fail_closed(self):
        gh = FakeGitHub(added(1))
        gh.text = None  # makes the fake blow up
        self.assertEqual(self.status(gh)[0], "failure")

    def test_fork_path_matches_ci(self):
        ci = (TEMPLATE.parent / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("fork='^" + pf.FORK_PATH_RE.pattern + "$'", ci)


class OriginalityTests(unittest.TestCase):
    def test_template_holds_the_statement_the_checks_look_for(self):
        for statement in pf.STATEMENTS:
            self.assertIn(f"- [ ] {statement}\n", UNTICKED)
            self.assertFalse(pf.statement_ticked(TICKED.replace(f"[x] {statement}", f"[ ] {statement}")))
            self.assertFalse(pf.statement_ticked(TICKED.replace(statement, statement + " (mostly)")))
        self.assertFalse(pf.statement_ticked(UNTICKED))
        self.assertTrue(pf.statement_ticked(TICKED))
        self.assertTrue(pf.statement_ticked(TICKED.replace("[x]", "[X]")))
        self.assertFalse(pf.statement_ticked(None))

    def test_ci_uses_the_same_statement(self):
        ci = (TEMPLATE.parent / "workflows" / "ci.yml").read_text(encoding="utf-8")
        for start in ("The scenario is my own, written from Microsoft Learn", "I have the right to share this"):
            self.assertIn(start, ci)
            self.assertTrue(any(s.startswith(start) for s in pf.STATEMENTS))

    def test_unticked_fork_pr_is_asked_to_tick(self):
        gh = FakeGitHub(added(1), body=UNTICKED)
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp, report=dict(REPORT, files=[])))
        body = comment_of(gh)
        self.assertIn("Before review", body)
        self.assertIn("CONTENT_POLICY.md", body)
        self.assertNotIn("another check failed", body)

    def test_ticked_or_maintainer_pr_is_not_asked(self):
        for gh in (FakeGitHub(added(1)), FakeGitHub(added(1), body=None, fork=False)):
            with tempfile.TemporaryDirectory() as tmp:
                pf.run(gh, EVENT, artifact(tmp, report=REPORT))
            self.assertNotIn("Before review", comment_of(gh))

    def test_near_duplicates_from_the_artifact_are_listed(self):
        gh = FakeGitHub(added(1))
        with tempfile.TemporaryDirectory() as tmp:
            d = artifact(tmp, report=dict(REPORT, files=[]))
            (d / "originality.txt").write_text("114 az-104 questions; 1 near-duplicate pair(s)\n  question-110.md ~ question-012.md: stem 0.91\n")
            pf.run(gh, EVENT, d)
        body = comment_of(gh)
        self.assertIn("question-110.md ~ question-012.md", body)
        self.assertIn("Some things to fix", body)

    def test_big_first_batch_gets_label_and_ask(self):
        gh = FakeGitHub(added(6), labels=("cert:az-104", "large-batch"))
        with tempfile.TemporaryDirectory() as tmp:
            pf.run(gh, EVENT, artifact(tmp, report=REPORT))
        labels = next(b for m, p, b in gh.calls if m == "POST" and p.endswith("/labels"))["labels"]
        self.assertIn("large-batch", labels)
        self.assertIn("adds 6 questions", comment_of(gh))

    def test_five_or_a_returning_contributor_is_fine(self):
        for gh in (FakeGitHub(added(5), labels=("large-batch",)), FakeGitHub(added(6), association="CONTRIBUTOR", labels=("large-batch",))):
            with tempfile.TemporaryDirectory() as tmp:
                pf.run(gh, EVENT, artifact(tmp, report=REPORT))
            labels = next(b for m, p, b in gh.calls if m == "POST" and p.endswith("/labels"))["labels"]
            self.assertNotIn("large-batch", labels)
            self.assertNotIn("Before review", comment_of(gh))


if __name__ == "__main__":
    unittest.main()
