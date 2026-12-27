# Screen Reader Lab entry points

For public HTTPS sites, [connect to AccessLint](../plugins/screen-reader-lab/README.md#use-github-actions) and run a test on a GitHub-hosted Mac. The [hosted Claude plugin](https://github.com/AccessLint/screen-reader-lab/tree/main/plugins/screen-reader-lab) and hosted MCP server have their own instructions. Users who need a persistent VM through the hosted connection can [pair a Tart clone named `lab`](../plugins/screen-reader-lab/README.md#pair-a-tart-vm-with-accesslint).

## Local plugin

The [Codex](../.agents/plugins/marketplace.json) and [Claude Code](../.claude-plugin/marketplace.json) marketplaces install the same directory as `screen-reader-lab` and `screen-reader-lab-local`, respectively. Both catalogs also list `voiceover-testing` from the separate `AccessLint/voiceover-agent-skills` repository.

[Codex onboarding](../plugins/screen-reader-lab/plugin.json) names [setup](../plugins/screen-reader-lab/skills/setup/SKILL.md). The [voiceover skill](../plugins/screen-reader-lab/skills/voiceover/SKILL.md) covers connection choice, testing, cleanup and reporting. Install them together with the [local plugin](../plugins/screen-reader-lab/README.md#install-from-the-accesslint-marketplace).

The [Codex](../plugins/screen-reader-lab/mcp.json) and [Claude Code](../plugins/screen-reader-lab/.mcp.json) MCP configurations register `screen-reader-lab-local` so a hosted server named `screen-reader-lab` can coexist with it. The local skills default to this connection for public and private pages. Only an explicit hosted request uses the [hosted guide](../plugins/screen-reader-lab/skills/setup/references/hosted.md). Both clients run the same command.

```sh
./scripts/screen-reader-lab local mcp
```

The [launcher](../plugins/screen-reader-lab/scripts/screen-reader-lab) uses a private copy of Tart 2.43.0. The marketplace plugin downloads and verifies it on first use. The desktop ZIP bundles Tart, the template recipe and the guest tools. Both clients connect to the running `lab-local` VM over stdio with `tart exec -i lab-local /usr/local/bin/screen-reader-lab stdio`. Tool discovery leaves the VM alone.

[Local setup](../plugins/screen-reader-lab/README.md#local-setup) reuses `lab-local` or creates it from `screen-reader-lab-local-template`. If both are missing, the marketplace launcher downloads and verifies the recipe and signed guest tools. Both distributions build the template automatically with `--local`.

The launcher starts the VM with clipboard sharing and audio passthrough disabled and runs `screen-reader-lab authorize` inside it. Only **Watch live** requests Screen Recording. For a server on the host, use [local port forwarding](../plugins/screen-reader-lab/README.md#test-a-local-development-server).

## Skill discovery

The [skills CLI reads plugin manifests](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md#plugin-manifest-discovery). Both Screen Reader Lab skills set [`metadata.internal`](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md#optional-fields) to the YAML boolean `true` to hide them from default discovery. Installing an individual skill with `--skill` copies the instructions without the MCP configuration. Use [the hosted connector or local plugin](../README.md#screen-reader-lab) for VoiceOver. The [AccessLint install command](../README.md#accesslint) selects the five accessibility skills.

## Verification

Run `node --test test/screen-reader-lab.test.mjs` to check the marketplace entries and launcher. From the installed plugin directory, run `./scripts/screen-reader-lab local doctor` to verify the guest worker and VoiceOver cursor.
