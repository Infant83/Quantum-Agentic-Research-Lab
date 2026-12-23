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

    def assert_installed_guide(self, path, callers):
        guide = self.skills / path
        self.assertEqual(guide.read_bytes(), (ROOT / "skills" / guide.relative_to(self.skills)).read_bytes())
        for doc in (*callers, path):
            source = self.skills / doc
            # Markdown examples inside inline code are not installed resources.
            prose = re.sub(r"`[^`\n]*`", "", source.read_text(encoding="utf-8"))
            links = re.findall(r"\]\(([^)]+)\)", prose)
            local = [(source.parent / link.split("#")[0]).resolve() for link in links
                     if not link.startswith(("https://", "#"))]
            if doc != path:
                self.assertIn(guide, local, doc)
            for target in local:
                self.assertTrue(target.is_relative_to(self.skills) and target.is_file(), target)
        return guide

    def test_figure_context_is_shared_across_installed_entry_points(self):
        self.assert_installed_guide("paper-figures/references/context.md", (
            "qarl/SKILL.md", "qarl/references/research-talks.md",
            "paper-workflow/SKILL.md", "paper-figures/SKILL.md"))

    def test_supporting_material_follows_the_reviewed_edition(self):
        guide = self.assert_installed_guide("paper-workflow/references/supporting-material.md", (
            "qarl/SKILL.md", "qarl/references/research-talks.md", "qarl/references/typesetting.md",
            "qarl/references/standard.md", "paper-workflow/SKILL.md",
            "paper-workflow/references/orchestration.md", "paper-figures/SKILL.md"))
        claim = json.loads(guide.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0])
        outputs = ["supplement.md", "talk.md"]
        ledger = dict(schema="paper-workflow-local-v1", draft="draft.md",
                      claims=[claim], artifacts=outputs)
        (self.folder / "links.json").write_text(json.dumps(ledger))
        (self.folder / "draft.md").write_text(claim["statement"] + " {C014}\nSee Table S1.")
        data = self.folder / "cutoffs.csv"
        data.write_text("cutoff,delta\n400,1.004\n500,0.37\n")
        for name, body in zip(outputs, ["Table S1\n" + data.read_text(), "Slide 3. See Table S1."]):
            (self.folder / name).write_text(body)
        self.invoke(self.runner, ".", "--out", "runs/v1")
        receipt = "runs/v1/claims.json"
        self.invoke(self.runner, ".", "--verify", receipt, "--out", "runs/replay")
        for name in outputs:
            with self.subTest(name=name):
                file = self.folder / name
                original = file.read_text()
                file.write_text(original.replace("S1", "S2"))
                changed = "runs/changed-" + file.stem
                self.invoke(self.runner, ".", "--verify", receipt, "--out", changed, expected=1)
                report = json.loads((self.folder / changed / "review.json").read_text())
                self.assertIn("digest mismatch", report["error"])
                file.write_text(original)
        # A missing comparison cannot support the selection even on a new edition.
        data.write_text("cutoff,delta\n500,0.37\n")
        self.invoke(self.runner, ".", "--out", "runs/incomplete", expected=1)
        report = json.loads((self.folder / "runs/incomplete/review.json").read_text())
        self.assertIn("Anchor mismatch", report["error"])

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
