# Assemble the desktop ZIP

Use Python 3.9 or newer with PyYAML 6 and the matching [standalone runtime](https://github.com/AccessLint/screenreaders/blob/main/packages/voiceover-mcp/DESKTOP.md). Use the approved runtime artifact’s SHA-256 from the release workflow. This command expects both repositories next to each other and the runtime ZIP under `../screenreaders/tmp/desktop`. Run it from the skills repository root.

```sh
runtime=../screenreaders/tmp/desktop/screen-reader-lab-runtime-darwin-arm64.zip
version=$(node -p 'require("./plugins/screen-reader-lab/plugin.json").version')
output=../screenreaders/tmp/desktop/screen-reader-lab-$version.zip
python3 desktop/screen-reader-lab/build.py "$runtime" "$output" --sha256 "$RUNTIME_SHA256"
node ../screenreaders/packages/voiceover-mcp/scripts/check-desktop.mjs "$output"
```

Set `RUNTIME_SHA256` to the expected 64-character digest. Use `--development` on the Python command when testing a local change or a development observer. The builder records this in `release.json`. It leaves the marketplace plugin untouched.

The ZIP uses the marketplace plugin’s version, OpenAI manifest, MCP configuration, icon and skills. Both launchers come from the standalone runtime so the ZIP runs without fetching another package. The builder checks that `scripts/vm-cli.sh` and `scripts/voiceover-mcp` match the marketplace copies byte for byte. Their source is `packages/voiceover-mcp/deploy/desktop` in screenreaders.

To roll out a new runtime, publish the tested ZIP under a new version. Update `plugins/screen-reader-lab/scripts/voiceover-vm` with that version and the SHA-256 of the finished ZIP. Bump the plugin version in both plugin manifests and the Claude marketplace listing so clients pick up the new pin.

Test the exact ZIP on a clean Apple silicon Mac and with a previously approved VM. Confirm setup and upgrade, read the sample page from a temporary loopback web server, check the rotor, checkbox, synthetic text, optional preview and cleanup. Confirm that the OpenAI organization is approved for local MCP and that redistribution and listing requirements are satisfied separately before submitting.
