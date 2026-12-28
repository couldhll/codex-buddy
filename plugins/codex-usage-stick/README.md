# Codex Usage Stick Plugin

This local Codex plugin starts a BLE bridge that sends Codex usage data to a
StickS3 running the matching Codex Usage Stick firmware.

The bridge obtains quota data through the local Codex CLI, with a fallback
to local Codex logs. It sends compact usage packets over Bluetooth.

## Install on macOS

On macOS, start with Python 3.10 or later (with `venv` and `pip`) and a recent
Codex CLI or desktop app that supports `codex plugin add`. If your StickS3
already runs the Codex Buddy firmware, you can skip flashing it again.

Keep the checkout in a permanent folder. Double-click `install.command` in
Finder or run this from the checkout.

```sh
./install.command
```

The installer creates or reuses `~/.codex/codex-usage-stick-venv`, installs
Bleak there, registers this checkout as a local marketplace and installs
**Codex Usage Stick**. It leaves the system Python, hook trust and login
items unchanged. Run it again from the same directory after pulling updates.

To use a Git marketplace instead, run `./install.command --deps-only` once.
In Codex, add `couldhll/codex-buddy` at ref `main` and install **Codex Usage
Stick**. Choose one installation method. The launcher also recognizes a
compatible Python on PATH with Bleak already installed.

## Hooks

Reopen Codex and review the hooks for `codex-usage-stick`. In the CLI, open
[`/hooks`](https://developers.openai.com/codex/hooks/). A changed plugin may
require a new review. The hooks are already included.

- `SessionStart` starts the bridge when a session opens.
- `UserPromptSubmit` checks that it is running when you send a message.
- `PermissionRequest` optionally forwards approval prompts to the StickS3.
  Leave it disabled if you only want the display.

Enable Bluetooth, turn on the StickS3 and send a message in Codex. Allow
Bluetooth access if prompted. On first pairing, enter the code shown on your
StickS3 on the Mac. Use one nearby StickS3 during initial setup.

### Updating from an earlier release

Before upgrading, stop the old bridge from its repository checkout with
the Python interpreter you used to install it. If you used the dedicated
environment, run the following command.

```sh
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Install the update and review the changed hooks in Codex. Editing files in
the plugin cache can invalidate that review.

### Wake and reconnect

The supervised macOS bridge uses a 60-second deadline by default. Only a
complete usage write resets the timer. If Bluetooth stalls after sleep,
the worker exits and the supervisor restarts it. Allow extra time for
scanning and connecting. Longer custom intervals or connection timeouts
extend the deadline. The device must be powered on and in range.

Look for `[watchdog] Usage send deadline: 60s` followed by fresh `sent`
entries in `~/.codex/codex-usage-bridge/bridge.log`. A running supervisor
alone does not confirm delivery. Foreground runs, explicit pairing,
single sends and dry runs do not enable the watchdog.

## Runtime Files

```text
~/.codex/codex-usage-bridge/config.json
~/.codex/codex-usage-bridge/hook.log
~/.codex/codex-usage-bridge/bridge.log
~/.codex/codex-usage-bridge/bridge.pid
```

## Config

Default `config.json`:

```json
{
  "name": "Codex-",
  "address": null,
  "interval": 5.0,
  "scan_timeout": 8.0,
  "restart_delay": 5.0,
  "verbose": true,
  "no_approval_proxy": true
}
```

Use `address` if macOS BLE name caching makes name scanning unreliable.
`no_approval_proxy` only disables the older app-server proxy experiment.
StickS3 approve/deny uses the `PermissionRequest` hook plus the local
`approval.sock` bridge and works with this value set to `true`.

## Commands

Check status:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --status
```

Start:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py
```

Stop:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Run in foreground:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --foreground
```

Manual hook test:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/hook_entry.py --event ManualTest
```

## Approve / Deny

When Codex asks for a permission approval, the bridge forwards the prompt to
the StickS3 through a local `PermissionRequest` hook. Press A to allow or B to
deny. If the StickS3 is not connected or no button is pressed before timeout,
the hook returns no decision and Codex falls back to its normal local approval
flow.
