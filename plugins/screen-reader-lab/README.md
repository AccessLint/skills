# Screen Reader Lab

Test a website in Safari with the real VoiceOver cursor. Screen Reader Lab runs Safari and VoiceOver in a dedicated local macOS VM and reports what VoiceOver announces as you move through the page.

You need an Apple silicon Mac that supports a macOS 27 guest and a local Codex or Claude Code session. Local testing works without Xcode, an AccessLint account or a tunnel.

For a standalone desktop installation, download the [desktop beta](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.6.4) and follow the instructions in the ZIP. The steps below cover the marketplace plugin.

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

The first launch downloads the 64 MB desktop ZIP and verifies its SHA-256. This can happen when your client discovers the MCP tools or when you run setup. Codex and Claude Code share the verified runtime under `~/Library/Application Support/AccessLint/ScreenReaderLab/runtimes/`. Tool discovery leaves the VM alone.

## Guided setup

Choose the [setup skill](skills/setup/SKILL.md) after installation or ask in a new local chat.

> Set up Screen Reader Lab on this Mac and check the VoiceOver cursor.

For manual setup, run `./scripts/screen-reader-lab local setup` in Terminal from the installed plugin directory. The setup skill can give you the full path. Creating a new VM downloads a 32 GB macOS image. Setup installs the matching worker in `accesslint-voiceover-local`, verifies the VoiceOver cursor and leaves the VM running.

Complete the [guest approvals](https://github.com/AccessLint/screen-reader-lab/blob/main/packages/screen-reader-lab-runtime/README.md#grant-permissions-in-the-vm) inside the VM. Allow **AccessLint VoiceOver Observer** to control VoiceOver, grant Accessibility access and enable AppleScript control in VoiceOver Utility if prompted. Never enter your Mac’s password in the guest. For live preview, run `./scripts/screen-reader-lab local setup --preview` and approve Screen Recording in the guest.

Repeat setup to resume after an interruption. If the MCP tools were unavailable during setup, reconnect the plugin or start a new chat once setup finishes.

## Updates

Close any active session and wait for verified cleanup. Run `./scripts/screen-reader-lab local setup` from the updated plugin directory to install the matching worker in the managed VM. Complete any new permission prompts in the guest, then reconnect Screen Reader Lab. Run `./scripts/screen-reader-lab local doctor` to check the worker and cursor.

## Test a page

> Use Screen Reader Lab to open https://example.com/ in Safari. Read the current item, move forward once, report both results and confirm cleanup.

The [VoiceOver skill](skills/voiceover/SKILL.md) uses `./scripts/screen-reader-lab local mcp` over stdio. Give it an HTTP or HTTPS URL the guest can reach, without embedded credentials. Keep Safari in the foreground inside the VM. Wait for verified cleanup before testing another page.

When the session lists the `rotor` capability, try the following request.

> On the test page, open the VoiceOver rotor, find Headings and jump to the second heading. Read the destination and confirm cleanup.

When the session reports the `act` capability, you can also test controls and text entry. Use synthetic data because the transcript can include the field contents.

> On the test form, use VoiceOver to activate the Name field, enter “Ada” and read it back. Leave the form unsubmitted and confirm cleanup.

VoiceOver activates the web item under its cursor. Safari types into the focused field. The local worker can follow links within the starting site in the original tab.

For a development server on the Mac, run `./scripts/screen-reader-lab local forward 3000` in a separate terminal from the plugin directory, substituting your port. Leave it running and ask the agent to test `http://127.0.0.1:3000/`. Press Ctrl-C to stop forwarding.

If your client times out during VM startup, run `./scripts/screen-reader-lab local start` and reconnect. Run `./scripts/screen-reader-lab local stop` after cleanup to shut down the working VM. Removing the plugin leaves the runtime, VM and guest data on disk.

## Licensing

The MIT license applies to AccessLint’s own Screen Reader Lab code. Bundled tools retain their own licenses. See the `licenses/` directory in the desktop ZIP for third-party notices.
