# Screen Reader Lab

Test a website in Safari with the real VoiceOver cursor. Screen Reader Lab runs Safari and VoiceOver in a dedicated local macOS VM and reports what VoiceOver announces as you move through the page.

Screen Reader Lab replaces VoiceOver Testing. For a standalone installation without Homebrew, download the [desktop beta](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.6.2) and follow the instructions in the ZIP. The steps below cover the marketplace plugin.

## Marketplace prerequisites

You need an Apple silicon Mac that supports a macOS 27 guest, [Homebrew](https://brew.sh/), and a local Codex or Claude Code session. Local testing works without Xcode, an AccessLint account, or a tunnel.

For a first installation, run these commands one at a time in Terminal on your Mac. Add the OpenAI tap first so Homebrew can find Tart and Softnet. Using the full formula names [limits trust to those packages](https://docs.brew.sh/Tap-Trust#installing-from-a-tap). You can leave unrelated taps alone.

```sh
brew tap openai/tools
brew install openai/tools/softnet openai/tools/tart
brew install accesslint/tap/voiceover-vm
voiceover-vm setup
```

Setup creates or reuses `accesslint-voiceover-local` and leaves it running. Complete the [guest approvals](https://github.com/AccessLint/screenreaders/blob/main/packages/voiceover-mcp/README.md#grant-permissions-in-the-vm) inside the VM. Allow **AccessLint VoiceOver Observer** to control VoiceOver, grant Accessibility access and enable AppleScript control in VoiceOver Utility if prompted. Never enter your Mac’s password in the guest.

Setup verifies the worker and VoiceOver cursor. Rerun the same command to resume after an interruption. Use `voiceover-vm doctor` for diagnostics. To watch a live preview, run `voiceover-vm setup --preview` and approve Screen Recording in the guest.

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

## Guided setup

If you need help finishing setup, choose the [setup skill](skills/setup/SKILL.md) after installation or ask in a new local chat.

> Set up Screen Reader Lab on this Mac and verify VoiceOver in Safari.

If the MCP tools were unavailable during setup, reconnect the plugin or start a new chat once setup finishes.

If a page open reports a missing `provision-tart.sh` after a Homebrew upgrade, run `voiceover-vm doctor`. If it passes, reconnect Screen Reader Lab or restart your client so it picks up the current launcher. Your existing VM and permissions can stay in place.

## Test a page

> Use Screen Reader Lab to open https://example.com/ in Safari. Read the current item, move forward once, report both results and confirm cleanup.

The [VoiceOver skill](skills/voiceover/SKILL.md) uses `voiceover-vm mcp` over stdio. Give it an HTTP or HTTPS URL the guest can reach, without embedded credentials. Keep Safari in the foreground inside the VM. Wait for verified cleanup before testing another page.

When the session lists the `rotor` capability, try the following request.

> On the test page, open the VoiceOver rotor, find Headings and jump to the second heading. Read the destination and confirm cleanup.

When the session reports the `act` capability, you can also test controls and text entry. Use synthetic data because the transcript can include the field contents.

> On the test form, use VoiceOver to activate the Name field, enter “Ada” and read it back. Leave the form unsubmitted and confirm cleanup.

VoiceOver activates the web item under its cursor. Safari types into the focused field. The local worker can follow links within the starting site in the original tab.

For a development server on the Mac, run `voiceover-vm forward 3000` in a separate terminal, substituting your port. Leave it running and ask the agent to test `http://127.0.0.1:3000/`. Press Ctrl-C to stop forwarding.

If your client times out during startup, run `voiceover-vm start` and reconnect. Run `voiceover-vm stop` after cleanup to shut down the working VM.

## Licensing

The MIT license applies to AccessLint’s own Screen Reader Lab code. Third-party tools installed during setup retain their own licenses.
