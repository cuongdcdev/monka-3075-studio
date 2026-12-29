# Keyboard notifications for agents and scripts

Run MK3075.pyz on the computer that has the wired keyboard. No open browser or resident app is required. See [setup](README.md) for Python and device access. Use python on Windows or the macOS virtual environment's interpreter as appropriate. On Linux run `python3 MK3075.pyz --grant --check` once per USB connection before using unattended commands.

Each changed pet screen uses a four-frame animation on **screen slot 1**. The keyboard loops it independently. The previous image is overwritten. RGB commands can replace the lighting effect. Use significant events such as a request for input or task completion. Avoid frequent updates, live clocks and per-tool calls. We do not know the device's write endurance or whether there is a separate RAM-only path.

## Choosing a pet

| Pet name | CLI species |
| --- | --- |
| Mochi | dog |
| Pip | cat |
| Byte | penguin |
| Bean | frog |
| Boo | ghost |
| Yuki | fox |
| Boba | hamster |
| Ember | dragon |
| Miso | shihtzu |
| Hehe | panda |
| Chips | partydog |
| Scarlet | captain |

Use a name or species with --pet. Available states are idle, working, ask, done, break, sleep and error. The aliases ready, happy, rest and failed map to idle, done, break and error respectively.

## Command reference

| Event | Example |
| --- | --- |
| Preview the action without USB access | `python3 MK3075.pyz --pet dog --state ask --dry-run` |
| Mochi greets you | `python3 MK3075.pyz --pet dog --state idle` |
| Pip types at a laptop | `python3 MK3075.pyz --pet cat --state working` |
| Need input, with amber lighting | `python3 MK3075.pyz --pet dog --state ask --rgb '#ffb347'` |
| Celebrate with mint lighting | `python3 MK3075.pyz --pet dog --state done --rgb '#65e8bd'` |
| Show a stretch reminder immediately | `python3 MK3075.pyz --pet dog --state break` |
| One reminder in 45 minutes | `python3 MK3075.pyz --pet dog --break-in 45` |
| Build event with local time | `python3 MK3075.pyz --pet Byte --state working --title BUILD --timestamp --text "Compiling..."` |
| Error message | `python3 MK3075.pyz --pet Ember --state error --text "3 errors"` |
| End the day | `python3 MK3075.pyz --pet Yuki --state sleep` |
| Just the backlight | `python3 MK3075.pyz --rgb '#66aaff'` |
| Turn off the backlight | `python3 MK3075.pyz --rgb off` |

Keep the timer process running. Ctrl+C cancels it before upload. The timer does not repeat or register a login task. The state remains until another display upload. Use --pet cat in any pet example to select Pip.

## JSON events

Choose a pet and state in Screen, then press Copy event JSON. The same format works with --event or --json. Pipe one JSON object to --event - or supply it directly. This example only validates the data.

```sh
echo '{"pet":"Mochi","state":"done","title":"CODEX","message":"Task completed!","rgb":"#65e8bd"}' | python3 MK3075.pyz --event - --dry-run
```

Remove --dry-run to send it. For a local time snapshot add "timestamp":true. The title has 16 characters including the optional time, and the message has 25. Use short labels. The native pixel font converts text to uppercase without accents. Unsupported characters appear as question marks. The CLI accepts --text or --message. Avoid private content. The keyboard may continue displaying the message after disconnecting the app.

## Write limits and optional return

The CLI and hook workers share a per-user cache. Identical screen or lighting payloads are skipped for five minutes after a successful transfer. A changed RGB value alone does not resend the same screen during that window. New automatic actions wait up to 15 seconds after the last transfer, and only the newest waiting event proceeds. An upload already in progress finishes first. These intervals are app choices, not manufacturer endurance ratings. Button-driven uploads are explicit and bypass the automatic limits.

Hashes, timestamps and pending identifiers live in ~/.cache/mk3075/events.json. A manual screen upload in this version cancels a pending return. Another program or an older version can change the keyboard without this cache knowing. Use one keyboard and one version of Studio. If automatic output is skipped after an external change, reapply manually or wait five minutes.

The default is one upload without automatic restoration. To opt in, prepare a return animation in Screen and select Save return screen. Then run

```sh
python3 MK3075.pyz --pet Bean --state break --text "Stretch!" --duration 30 --restore
```

The JSON equivalents are "duration":30 and "restore":true. Wait time starts after the upload. It defaults to 30 seconds and accepts 10–86400 seconds. Keep the worker running. A saved return screen is required before the initial write. Returning uploads the saved screen again, unless it matches the notification or a newer screen command superseded it. RGB stays as set. The saved return file contains the actual pixels and captions at ~/.cache/mk3075/return.bin. No prior screen is read from the keyboard. A dry run validates the notification without checking that file or accessing USB.

Foreground commands wait for device acknowledgement and return a nonzero status on error. Skipped and superseded events exit successfully with an explanation. Transfers are serialized per user through ~/.cache/mk3075/device.lock. Avoid rapid events, overlapping timers and competing clients. Do not retry in a tight loop.

## Codex and Claude Code

The following commands **print** JSON containing absolute paths for the current computer. Run the one for your client after placing the app in its permanent location.

```sh
python3 MK3075.pyz --pet dog --hook-example codex
python3 MK3075.pyz --pet dog --hook-example claude
```

Merge the generated entries into the existing hooks object in the appropriate user file. Preserve other hooks and settings. Review the commands before enabling them. Regenerate if you move the app or Python environment.

- For [Codex hooks](https://developers.openai.com/codex/hooks/) use ~/.codex/hooks.json or the corresponding file in CODEX_HOME. Review and trust the hook definitions in a client that supports local command hooks.
- For [Claude Code hooks](https://code.claude.com/docs/en/hooks) use ~/.claude/settings.json. Review the entries in /hooks and restart the session if needed. Shell quoting can vary on Windows. Test the generated command in the shell your client uses.

Both examples map PermissionRequest to the question animation and Stop to the celebration. PermissionRequest concerns tool approval. It does not cover every conversational question. Stop signals the end of a response, which can itself be a question or report an error. It does not certify success. For precise status, have your own tool call --state ask, --state done or --state working explicitly. For Claude Code, a PreToolUse matcher for AskUserQuestion can also trigger --hook ask when that tool is used.

The generated hooks only update the screen. For color too, append ` --rgb "#ffb347"` to the ask command and ` --rgb "#65e8bd"` to the done command, escaping double quotes inside JSON. To use another pet, regenerate with --pet cat. Remove only these matching hook entries to disable the integration.

The hook form starts a background worker and returns an empty JSON object. It ignores agent input, reads no transcript, and makes no permission decision. It does not report USB success. Check a direct --state command first. Some managed or remote clients cannot run local programs or keep workers alive. No hooks are installed by this package.

## Other tools

Use an argument array, an absolute app path and fixed state names. This example targets the same Python environment as the app and waits for completion.

```python
from pathlib import Path
import subprocess
import sys

app = Path.home() / "Tools" / "MK3075.pyz"

def notify(event):
    state, color = {
        "needs_input": ("ask", "#ffb347"),
        "finished": ("done", "#65e8bd"),
        "rest": ("break", "#81bbff"),
    }[event]
    subprocess.run([sys.executable, str(app), "--pet", "dog",
                    "--state", state, "--rgb", color], check=True)

notify("finished")
```

Pass only the event type. No prompt, project name, command output or private message is needed. When mixing multiple clients, the last completed upload controls the display.
