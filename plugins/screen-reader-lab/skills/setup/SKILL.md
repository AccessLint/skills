---
name: setup
description: Set up or troubleshoot Screen Reader Lab. Verify the local VoiceOver VM or help pair a Mac with AccessLint for hosted MCP testing in ChatGPT, Claude or Codex.
metadata:
  internal: true
---

Use the local instructions for this plugin. Use the hosted instructions when the user requests **Screen Reader Lab by AccessLint**, hosted MCP, a paired Mac or Screen Reader Lab for Mac. Each uses its own VM. Never switch connections to resolve a failure.

The host must be an Apple silicon Mac running macOS 26 or later. Explain that creating a VM downloads about 27 GB of macOS Tahoe and leaves the VM on disk. Wait for verified session cleanup before updating.

## Connect a Mac through AccessLint

Use the Mac app for hosted setup and **Check for Updates…** for upgrades. Skip local VM commands. If the hosted connector offers `voiceover_workers_list`, call it with `{}` to check existing pairings first. For an availability check, report the Macs and their status without opening a page. If only `voiceover_setup` is available, call it with `{}` for instructions. For an existing pairing, skip to step 4.

1. For a new pairing, guide the user to the app ZIP under **Assets** in [Screen Reader Lab for Mac](https://github.com/AccessLint/screen-reader-lab-mac/releases/latest). Open the app, choose **Download** and complete the [guest approvals](#guest-approvals), including Screen Recording.
2. Choose **Connect to AccessLint**, copy the code and choose **Open AccessLint**. Have the user enter the code only in AccessLint within ten minutes. Keep it out of chat. Choose a workspace, name the Mac and approve the requested websites, one per line. A full URL matches literally, including the trailing slash. A bare host such as `example.com` covers HTTPS on port 443 for that host alone.
3. After **Connected to AccessLint**, keep the Mac awake and the virtual Mac signed in. For **Waiting for DNS**, the Mac is paired. Wait a few minutes and choose **Check Again**.
4. Connect the assistant with OAuth using the same AccessLint account and workspace. API keys cannot run VoiceOver sessions. For a new ChatGPT plugin or Claude connector, follow [assistant setup](https://app.accesslint.com/settings/voiceover_workers/chat) and use the name **Screen Reader Lab by AccessLint**. For Codex, use `codex mcp add accesslint --url https://mcp.accesslint.com/mcp`, then `codex mcp login accesslint` if sign-in did not start.
5. Reconnect or start a new chat and check `voiceover_workers_list` for the named Mac and its availability. If it is missing, check the workspace in [Mac settings](https://app.accesslint.com/settings/voiceover_workers). If it is offline, make sure the Mac is awake and the virtual Mac is signed in.

## Set up or update the local plugin

Work in a local chat on the Mac. Check `uname -sm` for `Darwin arm64`. Resolve the [Screen Reader Lab CLI](../../scripts/screen-reader-lab) relative to this skill. Run commands from the plugin root. Quote the absolute launcher path in Terminal instructions. This launcher supports only `local`. Never install a separate CLI or enroll this VM with AccessLint.

Explain that setup requests Screen Recording access for live preview by default without capturing any frames. Run `./scripts/screen-reader-lab local setup`. If the user wants to skip Screen Recording, add `--no-preview` on each run. This leaves any existing approval in place.

Setup creates or reuses `accesslint-voiceover-local`, installs the matching worker, enables Safari WebDriver and verifies the VoiceOver cursor. On a new VM, it turns off automatic webpage reading and tries to configure guest permissions even with closed stdin. If setup reports missing access, repeat the same command in an interactive terminal. If no TTY is available, give the user the quoted command for Terminal.

Allow up to five minutes for [guest approvals](#guest-approvals). If setup times out, resume with the same command. If setup asks to quit Safari, use Command-Q inside the guest. For other failures, report the specific error. Use `./scripts/screen-reader-lab local doctor` to check the worker and cursor without requesting permissions. Never replace a VM, remove desktop locks or run reset to bypass a failure.

After an update or if the tools are unavailable, reconnect the plugin or start a new local chat. For VM startup timeouts, run `./scripts/screen-reader-lab local start` first.

## Guest approvals

Guide the user through only the permissions setup requests **inside the virtual Mac**. The default guest username and password are both `admin`. Never request a password in chat, enter the host password in the guest or change host permissions.

1. Allow **Screen Reader Lab observer** to control VoiceOver under **System Settings → Privacy & Security → Automation**. Older versions list it as **AccessLint VoiceOver Observer**.
2. In **Privacy & Security → Accessibility**, turn on the observer. If prompted, allow **Device Control and Data Access**.
3. If VoiceOver Utility opens, enable **General → Allow VoiceOver to be controlled with AppleScript**.
4. Grant **Screen & System Audio Recording** to the observer unless the local user chose `--no-preview`.

## Continue the requested task

If the user requested a page test, continue with the [VoiceOver skill](../voiceover/SKILL.md) on the same connection. Only report checks you performed. An online Mac alone does not establish what VoiceOver announces.
