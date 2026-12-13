---
name: setup
description: Set up or repair the local Screen Reader Lab VM on an Apple silicon Mac. Guide the user through guest permissions and verify VoiceOver.
---

Work on the user’s Mac. Keep setup local. Never enroll the Mac in a hosted service or change host permissions.

## Prepare the host

Check `uname -sm` for `Darwin arm64`. If unsupported, explain how to start a local chat on an Apple silicon Mac that supports a macOS 27 guest. Include `/opt/homebrew/bin` in PATH. If Homebrew is missing, direct the user to [Homebrew](https://brew.sh/).

Install missing tools. Use fully qualified formula names.

```sh
brew tap openai/tools
brew install openai/tools/softnet openai/tools/tart
brew install accesslint/tap/voiceover-vm
```

## After a Homebrew upgrade

If a tool cannot find `provision-tart.sh` under a previous Homebrew version, run `voiceover-vm doctor` with the current launcher. When it passes, the VM is ready. Reconnect Screen Reader Lab to start a fresh MCP process. If you cannot reconnect it, ask the user to restart the client. Retry the original request once after reconnection. Do not rerun setup, recreate the VM or restore an old Cellar directory for this error.

## Set up the VM

Explain that first use downloads a macOS image. Run `voiceover-vm setup` in an interactive terminal with a TTY. It creates or resumes `accesslint-voiceover-local`, installs the worker in place, enables WebDriver and starts VoiceOver. Use `voiceover-vm setup --preview` only when the user requests live preview. If no TTY is available, have the user run the command in Terminal on their Mac.

Guide the user through approvals inside the VM. The default guest username and password are both `admin`. Never request a password in chat or enter the Mac’s password in the guest.

1. Allow **AccessLint VoiceOver Observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**.
2. Grant the observer **Accessibility** access (**Device Control and Data Access** on macOS 27.2).
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.
4. Only for live preview, grant **Screen & System Audio Recording** in the guest.

Allow up to five minutes for approvals. If setup times out, resume with the same command. If Safari blocks automation, ask the user to quit Safari with Command-Q in the guest. For other failures, report the specific error. Use `voiceover-vm doctor` for diagnostics. Never replace a VM, remove desktop locks or run reset to bypass a failure.

## Continue the requested task

Setup verifies the worker and cursor access. Report Safari speech only after testing a page. Reconnect the plugin or start a new local chat if the tools are unavailable. For startup timeouts, run `voiceover-vm start` first. If the user requested a page test, continue with the [VoiceOver skill](../voiceover/SKILL.md) and the requested URL. Only report speech and cleanup you actually observed.
