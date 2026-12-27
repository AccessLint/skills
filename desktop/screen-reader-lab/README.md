# Screen Reader Lab for desktop

Test websites in Safari with VoiceOver in a local macOS virtual machine. Use an Apple silicon Mac running macOS 26 or later. This ZIP includes a private copy of Tart 2.43.0, the template recipe and the guest tools. You can run local tests without a separate Tart installation or an AccessLint account.

## Local setup

Ask “Set up the local Screen Reader Lab plugin on this Mac and check the VoiceOver cursor.” You can also run these commands one at a time from the installed plugin directory in Terminal.

```sh
./scripts/screen-reader-lab local setup
./scripts/screen-reader-lab local doctor
```

Setup reuses the unpaired `lab-local` VM or creates it from `screen-reader-lab-local-template`. If both are missing, setup automatically builds the template with the bundled guest ZIP. The first build downloads about 27 GB of macOS Tahoe and creates a 50 GB virtual disk.

The launcher disables clipboard sharing and audio passthrough when starting the VM. Follow the prompts **inside the virtual Mac** to allow the observer to control VoiceOver, use Accessibility and read the cursor through AppleScript. The [setup skill](skills/setup/SKILL.md) walks you through these approvals. Never enter your host Mac’s password in the guest.

On a blank desktop, setup and `local doctor` select VoiceOver Utility in Finder so VoiceOver has an item to read. The doctor command should print “The observer can read the VoiceOver cursor.” It requests no permissions. Reconnect the plugin once the VM is running if your assistant cannot see the tools.

## Run a test

> Use the local Screen Reader Lab plugin to open https://example.com/ with VoiceOver. Read the current item, move forward once and confirm cleanup.

Let the worker open Safari and keep the test window in front inside the VM. Use synthetic test data. The website receives browser requests. Chat can receive the URL, page text, speech and anything you type. [Privacy policy](https://www.accesslint.com/privacy/#screen-reader-lab)

**Only Watch live requests Screen Recording.** Text commands work without it. If prompted, grant the observer access under **Privacy & Security → Screen & System Audio Recording** inside the VM. Bring Safari back to the front and choose **Watch live** again. If the session ended, verify cleanup before opening another one. **Stop preview** ends sharing and leaves the session open.

For a development server on your Mac, enable Remote Login in the guest and run `./scripts/screen-reader-lab local forward 3000` in another host Terminal. Substitute your server’s port. Verify the guest’s SSH host key and use `http://127.0.0.1:3000/` in the VM. Press Ctrl-C after cleanup to stop forwarding.

## Later sessions

After verified session cleanup, run `./scripts/screen-reader-lab local stop`. Use `./scripts/screen-reader-lab local start` before the next session. The VM, template and guest permissions persist on disk. Updating the plugin leaves existing VMs in place. To rebuild with new guest tools, stop and rename the old clone and template before running setup again.

## Licensing

AccessLint’s code is MIT licensed. See [the Tart license](licenses/Tart.txt) for the bundled copy of Tart. The guest archive in `guest/` contains the license and third-party notices under `licenses/`.
