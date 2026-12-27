# Screen Reader Lab changelog

## [0.7.1 Beta](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.7.1) · December 27, 2026

- The local plugin supplies Tart 2.43.0 again. The marketplace launcher downloads and verifies a private copy on first use. The desktop ZIP includes the signed app and its license.
- Run [local setup](README.md#local-setup) to reuse `lab-local` or create it from the local template. Setup builds a missing template automatically, including for marketplace installs.
- VoiceOver approvals remain interactive inside the VM. Only **Watch live** requests Screen Recording.
- The launcher keeps Tart running after startup. On a blank desktop, setup and `local doctor` select VoiceOver Utility in Finder to give the cursor an item to read.

## [0.7.0 Beta](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.7.0) · December 24, 2026

**Setup creates a separate virtual Mac.** Your 0.6.6 VM and its data stay in place. The Codex plugin keeps the name `screen-reader-lab@accesslint`.

### What changed in Codex

| Feature | 0.6.6 | 0.7.0 |
| --- | --- | --- |
| Tart | Bundled with the runtime downloaded on first launch | Install Tart on the host Mac |
| Local VM | Setup updates the worker in `accesslint-voiceover-local` | Setup clones `lab-local` from an unpaired template |
| Local MCP server | `screen-reader-lab` | `screen-reader-lab-local` |
| VM startup | Opening a session can start the VM | The server connects to an already running VM |
| Screen Recording | Setup requests permission by default | Only **Watch live** requests permission |

### Upgrade from 0.6.6

1. Finish any active test and wait for verified cleanup. Refresh the marketplace with `codex plugin marketplace upgrade accesslint`, then run `codex plugin add screen-reader-lab@accesslint`.
2. Install [Tart](https://tart.run/quick-start/) on your Mac. For a marketplace install, [build `screen-reader-lab-local-template`](https://github.com/AccessLint/skills/blob/screen-reader-lab-v0.7.0/plugins/screen-reader-lab/README.md#build-the-local-template) once with the signed guest ZIP and checksum. The standalone desktop ZIP builds the template during setup. The first build downloads about 27 GB of macOS Tahoe.
3. From the installed plugin directory, run `./scripts/screen-reader-lab local setup`. Complete the VoiceOver approvals inside the new VM.
4. On a blank desktop, open a Finder window inside the VM so VoiceOver has an item to read. Run `./scripts/screen-reader-lab local doctor` on the host to verify the cursor.
5. Update any references to the local MCP server to `screen-reader-lab-local` and reconnect the plugin in Codex. For later sessions, run `./scripts/screen-reader-lab local start` first if the VM is stopped.

Remove `--preview` and `--no-preview` from scripts that call `local setup` or `local reset`. Both commands now reject these flags.

### Testing with VoiceOver

- The launcher disables clipboard sharing and audio passthrough when it starts `lab-local`.
- To [forward a development server](README.md#test-a-local-development-server), enable **Remote Login** in the guest and verify its SSH host key on first use.
- Text commands keep working if you deny or revoke Screen Recording. The session widget reads the latest snapshot without starting or renewing a preview.
- The skills default to local testing even for public HTTPS pages. The [hosted guide](skills/setup/references/hosted.md) covers a separate paired Tart VM and temporary Macs on GitHub Actions. Each Actions launch requires confirmation and uses the repository owner’s minutes.
- If VoiceOver starts on “scroll area,” the smoke test moves inside once and reads again. If the cursor stays there, the report marks page focus as unconfirmed.

[Compare the two releases](https://github.com/AccessLint/skills/compare/screen-reader-lab-v0.6.6...screen-reader-lab-v0.7.0)

## [0.6.6 Beta](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.6.6) · December 22, 2026

- Safari keeps the original page title so VoiceOver can announce it. The worker uses Safari’s window ID to track focus and capture the preview.
- Setup tries to configure permissions automatically on a new VM and waits for a readable VoiceOver cursor. Use `--no-preview` to skip the Screen Recording request in this version.
