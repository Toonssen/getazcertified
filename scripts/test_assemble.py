"""Tests for scripts/assemble.py: contributor section, challenges switch, CSP. Run: python -m unittest discover -s scripts"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "assemble.py"


def fake_out(root: Path, people: list[dict] | str | None) -> Path:
    """A minimal built app: en.html plus, optionally, contributors.json and an avatar file per valid entry."""
    out = root / "out"
    (out / "contributors").mkdir(parents=True)
    (out / "en.html").write_text("<!doctype html><html lang=en><title>x</title></html>", encoding="utf-8")
    if people is not None:
        raw = people if isinstance(people, str) else json.dumps(people)
        (out / "contributors" / "contributors.json").write_text(raw, encoding="utf-8")
        if isinstance(people, list):
            for c in people:
                if isinstance(c, dict) and isinstance(c.get("avatar"), str) and c["avatar"].startswith("/contributors/"):
                    (out / c["avatar"].lstrip("/")).write_bytes(b"png")
    return out


def run(out: Path, dist: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    clean = {k: v for k, v in os.environ.items() if k not in ("NEXT_PUBLIC_CHALLENGES", "NEXT_PUBLIC_SUPABASE_URL")}
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(out), str(dist)], capture_output=True, text=True, env={**clean, **(env or {})}
    )


def with_challenges(out: Path) -> Path:
    (out / "en" / "challenges").mkdir(parents=True)
    (out / "en" / "challenges.html").write_text("<!doctype html><title>c</title>", encoding="utf-8")
    (out / "en" / "challenges" / "gauntlet.html").write_text("<!doctype html><title>g</title>", encoding="utf-8")
    return out


SUPA = "https://lcafnlimmydhwbplnfdm.supabase.co"


def csp_of(dist: Path) -> str:
    for line in (dist / "_headers").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("Content-Security-Policy:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError("no CSP in _headers")


class LoadContributors(unittest.TestCase):
    def test_valid_entries_only(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            out = fake_out(Path(d), [
                {"login": "octocat", "avatar": "/contributors/octocat.png", "contributions": 3},
                {"login": "<script>", "avatar": "/contributors/x.png", "contributions": 1},
                {"login": "evil", "avatar": "https://example.com/e.png", "contributions": 1},
                {"login": "dots", "avatar": "/contributors/../../etc.png", "contributions": 1},
                "not-a-dict",
            ])
            (out / "contributors" / "nofile.png").unlink(missing_ok=True)
            people = assemble.load_contributors(out)
            self.assertEqual([c["login"] for c in people], ["octocat"])

    def test_avatar_file_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            out = fake_out(Path(d), [{"login": "ghost", "avatar": "/contributors/ghost.png", "contributions": 1}])
            (out / "contributors" / "ghost.png").unlink()
            self.assertEqual(assemble.load_contributors(out), [])

    def test_missing_or_broken_file(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(assemble.load_contributors(fake_out(Path(d) / "a", None)), [])
            self.assertEqual(assemble.load_contributors(fake_out(Path(d) / "b", "{not json")), [])
            self.assertEqual(assemble.load_contributors(fake_out(Path(d) / "c", '{"login": "x"}')), [])


class Render(unittest.TestCase):
    def test_empty_renders_nothing(self) -> None:
        self.assertEqual(assemble.render_contributors([]), "")

    def test_singular_and_plural(self) -> None:
        one = [{"login": "a", "avatar": "/contributors/a.png", "contributions": 1}]
        self.assertIn("1 person has helped", assemble.render_contributors(one))
        self.assertIn('title="a: 1 contribution"', assemble.render_contributors(one))
        two = one + [{"login": "b", "avatar": "/contributors/b.png", "contributions": 5}]
        html = assemble.render_contributors(two)
        self.assertIn("2 people have helped", html)
        self.assertIn('href="https://github.com/b"', html)
        self.assertIn('src="/contributors/b.png"', html)
        self.assertNotIn("style=", html)


class EndToEnd(unittest.TestCase):
    def test_landing_page_gets_contributors(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            out = fake_out(Path(d), [
                {"login": "octocat", "avatar": "/contributors/octocat.png", "contributions": 26},
                {"login": "hubot", "avatar": "/contributors/hubot.jpg", "contributions": 2},
            ])
            dist = Path(d) / "dist"
            r = run(out, dist)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("2 contributors", r.stdout)
            page = (dist / "index.html").read_text(encoding="utf-8")
            self.assertNotIn(assemble.CONTRIBUTORS_MARKER, page)
            self.assertIn("2 people have helped build getazcertified", page)
            self.assertIn('<img src="/contributors/hubot.jpg"', page)
            self.assertIn("CONTRIBUTING.md", page)

    def test_no_contributors_hides_list_and_warns(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            dist = Path(d) / "dist"
            r = run(fake_out(Path(d), None), dist)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("::warning::", r.stderr)
            page = (dist / "index.html").read_text(encoding="utf-8")
            self.assertNotIn(assemble.CONTRIBUTORS_MARKER, page)
            self.assertNotIn('class="avatars"', page)
            self.assertIn("Contribute on GitHub", page)

    def test_site_keeps_the_marker(self) -> None:
        text = (assemble.SITE / "index.html").read_text(encoding="utf-8")
        self.assertEqual(text.count(assemble.CONTRIBUTORS_MARKER), 1, "site/index.html lost the contributors marker")


if __name__ == "__main__":
    unittest.main()


class Challenges(unittest.TestCase):
    def test_off_by_default_removes_them_and_keeps_the_strict_csp(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            dist = Path(d) / "dist"
            r = run(with_challenges(fake_out(Path(d), None)), dist, {"NEXT_PUBLIC_SUPABASE_URL": SUPA})
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(list(dist.rglob("*challenges*")))
            csp = csp_of(dist)
            self.assertIn("connect-src 'self';", csp)
            self.assertIn("img-src 'self' data:;", csp)
            self.assertNotIn("supabase", csp)

    def test_on_keeps_them_and_allows_exactly_supabase_and_avatars(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            dist = Path(d) / "dist"
            env = {"NEXT_PUBLIC_CHALLENGES": "on", "NEXT_PUBLIC_SUPABASE_URL": SUPA + "/"}
            r = run(with_challenges(fake_out(Path(d), None)), dist, env)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("challenges on", r.stdout)
            self.assertTrue((dist / "en" / "challenges" / "gauntlet.html").exists())
            csp = csp_of(dist)
            self.assertIn(f"connect-src 'self' {SUPA};", csp)
            self.assertIn("img-src 'self' data: https://avatars.githubusercontent.com;", csp)
            self.assertIn("default-src 'none'", csp)

    def test_on_without_a_valid_supabase_url_fails(self) -> None:
        for url in ("", "https://evil.example.com", "http://lcafnlimmydhwbplnfdm.supabase.co", SUPA + ".evil.com"):
            with self.subTest(url=url), tempfile.TemporaryDirectory() as d:
                env = {"NEXT_PUBLIC_CHALLENGES": "on", "NEXT_PUBLIC_SUPABASE_URL": url}
                r = run(with_challenges(fake_out(Path(d), None)), Path(d) / "dist", env)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("NEXT_PUBLIC_SUPABASE_URL", r.stderr)

    def test_on_but_build_without_challenges_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            env = {"NEXT_PUBLIC_CHALLENGES": "on", "NEXT_PUBLIC_SUPABASE_URL": SUPA}
            r = run(fake_out(Path(d), None), Path(d) / "dist", env)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("no en/challenges.html", r.stderr)
