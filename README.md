# AccessLint skills

**AccessLint** finds and fixes web accessibility issues and checks for regressions. **[Screen Reader Lab](plugins/screen-reader-lab/README.md)** reports what VoiceOver announces as you navigate a website in Safari.

## Install

For VoiceOver, start with [Screen Reader Lab on GitHub Actions](#screen-reader-lab). To install the AccessLint accessibility skills, add the marketplace and install the plugin for your assistant.

### Codex

```sh
codex plugin marketplace add AccessLint/skills
codex plugin add accesslint@accesslint
```

### Claude Code

```sh
claude plugin marketplace add AccessLint/skills
claude plugin install accesslint@accesslint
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

For other agents, install these five accessibility skills with `npx skills@latest add AccessLint/skills --skill 'accessibility-*'`.

The plugin uses the [AccessLint CLI](https://github.com/AccessLint/accesslint/tree/main/cli) through Node.js and `npx` for local checks. If you added `@accesslint/mcp` manually, remove that entry from your MCP client. The plugin no longer starts a local MCP server.

For VoiceOver in Safari, add `https://mcp.accesslint.com/mcp` to your assistant and [connect your AccessLint workspace](https://app.accesslint.com/settings/voiceover_workers/chat). For interactive checks, connect a browser MCP server such as Chrome DevTools. The [evaluation guide](plugins/accesslint/skills/shared/methodology.md) explains which findings need human review.

## Screen Reader Lab

**Start with a GitHub-hosted macOS runner.** [Connect ChatGPT, Claude or Codex to AccessLint](plugins/screen-reader-lab/README.md#use-github-actions) and approve a public HTTPS page. You can use any computer. Replace `OWNER/REPO` with your GitHub repository.

> Check Screen Reader Lab setup for OWNER/REPO. Do not start a session.

Confirm the repository and URL before each launch. Tests use the repository owner’s GitHub Actions minutes and may incur charges.

> Use Screen Reader Lab on a temporary Mac in OWNER/REPO to open https://example.com/ with VoiceOver. Read the current item, move forward once and tell me what changed. Close the session and confirm cleanup.

**For local sites or text entry**, install the [local plugin](plugins/screen-reader-lab/README.md#install-from-the-accesslint-marketplace) for Codex or Claude Code on an Apple silicon Mac running macOS 26 or later. The plugin provides its own copy of Tart. [Local setup](plugins/screen-reader-lab/README.md#local-setup) creates or reuses the `lab-local` VM and walks you through VoiceOver permissions inside it. Only **Watch live** requests Screen Recording. You can [forward a development server](plugins/screen-reader-lab/README.md#test-a-local-development-server) and test without an AccessLint account.

To use your Mac from another device, [pair a separate Tart VM with AccessLint](plugins/screen-reader-lab/README.md#pair-a-tart-vm-with-accesslint).

If you installed Screen Reader Lab’s `setup` or `voiceover` skill separately, switch to one of the options above and remove the standalone copies. Those files contain instructions only. They can’t connect to VoiceOver on their own.

## License

AccessLint’s code is MIT licensed. Third-party dependencies retain their own licenses.
