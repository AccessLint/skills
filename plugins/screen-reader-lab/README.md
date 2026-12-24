# Screen Reader Lab

Check what VoiceOver announces as you navigate a website in Safari. The [local plugin](#install-from-the-accesslint-marketplace) runs on your Mac for both public websites and development servers. To use a temporary Mac instead, [set up GitHub Actions](#use-github-actions).

Chat can receive URLs, page text, speech and anything you type. Use synthetic test data. Keep passwords and other secrets out of URLs and forms. Activating a control can navigate or submit a form.

## Use GitHub Actions

You can run tests from any computer. Each confirmed launch starts a temporary Mac in a selected GitHub repository and uses the repository owner’s GitHub Actions minutes. Charges may apply.

1. [Connect ChatGPT, Claude or Codex](https://www.accesslint.com/help/test-with-voiceover/#connect-your-assistant) to **Screen Reader Lab by AccessLint** with OAuth at `https://mcp.accesslint.com/mcp`. Sign in to the repository owner’s AccessLint workspace. In Claude Code, you can use the [hosted plugin](https://github.com/AccessLint/screen-reader-lab/tree/main/plugins/screen-reader-lab).
2. Ask “Set up Screen Reader Lab for OWNER/REPO.” Replace `OWNER/REPO` with your GitHub repository. Follow the [GitHub Actions guide](https://www.accesslint.com/help/test-with-voiceover/#github-actions) if you need to connect GitHub or add the workflow. Review any workflow changes before merging, then check setup again.
3. [Approve the public HTTPS page](https://app.accesslint.com/settings/voiceover_workers) in that workspace. A full URL matches just that page, including its trailing slash. A bare host such as `example.com` covers HTTPS on that host alone. Approve redirect destinations too.
4. Ask for a test. Check the exact destination and repository before confirming one launch.

> Use Screen Reader Lab on a temporary Mac in OWNER/REPO. Open https://www.accesslint.com/help/test-with-voiceover/ in Safari. Use the VoiceOver rotor to list the first three headings in order. Close the session and confirm cleanup.

For Codex, add the hosted connection in Terminal and sign in.

```sh
codex mcp add accesslint --url https://mcp.accesslint.com/mcp
```

If sign-in doesn’t start, run `codex mcp login accesslint`. Start a new chat to check the connection.

> Check Screen Reader Lab setup for OWNER/REPO. Do not start a session.

## Install from the AccessLint marketplace

On an Apple silicon Mac running macOS 26 or later, [install Tart](https://tart.run/quick-start/) and make sure your assistant can find `tart` on its `PATH`. The local plugin includes setup and VoiceOver skills. You can test without an AccessLint account.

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

## Local setup

You can start with no VM. After [installing the plugin](#install-from-the-accesslint-marketplace), choose the [setup skill](skills/setup/SKILL.md#local-setup) in a local chat or ask your assistant.

> Set up the local Screen Reader Lab plugin on this Mac and check the VoiceOver cursor.

If your assistant asks for a pairing code, workspace or approved website, it has selected the hosted connection. Choose the local plugin’s `screen-reader-lab-local` server and repeat the request. Local setup works before the server is connected.

For a marketplace install, build the local template once. The desktop ZIP includes the guest tools and builds the template automatically, so you can [start setup](#start-the-vm) directly.

### Build the local template

Follow the [Tart recipe](https://github.com/AccessLint/screen-reader-lab/blob/f1b4ae5fa11c960be6d13183adb66cd86bee6269/packages/screen-reader-lab-runtime/tart/README.md) at the matching commit. Download `screen-reader-lab-guest-darwin-arm64.zip` and its `.zip.sha256` file from the [signed guest release](https://github.com/AccessLint/screen-reader-lab/releases/tag/screen-reader-lab-guest-f1b4ae5fa11c960be6d13183adb66cd86bee6269). Use the matching release checkout on the host Mac.

```sh
git clone --depth 1 --branch screen-reader-lab-guest-f1b4ae5fa11c960be6d13183adb66cd86bee6269 https://github.com/AccessLint/screen-reader-lab.git
cd screen-reader-lab
mkdir -p tmp/guest
```

Put both downloaded files in `tmp/guest/` and run the build from the repository root. The first build downloads about 27 GB of macOS Tahoe and creates a 50 GB virtual disk.

```sh
bash packages/screen-reader-lab-runtime/tart/build.sh --local tmp/guest/screen-reader-lab-guest-darwin-arm64.zip
```

Follow the [guest prompts](skills/setup/SKILL.md#guest-approvals) inside the VM for Automation, Accessibility and VoiceOver AppleScript control. Keep `screen-reader-lab-local-template` unpaired. Only **Watch live** requests Screen Recording.

### Start the VM

Run these commands from the installed plugin directory on your Mac. The setup skill can give you the full path.

```sh
./scripts/screen-reader-lab local setup
./scripts/screen-reader-lab local doctor
```

On first use, setup creates `lab-local` from the template. It starts the VM with clipboard sharing and audio passthrough disabled and runs `screen-reader-lab authorize` inside it. Complete any remaining approvals in the guest. On a blank desktop, open a Finder window so VoiceOver has an item to read. The doctor command should print “The observer can read the VoiceOver cursor.” It requests no permissions.

Keep `lab-local` running, signed in and unpaired. For later sessions, run `./scripts/screen-reader-lab local start` first. If the tools are unavailable, reconnect the plugin or start a new local chat once the VM is ready.

## Test a page locally

> Use the local Screen Reader Lab plugin to open https://example.com/ in Safari. Read the current item, move forward once and report the cursor text and any announcement separately. Close the session and confirm cleanup.

Both clients run `./scripts/screen-reader-lab local mcp`, which connects to the running guest with `tart exec -i lab-local /usr/local/bin/screen-reader-lab stdio`. Give the [VoiceOver skill](skills/voiceover/SKILL.md) an HTTP or HTTPS URL the guest can reach. Keep Safari in the foreground inside the VM. Wait for verified cleanup before starting another session.

Only **Watch live** requests Screen Recording. For preview, allow **Screen Reader Lab observer** in **Privacy & Security → Screen & System Audio Recording** inside the VM. Bring Safari back to the front and choose **Watch live** again. If a prompt ended the session, verify cleanup and open a new session first. **Stop preview** ends screen sharing and leaves the session open. You can deny or revoke access and still use text commands.

When the session lists the `navigate` capability, you can ask to visit another page on the same site in the same tab.

When the session lists the `rotor` capability, try the following request.

> On the test page, open the VoiceOver rotor, find Headings and jump to the second heading. Read the destination and confirm cleanup.

When the session reports the `act` capability, you can also test controls and text entry.

> On the test form, use VoiceOver to activate the Name field, enter “Ada” and read it back. Leave the form unsubmitted and confirm cleanup.

VoiceOver activates the web item under its cursor. Safari types into the focused field. The local worker can follow links within the starting site in the original tab.

After verified cleanup, run `./scripts/screen-reader-lab local stop` to shut down the VM. Removing the plugin leaves the template, VM and guest data on disk.

## Test a local development server

Enable **Remote Login** inside the guest. From the plugin directory on the host, run `./scripts/screen-reader-lab local forward 3000` in a separate Terminal, substituting your port. Verify the guest’s SSH host key on the first connection. Enter any guest password only in Terminal. Leave forwarding active and ask the assistant to test `http://127.0.0.1:3000/`. Press Ctrl-C after cleanup to stop forwarding.

## Pair a Tart VM with AccessLint

To use your own Mac through the hosted connector, follow the [Tart recipe](https://github.com/AccessLint/screen-reader-lab/blob/main/packages/screen-reader-lab-runtime/tart/README.md) on an Apple silicon Mac. Install Tart and build a clean `screen-reader-lab-template` with the guest tools. Keep the template unpaired so future clones start without credentials.

**On the host Mac**, clone the template once and start the VM.

```sh
tart clone screen-reader-lab-template lab
tart run --no-clipboard --no-audio lab
```

In [AccessLint settings](https://app.accesslint.com/settings/voiceover_workers), select the same workspace as your assistant and save **Approved websites**.

**Inside the `lab` VM**, open Terminal and run `screen-reader-lab connect`. Enter the eight-character code only in AccessLint under **Connect a Mac** and approve the Mac. Leave this Terminal open while the worker runs in the foreground. In a second guest Terminal, run `screen-reader-lab doctor` to verify the connection.

Keep the host awake and guest signed in. Name your paired Mac when requesting a test. Once all sessions have closed and cleanup is verified, press Ctrl-C in the guest Terminal running `connect`, then run `tart stop lab` on the host.

## Licensing

AccessLint’s Screen Reader Lab code is MIT licensed. Bundled tools retain their own licenses. See the `licenses/` directory in the guest ZIP for third-party notices.
