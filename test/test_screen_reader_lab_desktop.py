import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'desktop/screen-reader-lab'))
import build


class DesktopBundle(unittest.TestCase):
    def test_desktop_uses_shared_plugin_files_and_runtime_launcher(self):
        files = build.plugin_files()
        for name in ('plugin.json', 'mcp.json', 'skills/setup/SKILL.md', 'skills/voiceover/SKILL.md'):
            self.assertEqual(files[name], (build.plugin / name).read_bytes())
        self.assertNotIn('scripts/screen-reader-lab', files)

    def test_desktop_instructions_use_the_bundled_launcher(self):
        files = build.plugin_files()
        build.validate_plugin(files)
        self.assertIn(b'./scripts/screen-reader-lab local setup', files['skills/setup/SKILL.md'])
        self.assertIn(b'./scripts/screen-reader-lab local forward PORT', files['skills/voiceover/SKILL.md'])
        self.assertNotIn(b'Homebrew', files['README.md'])
        self.assertNotIn('.mcp.json', files)
        self.assertNotIn('.claude-plugin/plugin.json', files)

    def test_an_external_command_or_wrong_arguments_are_rejected(self):
        for current, replacement in [(b'./scripts/screen-reader-lab', b'screen-reader-lab'), (b'"mcp"', b'"setup"')]:
            with self.subTest(replacement=replacement):
                files = build.plugin_files()
                files['mcp.json'] = files['mcp.json'].replace(current, replacement)
                with self.assertRaisesRegex(ValueError, 'stdio launcher'):
                    build.validate_plugin(files)

    def test_bad_paths_and_links_are_rejected(self):
        for name, mode in [('../artifact', 0o100644), ('host//tool', 0o100644), ('host/link', 0o120777),
                           ('HOST/Tool', 0o100644), ('/etc/tool', 0o100755)]:
            with self.subTest(name=name), zipfile.ZipFile(io.BytesIO(), 'w') as archive:
                for path, permissions in [('host/tool', 0o100755), (name, mode)]:
                    entry = zipfile.ZipInfo(path)
                    entry.external_attr = permissions << 16
                    archive.writestr(entry, b'data')
                with self.assertRaisesRegex(ValueError, 'Invalid archive'):
                    build.check_entries(archive)

    def test_unpinned_runtime_is_rejected_before_assembly(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build.assemble(Path(__file__), '0' * 64, None)
