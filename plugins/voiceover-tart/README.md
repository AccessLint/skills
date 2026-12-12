# VoiceOver in Tart

Use VoiceOver in Safari inside a dedicated local macOS VM. Both clients start `/opt/homebrew/bin/voiceover-vm mcp`. The host CLI starts or reuses the local clone and forwards stdio. The plugin works without an AccessLint account, a tunnel, or a hosted worker.

## Prepare the Mac

On an Apple silicon Mac that supports a macOS 27 guest, install the AccessLint host CLI with template support (0.2.0 or later). Run the following in a terminal, replacing the example with a page reachable from Safari inside the guest.

```sh
brew install accesslint/tap/voiceover-vm
voiceover-vm setup
voiceover-vm configure 'https://staging.example.com/checkout'
voiceover-vm doctor
```

During setup, enable VoiceOver and AppleScript control in the template and grant AccessLint VoiceOver Observer the requested permissions. Keep the template free of accounts and test data. The first `doctor` starts a working clone and checks permission access without opening Safari. The loopback address in a test URL refers to the guest. Keep credentials out of URLs.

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

If you already have the AccessLint marketplace, refresh it before installing. Ask your agent to read the configured URL, move forward twice, and report what VoiceOver announced. Give the exact URL with your request. Both clients use the same local VM, which handles one session at a time.

Run `voiceover-vm configure URL` and restart the plugin connection to change the allowed page. If the client times out on a cold boot, run `voiceover-vm start` and reconnect. After the session closes, run `voiceover-vm stop` to shut down the clone.

[Template and permission guide](https://github.com/AccessLint/screenreaders/tree/main/packages/voiceover-mcp#use-a-local-tart-vm-from-codex-or-claude-code)
