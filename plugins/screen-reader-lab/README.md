# Screen Reader Lab

Check what VoiceOver announces as you navigate a website in Safari. Safari and VoiceOver run in a dedicated virtual machine on an Apple silicon Mac running macOS 26 or later. The initial macOS Tahoe download is about 27 GB.

Choose [hosted MCP](#use-a-paired-mac-through-accesslint) to use a paired Mac from ChatGPT, Claude or Codex. Choose the [local plugin](#install-from-the-accesslint-marketplace) to test directly on your Mac with Codex or Claude Code, including development servers. Each option sets up its own VM. You only need one.

Chat can receive URLs, page text, speech and anything you type. Use synthetic test data. Keep passwords and other secrets out of URLs and forms. Activating a control can navigate or submit a form.

## Use a paired Mac through AccessLint

1. Download the app ZIP under **Assets** in the [latest Screen Reader Lab for Mac release](https://github.com/AccessLint/screen-reader-lab-mac/releases/latest). Unzip it, open the app and choose **Download**. Grant permissions inside the virtual Mac, including Screen Recording.
2. Choose **Connect to AccessLint**, copy the code and choose **Open AccessLint**. Enter the code in AccessLint within ten minutes. Keep it out of chat. Choose a workspace and name the Mac.
3. Under **Approved websites**, enter one address per line and choose **Approve**. To try the heading test below, include `https://www.accesslint.com/help/test-with-voiceover/` with its trailing slash. A full URL approves just that page. A bare host such as `example.com` approves all HTTPS pages on that host on port 443. Add subdomains separately.
4. When you see **Connected to AccessLint**, choose **Set Up ChatGPT or Claude** or **Done**. You can also [set up chat on another computer](https://app.accesslint.com/settings/voiceover_workers/chat). Keep the Mac awake and the virtual Mac signed in.

Name the ChatGPT plugin or Claude connector **Screen Reader Lab by AccessLint**. Use OAuth with `https://mcp.accesslint.com/mcp` and the same AccessLint account and workspace. For Codex, run the following command and sign in.

```sh
codex mcp add accesslint --url https://mcp.accesslint.com/mcp
```

If Codex doesn’t start sign-in, run `codex mcp login accesslint`.

Start a new chat. In ChatGPT, type `@` and select **Screen Reader Lab by AccessLint** or the name you chose during setup. In your prompts, you can use either **Screen Reader Lab** or **AccessLint**.

> Use AccessLint to list my paired VoiceOver Macs and their availability. Do not start a session.

Once your Mac is online, try the approved page. If you paired several Macs, you can name one in the prompt.

> Use Screen Reader Lab to open `https://www.accesslint.com/help/test-with-voiceover/` in Safari on my paired Mac. Use the VoiceOver rotor to list the first three headings in order. Close the session and confirm cleanup.

If only setup is available, check the workspace in [Mac settings](https://app.accesslint.com/settings/voiceover_workers) and reconnect your assistant. For a blocked page, check the exact URL against **Approved websites**. See the [VoiceOver testing guide](https://www.accesslint.com/help/test-with-voiceover/) for client setup and troubleshooting.

## Install from the AccessLint marketplace

The local plugin includes the setup and VoiceOver skills. It works without Xcode, an AccessLint account or a tunnel.

**Codex**

```sh
codex plugin marketplace add AccessLint/skills
codex plugin add screen-reader-lab@accesslint
```

**Claude Code**

```sh
claude plugin marketplace add AccessLint/skills
claude plugin install screen-reader-lab-local@accesslint
```

If you already added the marketplace, refresh it before installation with `codex plugin marketplace upgrade accesslint` or `claude plugin marketplace update accesslint`.

If you installed the local plugin as `screen-reader-lab@accesslint`, refresh the marketplace and run `claude plugin list`. Claude Code can migrate the old name. If `screen-reader-lab-local@accesslint` is missing, run the install command above. Confirm the local name before adding the hosted plugin. The Codex plugin name stays the same.

The first launch downloads the 64 MB runtime and verifies its SHA-256. This can happen when your client discovers the MCP tools or when you run setup. Codex and Claude Code share the verified runtime under `~/Library/Application Support/AccessLint/ScreenReaderLab/runtimes/`. Tool discovery leaves the VM alone.

## Guided setup

Choose the [setup skill](skills/setup/SKILL.md) after installation or ask in a new local chat.

> Set up Screen Reader Lab on this Mac and check the VoiceOver cursor.

By default, setup requests Screen Recording access for live preview without capturing any frames. Add `--no-preview` to skip that permission on each run. This leaves any previous approval in place.

For manual setup, run `./scripts/screen-reader-lab local setup` in Terminal from the installed plugin directory. The setup skill can give you the full path. Setup installs the matching worker in `accesslint-voiceover-local`, verifies the VoiceOver cursor and leaves the VM running.

On a new VM, setup tries to configure VoiceOver and grant the observer access automatically. Complete any remaining [guest approvals](https://github.com/AccessLint/screen-reader-lab/blob/main/packages/screen-reader-lab-runtime/README.md#grant-permissions-in-the-vm) inside the VM when prompted. Never enter your Mac’s password in the guest.

Repeat setup to resume after an interruption. If the MCP tools were unavailable during setup, reconnect the plugin or start a new chat once setup finishes.

## Updates

Close any active session and wait for verified cleanup. For a paired Mac, open Screen Reader Lab for Mac and choose **Check for Updates…**. Follow the app’s prompts.

For the local plugin, run `./scripts/screen-reader-lab local setup` from the updated plugin directory to install the matching worker in the managed VM. Complete any new permission prompts in the guest, then reconnect Screen Reader Lab. Run `./scripts/screen-reader-lab local doctor` to check the worker and cursor.

## Test a page

> Use Screen Reader Lab to open https://example.com/ in Safari. Read the current item, move forward once and report the cursor text and any announcement separately. Close the session and confirm cleanup.

The local plugin runs `./scripts/screen-reader-lab local mcp` over stdio. Give the [VoiceOver skill](skills/voiceover/SKILL.md) an HTTP or HTTPS URL the guest can reach. Let the worker open Safari and keep its window in front inside the VM. The worker tracks the window by ID and preserves the page title. If your client shows **Watch live**, **Stop preview** ends screen sharing and leaves the session open.

When the session reports the `navigate` capability, you can ask to open another page on the same site in the current tab. Wait for verified cleanup before starting another session.

When the session lists the `rotor` capability, try the following request.

> On the test page, open the VoiceOver rotor, find Headings and jump to the second heading. Read the destination and confirm cleanup.

When the session reports the `act` capability, you can also test controls and text entry.

> On the test form, use VoiceOver to activate the Name field, enter “Ada” and read it back. Leave the form unsubmitted and confirm cleanup.

VoiceOver activates the web item under its cursor. Safari types into the focused field. The local worker can follow links within the starting site in the original tab.

If your client times out during VM startup, run `./scripts/screen-reader-lab local start` and reconnect. Run `./scripts/screen-reader-lab local stop` after cleanup to shut down the working VM. Removing the plugin leaves the runtime, VM and guest data on disk.

## Test a local development server

Run `./scripts/screen-reader-lab local forward 3000` in a separate terminal from the plugin directory, substituting your port. Leave it running and ask the agent to test `http://127.0.0.1:3000/`. Press Ctrl-C after cleanup to stop forwarding.

## Licensing

The MIT license applies to AccessLint’s own Screen Reader Lab code. Bundled tools retain their own licenses. See the `licenses/` directory in the desktop ZIP for third-party notices.
