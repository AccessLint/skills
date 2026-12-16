# Assemble the desktop ZIP

Use Python 3.9 or newer with PyYAML 6 to assemble the ZIP and Node 24 to check it. Use the matching standalone runtime and its approved SHA-256 from the [Screen Reader Lab Runtime workflow](https://github.com/AccessLint/screen-reader-lab/actions/workflows/screen-reader-lab-runtime.yml). Place the ZIP in `tmp/desktop` in the Screen Reader Lab checkout. Run these commands from the skills repository root. Set `RUNTIME_REPO` if the checkout is somewhere other than `../screen-reader-lab`.

```sh
runtime_repo=${RUNTIME_REPO:-../screen-reader-lab}
runtime="$runtime_repo/tmp/desktop/screen-reader-lab-runtime-darwin-arm64.zip"
version=$(node -p 'require("./plugins/screen-reader-lab/plugin.json").version')
output="$runtime_repo/tmp/desktop/screen-reader-lab-$version.zip"
python3 desktop/screen-reader-lab/build.py "$runtime" "$output" --sha256 "$RUNTIME_SHA256"
node "$runtime_repo/packages/screen-reader-lab-runtime/scripts/check-desktop.ts" "$output"
```

Set `RUNTIME_SHA256` to the expected 64-character digest. Use `--development` on the Python command when testing a local change or a development observer. The builder records this in `release.json`. It leaves the marketplace plugin untouched.

The ZIP uses the marketplace plugin’s version, OpenAI manifest, MCP configuration, icon and skills. The standalone runtime provides `scripts/screen-reader-lab` so the ZIP runs without fetching another package. The builder checks that `scripts/screen-reader-lab` and `scripts/vm-cli.sh` match the marketplace copies byte for byte. Their source is [the runtime’s desktop directory](https://github.com/AccessLint/screen-reader-lab/tree/main/packages/screen-reader-lab-runtime/deploy/desktop).

To roll out a new runtime, publish the tested ZIP under a new version. Update `plugins/screen-reader-lab/host/local.sh` with that version and the SHA-256 of the finished ZIP. Bump the plugin version in both plugin manifests and the Claude marketplace listing so clients pick up the new pin.

Test the exact ZIP on a clean Apple silicon Mac and with a previously approved VM. Confirm setup and upgrade, read the sample page from a temporary loopback web server, check the rotor, checkbox, synthetic text, optional preview and cleanup. Confirm that the OpenAI organization is approved for local MCP and that redistribution and listing requirements are satisfied separately before submitting.
