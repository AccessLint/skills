# Screen Reader Lab

Test a website in Safari with the real VoiceOver cursor. Screen Reader Lab runs Safari and VoiceOver in a dedicated local macOS VM and reports what VoiceOver announces as you move through the page.

You need an Apple silicon Mac that supports a macOS 27 guest, [Homebrew](https://brew.sh/), and a local Codex or Claude Code session. Local testing works without Xcode, an AccessLint account, or a tunnel.

## Install from the AccessLint marketplace

Screen Reader Lab is available through the AccessLint marketplace. It hasn’t been published to the ChatGPT plugin directory.

**Codex**

```sh
codex plugin marketplace add AccessLint/skills
codex plugin add screen-reader-lab@accesslint
```

**Claude Code**

```sh
claude plugin marketplace add AccessLint/skills
claude plugin install screen-reader-lab@accesslint
```

If you already added the marketplace, refresh it before installation with `codex plugin marketplace upgrade accesslint` or `claude plugin marketplace update accesslint`.

## Run setup

Choose setup after installation or start a new local chat and ask the agent to run the [setup skill](skills/setup/SKILL.md).

> Set up Screen Reader Lab on this Mac and verify VoiceOver in Safari.

Setup installs missing tools, downloads a macOS image and prepares a reusable Tart template. Keep accounts, personal files and credentials out of the template. Each working clone copies its contents.

When the VM opens, complete the [guest approvals](https://github.com/AccessLint/screenreaders/blob/main/packages/voiceover-mcp/README.md#grant-permissions-in-the-vm). Allow **AccessLint VoiceOver Observer** to control VoiceOver, grant it Accessibility access and enable AppleScript control in VoiceOver Utility if requested. Use the guest password inside the VM. Never enter your Mac’s login password there.

If your agent cannot run an interactive terminal, follow the [manual setup instructions](https://github.com/AccessLint/screenreaders/blob/main/packages/voiceover-mcp/README.md#install-tart-and-the-host-cli) on the Mac. Rerun `voiceover-vm setup` to resume after a timeout. Once `voiceover-vm doctor` passes, reconnect the plugin or start a new chat if the MCP tools were unavailable during setup.

## Test a page

> Use Screen Reader Lab to open https://example.com/ in Safari. Read the current item, move forward once, report both results and confirm cleanup.

The [VoiceOver skill](skills/voiceover/SKILL.md) uses `voiceover-vm mcp` over stdio. Give it an HTTP or HTTPS URL the guest can reach, without embedded credentials. Keep Safari in the foreground inside the VM. Wait for verified cleanup before testing another page.

For a development server on the Mac, run `voiceover-vm forward 3000` in a separate terminal, substituting your port. Leave it running and ask the agent to test `http://127.0.0.1:3000/`. Press Ctrl-C to stop forwarding.

If your client times out during startup, run `voiceover-vm start` and reconnect. Run `voiceover-vm stop` after cleanup to shut down the working VM. [VM maintenance and troubleshooting](https://github.com/AccessLint/screenreaders/blob/main/packages/voiceover-mcp/MAINTENANCE.md#manage-a-local-vm)
