import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, unlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const launcher = fileURLToPath(new URL('../plugins/screen-reader-lab/scripts/voiceover-mcp', import.meta.url))

function executable(path, body) {
  mkdirSync(dirname(path), { recursive: true })
  writeFileSync(path, `#!/bin/sh\nset -eu\n${body}\n`, { mode: 0o755 })
}

function homebrew(t) {
  const root = mkdtempSync(join(tmpdir(), 'voiceover brew-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const prefix = join(root, 'opt/voiceover-vm')
  const bin = join(root, 'bin')
  mkdirSync(dirname(prefix))
  executable(join(bin, 'brew'), 'test "$*" = "--prefix voiceover-vm"\necho "$PREFIX"')
  symlinkSync(join(prefix, 'bin/voiceover-vm'), join(bin, 'voiceover-vm'))
  function install(version) {
    const keg = join(root, 'Cellar/voiceover-vm', version)
    executable(join(keg, 'bin/voiceover-vm'), `exec "${keg}/libexec/voiceover-vm" "$@"`)
    executable(join(keg, 'libexec/voiceover-vm'), 'test "$*" = mcp\necho "$(dirname "$0")/provision-tart.sh"')
    writeFileSync(join(keg, 'libexec/provision-tart.sh'), version)
    symlinkSync(keg, prefix)
    return keg
  }
  function start(path = bin) {
    return execFileSync(launcher, { encoding: 'utf8', env: { PREFIX: prefix, PATH: path + ':/usr/bin:/bin' } }).trim()
  }
  return { install, start, root, prefix, bin }
}

test('an MCP server started before a Homebrew upgrade can still open the guest', t => {
  const { install, start, prefix } = homebrew(t)
  const previous = install('0.7.0')
  const script = start()
  assert.equal(readFileSync(script, 'utf8'), '0.7.0')
  unlinkSync(prefix)
  install('0.8.1')
  rmSync(previous, { recursive: true })
  assert.equal(readFileSync(script, 'utf8'), '0.8.1')
})

test('a custom launcher earlier on PATH takes precedence over Homebrew', t => {
  const { install, start, root, bin } = homebrew(t)
  install('0.8.1')
  const custom = join(root, 'custom')
  executable(join(custom, 'voiceover-vm'), 'echo "custom $*"')
  assert.equal(start(custom + ':' + bin), 'custom mcp')
})
