# VoiceOver in Tart

Use VoiceOver in Safari inside a dedicated local macOS VM. Both clients start `/opt/homebrew/bin/voiceover-vm mcp`. The host CLI starts or reuses the local clone and forwards stdio. The plugin works without an AccessLint account, a tunnel, or a hosted worker.

## Prepare the Mac

On an Apple silicon Mac that supports a macOS 27 guest, use host CLI 0.3.0 or later and guest worker 0.2.0 or later. Prepare the VM once.

```sh
brew install accesslint/tap/voiceover-vm
voiceover-vm setup
voiceover-vm doctor
```

During setup, enable VoiceOver and AppleScript control in the template and grant AccessLint VoiceOver Observer the requested permissions. Keep the template free of accounts and test data. The first `doctor` starts a working clone and checks permission access without opening Safari.

If you have an older host CLI, run `brew update` and `brew upgrade accesslint/tap/voiceover-vm`. The plugin ignores previously saved URLs. If you prepared a template with an older worker, run `voiceover-vm update` and then `voiceover-vm reset`. Reset saves the old clone as a backup.

## Install one or both clients

For Codex, run these commands and start a new chat.

```sh
codex plugin marketplace add AccessLint/skills
codex plugin add voiceover-tart@accesslint
```

For Claude Code, run these commands and start a new session.

```sh
claude plugin marketplace add AccessLint/skills
claude plugin install voiceover-tart@accesslint
```

If you already have the AccessLint marketplace, refresh it before installing.

## Test a page

Give the agent an HTTP or HTTPS URL reachable from Safari inside the VM. For example, ask it to “Open https://example.com/ with VoiceOver in Tart, move forward twice, report the announcements, and close the session.”

Each session can open a different page on the same connection. Both clients share one desktop, so wait for verified cleanup before starting the next session. Use a guest-reachable address for a server on your Mac. The guest's `localhost` points to the VM itself. Keep credentials out of URLs.

If the client times out on a cold boot, run `voiceover-vm start` and reconnect. After the session closes, run `voiceover-vm stop` to shut down the clone.

[Template and permission guide](https://github.com/AccessLint/screenreaders/tree/main/packages/voiceover-mcp#use-a-local-tart-vm-from-codex-or-claude-code)
