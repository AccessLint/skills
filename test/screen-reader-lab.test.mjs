import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const plugin = fileURLToPath(new URL('../plugins/screen-reader-lab/', import.meta.url))
const read = path => readFileSync(join(plugin, path), 'utf8')
const json = path => JSON.parse(read(path))
const commands = ['mcp.json', '.mcp.json'].map(file => json(file).mcpServers['screen-reader-lab-local'])

test('Codex and Claude install the same local plugin under their marketplace IDs', () => {
  const codex = json('plugin.json')
  const claude = json('.claude-plugin/plugin.json')
  const marketplace = json('../../.claude-plugin/marketplace.json')
  const listing = marketplace.plugins.find(entry => entry.name === claude.name)
  const agent = json('../../.agents/plugins/marketplace.json').plugins.find(entry => entry.name === codex.name)
  assert.equal(codex.name, 'screen-reader-lab')
  assert.equal(claude.name, 'screen-reader-lab-local')
  assert.equal(marketplace.renames['screen-reader-lab'], claude.name)
  assert.equal(listing.version, codex.version)
  assert.equal(claude.version, codex.version)
  assert.equal(listing.source, './plugins/screen-reader-lab')
  assert.equal(agent.source.path, listing.source)
})

test('both marketplaces run the bundled stdio launcher', () => {
  assert.deepEqual(commands, [
    { type: 'stdio', command: './scripts/screen-reader-lab', args: ['local', 'mcp'] },
    { type: 'stdio', command: '${CLAUDE_PLUGIN_ROOT}/scripts/screen-reader-lab', args: ['local', 'mcp'] }
  ])
})

test('the onboarding skill and VoiceOver skill are installed together', () => {
  const onboarding = json('plugin.json').extensions['com.openai'].onboardingSkill
  assert.equal(onboarding, './skills/setup/SKILL.md')
  for (const name of ['setup', 'voiceover']) {
    const [, metadata, body] = read(`skills/${name}/SKILL.md`).split('---\n')
    assert.ok(metadata.includes(`name: ${name}\n`))
    assert.match(metadata, /^metadata:\n  internal: true$/m)
    assert.match(body, /scripts\/screen-reader-lab local /)
  }
})

test('onboarding uses private Tart and leaves preview to Watch live', () => {
  for (const guide of ['README.md', 'skills/setup/SKILL.md']) {
    const content = read(guide).split('## Pair a Tart VM')[0]
    assert.match(content, /\.\/scripts\/screen-reader-lab local setup/)
    assert.match(content, /^## Local setup$/m)
    assert.match(content, /Tart/)
    assert.doesNotMatch(content, /command -v tart|tart\.run\/quick-start|git clone|tart list/)
    assert.match(content, /lab-local/)
    assert.match(content, /Watch live/)
    assert.doesNotMatch(content, /--no-preview|--preview/)
  }
})

test('public URLs stay local and pairing is confined to the hosted guide', () => {
  for (const name of ['setup', 'voiceover']) {
    const skill = read(`skills/${name}/SKILL.md`)
    assert.match(skill, /by default, including .*public HTTPS/)
    assert.match(skill, /screen-reader-lab-local/)
    assert.match(skill, /references\/hosted\.md/)
    assert.doesNotMatch(skill, /screen-reader-lab connect|tart run .* lab\b|mcp\.accesslint\.com/)
  }
  for (const file of ['README.md', 'skills/setup/references/hosted.md']) {
    assert.match(read(file), /tart run --no-clipboard --no-audio lab\b/)
  }
})

const fakeTart = `#!/bin/bash
set -eu
[[ "$TART_NO_AUTO_PRUNE" = 1 ]] || exit 1
echo "$*" >> "$HOME/calls"
vm="$HOME/lab-local"
state="$HOME/Library/Application Support/AccessLint/ScreenReaderLab"
case "$1" in
  get)
    [[ -e "$HOME/$2" ]] || exit 1
    if [[ $# = 4 ]]; then
      if [[ -e "$vm/running" ]]; then echo '{"State":"running"}'; else echo '{"State":"stopped"}'; fi
    fi
    ;;
  clone)
    [[ "$2 $3" = "screen-reader-lab-local-template lab-local" && -f "$HOME/$2" ]] || exit 1
    mkdir "$vm"
    printf local > "$state/clone-mode"
    ;;
  run)
    [[ "$*" = "run --no-clipboard --no-audio lab-local" ]] || exit 1
    touch "$vm/running"
    ;;
  exec)
    shift
    if [[ "$1" = -i ]]; then shift; fi
    if [[ "$2" = /usr/bin/stat ]]; then
      for attempt in {1..100}; do
        if [[ -e "$vm/running" ]]; then break; fi
        sleep 0.01
      done
    fi
    [[ "$1" = lab-local && -e "$vm/running" ]] || exit 1
    shift
    case "$1" in
      /usr/bin/stat)
        echo admin
        ;;
      /bin/sh)
        exec "$@"
        ;;
      /usr/local/bin/screen-reader-lab)
        case "$2" in
          stdio) cat ;;
          authorize|verify) [[ ! -f "$HOME/denied" ]] ;;
          *) exit 2 ;;
        esac
        ;;
      *) exit 2 ;;
    esac
    ;;
  stop)
    [[ "$2" = lab-local ]] || exit 1
    rm "$vm/running"
    ;;
  rename)
    [[ "$2" = lab-local && "$3" = lab-local-backup-* ]] || exit 1
    mv "$vm" "$HOME/$3"
    ;;
  *) exit 2 ;;
esac
`

function fixture(t, marketplace = false) {
  const home = realpathSync(mkdtempSync(join(tmpdir(), 'Screen Reader Lab ')))
  t.after(() => rmSync(home, { recursive: true, force: true }))
  const root = join(home, 'Installed Plugin')
  const state = join(home, 'Library/Application Support/AccessLint/ScreenReaderLab')
  const template = join(home, 'screen-reader-lab-local-template')
  const vm = join(home, 'lab-local')
  const callLog = join(home, 'calls')
  const env = { HOME: home, BASH_ENV: join(home, 'fixture.sh'), PATH: `${home}:/usr/bin:/bin` }
  for (const dir of ['scripts', 'host']) mkdirSync(join(root, dir), { recursive: true })
  mkdirSync(join(state, 'desktop'), { recursive: true })
  for (const path of ['plugin.json', 'scripts/vm-cli.sh', 'scripts/screen-reader-lab', 'host/local.sh', 'host/runtime.sh', 'host/runtime.json']) {
    copyFileSync(join(plugin, path), join(root, path))
  }
  writeFileSync(join(home, 'tart'), '#!/bin/sh\nexit 98\n', { mode: 0o755 })
  writeFileSync(env.BASH_ENV, `
    curl() {
      echo "$*" >> "$HOME/requests"
      case "$*" in
        *github.com/openai/tart/releases/download/*/tart.tar.gz*) cp "$HOME/tart.tar.gz" "\${!#}" ;;
        *github.com/AccessLint/skills/releases/download/*/screen-reader-lab-*.zip*) cp "$HOME/template.zip" "\${!#}" ;;
        *) return 1 ;;
      esac
    }
    codesign() {
      [[ "$*" = "--verify --strict --deep "*"/tart.app" && ! -f "$HOME/invalid-signature" ]]
    }
  `)
  const bundle = marketplace ? join(home, 'assets') : join(root, 'runtime')
  const bin = join(bundle, 'tart.app/Contents/MacOS')
  mkdirSync(bin, { recursive: true })
  writeFileSync(join(bin, 'tart'), fakeTart, { mode: 0o755 })
  if (marketplace) {
    writeFileSync(join(bundle, 'LICENSE'), 'Tart license')
    execFileSync('tar', ['-czf', join(home, 'tart.tar.gz'), 'tart.app', 'LICENSE'], { cwd: bundle })
    for (const file of ['guest/screen-reader-lab-guest-darwin-arm64.zip', 'guest/screen-reader-lab-guest-darwin-arm64.zip.sha256',
                        'tart/install.sh', 'tart/screen-reader-lab', 'deploy/runtime-dependencies.json', 'deploy/start-voiceover.sh',
                        'deploy/voiceover-preferences.sh', 'deploy/setup-voiceover.sh', 'host/local.sh']) {
      const path = join(bundle, file)
      mkdirSync(dirname(path), { recursive: true })
      writeFileSync(path, file)
    }
    writeFileSync(join(bundle, 'tart/build.sh'), `
      [[ $# = 2 && "$1" = --local && -f "$2" && -f "$2.sha256" ]] || exit 2
      [[ "$(command -v tart)" = */tart.app/Contents/MacOS/tart ]] || exit 3
      touch "$HOME/screen-reader-lab-local-template"
    `)
    execFileSync('zip', ['-qr', join(home, 'template.zip'), 'guest', 'tart', 'deploy', 'host'], { cwd: bundle })
    const pins = json('host/runtime.json')
    const digest = name => createHash('sha256').update(readFileSync(join(home, name))).digest('hex')
    pins.tart.archiveSha256 = digest('tart.tar.gz')
    pins.template.archiveSha256 = digest('template.zip')
    writeFileSync(join(root, 'host/runtime.json'), JSON.stringify(pins))
  }
  const launch = (command, args, input = '') => spawnSync(
    resolve(root, command.replace('${CLAUDE_PLUGIN_ROOT}', root)), args,
    { cwd: home, env, encoding: 'utf8', input, timeout: 10000 }
  )
  const discover = ({ command, args }, input) => launch(command, args, input)
  const run = (...args) => launch('./scripts/screen-reader-lab', args)
  const calls = () => existsSync(callLog) ? readFileSync(callLog, 'utf8').trim().split('\n') : []
  const running = () => {
    mkdirSync(vm)
    writeFileSync(join(vm, 'running'), '')
    writeFileSync(join(state, 'clone-mode'), 'local')
  }
  const requests = () => existsSync(join(home, 'requests')) ? readFileSync(join(home, 'requests'), 'utf8').trim().split('\n') : []
  return { home, root, template, vm, state, run, discover, calls, running, requests, cache: join(state, 'runtimes') }
}

test('help, version and invalid commands stay offline', t => {
  const { run, calls, requests } = fixture(t, true)
  const version = run('--version')
  assert.equal(version.status, 0, version.stderr)
  assert.equal(version.stdout, `screen-reader-lab plugin ${json('plugin.json').version}\n`)
  for (const args of [['--help'], ['local', '--help'], ['local', 'mcp', '--help']]) {
    const reply = run(...args)
    assert.equal(reply.status, 0, reply.stderr)
    assert.match(reply.stdout, /screen-reader-lab/)
  }
  for (const action of ['setup', 'reset']) {
    const reply = run('local', action, '--help')
    assert.equal(reply.status, 0, reply.stderr)
    assert.match(reply.stdout, /Only Watch live requests Screen Recording/)
    for (const flag of ['--preview', '--no-preview']) assert.equal(run('local', action, flag).status, 2)
  }
  for (const args of [[], ['mcp'], ['setup'], ['hosted', 'connect'], ['local'], ['local', 'mcp', '--preview'], ['local', 'forward', '65536']]) {
    const reply = run(...args)
    assert.equal(reply.status, 2, reply.stderr)
    assert.equal(reply.stdout, '')
    assert.match(reply.stderr, /screen-reader-lab local/)
  }
  assert.deepEqual(calls(), [])
  assert.deepEqual(requests(), [])
})

test('both clients pass stdio straight through to the local guest without setup or startup', t => {
  const { discover, running, calls } = fixture(t)
  assert.notEqual(discover(commands[0]).status, 0)
  running()
  for (const command of commands) {
    const request = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'
    const reply = discover(command, request)
    assert.equal(reply.status, 0, reply.stderr)
    assert.equal(reply.stdout, request)
  }
  assert.deepEqual(calls(), Array(3).fill('exec -i lab-local /usr/local/bin/screen-reader-lab stdio'))
})

test('marketplace clients share private Tart without downloading a template for existing VMs', t => {
  const { running, calls, discover, requests, cache, run } = fixture(t, true)
  assert.notEqual(discover(commands[0]).status, 0)
  running()
  for (const command of commands) {
    const reply = discover(command, 'test stdio\n')
    assert.equal(reply.status, 0, reply.stderr)
    assert.equal(reply.stdout, 'test stdio\n')
  }
  assert.deepEqual(calls(), Array(3).fill('exec -i lab-local /usr/local/bin/screen-reader-lab stdio'))
  assert.equal(run('local', 'setup').status, 0)
  assert.equal(requests().length, 1)
  assert.ok(requests()[0].includes(`https://github.com/openai/tart/releases/download/${json('host/runtime.json').tart.version}/tart.tar.gz`))
  const [digest] = readdirSync(cache)
  assert.equal(readFileSync(join(cache, digest, 'LICENSE'), 'utf8'), 'Tart license')
  rmSync(join(cache, digest, 'tart.app/Contents/MacOS/tart'))
  assert.match(run('local', 'doctor').stderr, /Incomplete Tart bundle/)
})

test('a clean marketplace install builds only the local recipe and caches both downloads', t => {
  const { calls, run, requests, cache, root } = fixture(t, true)
  const reply = run('local', 'setup')
  assert.equal(reply.status, 0, reply.stderr)
  assert.equal(requests().length, 2)
  const { template } = JSON.parse(readFileSync(join(root, 'host/runtime.json')))
  assert.ok(requests()[1].includes(`/screen-reader-lab-v${template.version}/screen-reader-lab-${template.version}.zip`))
  const files = join(cache, template.archiveSha256)
  assert.deepEqual(readdirSync(files).sort(), ['deploy', 'guest', 'tart'])
  assert.equal(existsSync(join(files, 'deploy/setup-voiceover.sh')), false)
  assert.equal(calls().at(-1), 'exec lab-local /usr/local/bin/screen-reader-lab authorize')
  assert.equal(run('local', 'doctor').status, 0)
  assert.equal(requests().length, 2)
})

test('damaged downloads and failed Tart signature checks stop before guest access and can be retried', t => {
  const { home, calls, run, cache } = fixture(t, true)
  const archive = join(home, 'tart.tar.gz')
  const original = readFileSync(archive)
  writeFileSync(archive, 'bad archive')
  assert.match(run('local', 'setup').stderr, /Checksum verification failed for tart/)
  assert.deepEqual(readdirSync(cache), [])
  writeFileSync(archive, original)
  const denial = join(home, 'invalid-signature')
  writeFileSync(denial, '')
  assert.match(run('local', 'setup').stderr, /signature verification failed/)
  assert.deepEqual(readdirSync(cache), [])
  assert.deepEqual(calls(), [])
  rmSync(denial)
  writeFileSync(join(home, 'template.zip'), 'bad template')
  assert.match(run('local', 'setup').stderr, /Checksum verification failed for template/)
  assert.deepEqual(calls(), ['get lab-local', 'get screen-reader-lab-local-template'])
  assert.equal(readdirSync(cache).length, 1)
})

test('fresh setup uses the local template, isolates the clone and follows guest prompts', t => {
  const { run, template, calls } = fixture(t)
  writeFileSync(template, '')
  const setup = run('local', 'setup')
  assert.equal(setup.status, 0, setup.stderr)
  assert.equal(run('local', 'doctor').status, 0)
  assert.equal(run('local', 'setup').status, 0)
  assert.deepEqual(calls().filter(line => /^(clone|run) |screen-reader-lab /.test(line)), [
    'clone screen-reader-lab-local-template lab-local',
    'run --no-clipboard --no-audio lab-local',
    'exec lab-local /usr/local/bin/screen-reader-lab authorize',
    'exec lab-local /usr/local/bin/screen-reader-lab verify',
    'exec lab-local /usr/local/bin/screen-reader-lab authorize'
  ])
})

test('desktop setup builds only a local template with the bundled guest archive', t => {
  const { root, run, calls, requests } = fixture(t)
  const archive = join(root, 'guest/screen-reader-lab-guest-darwin-arm64.zip')
  mkdirSync(join(root, 'guest'))
  mkdirSync(join(root, 'tart'))
  writeFileSync(archive, '')
  writeFileSync(`${archive}.sha256`, '')
  writeFileSync(join(root, 'tart/build.sh'), `
    [[ $# = 2 && "$1" = --local && "$2" = "${archive}" ]] || exit 2
    [[ "$(command -v tart)" = "${root}/runtime/tart.app/Contents/MacOS/tart" ]] || exit 3
    touch "$HOME/screen-reader-lab-local-template"
  `)
  const result = run('local', 'setup')
  assert.equal(result.status, 0, result.stderr)
  assert.deepEqual(requests(), [])
  assert.equal(calls().at(-1), 'exec lab-local /usr/local/bin/screen-reader-lab authorize')
})

test('denial propagates and a repeat setup uses the same clone without requesting preview', t => {
  const { home, run, running, calls } = fixture(t)
  running()
  const denied = join(home, 'denied')
  writeFileSync(denied, '')
  assert.notEqual(run('local', 'setup').status, 0)
  assert.notEqual(run('local', 'doctor').status, 0)
  rmSync(denied)
  assert.equal(run('local', 'setup').status, 0)
  assert.deepEqual(calls().filter(line => line.includes('/usr/local/bin/')), [
    'exec lab-local /usr/local/bin/screen-reader-lab authorize',
    'exec lab-local /usr/local/bin/screen-reader-lab verify',
    'exec lab-local /usr/local/bin/screen-reader-lab authorize'
  ])
})

test('a paired guest never reaches authorization or verification', t => {
  const { running, run, state, calls } = fixture(t)
  running()
  for (const mode of ['paired', 'local']) {
    writeFileSync(join(state, 'clone-mode'), mode)
    if (mode === 'local') writeFileSync(join(state, 'enrollment.json'), '{}')
    for (const action of ['setup', 'doctor', 'stop']) assert.notEqual(run('local', action).status, 0)
  }
  assert.equal(calls().some(line => line.includes('/usr/local/bin/') || /^stop /.test(line)), false)
})

test('restart and reset use the isolation flags and leave an active session alone', t => {
  const { running, run, state, template, calls } = fixture(t)
  running()
  writeFileSync(template, '')
  const lease = join(state, 'desktop/desktop.lease')
  writeFileSync(lease, '')
  for (const action of ['setup', 'reset', 'stop']) assert.notEqual(run('local', action).status, 0)
  assert.equal(calls().some(line => /^(stop|rename|run|clone) /.test(line)), false)
  rmSync(lease)
  for (const action of ['stop', 'start', 'reset']) {
    const result = run('local', action)
    assert.equal(result.status, 0, result.stderr)
  }
  assert.deepEqual(calls().filter(line => line.startsWith('run ')), Array(2).fill('run --no-clipboard --no-audio lab-local'))
  assert.equal(calls().at(-1), 'exec lab-local /usr/local/bin/screen-reader-lab authorize')
})
