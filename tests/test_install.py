"""Exercise the CLI against disposable source and destination trees."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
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
        for name in ("qarl", "qrl", "paper-workflow", "paper-figures"):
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
        return result

    def report(self, *args, status=0):
        result = self.invoke("--dest", self.dest, "--json", *args, status=status)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def test_json_check_install_and_repeat(self):
        self.dest = self.root / "사용자 폴더" / "skills"
        missing = self.report("--check", status=1)
        self.assertEqual(missing["mode"], "check")
        self.assertEqual(missing["status"], "missing")
        self.assertEqual(missing["destination"], str(self.dest))
        self.assertEqual(set(missing["skills"]), {"qarl", "qrl", "paper-workflow", "paper-figures"})
        self.assertEqual(set(missing["skills"].values()), {"missing"})
        self.assertFalse(self.dest.parent.exists())
        installed = self.report()
        self.assertEqual(installed["mode"], "install")
        self.assertEqual(installed["status"], "installed")
        self.assertEqual(set(installed["skills"].values()), {"installed"})
        for flags in [(), ("--check",)]:
            report = self.report(*flags)
            self.assertEqual(report["status"], "current")
            self.assertEqual(set(report["skills"].values()), {"unchanged"})

    def test_json_conflict_blocks_missing_skills(self):
        self.dest.mkdir()
        shutil.copytree(self.src / "qarl", self.dest / "qarl")
        other = self.dest / "paper-figures"
        other.mkdir()
        (other / "SKILL.md").write_text("local")
        for flags in [(), ("--check",)]:
            report = self.report(*flags, status=1)
            self.assertEqual(report["status"], "conflict")
            self.assertEqual(report["skills"], {"qarl": "unchanged", "qrl": "missing",
                                                "paper-workflow": "missing", "paper-figures": "conflict"})
            self.assertFalse((self.dest / "qrl").exists())
            self.assertEqual((other / "SKILL.md").read_text(), "local")
        shutil.rmtree(other)
        report = self.report()
        self.assertEqual(report["skills"]["qarl"], "unchanged")
        self.assertEqual(report["skills"]["qrl"], "installed")
        self.assertEqual(self.report("--check")["status"], "current")

    def test_json_invalid_source_and_destination(self):
        self.dest.write_text("local")
        report = self.report(status=1)
        self.assertEqual(report["status"], "error")
        self.assertIn("destination", report["error"])
        self.assertEqual(self.dest.read_text(), "local")
        self.dest.unlink()
        (self.src / "paper-figures/SKILL.md").unlink()
        report = self.report(status=1)
        self.assertEqual(report["status"], "error")
        self.assertIn("SKILL.md", report["error"])
        self.assertFalse(self.dest.exists())

    def test_json_legacy_backup(self):
        old, backup = self.legacy_fixture()
        report = self.report("--migrate-qrl")
        self.assertEqual(report["status"], "installed")
        self.assertEqual(Path(report["backup"]), (backup / "qrl").resolve())
        self.assertEqual((Path(report["backup"]) / "SKILL.md").read_bytes(), b"old")
        self.assertEqual((old / "SKILL.md").read_text(), "qrl")

    def test_check_install_and_repeat(self):
        cache = self.src / "qrl/__pycache__"
        cache.mkdir()
        (cache / "junk.pyc").write_bytes(b"cache")
        self.invoke("--dest", self.dest, "--check", status=1)
        self.assertFalse(self.dest.exists())
        self.invoke("--dest", self.dest)
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()),
                         ["paper-figures", "paper-workflow", "qarl", "qrl"])
        self.assertFalse((self.dest / "qrl/__pycache__").exists())
        asset = self.dest / "qrl/assets/input"
        self.assertEqual(asset.read_bytes(), b"\x80\x00")
        original = asset.stat().st_mtime_ns
        self.invoke("--dest", self.dest)
        self.invoke("--dest", self.dest, "--check")
        self.assertEqual(original, asset.stat().st_mtime_ns)

    def test_destination_defaults(self):
        self.invoke(home=str(self.root / "codex"))
        self.assertTrue((self.root / "codex/skills/qarl/SKILL.md").is_file())
        self.invoke()
        self.assertTrue((self.root / ".codex/skills/qrl/SKILL.md").is_file())

    def legacy_fixture(self):
        # Pin only the temporary installer to a synthetic legacy release. No Git checkout needed.
        old = self.dest / "qrl"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_bytes(b"old")
        manifest = f"{sha256(b'old').hexdigest()}  SKILL.md\n"
        digest = sha256(manifest.encode()).hexdigest()
        self.script.write_text(re.sub(r'^QRL_V1 = ".*"', f'QRL_V1 = "{digest}"',
                                       self.script.read_text(), flags=re.M))
        return old, self.root / "qrl-backup-v1.0.0"

    def test_migration_is_opt_in_and_repeatable(self):
        old, backup = self.legacy_fixture()
        self.invoke("--dest", self.dest, status=1)
        self.assertFalse(backup.exists())
        self.assertEqual((old / "SKILL.md").read_bytes(), b"old")
        self.invoke("--dest", self.dest, "--migrate-qrl")
        self.invoke("--dest", self.dest, "--migrate-qrl")
        self.invoke("--dest", self.dest, "--check")
        self.assertEqual((backup / "qrl/SKILL.md").read_bytes(), b"old")
        self.assertEqual((old / "SKILL.md").read_text(), "qrl")
        self.assertTrue((self.dest / "qarl/SKILL.md").exists())

    def test_migration_rejects_changes_and_conflicts_before_writes(self):
        old, backup = self.legacy_fixture()
        for extra in (old / "extra", old / "saved.pyc", self.dest / "paper-figures", backup):
            with self.subTest(extra=extra):
                extra.write_text("local")
                self.invoke("--dest", self.dest, "--migrate-qrl", status=1)
                self.assertFalse((self.dest / "qarl").exists())
                self.assertEqual((old / "SKILL.md").read_bytes(), b"old")
                self.assertEqual(extra.read_text(), "local")
                extra.unlink()
                self.assertFalse(backup.exists())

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
