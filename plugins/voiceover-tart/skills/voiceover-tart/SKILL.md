---
name: voiceover-tart
description: Read or move the VoiceOver cursor on a specified Safari page in a local Tart VM. Use when a developer asks for a screen reader check with the VoiceOver in Tart plugin.
---

Use the four session tools provided by this plugin. Keep the session on the developer's local VM. A hosted connector or the host Mac's desktop may have different permissions.

1. Get the exact fixture URL from the developer's request. If missing, ask for it. If the worker is unavailable, direct the developer to run `voiceover-vm doctor` in a host terminal. Leave the configured URL and guest permissions unchanged.
2. Call `voiceover_session_open` with `url`. Only proceed with the returned `sessionId` when the outcome is `opened`. Explain a blocked or busy result. Never switch to another desktop or change the allowlist to work around a refusal.
3. Call `voiceover_session_command` with that `sessionId`, a new `commandId` per action, and `command` set to `{"kind":"read"}` or `{"kind":"move","direction":"forward"}`. Other directions are `backward`, `in`, and `out`. Retry a lost reply with the identical ID and payload. Stop if the session is interrupted.
4. Always call `voiceover_session_close` with the session ID when done, including after an error. Poll `voiceover_session_status` briefly until the phase is `closed`. Report any missing or unverified cleanup receipt. Leave recovery to the developer.
5. Report what each move returned. Distinguish `cursor-text` from `move-announcement` and identify any missing speech. Keep conclusions limited to the pages and commands observed. The worker supports reading and moving the cursor only.
