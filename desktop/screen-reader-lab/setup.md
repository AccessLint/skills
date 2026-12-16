---
name: setup
description: Set up or repair Screen Reader Lab with the bundled VM launcher on an Apple silicon Mac. Guide the user through guest permissions and verify the VoiceOver cursor.
---

Work in a local chat on the user’s Mac. Check `uname -sm` for `Darwin arm64`. The host must support a macOS 27 guest. Use the [bundled launcher](../../scripts/voiceover-vm) relative to this skill. Resolve its absolute path and quote it when giving Terminal instructions. Run the commands below from the plugin root. Never install a separate CLI, enroll a hosted service or change host permissions.

Explain that first use downloads a macOS image, can use tens of gigabytes and leaves a persistent VM. Wait for verified cleanup before an upgrade. Run `./scripts/voiceover-vm setup` in an interactive terminal with a TTY. If unavailable, give the user the quoted command to run in Terminal. It creates or reuses `accesslint-voiceover-local`, installs the matching worker, enables WebDriver and starts VoiceOver inside the guest. Use `./scripts/voiceover-vm setup --preview` only when the user requests live preview.

Guide the user through approvals inside the VM. The default guest username and password are both `admin`. Never request a password in chat or enter the Mac’s password in the guest.

1. Allow **AccessLint VoiceOver Observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**.
2. Grant the observer **Accessibility** access (**Device Control and Data Access** on macOS 27.2).
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.
4. Only for live preview, grant **Screen & System Audio Recording** in the guest.

Allow up to five minutes. Resume an interrupted setup with the same command. Use `./scripts/voiceover-vm doctor` for diagnostics. If Safari blocks automation, ask the user to quit Safari in the guest. Report other failures. Never remove locks, reset or replace the VM to bypass an error.

Report cursor readiness separately from testing a page. After an update, reconnect the plugin. If a page test was requested, continue with the [VoiceOver skill](../voiceover/SKILL.md).
