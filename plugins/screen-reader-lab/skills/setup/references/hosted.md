# Hosted Screen Reader Lab

Use this guide only for a requested hosted connection. The hosted connector is **Screen Reader Lab by AccessLint** at `https://mcp.accesslint.com/mcp`. It may be listed as `accesslint` in Codex or under a custom name. Never switch connections to resolve a failure. Never launch a hosted test during setup.

## Connect an assistant to AccessLint

Use OAuth with `https://mcp.accesslint.com/mcp` and the intended workspace. API keys cannot run VoiceOver sessions. For ChatGPT or Claude, follow [assistant setup](https://www.accesslint.com/help/test-with-voiceover/#connect-your-assistant). For Codex, use `codex mcp add accesslint --url https://mcp.accesslint.com/mcp`, then `codex mcp login accesslint` if sign-in did not start.

Call `voiceover_workers_list` with `{}` on that connection. If only `voiceover_setup` is available, call it with `{}` and verify the account and [workspace](https://app.accesslint.com/settings/voiceover_workers). For an availability check, report the requested status and stop.

## Use GitHub Actions

Confirm `githubSetup.workspace` and `OWNER/REPO`. Repeat `voiceover_workers_list` with `{"repository":"OWNER/REPO"}`. Require `githubSetup.status: ready` and an exact match in `cloud.repositories` before testing. Give one step at a time.

- For `githubSetup.status: not_connected`, check for lost access or a pending request first. For a new connection, share the [GitHub Actions guide](https://www.accesslint.com/help/test-with-voiceover/#github-actions). Explain that the GitHub App needs Actions read/write across workflows and Metadata read for selected repositories. Eligible workspace members can see repository names and launch tests using the owner’s Actions minutes, which may incur charges.
- For `workflow_pending`, check whether the user just merged the workflow. Otherwise direct them to the guide for workflow setup. Recheck after the connection or merge.
- For unknown or inconsistent results, stop and verify the workspace and repository owner. Never infer that a missing repository is ready.

Check a page separately with `voiceover_workers_list` and the exact `url`. Without a URL, `cloud.approved: false` is expected. For `approval_required`, share `cloud.approvalUrl` and recheck after approval. Never bypass a block.

## Pair a Tart VM with AccessLint

Follow the [Tart recipe](https://github.com/AccessLint/screen-reader-lab/blob/main/packages/screen-reader-lab-runtime/tart/README.md) on an Apple silicon Mac. Use a dedicated clone for pairing. Keep credentials out of the template and leave the local plugin’s VM alone.

1. On the host Mac, install Tart and build a clean `screen-reader-lab-template` with the guest tools. Run `tart clone screen-reader-lab-template lab` once, then `tart run --no-clipboard --no-audio lab` on the host.
2. Have the user select the same workspace as the assistant in [AccessLint settings](https://app.accesslint.com/settings/voiceover_workers) and save **Approved websites** before pairing.
3. Have the user open Terminal **inside the `lab` VM** and run `screen-reader-lab connect`. Enter the eight-character code only in AccessLint under **Connect a Mac** and approve the Mac. Keep the code out of chat.
4. Leave that Terminal open. The worker runs in the foreground. Keep the host awake and guest signed in. Run `screen-reader-lab doctor` in a second guest Terminal and recheck `voiceover_workers_list` for the named Mac.
5. To stop after all sessions close and cleanup is verified, press Ctrl-C in the guest Terminal running `connect`, then run `tart stop lab` on the host.

## Test through hosted MCP

Call `voiceover_workers_list` with the exact `url` when known, otherwise use `{}`. Preserve the trailing slash. For an availability check, report the requested status and stop. If only `voiceover_setup` is available or inventory is unknown, follow [setup](#connect-an-assistant-to-accesslint).

Never retry a launch automatically. Stop on a blocked URL, revoked access or uncertain cleanup. Keep each session ID with its URL through cleanup. Leave **Watch live** to the user. A preview failure still allows text commands.

### GitHub Actions

Require `cloud.approved: true` for this URL. For `approval_required`, share `cloud.approvalUrl` and recheck after approval. Pages and redirects must be approved public HTTPS URLs with simple paths. Credentials, explicit ports, query strings and fragments are unsupported. Temporary Macs do not support text entry.

Use the exact `OWNER/REPO` from `cloud.repositories`. Ask which repository if ambiguous. If missing, follow [setup](#use-github-actions). Show the repository and explain that the job uses the repository owner’s GitHub Actions minutes and may incur charges.

Show the exact HTTPS destination and get explicit confirmation for **one launch**. Only then open once with `url`, `target: "cloud"`, `confirmed: true` and the selected `repository`. Omit `workerId`.

### Paired Tart VM

When requested, use the approved `url` alone for automatic selection or pass the returned string `workerId` for a named Mac. Clarify ambiguous names. Stop if the requested Mac is unavailable. Omit `target`, `repository` and `confirmed`. Sessions pinned to an exact URL must stay on that page.

Continue with the [VoiceOver test](../../voiceover/SKILL.md#run-the-requested-test) on the same hosted connection.
