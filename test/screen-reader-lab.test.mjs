import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const plugin = fileURLToPath(new URL('../plugins/screen-reader-lab/', import.meta.url))
const json = path => JSON.parse(readFileSync(join(plugin, path)))
const commands = ['mcp.json', '.mcp.json'].map(file => {
  const { command, args } = json(file).mcpServers['screen-reader-lab']
  return [command, ...args]
})

test('Claude renames the local plugin and Codex keeps its original ID', () => {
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

test('both marketplaces use the plugin launcher', () => {
  assert.deepEqual(commands, [
    ['./scripts/screen-reader-lab', 'local', 'mcp'],
    ['${CLAUDE_PLUGIN_ROOT}/scripts/screen-reader-lab', 'local', 'mcp']
  ])
})

function fixture(t) {
  const home = mkdtempSync(join(tmpdir(), 'Screen Reader Lab '))
  t.after(() => rmSync(home, { recursive: true, force: true }))
  const root = join(home, 'Installed Plugin')
  const source = join(home, 'bundle')
  const archive = join(home, 'fixture.zip')
  const env = { HOME: home, BASH_ENV: join(home, 'fixture.sh'), PATH: '/usr/bin:/bin' }
  for (const dir of ['runtime/tart.app/Contents/MacOS', 'host', 'scripts']) mkdirSync(join(source, dir), { recursive: true })
  writeFileSync(join(source, 'runtime/bun'), '', { mode: 0o755 })
  writeFileSync(join(source, 'runtime/tart.app/Contents/MacOS/tart'), '', { mode: 0o755 })
  writeFileSync(join(source, 'host/tart-mcp.cjs'), '')
  writeFileSync(join(source, 'host/local.sh'), '')
  writeFileSync(join(source, 'scripts/screen-reader-lab'), '#!/bin/sh\nprintf "%s\\n" "$@"\n', { mode: 0o755 })
  execFileSync('zip', ['-qr', archive, 'scripts', 'runtime', 'host'], { cwd: source })
  const digest = createHash('sha256').update(readFileSync(archive)).digest('hex')
  const script = readFileSync(join(plugin, 'host/local.sh'), 'utf8')
  assert.match(script, /^sha256=[0-9a-f]{64}$/m)
  mkdirSync(join(root, 'scripts'), { recursive: true })
  mkdirSync(join(root, 'host'))
  for (const path of ['plugin.json', 'scripts/vm-cli.sh', 'scripts/screen-reader-lab']) {
    copyFileSync(join(plugin, path), join(root, path))
  }
  const launcher = join(root, 'scripts/screen-reader-lab')
  writeFileSync(join(root, 'host/local.sh'), script.replace(/^sha256=.*$/m, 'sha256=' + digest))
  writeFileSync(env.BASH_ENV, `
    uname() { echo 'Darwin arm64'; }
    curl() {
      echo "$*" >> "$HOME/requests"
      cp "$HOME/fixture.zip" runtime.zip
    }
  `)
  const run = (command, ...args) => spawnSync(
    resolve(root, command.replace('${CLAUDE_PLUGIN_ROOT}', root)), args, { cwd: home, env, encoding: 'utf8' }
  )
  return { home, archive, launcher, run, digest, runtimes: join(home, 'Library/Application Support/AccessLint/ScreenReaderLab/runtimes') }
}

test('help, version and invalid commands stay offline', t => {
  const { home, launcher, run, runtimes } = fixture(t)
  for (const args of [['--help'], ['--version'], ['local', '--help'], ['local', 'mcp', '--help']]) {
    const reply = run(launcher, ...args)
    assert.equal(reply.status, 0, reply.stderr)
    assert.match(reply.stdout, /screen-reader-lab/)
  }
  for (const action of ['setup', 'reset']) {
    const reply = run(launcher, 'local', action, '--help')
    assert.equal(reply.status, 0, reply.stderr)
    assert.match(reply.stdout, /--no-preview/)
  }
  for (const args of [[], ['mcp'], ['setup'], ['hosted', 'connect'], ['local'], ['local', 'mcp', '--preview']]) {
    const reply = run(launcher, ...args)
    assert.equal(reply.status, 2, reply.stderr)
    assert.equal(reply.stdout, '')
    assert.match(reply.stderr, /screen-reader-lab local/)
  }
  assert.equal(existsSync(join(home, 'requests')), false)
  assert.equal(existsSync(runtimes), false)
})

test('discovery and setup share one verified download and preserve stdio', t => {
  const { home, archive, launcher, run, digest, runtimes } = fixture(t)
  const first = run(...commands[0])
  assert.equal(first.status, 0, first.stderr)
  assert.equal(first.stdout, 'local\nmcp\n')
  assert.deepEqual(readdirSync(runtimes), [digest])
  rmSync(archive)
  assert.equal(run(...commands[1]).stdout, 'local\nmcp\n')
  assert.equal(run(launcher, 'local', 'setup', '--preview').stdout, 'local\nsetup\n--preview\n')
  for (const action of ['setup', 'reset']) {
    assert.equal(run(launcher, 'local', action, '--no-preview').stdout, `local\n${action}\n--no-preview\n`)
  }
  const requests = readFileSync(join(home, 'requests'), 'utf8').trim().split('\n')
  assert.equal(requests.length, 1)
  assert.match(requests[0], /https:\/\/github\.com\/AccessLint\/skills\/releases\/download\/screen-reader-lab-v([\d.]+)\/screen-reader-lab-\1\.zip/)
})

test('a corrupt download is discarded and a later setup can retry', t => {
  const { archive, launcher, run, runtimes } = fixture(t)
  const original = readFileSync(archive)
  writeFileSync(archive, 'damaged')
  const reply = run(...commands[1])
  assert.notEqual(reply.status, 0)
  assert.equal(reply.stdout, '')
  assert.match(reply.stderr, /checksum verification/)
  assert.deepEqual(readdirSync(runtimes), [])
  writeFileSync(archive, original)
  assert.equal(run(launcher, 'local', 'setup').stdout, 'local\nsetup\n')
})

test('an incomplete cache stops both clients before execution', t => {
  const { run, launcher, runtimes, digest } = fixture(t)
  assert.equal(run(launcher, 'local', 'setup').status, 0)
  const runtime = join(runtimes, digest)
  rmSync(join(runtime, 'runtime/bun'))
  for (const command of commands) {
    const reply = run(...command)
    assert.equal(reply.status, 1)
    assert.equal(reply.stdout, '')
    assert.match(reply.stderr, /Incomplete Screen Reader Lab runtime/)
    assert.ok(reply.stderr.includes(runtime))
  }
})
