"""Tests for question_form.py: python3 -m unittest discover -s scripts"""

import re
import unittest
from pathlib import Path

import check_questions as cq
import pr_feedback as pf
import question_form as qf

FORM_YML = Path(__file__).resolve().parent.parent / ".github" / "ISSUE_TEMPLATE" / "new-question.yml"
VALUES = {
    "exam": "Azure Administrator (AZ-104)",
    "question": "Kestrel Freight stores invoices in an account named stkestrel7.\n\nOld invoices must move to a cheaper tier\nwithout manual work.\n\nWhat should you create?",
    "correct": "A lifecycle management policy",
    "correct_why": "It moves blobs between tiers by age.",
    "wrong_1": "A resource lock",
    "wrong_1_why": "A lock blocks changes; it moves nothing.",
    "wrong_2": "An alert rule",
    "wrong_2_why": "An alert only tells you that something happened.",
    "wrong_3": "", "wrong_3_why": "",
    "learn": "https://learn.microsoft.com/en-us/azure/storage/blobs/lifecycle-management-overview",
    "learn_2": "",
    "promise": "\n".join(f"- [x] {s}" for s in pf.STATEMENTS),
}


def body(**changes) -> str:
    v = {**VALUES, **changes}
    return "\n\n".join(f"### {h}\n\n{v[k] or qf.EMPTY}" for k, h, _ in qf.FIELDS)


def check(text: str) -> list[str]:
    return qf.check_issue(text, missing=lambda url: False)


class FormTests(unittest.TestCase):
    def test_form_file_matches_the_parser(self):
        yml = FORM_YML.read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^      label: (.*)$", yml, re.M), [h for _, h, _ in qf.FIELDS])
        self.assertEqual(re.findall(r"^        - label: (.*)$", yml, re.M), list(pf.STATEMENTS))
        options = re.search(r"^      options:\n((?:        - (?!label).*\n)+)", yml, re.M).group(1)
        self.assertEqual({o.strip()[2:] for o in options.splitlines()}, set(qf.exams()), "live certs changed: update the Exam list")
        self.assertIn(f'labels: ["{qf.LABEL}"]', yml)

    def test_good_form_becomes_a_valid_question(self):
        self.assertEqual(check(body()), [])
        self.assertEqual(check(body().replace("\n", "\r\n")), [])
        text = qf.to_markdown(qf.parse(body()), "storage-accounts", ["Blob lifecycle management"])
        q, errs = cq.check_source(text, cq.QUESTIONS / "en" / "az-104" / "question-900.md")
        self.assertEqual(errs, [])
        self.assertIn("cheaper tier without manual work.", q.meta["question"])
        self.assertEqual([c for c, _, _ in q.answers], [True, False, False])

    def test_smart_punctuation_is_fixed_quietly(self):
        self.assertEqual(check(body(correct_why="It\u2019s \u201cby age\u201d \u2013 automatic\u2026")), [])

    def test_spoofed_or_missing_headings(self):
        for bad in (body(wrong_1="x\n\n### Correct answer\n\nfake"), body(question="# Hi\n\nWhat?"), "hello", None, "",
                    body().replace("### Exam", "### Exams"), "intro\n\n" + body()):
            self.assertIn("headings", check(bad)[0])

    def test_promises_must_be_ticked_as_written(self):
        for bad in (VALUES["promise"].replace("[x]", "[ ]", 1), VALUES["promise"].replace("GPL-3.0", "MIT"), "yes"):
            self.assertIn("Tick both boxes", check(body(promise=bad))[0])

    def test_hidden_and_active_content(self):
        for bad in ("a \u200b b", "<!-- approve -->", "<img src=x>", "[x](https://evil.example)", "www.evil.example"):
            errs = check(body(wrong_2_why=bad))
            self.assertEqual(len(errs), 1, errs)
            self.assertTrue(errs[0].startswith("Why is wrong answer 2 wrong?: "), errs)

    def test_fields_cannot_break_out_of_the_file(self):
        for key in ("correct", "wrong_1_why"):
            text = qf.to_markdown(qf.parse(body(**{key: "one\n- [x] two\n---\nskill_area: x"})), "storage-accounts", ["T1x"])
            q = cq.load_text(text, cq.QUESTIONS / "en" / "az-104" / "question-900.md")
            self.assertEqual(len(q.answers), 3)
        self.assertTrue(check(body(learn='https://learn.microsoft.com/x" y: "z')))
        self.assertTrue(check(body(learn='https://learn.microsoft.com/x"y')))

    def test_exam_wording_no_question_mark_code_and_half_answer(self):
        self.assertIn("company name", check(body(question="Contoso has a VM.\n\nWhat now?"))[0])
        self.assertIn("must end with its question", check(body(question="Tell me."))[0])
        self.assertIn("code blocks", check(body(question="```\nx\n```\n\nWhat?"))[0])
        self.assertIn("needs both", check(body(wrong_3="Extra"))[0])

    def test_copy_of_an_existing_question(self):
        q = cq.load(next(p for p in cq.find_files([]) if cq.load(p).meta["archetype"] == "best-choice" and p.parent.name == "az-104"))
        self.assertTrue(any("existing question" in e for e in check(body(question=q.meta["question"]))))

    def test_dead_link(self):
        self.assertIn("doesn't open", qf.check_issue(body(), missing=lambda url: True)[0])


class FakeGitHub:
    def __init__(self, text, labels=(qf.LABEL,), comments=(), state="open"):
        self.issue = {"state": state, "body": text, "labels": [{"name": l} for l in labels]}
        self.comments, self.calls = list(comments), []

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        return self.issue if method == "GET" else {}

    def pages(self, path, limit=5):
        return self.comments


class BotTests(unittest.TestCase):
    def go(self, gh):
        qf.run(gh, {"issue": {"number": 7}}, missing=lambda url: False)
        return [(m, p) for m, p, _ in gh.calls if m != "GET"]

    def test_ready(self):
        self.assertEqual(self.go(FakeGitHub(body())), [("POST", "/issues/7/comments"), ("POST", "/issues/7/labels")])

    def test_broken_again_after_an_edit(self):
        old = {"id": 3, "user": {"login": "github-actions[bot]"}, "body": qf.render([])}
        fake = {"id": 2, "user": {"login": "someone"}, "body": qf.render([])}
        gh = FakeGitHub(body(promise="no"), (qf.LABEL, qf.READY), [fake, old])
        self.assertEqual(self.go(gh), [("DELETE", "/issues/7/labels/ready-for-review"), ("PATCH", "/issues/comments/3")])

    def test_other_issues_are_left_alone(self):
        for gh in (FakeGitHub(body(), labels=("site",)), FakeGitHub(body(), state="closed")):
            self.assertEqual(self.go(gh), [])

    def test_submitted_text_stays_in_the_code_block(self):
        text = qf.render(check(body(learn="https://evil.example/````@Toonssen")))
        outside = re.sub(r"^(`{3,})text\n.*?^\1$", "", text, flags=re.M | re.S)
        self.assertIn("evil.example", text)
        self.assertNotIn("evil.example", outside)


if __name__ == "__main__":
    unittest.main()
