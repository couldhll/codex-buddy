# Codex Usage Stick Setup Guide

This guide walks through flashing the StickS3 firmware, uploading GIF assets,
installing the Codex plugin, and checking the BLE bridge.

## Requirements

- M5Stack StickS3.
- USB-C cable with data support.
- macOS with Codex installed.
- PlatformIO Core.
- Python 3.10 or later. The installer sets up the Bluetooth dependency.

## 1. Clone The Project

```bash
git clone https://github.com/couldhll/codex-buddy.git
cd codex-buddy
```

If you downloaded a ZIP instead, open a terminal in the extracted project
folder.

## 2. Build The Firmware

```bash
pio run -e m5stack-sticks3
```

Expected result:

```text
m5stack-sticks3  SUCCESS
```

## 3. Flash The Firmware

Connect the StickS3 by USB-C, then run:

```bash
pio run -e m5stack-sticks3 -t upload
pio run -e m5stack-sticks3 -t uploadfs
```

If the device had unrelated firmware before, erase first:

```bash
pio run -e m5stack-sticks3 -t erase
pio run -e m5stack-sticks3 -t upload
```

After flashing, the device should advertise as:

```text
Codex-XXXX
```

## 4. Upload GIF Assets

The firmware reads GIF assets from LittleFS:

```text
/characters/<name>/manifest.json
/characters/<name>/*.gif
```

PlatformIO creates LittleFS from the local `data/` folder. This repo includes
the default Mao pet at `data/characters/Mao/`, so `uploadfs` installs Mao out
of the box.

Use your own character folder:

```bash
cd codex-buddy
mkdir -p ./data/characters
rm -rf ./data/characters/MyPet
cp -R /Users/you/Downloads/MyPet ./data/characters/MyPet
pio run -e m5stack-sticks3 -t uploadfs
```

Keep one character folder under `data/characters/` while testing. The firmware
loads the first character directory it finds.

If `uploadfs` says it cannot read the source directory, the `data/` folder is
missing or empty.

## 5. Install The Codex Plugin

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

### Updating from an earlier release

Before upgrading, stop the old bridge from its repository checkout with
the Python interpreter you used to install it. If you used the dedicated
environment, run the following command.

```sh
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Install the update and review the changed hooks in Codex. Editing files in
the plugin cache can invalidate that review.

## 6. Review The Hooks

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

## 7. Trigger The Bridge

Submit a prompt in Codex. The `UserPromptSubmit` hook should run.

Check the hook log:

```bash
tail -n 20 ~/.codex/codex-usage-bridge/hook.log
```

A successful automatic trigger includes:

```text
"event": "UserPromptSubmit"
```

Check the bridge log:

```bash
tail -n 40 ~/.codex/codex-usage-bridge/bridge.log
```

A successful BLE send includes:

```text
sent {"state":"busy","tokens":...,"primary":...,"secondary":...}
```

## 8. Manual Bridge Commands

Check status:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --status
```

Start or reuse the background bridge:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py
```

Run in the foreground:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --foreground
```

Stop the background bridge:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Run the raw bridge:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" tools/codex_usage_ble_bridge.py --verbose --no-approval-proxy
```

## Configuration

The first bridge start creates:

```text
~/.codex/codex-usage-bridge/config.json
```

Default config:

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

Use `address` if macOS keeps showing a stale cached BLE name.

## Troubleshooting

### Hook log only shows ManualTest

`ManualTest` means the hook entry was run manually. Submit a Codex prompt and
look for:

```text
"event": "UserPromptSubmit"
```

If it does not appear:

1. Confirm Codex Usage Stick is enabled.
2. Review the hooks with `/hooks` in the Codex CLI and reopen Codex.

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

### StickS3 stays on waiting

1. Confirm the firmware advertises as `Codex-XXXX`.
2. Confirm the bridge is running:

   ```bash
   "$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --status
   ```

3. Stop any running bridge with `--stop` before trying a foreground run.

   ```bash
   "$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --foreground
   ```

4. If the device is not found, increase `scan_timeout` or set `address` in
   `~/.codex/codex-usage-bridge/config.json`.

### Bluetooth pairing fails on macOS

If the first connection does not pair correctly, or the bridge log shows:

```text
Peer removed pairing information
```

reset the macOS BLE pairing record:

1. Open macOS `System Settings -> Bluetooth`.
2. Find the `Codex-XXXX` device and choose `Forget This Device`.
3. Turn Mac Bluetooth off and on again.
4. Restart the StickS3.
5. Submit a prompt in Codex to let the plugin reconnect.

### GIF assets do not appear

Confirm the local upload folder looks like:

```text
data/
  characters/
    YourPet/
      manifest.json
      idle.gif
      busy.gif
      ...
```

Then upload LittleFS:

```bash
pio run -e m5stack-sticks3 -t uploadfs
```

### Landscape GIF looks slow

This version renders the landscape pet into a small canvas before pushing it to
the LCD. If you still see slow animation, use smaller GIFs or reduce the source
frame complexity.

## Release Checklist

Before publishing a new GitHub version:

```bash
pio run -e m5stack-sticks3
python3 -m json.tool plugins/codex-usage-stick/.codex-plugin/plugin.json >/dev/null
python3 -m json.tool plugins/codex-usage-stick/hooks.json >/dev/null
python3 -m json.tool .agents/plugins/marketplace.json >/dev/null
python3 -m py_compile plugins/codex-usage-stick/scripts/*.py tools/codex_usage_ble_bridge.py
```

Also confirm no local-only paths are present in `plugins/codex-usage-stick/hooks.json`.
