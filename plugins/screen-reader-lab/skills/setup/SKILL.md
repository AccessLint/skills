---
name: setup
description: Set up or repair Screen Reader Lab with the plugin’s CLI on an Apple silicon Mac. Guide the user through guest permissions and verify the VoiceOver cursor.
---

Work in a local chat on the user’s Mac. Check `uname -sm` for `Darwin arm64`. The Mac must support a macOS 27 guest. Never install a separate CLI, enroll a hosted service or change host permissions.

Resolve the [Screen Reader Lab CLI](../../scripts/screen-reader-lab) relative to this skill. Run commands from the plugin root. When giving Terminal instructions, quote the absolute path to the launcher.

## Set up or update the VM

Explain that creating a VM downloads a 32 GB macOS image and leaves the VM on disk. For an update, wait for verified session cleanup.

Run `./scripts/screen-reader-lab local setup` in an interactive terminal with a TTY. If unavailable, give the user the quoted command to run in Terminal. Setup creates or reuses `accesslint-voiceover-local`, installs the matching worker, enables Safari WebDriver and starts VoiceOver in the guest. Use `./scripts/screen-reader-lab local setup --preview` only when the user requests live preview.

Guide the user through approvals inside the VM. The default guest username and password are both `admin`. Never request a password in chat or enter the Mac’s password in the guest.

1. Allow **AccessLint VoiceOver Observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**.
2. Grant the observer **Accessibility** access (**Device Control and Data Access** on macOS 27.2).
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.
4. Only for live preview, grant **Screen & System Audio Recording** in the guest.

Allow up to five minutes for approvals. If setup times out, resume with the same command. If Safari blocks automation, ask the user to quit Safari with Command-Q in the guest. For other failures, report the specific error. Use `./scripts/screen-reader-lab local doctor` for diagnostics. Never replace a VM, remove desktop locks or run reset to bypass a failure.

## Continue the requested task

Setup verifies the worker and cursor access. After an update or if the tools are unavailable, reconnect the plugin or start a new local chat. For VM startup timeouts, run `./scripts/screen-reader-lab local start` first. If the user requested a page test, continue with the [VoiceOver skill](../voiceover/SKILL.md) and the requested URL. Only report speech and cleanup you actually observed.
