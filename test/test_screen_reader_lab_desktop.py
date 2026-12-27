import io
import json
import plistlib
import subprocess
import sys
import tarfile
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'desktop/screen-reader-lab'))
import build


def write_tart(path, names=None, link=None):
    with tarfile.open(path, 'w:gz') as archive:
        for name in names or sorted(build.tart_files):
            entry = tarfile.TarInfo(name)
            if name == link:
                entry.type = tarfile.SYMTYPE
                entry.linkname = '/usr/local/bin/tart'
                archive.addfile(entry)
                continue
            data = name.encode()
            if name.endswith('/Info.plist'):
                data = plistlib.dumps({'CFBundleShortVersionString': '2.43.0'})
            entry.mode = 0o755 if name == build.tart_executable else 0o644
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
    return {'version': '2.43.0', 'archiveSha256': build.sha(path.read_bytes())}


class DesktopBundle(unittest.TestCase):
    def test_desktop_uses_the_marketplace_launcher_and_skills(self):
        files = build.plugin_files()
        for name in ('plugin.json', 'mcp.json', 'skills/setup/SKILL.md', 'skills/voiceover/SKILL.md',
                     'skills/setup/references/hosted.md',
                     'scripts/screen-reader-lab', 'scripts/vm-cli.sh', 'host/local.sh',
                     'host/runtime.sh', 'host/runtime.json'):
            self.assertEqual(files[name], (build.plugin / name).read_bytes())

    def test_desktop_instructions_use_the_bundled_launcher(self):
        files = build.plugin_files()
        build.validate_plugin(files)
        self.assertIn(b'./scripts/screen-reader-lab local setup', files['skills/setup/SKILL.md'])
        self.assertIn(b'./scripts/screen-reader-lab local forward PORT', files['skills/voiceover/SKILL.md'])
        self.assertIn(b'lab-local', files['README.md'])
        self.assertIn(b'Watch live', files['README.md'])
        self.assertNotIn(b'--no-preview', files['README.md'])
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

    def test_unpinned_guest_is_rejected_before_assembly(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build.assemble(Path(__file__), '0' * 64, None, None, None)

    def test_tart_requires_the_complete_app_and_license_without_links_or_extra_files(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'tart.tar.gz'
            expected = sorted(build.tart_files)
            for names, link in [(expected + ['../unexpected'], None), (expected + ['LICENSE'], None),
                                (expected, build.tart_executable), (expected, 'LICENSE'),
                                (sorted(build.tart_files - {'LICENSE'}), None)]:
                with self.subTest(names=names, link=link):
                    pin = write_tart(path, names, link)
                    with self.assertRaisesRegex(ValueError, 'Invalid Tart|Missing Tart'):
                        build.bundled_tart(path, pin)

    def test_tart_rejects_version_mismatch_and_symlink_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'tart.tar.gz'
            pin = write_tart(path)
            link = path.with_name('link')
            link.symlink_to(path)
            with self.assertRaisesRegex(ValueError, 'regular file'):
                build.bundled_tart(link, pin)
            with self.assertRaisesRegex(ValueError, 'Tart version'):
                build.bundled_tart(path, {**pin, 'version': '0.0.0'})


class GuestBundle(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.checkout = Path(directory.name)
        self.runtime = self.checkout / 'packages/screen-reader-lab-runtime'
        self.guest = self.checkout / build.guest_name
        self.target = self.checkout / 'output/desktop.zip'
        self.sidecar = self.guest.with_suffix('.zip.sha256')
        self.tart = self.checkout / 'tart.tar.gz'
        self.pin = write_tart(self.tart)
        files = build.plugin_files()
        pins = json.loads(files['host/runtime.json'])
        files['host/runtime.json'] = build.encoded({**pins, 'tart': self.pin})
        plugin_files = patch.object(build, 'plugin_files', side_effect=files.copy)
        plugin_files.start()
        self.addCleanup(plugin_files.stop)
        codesign = patch.object(build.subprocess, 'run')
        self.codesign = codesign.start()
        self.addCleanup(codesign.stop)
        for name in build.recipe + ('deploy/setup-voiceover.sh',):
            path = self.runtime / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
        self.revision = 'a' * 40
        self.dirty = set()
        git = patch.object(build, 'git', side_effect=self.git)
        git.start()
        self.addCleanup(git.stop)

    def git(self, directory, command, *args):
        if command == 'rev-parse':
            return self.revision if directory == self.checkout else 'b' * 40
        self.assertEqual(command, 'status')
        return ' M file' if directory in self.dirty else ''

    def write_guest(self, changed=None, development=False, modified=False):
        files = {name: name.encode() for name in build.guest_files}
        files['payload.sha256'] = ''.join(f'{build.sha(files[name])}  {name}\n' for name in sorted(files)
                                         if name.startswith('guest/') or name == 'runtime/bun').encode()
        release = {
            'screenreaders': self.revision, 'development': development, 'modified': modified,
            'observer': build.sha(files[build.observer_executable]), 'payload': build.sha(files['payload.sha256']),
            'files': {name: build.sha(data) for name, data in files.items()},
        }
        files['release.json'] = build.encoded(release)
        if changed:
            files[changed] = b'changed'
        with zipfile.ZipFile(self.guest, 'w') as archive:
            for name, data in files.items():
                entry = zipfile.ZipInfo(name)
                entry.external_attr = (0o100755 if name in build.guest_executables else 0o100644) << 16
                archive.writestr(entry, data)
        self.digest = build.sha(self.guest.read_bytes())
        self.sidecar.write_text(f'{self.digest}  {self.guest.name}\n')

    def assemble(self, development=False):
        build.assemble(self.guest, self.digest, self.target, self.checkout, self.tart, development)

    def test_preserves_the_guest_archive_and_only_the_local_recipe(self):
        self.write_guest()
        self.assemble()
        nested = f'guest/{self.guest.name}'
        with zipfile.ZipFile(self.target) as archive:
            names = set(archive.namelist())
            tart_paths = {f'runtime/{name}' for name in build.tart_files - {'LICENSE'}}
            self.assertEqual(names, set(build.plugin_files()) | set(build.recipe) | tart_paths |
                             {nested, f'{nested}.sha256', 'release.json', 'licenses/Tart.txt'})
            self.assertEqual(archive.read('licenses/Tart.txt'), b'LICENSE')
            with tarfile.open(self.tart) as tart:
                for path in tart_paths:
                    self.assertEqual(archive.read(path), tart.extractfile(path.removeprefix('runtime/')).read())
            self.assertEqual(archive.read(nested), self.guest.read_bytes())
            self.assertEqual(archive.read(f'{nested}.sha256'), self.sidecar.read_bytes())
            self.assertNotIn('deploy/setup-voiceover.sh', names)
            for name in build.recipe:
                self.assertEqual(archive.read(name), (self.runtime / name).read_bytes())
            self.assertEqual({e.filename for e in archive.infolist() if e.external_attr >> 16 & 0o111},
                             {'scripts/screen-reader-lab', 'tart/build.sh', 'tart/screen-reader-lab',
                              'runtime/tart.app/Contents/MacOS/tart'})
            release = json.loads(archive.read('release.json'))
            self.assertFalse(release['development'])
            self.assertEqual(release['runtimeSHA256'], self.digest)
            self.assertEqual(release['tart'], self.pin['version'])
            self.assertEqual(release['tartSHA256'], self.pin['archiveSha256'])
            self.assertEqual(release['files'], {name: build.sha(archive.read(name)) for name in names - {'release.json'}})
        self.codesign.assert_called_once()
        command = self.codesign.call_args.args[0]
        self.assertEqual(command[:-1], ['/usr/bin/codesign', '--verify', '--strict', '--deep'])
        self.assertEqual(command[-1].name, 'tart.app')
        self.assertTrue(self.codesign.call_args.kwargs['check'])
        self.assertEqual(self.target.with_suffix('.zip.sha256').read_text(),
                         f'{build.sha(self.target.read_bytes())}  {self.target.name}\n')

    def test_development_requires_the_pinned_tart_archive_and_a_valid_signature(self):
        self.write_guest()
        self.codesign.side_effect = subprocess.CalledProcessError(1, 'codesign')
        with self.assertRaises(subprocess.CalledProcessError):
            self.assemble(development=True)
        self.tart.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Tart archive.*SHA-256'):
            self.assemble(development=True)
        self.codesign.assert_called_once()
        self.assertFalse(self.target.exists())

    def test_development_never_relaxes_the_checksum_or_revision_checks(self):
        self.write_guest(changed='guest/lib/worker.cjs')
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            self.assemble(development=True)
        self.write_guest(changed='host/local.sh')
        with self.assertRaisesRegex(ValueError, 'unexpected guest files'):
            self.assemble(development=True)
        self.write_guest()
        self.sidecar.write_text(f'{self.digest}  other.zip\n')
        with self.assertRaisesRegex(ValueError, 'matching guest ZIP'):
            self.assemble(development=True)
        self.write_guest()
        self.revision = 'c' * 40
        with self.assertRaisesRegex(ValueError, 'runtime checkout'):
            self.assemble(development=True)
        self.assertFalse(self.target.exists())

    def test_release_requires_clean_checkouts_and_a_release_guest(self):
        self.write_guest()
        for directory in (build.repo, self.checkout):
            self.dirty = {directory}
            with self.assertRaisesRegex(ValueError, 'clean revisions'):
                self.assemble()
        self.dirty.clear()
        for flags in ({'modified': True}, {'development': True}):
            self.write_guest(**flags)
            with self.assertRaisesRegex(ValueError, 'clean revisions'):
                self.assemble()
        self.assemble(development=True)
        with zipfile.ZipFile(self.target) as archive:
            self.assertTrue(json.loads(archive.read('release.json'))['development'])
