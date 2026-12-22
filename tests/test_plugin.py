"""Check that the Codex and Claude plugin formats expose the complete, portable skill bundle."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PluginTests(unittest.TestCase):
    def test_plugin_and_standalone_license_scope(self):
        license_text = (ROOT / "LICENSE").read_bytes()
        self.assertTrue(license_text.startswith(b"MIT License"))
        for path in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
            self.assertEqual(json.loads((ROOT / path).read_text())["license"], "MIT")
        for name in ("qarl", "qrl", "paper-workflow", "paper-figures"):
            skill = ROOT / "skills" / name
            self.assertEqual((skill / "LICENSE").read_bytes(), license_text)
            if name != "qrl":
                self.assertTrue((skill / "NOTICE.md").is_file())
        self.assertIn("examples/", (ROOT / "LICENSING.md").read_text())

    def test_marketplace_and_manifests_resolve_same_bundle(self):
        catalog = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        entry, = catalog['plugins']
        self.assertEqual(entry['source']['source'], 'local')
        path = entry['source']['path']
        self.assertTrue(path.startswith('./'))
        self.assertNotIn('..', Path(path).parts)
        plugin = (ROOT / path).resolve()
        self.assertEqual(plugin, ROOT)
        portable = json.loads((plugin / 'plugin.json').read_text())
        compat = json.loads((plugin / '.codex-plugin/plugin.json').read_text())
        self.assertEqual(entry['name'], portable['name'])
        for key in ('name', 'version', 'description', 'author', 'repository'):
            self.assertEqual(portable[key], compat[key])
        self.assertEqual(portable['extensions']['com.openai']['interface'], compat['interface'])
        bundle = (plugin / compat['skills']).resolve()
        self.assertEqual(bundle, plugin / 'skills')
        self.assertEqual({p.name for p in bundle.iterdir() if p.is_dir()},
                         {'qarl', 'qrl', 'paper-workflow', 'paper-figures'})
        for skill in bundle.iterdir():
            doc = skill / 'SKILL.md'
            self.assertIn(f'name: {skill.name}\n', doc.read_text())
            for ref in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
                if ref.startswith(('https://', '#')):
                    continue
                target = (doc.parent / ref.split('#')[0]).resolve()
                self.assertTrue(target.is_relative_to(bundle) and target.is_file(), ref)

    def test_claude_marketplace_tracks_the_same_bundle(self):
        catalog = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        for key in ('name', 'owner', 'plugins'):
            self.assertIn(key, catalog)
        entry, = catalog['plugins']
        self.assertEqual(entry['source'], './')
        claude = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
        portable = json.loads((ROOT / 'plugin.json').read_text())
        self.assertEqual(entry['name'], claude['name'])
        for key in ('name', 'author', 'repository', 'homepage', 'keywords'):
            self.assertEqual(portable[key], claude[key])
        # Without a version, installs from the repository follow each commit.
        self.assertNotIn('version', claude)
        self.assertNotIn('version', entry)
        self.assertFalse((ROOT / 'bin').exists())
        self.assertEqual({p.name for p in (ROOT / 'skills').iterdir() if p.is_dir()},
                         {'qarl', 'qrl', 'paper-workflow', 'paper-figures'})
