---
name: accessibility-fix
description: "Remediation only — repair web accessibility (a11y) violations against WCAG 2.2 with a baseline, edit, and verify loop. Takes a target (URL, files, directory) or a findings worklist from `accessibility-scan`/`accessibility-inspect`/`accessibility-audit`, applies mechanical fixes as given, leaves TODOs for visual or contextual judgment, and verifies by re-running the baseline check. It only fixes. To find issues use `accessibility-scan` (one page, automated), `accessibility-inspect` (one page, manual), or `accessibility-audit` (whole site, WCAG-EM); to check for regressions use `accessibility-diff`. Use it for 'fix the a11y issues in X', 'make this accessible', 'add missing alt text and labels', 'apply these accessibility fixes', 'remediate these violations'."
argument-hint: "[target|url|report]"
allowed-tools: Read, Edit, Write, Glob, Grep, Bash, Skill, Task
---

This skill remediates accessibility violations: baseline, edit, verify. It only fixes. To find what's wrong, use `accesslint:accessibility-scan` (one page, automated), `accesslint:accessibility-inspect` (one page, manual), or `accesslint:accessibility-audit` (whole site, WCAG-EM); to check for regressions, use `accesslint:accessibility-diff`. The engine runs here are internal to the loop — a baseline before and a check after — not a report.

Shared conventions (grounding, never invent content): [`../shared/methodology.md`](../shared/methodology.md).

For large remediations, run via `Task` for context isolation; the steps are the same.

## Input

- A findings worklist (from `accessibility-scan`, `accessibility-inspect`, or `accessibility-audit`, or pasted): apply it directly; the baseline is already done.
- A target (URL, config target name, files, or a directory): audit it first for the baseline, then fix.

Given neither, ask what to fix. Don't sweep a whole codebase unprompted.

## Picking a flow (for baseline and verify)

Use the same CLI command for the baseline and verification. Choose the input that matches the target.

- For a URL, named target or HTML file, run `npx -y @accesslint/cli@latest scan "$TARGET" --format json`. For a directory, check each relevant HTML file.
- For raw markup or rendered JSX, pipe the HTML to `npx -y @accesslint/cli@latest scan --stdin --format json`. Prefer a running page when behavior or computed styles matter.
- For an existing authenticated tab, add `--port "$PORT" --attach` with its Chrome debugging port and URL. Use `--wait-for` for async content and `--selector` to limit reported findings.

Exit 1 carries findings. Exit 2 means the scan failed. Report skipped rules and never treat zero completed checks as a successful verification.

## Steps

1. Baseline. Read `violations` from the JSON and record the violation set (rule ID and selector for each). Skip this if you were handed a worklist.
2. Apply. For each violation:
   - If a finding has a `source` array, start with its first file and line. Use the remaining owner entries and `symbol` to disambiguate.
   - If not, grep stable hooks (`data-testid`, `id`, `aria-label`), then visible text, then tree position.
   - Use the finding’s `message`, `html` and `selector` to confirm a mechanical fix. Leave a `TODO` with the rule ID for contextual or visual decisions. Don't invent content (alt text, labels, link text).
   - Group edits to the same file into one operation.
   - Confirm scope before editing files outside the obvious target, or before more than about 10 mechanical fixes.
3. Verify. Re-run the same audit and compare to the baseline: every targeted violation gone, no new ones. For a precise new/fixed/pre-existing comparison on a URL, use `accesslint:accessibility-diff` rather than checking by eye.

Source locations come from React DevTools fibers and appear only in live-DOM audits against React dev builds. Static audits won't have them; fall back to selectors. For rule details, check the finding’s `description`, `level` and `wcag` fields.

## When to stop

- If the correct fix depends on missing information, leave a `TODO` and explain what you need.
- Verification fails (a new violation appeared, or a targeted one remains): report it and stop. Don't iterate silently.

## Output

Per cycle: the flow used, violations by impact, what was applied (file and rule), what was deferred (TODOs and why), and the before and after counts.
