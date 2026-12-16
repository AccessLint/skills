# AccessLint skills

**AccessLint** finds and fixes web accessibility issues and checks for regressions. **[Screen Reader Lab](plugins/screen-reader-lab/README.md)** reports what VoiceOver announces as you navigate a website in Safari.

## Install

Add the marketplace once. Run the install command for either plugin or both.

### Codex

```sh
codex plugin marketplace add AccessLint/skills
codex plugin add accesslint@accesslint
codex plugin add screen-reader-lab@accesslint
```

### Claude Code

```sh
claude plugin marketplace add AccessLint/skills
claude plugin install accesslint@accesslint
claude plugin install screen-reader-lab@accesslint
```

For other agents, run `npx skills add AccessLint/skills` to select individual skills. Configure any required MCP servers separately.

## AccessLint

> Check the checkout page at http://localhost:3000/checkout for keyboard and focus issues.

| Skill | When to use it |
| --- | --- |
| [`accessibility-scan`](plugins/accesslint/skills/accessibility-scan/SKILL.md) | Run automated WCAG 2.2 checks on a rendered page. |
| [`accessibility-inspect`](plugins/accesslint/skills/accessibility-inspect/SKILL.md) | Check keyboard navigation, focus order, accessible names and zoom. |
| [`accessibility-audit`](plugins/accesslint/skills/accessibility-audit/SKILL.md) | Evaluate representative pages and user flows using WCAG-EM. |
| [`accessibility-fix`](plugins/accesslint/skills/accessibility-fix/SKILL.md) | Fix reported issues and rerun the checks. |
| [`accessibility-diff`](plugins/accesslint/skills/accessibility-diff/SKILL.md) | See which issues a change introduced or resolved. |

The plugin runs [`@accesslint/mcp`](plugins/accesslint/.mcp.json) locally using Node.js and `npx`. For interactive checks, connect a browser MCP server such as Chrome DevTools. The [evaluation guide](plugins/accesslint/skills/shared/methodology.md) explains which findings need human review.

## Screen Reader Lab

[Screen Reader Lab](plugins/screen-reader-lab/README.md) runs Safari and VoiceOver in a local virtual machine on an Apple silicon Mac that supports a macOS 27 guest.

The [marketplace plugin](plugins/screen-reader-lab/README.md#guided-setup) downloads and verifies the runtime on first launch. The [standalone desktop ZIP](https://github.com/AccessLint/skills/releases/tag/screen-reader-lab-v0.6.2) includes it.

Ask “Set up Screen Reader Lab on this Mac and check the VoiceOver cursor.” Creating a new VM downloads a 32 GB macOS image. Complete the permission prompts inside the VM, then start a new local chat.

> Open https://example.com/ with VoiceOver. Read the first item, move forward once and tell me what changed. Close the session and confirm cleanup.

## License

AccessLint’s code is MIT licensed. Bundled dependencies retain their own licenses.
