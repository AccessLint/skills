import argparse
import hashlib
import io
import json
import plistlib
import re
import stat
import subprocess
import tarfile
import unicodedata
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

desktop = Path(__file__).resolve().parent
repo = desktop.parents[1]
plugin = repo / 'plugins/screen-reader-lab'
guest_name = 'screen-reader-lab-guest-darwin-arm64.zip'
observer = 'guest/native/darwin-arm64/Screen Reader Lab observer.app/Contents'
observer_executable = f'{observer}/MacOS/voiceover-observer'
guest_executables = {'guest/voiceover-worker', 'runtime/bun', 'guest/bin/cloudflared', observer_executable}
guest_files = guest_executables | {
    'guest/lib/worker.cjs', 'guest/session.html', 'guest/native/send-key.applescript',
    'guest/node_modules/tldts/dist/index.cjs.min.js', 'payload.sha256', 'licenses/AccessLint.txt',
    'licenses/Bun.md', 'licenses/cloudflared.txt', f'{observer}/Info.plist', f'{observer}/_CodeSignature/CodeResources',
}
recipe = (
    'tart/build.sh', 'tart/install.sh', 'tart/screen-reader-lab',
    'deploy/runtime-dependencies.json', 'deploy/start-voiceover.sh', 'deploy/voiceover-preferences.sh',
)
tart_contents = 'tart.app/Contents'
tart_executable = f'{tart_contents}/MacOS/tart'
tart_files = {
    'LICENSE', tart_executable, f'{tart_contents}/Info.plist', f'{tart_contents}/Resources/Assets.car',
    f'{tart_contents}/Resources/UPW Tart.icns', f'{tart_contents}/_CodeSignature/CodeResources',
    f'{tart_contents}/embedded.provisionprofile',
}
executable = {'scripts/screen-reader-lab', 'tart/build.sh', 'tart/screen-reader-lab', f'runtime/{tart_executable}'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode()


def git(directory, *args):
    return subprocess.check_output(['git', *args], cwd=directory, text=True).strip()


def read_file(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Expected a regular file at {path}')
    return path.read_bytes()


def check_entries(archive):
    seen = set()
    size = 0
    for entry in archive.infolist():
        path = entry.filename
        key = unicodedata.normalize('NFC', path).casefold()
        parts = path.split('/')
        if (key in seen or path != path.strip() or '\\' in path or len(parts) > 20
                or any(part in ('', '.', '..') for part in parts)
                or not stat.S_ISREG(entry.external_attr >> 16) or entry.flag_bits & 1
                or entry.file_size > 100 * 2**20):
            raise ValueError(f'Invalid archive entry {path}')
        seen.add(key)
        size += entry.file_size
    if len(seen) > 5000 or size > 512 * 2**20:
        raise ValueError('Too many files or too much uncompressed data')


def plugin_files():
    shared = (
        'plugin.json', 'mcp.json', 'assets/icon.svg', 'skills/setup/SKILL.md', 'skills/voiceover/SKILL.md',
        'skills/setup/references/hosted.md',
        'scripts/screen-reader-lab', 'scripts/vm-cli.sh', 'host/local.sh', 'host/runtime.sh', 'host/runtime.json',
    )
    return {
        **{name: read_file(plugin / name) for name in shared},
        'README.md': read_file(desktop / 'README.md'),
        'examples/voiceover.html': read_file(desktop / 'voiceover.html'),
    }


def validate_plugin(files):
    manifest = json.loads(files['plugin.json'])
    openai = manifest['extensions']['com.openai']
    interface = openai['interface']
    if (manifest['name'] != 'screen-reader-lab' or not re.fullmatch(r'\d+\.\d+\.\d+', manifest['version'])
            or 'apps' in manifest or 'apps' in openai or 'hooks' in manifest
            or openai['onboardingSkill'] != './skills/setup/SKILL.md'
            or any(interface[key] != './assets/icon.svg' for key in ('logo', 'composerIcon'))):
        raise ValueError('Unexpected desktop plugin manifest')
    servers = json.loads(files['mcp.json'])['mcpServers']
    launcher = {'type': 'stdio', 'command': './scripts/screen-reader-lab', 'args': ['local', 'mcp']}
    if servers != {'screen-reader-lab-local': launcher}:
        raise ValueError('Expected only the bundled stdio launcher')
    for name in ('setup', 'voiceover'):
        text = files[f'skills/{name}/SKILL.md'].decode()
        header, body = text.removeprefix('---\n').split('\n---\n', 1)
        metadata = yaml.safe_load(header)
        if (metadata['name'] != name or not metadata['description'] or not text.startswith('---\n')
                or not body.strip() or 'Cellar/' in body):
            raise ValueError(f'Invalid desktop skill {name}')


def verify_guest(data):
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        check_entries(source)
        release = json.loads(source.read('release.json'))
        hashes = release['files']
        names = set(hashes)
        extra = names - guest_files - {f'{observer}/CodeResources'}
        if (names | {'release.json'} != set(source.namelist()) or not guest_files <= names
                or any(not re.fullmatch(r'licenses/[@\w.-]+-\d[^/]*-(license|notice|copying)[^/]*\.txt',
                                        name, re.I) for name in extra)):
            raise ValueError('Missing or unexpected guest files')
        for name, expected in hashes.items():
            if sha(source.read(name)) != expected:
                raise ValueError(f'Guest checksum mismatch for {name}')
            if bool((source.getinfo(name).external_attr >> 16) & 0o111) != (name in guest_executables):
                raise ValueError(f'Incorrect guest mode for {name}')
        payload = ''.join(f'{hashes[name]}  {name}\n' for name in sorted(names)
                          if name.startswith('guest/') or name == 'runtime/bun')
        if (source.read('payload.sha256') != payload.encode() or hashes['payload.sha256'] != release['payload']
                or hashes[observer_executable] != release['observer']):
            raise ValueError('Guest payload digest mismatch')
        return release


def bundled_tart(archive, pin):
    data = read_file(archive)
    if sha(data) != pin['archiveSha256']:
        raise ValueError('The Tart archive does not match the pinned SHA-256')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as source:
        for entry in source:
            if (entry.name not in tart_files or entry.name in files or not entry.isfile()
                    or not 0 < entry.size <= 100 * 2**20
                    or bool(entry.mode & 0o111) != (entry.name == tart_executable)):
                raise ValueError(f'Invalid Tart archive entry {entry.name}')
            files[entry.name] = source.extractfile(entry).read()
    if files.keys() != tart_files:
        raise ValueError('Missing Tart app files or license')
    info = plistlib.loads(files[f'{tart_contents}/Info.plist'])
    if info.get('CFBundleShortVersionString') != pin['version']:
        raise ValueError('Unexpected Tart version')
    license_text = files.pop('LICENSE')
    with TemporaryDirectory() as staging:
        for name, content in files.items():
            path = Path(staging) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            path.chmod(0o755 if name == tart_executable else 0o644)
        subprocess.run(['/usr/bin/codesign', '--verify', '--strict', '--deep', Path(staging) / 'tart.app'], check=True)
    return {'licenses/Tart.txt': license_text, **{f'runtime/{name}': content for name, content in files.items()}}


def assemble(guest, checksum, target, runtime_repo, tart_archive, development=False):
    data = read_file(guest)
    if sha(data) != checksum:
        raise ValueError('The guest ZIP does not match the pinned SHA-256')
    sidecar = read_file(guest.with_suffix('.zip.sha256'))
    if guest.name != guest_name or sidecar != f'{checksum}  {guest_name}\n'.encode():
        raise ValueError('Expected the matching guest ZIP and .zip.sha256 file')
    release = verify_guest(data)
    if git(runtime_repo, 'rev-parse', 'HEAD') != release['screenreaders']:
        raise ValueError('Use the runtime checkout that produced the guest ZIP')
    runtime = runtime_repo / 'packages/screen-reader-lab-runtime'
    files = plugin_files()
    validate_plugin(files)
    for name in recipe:
        files[name] = read_file(runtime / name)
    files[f'guest/{guest_name}'] = data
    files[f'guest/{guest_name}.sha256'] = sidecar
    modified = bool(git(repo, 'status', '--porcelain', '--', 'desktop', 'plugins/screen-reader-lab'))
    runtime_modified = bool(git(runtime_repo, 'status', '--porcelain'))
    if not development and (modified or runtime_modified or release['modified'] or release['development']):
        raise ValueError('Use clean revisions and a release guest ZIP or pass --development')
    tart = json.loads(files['host/runtime.json'])['tart']
    files.update(bundled_tart(tart_archive, tart))
    release.update(skills=git(repo, 'rev-parse', 'HEAD'), skillsModified=modified,
                   runtimeModified=runtime_modified, runtimeSHA256=checksum, development=development,
                   tart=tart['version'], tartSHA256=tart['archiveSha256'])
    release['files'] = {name: sha(data) for name, data in sorted(files.items())}
    files['release.json'] = encoded(release)
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, 'w') as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.external_attr = (0o100755 if name in executable else 0o100644) << 16
            compression = zipfile.ZIP_STORED if name.endswith('.zip') else zipfile.ZIP_DEFLATED
            archive.writestr(entry, data, compress_type=compression)
    if target.stat().st_size > 100_000_000:
        raise ValueError('Compressed ZIP exceeds 100 MB')
    with zipfile.ZipFile(target) as archive:
        check_entries(archive)
        if set(archive.namelist()) != set(files):
            raise ValueError('Unexpected ZIP contents')
        for entry in archive.infolist():
            runnable = bool((entry.external_attr >> 16) & 0o111)
            if runnable != (entry.filename in executable) or archive.read(entry) != files[entry.filename]:
                raise ValueError(f'Incorrect mode or bytes for {entry.filename}')
    result = f'{sha(target.read_bytes())}  {target.name}'
    target.with_suffix('.zip.sha256').write_text(result + '\n')
    print(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('guest', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--runtime-repo', type=Path, required=True)
    parser.add_argument('--tart-archive', type=Path, required=True)
    parser.add_argument('--development', action='store_true')
    args = parser.parse_args()
    assemble(args.guest, args.sha256, args.target, args.runtime_repo, args.tart_archive, args.development)
