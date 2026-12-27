# Assemble the desktop ZIP

Use Python 3.9 or newer with PyYAML 6. Get `screen-reader-lab-guest-darwin-arm64.zip` and its matching `.zip.sha256` from the same [guest tools release](https://github.com/AccessLint/screen-reader-lab/releases?q=screen-reader-lab-guest). Use a checkout of [Screen Reader Lab](https://github.com/AccessLint/screen-reader-lab) at the commit identified by the guest release. The builder reads the local Tart recipe from that checkout. Building the plugin does not start a VM.

## Build

On a Mac, set `RUNTIME_REPO` to the checkout path and `GUEST_SHA256` to the expected SHA-256 from the release. Put the guest ZIP and checksum together in the checkout’s `tmp/guest/` directory. From the skills repository root, download the Tart archive pinned in [runtime.json](../../plugins/screen-reader-lab/host/runtime.json). Skip the download if you already have the matching archive.

```sh
guest="$RUNTIME_REPO/tmp/guest/screen-reader-lab-guest-darwin-arm64.zip"
tart_version=$(plutil -extract tart.version raw -o - plugins/screen-reader-lab/host/runtime.json)
tart_archive="$RUNTIME_REPO/tmp/guest/tart-$tart_version.tar.gz"
curl -q --proto '=https' --proto-redir '=https' -fsSL "https://github.com/openai/tart/releases/download/$tart_version/tart.tar.gz" -o "$tart_archive"
version=$(python3 -c 'import json; print(json.load(open("plugins/screen-reader-lab/plugin.json"))["version"])')
output="$RUNTIME_REPO/tmp/desktop/screen-reader-lab-$version.zip"
python3 desktop/screen-reader-lab/build.py "$guest" "$output" --runtime-repo "$RUNTIME_REPO" --sha256 "$GUEST_SHA256" --tart-archive "$tart_archive"
```

For a local build, [build the guest tools from source](https://github.com/AccessLint/screen-reader-lab/blob/main/packages/screen-reader-lab-runtime/README.md#build-the-guest-tools) and add `--development` to the Python command. Development builds allow local changes and development guest tools. The checkout commit and all checksums must still match. Release builds require clean sources and a release guest ZIP.

The builder verifies the Tart archive checksum, app version and code signature. It includes `runtime/tart.app` and `licenses/Tart.txt` alongside the marketplace launcher, manifest, MCP configuration, icon and skills. It preserves the guest ZIP and checksum under `guest/` and includes only the local recipe under `tart/` and `deploy/`. The launcher calls `tart/build.sh --local` when a template is needed. The automatic privacy grant script is excluded.

The marketplace launcher uses the same Tart pin. Its separate `template` pin selects a published desktop ZIP by version and SHA-256. It extracts only the guest archive, checksum and local recipe from that ZIP. When changing guest tools, verify the published ZIP before updating the template pin.

## Verify

```sh
python3 -B -m unittest discover -s test -p 'test_screen_reader_lab_desktop.py'
node --test test/screen-reader-lab.test.mjs
(cd "$(dirname "$output")" && shasum -a 256 -c "$(basename "$output").sha256")
```

The builder checks archive paths, file contents, executable permissions and the 100 MB ZIP size limit. It records the source revisions and file hashes in `release.json` and writes a checksum beside the finished ZIP.

Before distributing a release, test the exact bundle on an Apple silicon Mac without Tart on the system path. Follow the [desktop guide](README.md) on a fresh VM and an existing `lab-local` clone. Verify startup with clipboard sharing and audio passthrough disabled, the interactive guest approvals, text commands without Screen Recording, optional **Watch live** and verified cleanup. Use `examples/voiceover.html` from a temporary local development server to test navigation, the checkbox and synthetic text entry.
