# Screen Reader Lab for desktop

Test a website in Safari with VoiceOver inside a dedicated macOS virtual machine. Use a local chat on an Apple silicon Mac running macOS 26 or later. The plugin includes the server, JavaScript runtime, CLI and worker.

Install the [local plugin from the AccessLint marketplace](https://github.com/AccessLint/skills/tree/main/plugins/screen-reader-lab#install-from-the-accesslint-marketplace) or follow the [hosted setup guide](https://www.accesslint.com/help/test-with-voiceover/) to use a paired Mac through AccessLint.

## First use

Ask “Set up Screen Reader Lab on this Mac and check the VoiceOver cursor.” The [setup skill](skills/setup/SKILL.md) guides you through the guest permissions. Setup requires an interactive terminal. Creating a new VM downloads about 27 GB for macOS Tahoe. The working VM, permissions and guest data persist after a session closes.

For manual setup, run these commands one at a time from the installed plugin directory.

```sh
./scripts/screen-reader-lab local setup
./scripts/screen-reader-lab local doctor
```

For optional live preview, run `./scripts/screen-reader-lab local setup --preview` and grant Screen Recording inside the guest. Never enter your Mac’s password in the VM. Keep personal data out of it.

## Run a test

Ask “Open my test page with VoiceOver, read the heading, move forward once and confirm cleanup.” Supply a reachable HTTP or HTTPS URL. Use synthetic test data. The site receives browser requests. Chat can receive the URL, page text, speech and text you type. The optional preview displays the guest test window. [Privacy policy](https://www.accesslint.com/privacy/#screen-reader-lab)

For a host development server, run `./scripts/screen-reader-lab local forward 3000` in another terminal and use `http://127.0.0.1:3000/` in the guest. Substitute the desired port. Stop forwarding with Ctrl-C.

## Upgrades and recovery

Wait for verified session cleanup. Run `./scripts/screen-reader-lab local setup` from the updated package to install its matching worker in the managed `accesslint-voiceover-local` VM. Complete any new permission prompts inside the guest, then reconnect. To resume an interrupted setup, repeat the same command.

Run `./scripts/screen-reader-lab local stop` after cleanup to shut down the VM. Removing the plugin leaves the VM and guest files on disk.

## Licensing

The [MIT license](licenses/AccessLint.txt) applies to AccessLint’s own Screen Reader Lab code. OpenAI provides the bundled Tart 2.43.0 app under [FSL-1.1-ALv2](licenses/Tart.txt). Other bundled components retain their own licenses. See the [third-party notices](licenses/).
