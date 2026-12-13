---
name: setup
description: Set up or resume Screen Reader Lab on an Apple silicon Mac, guide the user through VoiceOver permissions in the VM, and check the local MCP connection.
---

Run setup on the user's Mac. It works before the plugin's MCP tools are available. Never enroll the Mac in a hosted service or change permissions on the host.

## Prepare the host

1. Check `uname -sm` for `Darwin arm64`. If the chat runs in the cloud or the Mac cannot run a macOS 27 guest, stop and explain how to start a local chat on a supported Mac. Include `/opt/homebrew/bin` in the shell’s PATH before checking for Homebrew. If it is missing, point the user to [Homebrew](https://brew.sh/) and resume after installation.
2. Explain that first setup downloads a macOS image and keeps a private template and working clone on disk. Keep personal files, accounts and credentials out of the template. Every clone copies its guest account.
3. Check for `softnet`, `tart` and `voiceover-vm`. Install only missing packages from the command below. Check `brew list --versions voiceover-vm`. If the version is below 0.5.2, run `brew update` and `brew upgrade accesslint/tap/voiceover-vm`.

```sh
brew install openai/tools/softnet openai/tools/tart accesslint/tap/voiceover-vm
```

## Prepare the template

Explain the approvals before starting. Run `voiceover-vm setup` in an interactive terminal with a TTY. Allow time for the download and up to five minutes for approvals. If the client cannot provide an interactive terminal, have the user run that command in Terminal on the Mac. Noninteractive setup only checks existing grants.

Ask the user to complete the following inside `accesslint-voiceover-template`. Use the guest account for guest prompts. The default guest username and password are both `admin`. Never request a password in chat or enter the host Mac's password in the guest.

1. Allow **AccessLint VoiceOver Observer** to control VoiceOver. If previously denied, enable it under **System Settings → Privacy & Security → Automation**.
2. Grant the observer **Accessibility** under **Privacy & Security**. On macOS 27.2 the setting is **Device Control and Data Access**.
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.

Setup checks the cursor and shuts down the template. On timeout, rerun the same command to resume. Preserve existing VMs. Never reset a clone as part of setup.

## Verify the working VM

Run `voiceover-vm doctor`. It starts the working clone and checks the worker and permissions. If prompted, let the user grant access in the clone and retry. Report any remaining error. A successful doctor check alone does not verify Safari speech.

If doctor or MCP reports that Safari is already open, ask the user to quit Safari with Command-Q inside `accesslint-voiceover-local` and rerun doctor. After verified cleanup, `voiceover-vm stop` prevents Safari from reopening at the next login. Never remove a desktop lock or reset the clone to bypass an error.

If the plugin's tools are unavailable, reconnect the plugin or start a new local chat. For a startup timeout, run `voiceover-vm start` first. Provide the test prompt below if a new chat is needed.

> Use Screen Reader Lab to open https://example.com/ in Safari. Read the current item, move forward once, report both results and confirm cleanup.

Use the [VoiceOver skill](../voiceover/SKILL.md) for this check, using the user's requested test URL when supplied. Report VM readiness, observed speech and cleanup separately. Never claim a successful browser check without the tool results.
