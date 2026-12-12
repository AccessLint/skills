---
name: voiceover
description: Use Screen Reader Lab to read or move the VoiceOver cursor on a requested Safari page inside a local macOS VM and report the results.
---

Use this plugin's local session tools. Keep Safari in the foreground inside the VM. Never switch to a hosted connector or the host desktop if the local worker is unavailable. Offer [setup](../setup/SKILL.md) if it needs preparation.

1. Take the exact HTTP or HTTPS URL from the request. Ask for it if missing. Keep credentials out of URLs. For an app on the host Mac, have the user run `voiceover-vm forward PORT` in a separate terminal and leave it running. Use `127.0.0.1` in the guest with the same scheme, port and path. Stop forwarding with Ctrl-C when finished.
2. Call `voiceover_session_open` with `url`. Only proceed with the returned `sessionId` when the outcome is `opened`. Explain a blocked or busy result. Never change the target to work around a refusal.
3. Call `voiceover_session_command` with that `sessionId`, a new `commandId` per action, and `command` set to `{"kind":"read"}` or `{"kind":"move","direction":"forward"}`. Other directions are `backward`, `in`, and `out`. Retry a lost reply with the identical ID and payload. Stop if the session is interrupted.
4. Always call `voiceover_session_close` for an opened session, including after errors. Poll `voiceover_session_status` briefly while closing. Require `phase: closed` and `cleanup.status: verified` before opening another URL. Report missing or unverified cleanup and leave recovery to the user.
5. Report the results in order. Distinguish cursor text from move announcements. Identify missing speech and limit conclusions to the pages and commands observed. The worker only reads and moves the cursor.
