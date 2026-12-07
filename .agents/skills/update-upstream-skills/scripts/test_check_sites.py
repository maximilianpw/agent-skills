#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_sites.py")


def page(*skills: str) -> str:
    """Render skills the way the Next.js site streams them."""
    pushes = []
    for index, text in enumerate(skills):
        frame = f"{index + 10:x}:T{len(text):x},{text}"
        pushes.append(f"<script>self.__next_f.push([1,{json.dumps(frame)}])</script>")
    return "<html>" + "".join(pushes) + "</html>"


def skill(name: str, body: str) -> str:
    return f"---\nname: {name}\ndescription: Test skill.\n---\n\n{body}\n"


class CheckSitesTest(unittest.TestCase):
    def run_check(self, root: Path, html: str, *extra: str) -> subprocess.CompletedProcess[str]:
        (root / "page.html").write_text(html)
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(root), "--page", str(root / "page.html"), *extra],
            capture_output=True,
            text=True,
        )

    def test_detects_changed_and_new_skills_and_clears_after_record(self) -> None:
        with tempfile.TemporaryDirectory(prefix="check-sites-test-") as temp:
            root = Path(temp)
            manifest = {
                "version": 1,
                "sites": [
                    {
                        "url": "https://example.invalid/",
                        "skills": [{"name": "alpha", "local": "skills/alpha/SKILL.md", "reviewedSha256": ""}],
                        "ignored": ["gamma"],
                    }
                ],
            }
            (root / "upstream-sites.json").write_text(json.dumps(manifest))

            self.assertEqual(self.run_check(root, page(skill("alpha", "v1")), "--record").returncode, 0)
            current = self.run_check(root, page(skill("alpha", "v1"), skill("gamma", "ignored")))
            self.assertEqual(current.returncode, 0, current.stdout + current.stderr)
            self.assertIn("CURRENT alpha", current.stdout)

            changed = self.run_check(root, page(skill("alpha", "v2"), skill("beta", "new")))
            self.assertEqual(changed.returncode, 1, changed.stdout + changed.stderr)
            self.assertIn("REVIEW  alpha", changed.stdout)
            self.assertIn("NEW     beta", changed.stdout)
            artifact = next((root / ".scratch" / "upstream-sites").glob("*/alpha/latest.md"))
            self.assertIn("v2", artifact.read_text())

            missing = self.run_check(root, page(skill("beta", "new")))
            self.assertEqual(missing.returncode, 1)
            self.assertIn("no longer published", missing.stdout)

    def test_fails_when_page_format_changes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="check-sites-test-") as temp:
            root = Path(temp)
            manifest = {"version": 1, "sites": [{"url": "https://example.invalid/", "skills": []}]}
            (root / "upstream-sites.json").write_text(json.dumps(manifest))
            result = self.run_check(root, "<html>redesigned</html>")
            self.assertEqual(result.returncode, 2)
            self.assertIn("page format may have changed", result.stderr)


if __name__ == "__main__":
    unittest.main()
