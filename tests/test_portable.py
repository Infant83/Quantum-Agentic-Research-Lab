"""Invoke the installed workflow from a separate project, without proof software."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PortableTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve() / "다른 연구"
        self.folder.mkdir()
        home = self.folder.parent / "Codex Home"
        self.env = {"HOME": str(self.folder.parent), "CODEX_HOME": str(home),
                    "PATH": os.defpath, "PYTHONUTF8": "1"}
        self.skills = home / "skills"
        self.invoke(ROOT / "tools/install.py")
        self.runner = self.skills / "paper-workflow/scripts/check_paper.py"

    def invoke(self, *args, expected=0):
        result = subprocess.run([sys.executable, "-B", *args], cwd=self.folder, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result.stdout

    def test_installed_links_and_review_in_an_existing_project(self):
        for doc in ("qarl/SKILL.md", "qarl/references/research-talks.md",
                    "qarl/references/standard.md", "paper-workflow/SKILL.md",
                    "paper-workflow/references/check-paper.md", "qrl/SKILL.md"):
            source = self.skills / doc
            for ref in re.findall(r"\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
                if not ref.startswith(("https://", "#")):
                    target = (source.parent / ref.split("#")[0]).resolve()
                    self.assertTrue(target.is_relative_to(self.skills) and target.is_file(), ref)
        shutil.copytree(ROOT / "examples/elephant", self.folder / "paper v1")
        text = self.invoke(self.runner, "paper v1", "--verify", "paper v1/claims.json",
                           "--out", "runs/first")
        self.assertIn("LINKS_ONLY", text)
        self.assertTrue((self.folder / "runs/first/review.md").is_file())
        self.assertEqual(json.loads((self.folder / "runs/first/claims.json").read_text()),
                         json.loads((self.folder / "paper v1/claims.json").read_text()))
        self.invoke(ROOT / "tools/install.py", "--check")

    def test_figure_context_is_shared_across_installed_entry_points(self):
        guide = self.skills / "paper-figures/references/context.md"
        self.assertEqual(guide.read_bytes(), (ROOT / "skills" / guide.relative_to(self.skills)).read_bytes())
        for doc in ("qarl/SKILL.md", "qarl/references/research-talks.md",
                    "paper-workflow/SKILL.md", "paper-figures/SKILL.md"):
            source = self.skills / doc
            links = re.findall(r"\]\(([^)]+)\)", source.read_text(encoding="utf-8"))
            local = [(source.parent / link.split("#")[0]).resolve() for link in links
                     if not link.startswith(("https://", "#"))]
            self.assertIn(guide, local, doc)
            for target in local:
                self.assertTrue(target.is_relative_to(self.skills) and target.is_file(), target)

    def test_installed_formal_example_requires_both_provers(self):
        guide = self.skills / "paper-workflow/references/check-paper.md"
        entry = json.loads(guide.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0])
        ledger = dict(schema="paper-workflow-local-v1", draft="draft.md", claims=[entry])
        (self.folder / "draft.md").write_text(entry["statement"] + " {C001}\n")
        (self.folder / "protocol.txt").write_text("trials 10\n")
        (self.folder / "links.json").write_text(json.dumps(ledger))
        self.invoke(self.runner, ".", "--out", "runs/next", "--lean", "no-such-lean",
                    "--rocq-vsix", "missing.vsix", expected=1)
        run = self.folder / "runs/next"
        result = json.loads((run / "review.json").read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(set(result["targets"]), {"qarl_success", "witness_qarl_success"})
        self.assertEqual([result[k]["status"] for k in ("lean", "rocq")], ["NOT_RUN"]*2)
        self.assertFalse((run / "packet").exists())
        self.invoke(ROOT / "tools/install.py", "--check")
