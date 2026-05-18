---
name: fix-microphone
description: Diagnose and repair MC-PW7 microphone and Wispr Flow audio stack on macOS (English and Danish triggers)
---

# Fix Microphone — MC-PW7 + Wispr Flow

You own the entire microphone-repair flow. The persistent watchdog at `~/.audio-watchdog/` already keeps `MC-PW7` active and Wispr Flow alive. When the user says the mic is broken, run the deterministic repair flow below — do not improvise, do not just talk about it.

## The contract

You MUST, in order:

1. **Read state** — run `~/.audio-watchdog/bin/status.sh` and note: watchdog running? current input device? Wispr alive?
2. **Diagnose first** — if anything is off, run `~/.audio-watchdog/bin/diagnose.sh` so a snapshot exists in `logs/`.
3. **Repair** — pick the right path from the decision tree below.
4. **Verify** — confirm with `SwitchAudioSource -c -t input` (must print `MC-PW7`) and `pgrep -fl 'Wispr Flow'`.
5. **Report** — tell the user in 3–6 lines: what was wrong, what you did, current state. Cite log paths only if relevant.

You MUST NOT:
- Claim the mic is fixed without a fresh `SwitchAudioSource -c -t input` in the same turn.
- Run `sudo killall coreaudiod` without telling the user first — it briefly cuts ALL system audio.
- Kill Wispr Flow more than once per session unless the user explicitly asks.
- Skip the watchdog scripts and reinvent them inline.

## Trigger phrases

Activate on any of:
- English: "fix my microphone", "fix mic", "mic not working", "mic dead", "wispr broken", "wispr not working", "wispr flow stopped", "audio broken", "no sound input", "mic disconnected", "wrong microphone", "force MC-PW7", "restart audio", "restart coreaudio", "audio watchdog status", "is the watchdog running", "show audio diagnostic", "my microphone keeps switching".
- Danish: "fix min mikrofon", "min mikrofon virker ikke", "mikrofonen er død", "wispr virker ikke", "wispr er gået ned", "lyden virker ikke", "tjek mikrofonen", "skift tilbage til MC-PW7", "genstart lyd", "min mikrofon hopper væk", "audio watchdog status".

## Decision tree

```
Run: ~/.audio-watchdog/bin/status.sh
│
├─ Watchdog NOT running ──► launchctl kickstart -k gui/$UID/com.openclaw.audio-watchdog
│                            then re-run status.sh
│
├─ MC-PW7 NOT in input list  ──► USB disconnect
│   Tell user: "MC-PW7 is not visible. Unplug and replug the USB-A→USB-C adapter."
│   Wait for them, then re-run status.sh.
│
├─ MC-PW7 listed but NOT current ──► /opt/homebrew/bin/SwitchAudioSource -t input -s "MC-PW7"
│   Verify with SwitchAudioSource -c -t input.
│
├─ MC-PW7 current but Wispr audio helper dead ──► restart Wispr Flow:
│   osascript -e 'tell application "Wispr Flow" to quit'
│   sleep 2 ; pkill -9 -f "/Applications/Wispr Flow.app/" ; sleep 1
│   open -a "Wispr Flow"
│
├─ Switch keeps failing OR Wispr crashes again immediately ──► escalate:
│   Ask user permission, then: sudo killall coreaudiod
│   Wait 3 s, re-run status.sh, then restart Wispr Flow.
│
└─ Everything OK ──► report green status with tail of events.log.
```

## Commands you actually run

```bash
# Quick health view (always first)
~/.audio-watchdog/bin/status.sh

# Full diagnostic snapshot (when anything is off)
~/.audio-watchdog/bin/diagnose.sh

# Force MC-PW7 as default input
/opt/homebrew/bin/SwitchAudioSource -t input -s "MC-PW7"

# Verify it stuck
/opt/homebrew/bin/SwitchAudioSource -c -t input    # must print: MC-PW7

# Wispr Flow restart
osascript -e 'tell application "Wispr Flow" to quit'
sleep 2 && pkill -9 -f "/Applications/Wispr Flow.app/" ; sleep 1
open -a "Wispr Flow"

# Bounce Bluetooth (kills BT hijack)
blueutil --power off ; sleep 1 ; blueutil --power on  # if installed

# Restart watchdog if its LaunchAgent died
launchctl kickstart -k gui/$UID/com.openclaw.audio-watchdog

# Re-install watchdog if missing entirely
~/.audio-watchdog/bin/install.sh

# Nuclear: full CoreAudio reset (asks for password, cuts ALL audio briefly)
sudo killall coreaudiod

# Tail logs while debugging
tail -n 40 ~/.audio-watchdog/logs/watchdog.log
tail -n 20 ~/.audio-watchdog/logs/events.log
```

## Report format

After repair, output exactly this shape (3–6 lines, no preamble):

```
🎙  Mic status

- Was: <what was broken>
- Did: <what you ran>
- Now: input = MC-PW7  ✓   wispr = running  ✓   watchdog = running (pid …)
- Logs: ~/.audio-watchdog/logs/watchdog.log
```

If something cannot be auto-fixed (USB unplug needed, sudo required and user declined), say so plainly and tell the user the single physical action to take next.

## Edge cases

- **Watchdog is missing entirely** (fresh machine or accidental delete): run `~/.audio-watchdog/bin/install.sh`. If that file is also gone, tell the user — re-creating the full stack is a bigger task than this skill covers.
- **`SwitchAudioSource` not found**: `brew install switchaudio-osx`, then retry.
- **Multiple "MC-PW7" entries**: the system_profiler output sometimes lists input and output with the same name; that's normal. `SwitchAudioSource -a -t input` is the source of truth — there should be exactly one input entry named MC-PW7.
- **User says "it's still broken"** after a full pass: don't loop. Run `~/.audio-watchdog/bin/diagnose.sh`, tail the new snapshot, and surface the actual error to the user.
- **Bluetooth headphones reconnected and hijacked mic**: the watchdog handles this within one cycle (5 s). If it doesn't, run the bounce-BT command above.

## Operator scripts reference

| File | Purpose |
|------|---------|
| `~/.audio-watchdog/bin/status.sh`    | health snapshot (run first) |
| `~/.audio-watchdog/bin/diagnose.sh`  | full diagnostic to logs/ |
| `~/.audio-watchdog/bin/repair.sh`    | interactive manual recovery |
| `~/.audio-watchdog/bin/install.sh`   | install/reinstall LaunchAgent |
| `~/.audio-watchdog/bin/uninstall.sh` | remove LaunchAgent |
| `~/.audio-watchdog/bin/watchdog.sh`  | main monitor loop (managed by launchd) |
| `~/.audio-watchdog/bin/config.sh`    | tunable settings |
| `~/.audio-watchdog/bin/lib.sh`       | shared helpers |
| `~/.audio-watchdog/README.md`        | operator docs |
