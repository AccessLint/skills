import argparse
import hashlib
import json
import re
import stat
import subprocess
import unicodedata
import zipfile
from pathlib import Path

import yaml

desktop = Path(__file__).resolve().parent
repo = desktop.parents[1]
plugin = repo / 'plugins/screen-reader-lab'
executable = {
    'scripts/voiceover-mcp', 'scripts/voiceover-vm', 'guest/voiceover-mcp',
    'runtime/bun', 'runtime/tart.app/Contents/MacOS/tart',
    'guest/native/darwin-arm64/AccessLint VoiceOver Observer.app/Contents/MacOS/voiceover-observer',
}
required = executable | {
    'host/provision-tart.sh', 'host/bundled-worker.sh', 'host/install-worker.sh', 'host/session.html',
    'host/tart-mcp.cjs', 'guest/lib/worker.cjs', 'guest/native/send-key.applescript',
    'guest/node_modules/tldts/dist/index.cjs.min.js', 'payload.sha256', 'licenses/Tart.txt',
    'licenses/AccessLint.txt', 'licenses/Bun.md', 'runtime/tart.app/Contents/Info.plist',
}
roots = {'scripts', 'host', 'guest', 'runtime', 'licenses'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()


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
    manifest = json.loads((plugin / 'plugin.json').read_text())
    manifest['version'] = '0.6.1'
    interface = manifest['extensions']['com.openai']['interface']
    interface['longDescription'] = (
        'Test websites in Safari with VoiceOver inside a dedicated local VM. Navigate headings, '
        'activate controls and type sample text. Requires an Apple silicon Mac that supports a '
        'macOS 27 guest. First use downloads a macOS image and requires permissions inside the VM.'
    )
    interface['privacyPolicyURL'] = 'https://www.accesslint.com/privacy/#screen-reader-lab'
    interface['supportURL'] = 'https://www.accesslint.com/help/'
    interface['websiteURL'] = 'https://github.com/AccessLint/skills/tree/main/plugins/screen-reader-lab'
    interface['defaultPrompt'] = [
        'Set up Screen Reader Lab on this Mac and check the VoiceOver cursor.',
        'Ask which page to test with VoiceOver, then read the first item, move forward and confirm cleanup.',
    ]
    voiceover = (plugin / 'skills/voiceover/SKILL.md').read_text()
    intro, start, steps = voiceover.partition('\n1. ')
    intro = re.sub(r'^If a tool reports a missing `Cellar/.*\n', '', intro, flags=re.M)
    if not start:
        raise ValueError('Review the marketplace upgrade guidance before packaging')
    guidance = ('Use the [bundled launcher](../../scripts/voiceover-vm) for VM commands. '
                'Resolve its path relative to this skill. Run the commands below from the plugin root. '
                'For a missing or incompatible worker, run the bundled setup and reconnect.\n\n'
                'Before using the rotor, confirm the cursor is on the test page. If a browser or system prompt '
                'has focus, stop and report it. Leave browser settings and unrelated controls alone. '
                'The rotor can open directly on the requested item. Follow the announced item and '
                'stop issuing rotor commands when it closes or a command is blocked.\n\n')
    voiceover = intro.rstrip() + '\n\n' + guidance + '1. ' + steps.replace('`voiceover-vm forward PORT`', '`./scripts/voiceover-vm forward PORT`')
    return {
        'plugin.json': encoded(manifest),
        'mcp.json': (plugin / 'mcp.json').read_bytes(),
        'assets/icon.svg': (plugin / 'assets/icon.svg').read_bytes(),
        'skills/voiceover/SKILL.md': voiceover.encode(),
        'skills/setup/SKILL.md': (desktop / 'setup.md').read_bytes(),
        'README.md': (desktop / 'README.md').read_bytes(),
        'examples/voiceover.html': (desktop / 'voiceover.html').read_bytes(),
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
    if servers != {'screen-reader-lab': {'type': 'stdio', 'command': './scripts/voiceover-mcp'}}:
        raise ValueError('Expected only the bundled stdio launcher')
    for name in ('setup', 'voiceover'):
        text = files[f'skills/{name}/SKILL.md'].decode()
        header, body = text.removeprefix('---\n').split('\n---\n', 1)
        metadata = yaml.safe_load(header)
        if (metadata['name'] != name or not metadata['description'] or not text.startswith('---\n')
                or 'homebrew' in body.lower() or 'Cellar/' in body):
            raise ValueError(f'Invalid desktop skill {name}')


def assemble(runtime, checksum, target, development=False):
    if sha(runtime.read_bytes()) != checksum:
        raise ValueError('The runtime does not match the pinned SHA-256')
    files = plugin_files()
    with zipfile.ZipFile(runtime) as source:
        check_entries(source)
        release = json.loads(source.read('release.json'))
        names = set(release['files'])
        if not required <= names or names | {'release.json'} != set(source.namelist()):
            raise ValueError('Missing or unexpected runtime files')
        for name, expected in release['files'].items():
            if name != 'payload.sha256' and name.split('/')[0] not in roots:
                raise ValueError(f'Unexpected runtime path {name}')
            data = source.read(name)
            if sha(data) != expected:
                raise ValueError(f'Runtime checksum mismatch for {name}')
            files[name] = data
    if sha(files['payload.sha256']) != release['payload']:
        raise ValueError('Guest payload digest mismatch')
    validate_plugin(files)
    modified = bool(git('status', '--porcelain', '--', 'desktop', 'plugins/screen-reader-lab'))
    if not development and (modified or release['modified'] or release['development']):
        raise ValueError('Use clean revisions and a release runtime or pass --development')
    release.update(skills=git('rev-parse', 'HEAD'), skillsModified=modified,
                   runtimeSHA256=checksum, development=development)
    release['files'] = {name: sha(data) for name, data in sorted(files.items())}
    files['release.json'] = encoded(release)
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, 'w') as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.external_attr = (0o100755 if name in executable else 0o100644) << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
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
    parser.add_argument('runtime', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--development', action='store_true')
    args = parser.parse_args()
    assemble(args.runtime, args.sha256, args.target, args.development)
