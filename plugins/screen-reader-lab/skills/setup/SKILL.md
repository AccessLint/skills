---
name: setup
description: Reuse an existing Screen Reader Lab VM or prepare a first installation on an Apple silicon Mac. Guide the user through guest permissions and check the local MCP connection.
---

Work on the user’s Mac. Keep setup local. Never enroll the Mac in a hosted service or change host permissions.

## Prepare the host

1. Check `uname -sm` for `Darwin arm64`. For a cloud session or an unsupported Mac, explain how to start a local chat on a supported Mac.
2. Include `/opt/homebrew/bin` in PATH. Check for Homebrew, Softnet, Tart and voiceover-vm. If Homebrew is missing, direct the user to [Homebrew](https://brew.sh/). Install only missing tools.

```sh
brew tap openai/tools
brew install openai/tools/softnet openai/tools/tart
brew install accesslint/tap/voiceover-vm
```

Use voiceover-vm 0.6.1 or later. Check the active launcher with `voiceover-vm --help` for `setup [--template]`. Homebrew can list several installed versions. If the active launcher lacks this option, run `brew update` and `brew upgrade accesslint/tap/voiceover-vm`. If the upgrade fails, report that error and preserve all VMs.

## Choose the existing VM first

Run `tart list --source local` and look for the exact name `accesslint-voiceover-local`. A stopped VM counts as existing. Ignore timestamped backups. If Tart cannot list VMs, resolve that error before provisioning anything.

- **Working VM exists.** Run `voiceover-vm doctor` directly. It starts or reuses the working VM and checks the worker and permissions. Skip template setup even if the template or its readiness files are missing. If doctor fails, report the specific error and address it in the existing VM. Never create a template, reset the VM or replace it to recover from an error.
- **Only a prepared template exists.** Run `voiceover-vm doctor` to create the first working copy. If doctor reports that the template is incomplete, resume first-time setup.
- **No working VM or prepared template exists.** Follow first-time setup below. If the user wants to keep a single existing VM, stop and explain any discrepancy in the inventory before creating one.

Use `voiceover-vm setup --template` only when the user explicitly asks for a separate template. A failed page open, redirect, missing permission or busy desktop is never a reason to create one.

## First-time setup

Explain that initial setup downloads a macOS image and keeps a private template and working copy. Keep personal files, accounts and credentials out of the template because every clone copies the guest account.

Explain the approvals below. Run `voiceover-vm setup` in an interactive terminal with a TTY. Allow time for the download and up to five minutes for approvals. If no TTY is available, ask the user to run that command in Terminal on their Mac. Noninteractive setup only checks existing grants. On timeout, check the inventory again before resuming. When setup completes, run `voiceover-vm doctor`.

## Guest permissions

Use the guest named in the prompt. Existing installations use `accesslint-voiceover-local`. Initial template setup uses `accesslint-voiceover-template`. The default guest username and password are both `admin`. Never request a password in chat or use the Mac’s password in a guest.

1. Allow **AccessLint VoiceOver Observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**.
2. Grant the observer **Accessibility** access, called **Device Control and Data Access** on macOS 27.2.
3. Grant the observer **Screen & System Audio Recording** access for the live preview.
4. If prompted, enable **General → Allow VoiceOver to be controlled with AppleScript** in VoiceOver Utility.

If Safari is already open, ask the user to quit Safari with Command-Q in the working VM, then retry doctor. Never remove desktop locks or reset a VM to bypass an error. After verified cleanup, `voiceover-vm stop` prevents Safari from reopening at the next login.

## Continue the requested task

If the local tools are unavailable after setup, reconnect the plugin or start a new local chat. For startup timeouts, run `voiceover-vm start` first. Report VM readiness separately from Safari speech. If the user requested a page test, continue with the [VoiceOver skill](../voiceover/SKILL.md) and the exact requested URL. Only report speech and cleanup you actually observed.
