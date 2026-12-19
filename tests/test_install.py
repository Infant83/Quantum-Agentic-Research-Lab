"""Exercise the CLI against disposable source and destination trees."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.script = self.root / "tools/install.py"
        self.script.parent.mkdir()
        shutil.copyfile(Path(__file__).resolve().parents[1] / "tools/install.py", self.script)
        self.src = self.root / "skills"
        self.dest = self.root / "user skills"
        for name in ("qrl", "paper-workflow", "paper-figures"):
            skill = self.src / name
            (skill / "assets").mkdir(parents=True)
            (skill / "SKILL.md").write_text(name)
            (skill / "assets/input").write_bytes(b"\x80\x00")
        (self.src / "other-skill").mkdir()

    def invoke(self, *args, status=0, home=""):
        env = dict(os.environ, HOME=str(self.root), CODEX_HOME=home)
        result = subprocess.run([sys.executable, self.script, *args], env=env,
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)

    def test_check_install_and_repeat(self):
        cache = self.src / "qrl/__pycache__"
        cache.mkdir()
        (cache / "junk.pyc").write_bytes(b"cache")
        self.invoke("--dest", self.dest, "--check", status=1)
        self.assertFalse(self.dest.exists())
        self.invoke("--dest", self.dest)
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()), ["paper-figures", "paper-workflow", "qrl"])
        self.assertFalse((self.dest / "qrl/__pycache__").exists())
        asset = self.dest / "qrl/assets/input"
        self.assertEqual(asset.read_bytes(), b"\x80\x00")
        original = asset.stat().st_mtime_ns
        self.invoke("--dest", self.dest)
        self.invoke("--dest", self.dest, "--check")
        self.assertEqual(original, asset.stat().st_mtime_ns)

    def test_destination_defaults(self):
        self.invoke(home=str(self.root / "codex"))
        self.assertTrue((self.root / "codex/skills/qrl/SKILL.md").is_file())
        self.invoke()
        self.assertTrue((self.root / ".codex/skills/qrl/SKILL.md").is_file())

    def test_conflict_prevents_all_writes(self):
        skill = self.dest / "paper-figures"
        shutil.copytree(self.src / "paper-figures", skill)
        (skill / "SKILL.md").write_text("local")
        self.invoke("--dest", self.dest, status=1)
        self.assertEqual((skill / "SKILL.md").read_text(), "local")
        self.assertFalse((self.dest / "qrl").exists())
        (skill / "SKILL.md").write_text("paper-figures")
        self.invoke("--dest", self.dest)
        (skill / "own").touch()
        self.invoke("--check", "--dest", self.dest, status=1)

    def test_links_are_rejected(self):
        link = self.src / "paper-figures/assets/link"
        link.symlink_to(self.script)
        self.invoke("--dest", self.dest, status=1)
        self.assertFalse(self.dest.exists())
        link.unlink()
        self.dest.mkdir()
        (self.dest / "paper-figures").symlink_to(self.src / "paper-figures", target_is_directory=True)
        self.invoke("--dest", self.dest, status=1)
        self.assertFalse((self.dest / "qrl").exists())
