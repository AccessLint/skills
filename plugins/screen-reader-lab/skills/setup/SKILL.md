---
name: setup
description: Set up the local Screen Reader Lab plugin on this Mac and verify the VoiceOver cursor in its unpaired VM.
metadata:
  internal: true
---

Use [local setup](#local-setup) by default, including when the user supplies a public HTTPS URL, says “on this Mac” or rules out a cloud Mac. Setup runs through the plugin launcher even before the local MCP tools are available.

Local testing needs no AccessLint workspace, pairing code or approved website. Never call `voiceover_setup` or `voiceover_workers_list` for local setup. Those tools belong to the hosted connector. If only hosted tools are visible, continue local setup and reconnect `screen-reader-lab-local`.

Only use the [hosted guide](references/hosted.md) for an explicit request to use hosted MCP, GitHub Actions or a Mac paired through AccessLint. Never switch connections to resolve a failure.

## Local setup

Work in a local chat on the Mac. Check `uname -sm` for `Darwin arm64` and confirm macOS 26 or later. Resolve the [Screen Reader Lab CLI](../../scripts/screen-reader-lab) relative to this skill. Run commands from the plugin root. Quote the absolute launcher path in Terminal instructions. This launcher supports only `local`. Never install a separate CLI or enroll this VM with AccessLint.

Use the plugin’s private copy of Tart. Skip system Tart checks and installation. On first use, the marketplace launcher downloads and verifies Tart 2.43.0. When it needs to build a template, it downloads and verifies the template files and signed guest tools. The desktop ZIP includes all three.

1. Explain that setup reuses the unpaired `lab-local` VM or creates it from `screen-reader-lab-local-template`. If both are missing, setup builds the template automatically with `--local`. The first build downloads about 27 GB of macOS Tahoe and creates a 50 GB virtual disk.
2. From the installed plugin root, run `./scripts/screen-reader-lab local setup`. The launcher disables clipboard sharing and audio passthrough at startup and runs `screen-reader-lab authorize` inside the guest.
3. Guide the user through [guest approvals](#guest-approvals) during the build and setup. Allow up to five minutes for approvals. If VoiceOver has nothing to read on a blank desktop during the build, ask the user to open a Finder window inside the guest. For an interrupted clone setup, repeat the command.
4. Run `./scripts/screen-reader-lab local doctor` to check the worker and VoiceOver cursor without requesting permissions. On a blank desktop, the launcher selects VoiceOver Utility in Finder inside the guest. Look for “The observer can read the VoiceOver cursor.”
5. Keep the VM running and signed in. For a stopped clone, run `./scripts/screen-reader-lab local start`. Both clients use `./scripts/screen-reader-lab local mcp` to connect to the running guest. If the tools are unavailable, reconnect the plugin or start a new local chat. After verified cleanup, use `./scripts/screen-reader-lab local stop` to shut down the clone.

Report the specific error on failure. Never run `local reset`, replace a VM or remove desktop locks to bypass a failure.

### Guest approvals

Guide the user through only the permissions setup requests **inside the virtual Mac**. The default guest username and password are both `admin`. Never request a password in chat, enter the host password in the guest or change host permissions.

1. Allow **Screen Reader Lab observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**.
2. In **Privacy & Security → Accessibility**, turn on the observer. If prompted, allow **Device Control and Data Access**.
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.

Leave **Watch live** to the user. Only selecting it requests Screen Recording. The user can deny or revoke access and continue with text commands.

## Continue the requested task

If the user requested a page test, continue with the [VoiceOver skill](../voiceover/SKILL.md) on the same connection. Only report checks you performed. If the local server is still unavailable, report the local error and stop.
