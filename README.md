# AccessLint skills

**AccessLint** finds and fixes web accessibility issues and checks for regressions. **[Screen Reader Lab](plugins/screen-reader-lab/README.md)** reports what VoiceOver announces as you navigate a website in Safari.

## Install

Add the marketplace once. Run the install command for either plugin or both. For VoiceOver in ChatGPT or on a paired Mac, skip ahead to [Screen Reader Lab](#screen-reader-lab).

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
claude plugin install screen-reader-lab-local@accesslint
```

## AccessLint

> Check the checkout page at http://localhost:3000/checkout for keyboard and focus issues.

| Skill | When to use it |
| --- | --- |
| [`accessibility-scan`](plugins/accesslint/skills/accessibility-scan/SKILL.md) | Run automated WCAG 2.2 checks on a rendered page. |
| [`accessibility-inspect`](plugins/accesslint/skills/accessibility-inspect/SKILL.md) | Check keyboard navigation, focus order, accessible names and zoom. |
| [`accessibility-audit`](plugins/accesslint/skills/accessibility-audit/SKILL.md) | Evaluate representative pages and user flows using WCAG-EM. |
| [`accessibility-fix`](plugins/accesslint/skills/accessibility-fix/SKILL.md) | Fix reported issues and rerun the checks. |
| [`accessibility-diff`](plugins/accesslint/skills/accessibility-diff/SKILL.md) | See which issues a change introduced or resolved. |

For other agents, install these five accessibility skills with `npx skills@latest add AccessLint/skills --skill 'accessibility-*'`. Configure the required MCP servers separately.

The plugin runs [`@accesslint/mcp`](plugins/accesslint/.mcp.json) locally using Node.js and `npx`. For interactive checks, connect a browser MCP server such as Chrome DevTools. The [evaluation guide](plugins/accesslint/skills/shared/methodology.md) explains which findings need human review.

## Screen Reader Lab

[Screen Reader Lab](plugins/screen-reader-lab/README.md) runs Safari and VoiceOver in a dedicated virtual machine on an Apple silicon Mac running macOS 26 or later. The initial macOS Tahoe download is about 27 GB.

**Hosted MCP for ChatGPT, Claude or Codex.** [Pair a Mac with AccessLint](plugins/screen-reader-lab/README.md#use-a-paired-mac-through-accesslint), approve the websites you want to test and connect **Screen Reader Lab by AccessLint** to the same workspace. You can chat from another computer and use either **Screen Reader Lab** or **AccessLint** in your prompts.

> Use AccessLint to list my paired VoiceOver Macs and their availability. Do not start a session.

**Local plugin for Codex or Claude Code.** [Install the plugin](plugins/screen-reader-lab/README.md#install-from-the-accesslint-marketplace) and follow [guided setup](plugins/screen-reader-lab/README.md#guided-setup) on your Mac. No AccessLint account is required. You can also [forward a development server](plugins/screen-reader-lab/README.md#test-a-local-development-server) to the VM.

> Use Screen Reader Lab to open https://example.com/ with VoiceOver. Read the current item, move forward once and tell me what changed. Close the session and confirm cleanup.

If you installed Screen Reader Lab’s `setup` or `voiceover` skill separately, switch to one of the options above and remove the standalone copies. Those files contain instructions only. They can’t connect to VoiceOver on their own.

## License

AccessLint’s code is MIT licensed. Bundled dependencies retain their own licenses.
