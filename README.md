# Codex Buddy

**macOS 快速安装** · 已刷好 Codex Buddy 固件的 StickS3 无需重新刷机。
准备好 Python 3.10 以上版本（含 3.10）和支持插件的 Codex，下载并解压仓库，
将文件夹放到固定位置，双击 `install.command`。安装完成后重新打开 Codex，
用 Codex CLI 的 `/hooks` 审核本插件的 `SessionStart` 和 `UserPromptSubmit`。
如需用 S3 审批操作，再审核 `PermissionRequest`。发送一条消息并完成首次蓝牙配对。
默认连续 60 秒未成功发送用量时，插件会尝试重连。无需添加登录项。

Codex Buddy turns an M5Stack StickS3 into a desktop companion for Codex usage, live states, and animated GIF pets.
It pairs firmware with a local Codex bridge so the device can show usage bars, reset countdowns, and live work-state animations over BLE.

The StickS3 shows Codex usage over BLE: a GIF pet, a 5-hour usage bar, a 7-day
usage bar, reset countdowns, and live state changes such as `busy`, `idle`,
`completed`, `attention`, `dizzy`, `heart`, and `sleep`.

This project is a personal fork of Anthropic's
[`claude-desktop-buddy`](https://github.com/anthropics/claude-desktop-buddy)
reference firmware. The BLE display idea comes from that reference project,
but this fork is focused on Codex, M5Stack StickS3, GIF pets, and a local Codex
usage bridge.

<p align="center">
  <img src="docs/codex-usage-stick-landscape.jpeg" height="500" alt="Codex Usage Stick landscape dashboard">
  <img src="docs/codex-usage-stick-portrait.gif" height="500" alt="Codex Usage Stick portrait dashboard animation">
</p>

## What It Displays

- GIF pet area.
- `CODEX USAGE` header with `LIVE` or `WAIT`.
- Primary usage window labeled `5h`.
- Secondary usage window labeled `7d`.
- Reset countdowns for both windows.
- Color-coded usage bars:
  - `0-34%`: blue
  - `35-69%`: green
  - `70-100%`: orange
- Color-coded reset time values:
  - `5h`: green above 3h, orange above 1h, red at 1h or below
  - `7d`: green above 4d, orange above 2d, red at 2d or below

Portrait mode places the pet above the usage bars. Landscape mode places the
pet on the left and usage bars on the right.

## Hardware

Tested target:

```text
M5Stack StickS3 / ESP32-S3
```

## Quick Start

Already flashed your StickS3? Go to [plugin installation](#2-install-the-codex-plugin).

For a full walkthrough, use [docs/USAGE.md](docs/USAGE.md).
Remember to install PlatformIO before building or flashing the firmware.

### 1. Build And Flash Firmware

```bash
git clone https://github.com/couldhll/codex-buddy.git
cd codex-buddy
pio run -e m5stack-sticks3
pio run -e m5stack-sticks3 -t upload
pio run -e m5stack-sticks3 -t uploadfs
```

When flashing firmware or uploading filesystem data, hold the lower-left side
button to enter flashing mode. Short-press twice to power off, and short-press
once to power on.

### 2. Install The Codex Plugin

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

### 3. Connect The StickS3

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

### Updating from an earlier release

Before upgrading, stop the old bridge from its repository checkout with
the Python interpreter you used to install it. If you used the dedicated
environment, run the following command.

```sh
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Install the update and review the changed hooks in Codex. Editing files in
the plugin cache can invalidate that review.

### 4. Move The Stick To Another Computer

The StickS3 connects over BLE, not Wi-Fi. To move the same StickS3 to another
computer, first stop the bridge on the old computer.

```bash
cd codex-buddy
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --stop
```

Then open Codex on the new computer, install and trust the plugin, and submit
any prompt. The `UserPromptSubmit` hook starts the local BLE bridge and connects
to the StickS3.

If it does not connect, restart the StickS3 and check the new computer's bridge
log:

```bash
tail -n 80 ~/.codex/codex-usage-bridge/bridge.log
```

A StickS3 should be connected to one computer at a time. If the old computer is
still running the bridge, the new computer may see the device but fail to claim
the BLE connection.

## Current Status

This is a working prototype.

Tested:

- M5Stack StickS3 firmware build and upload.
- BLE advertising as `Codex-XXXX`.
- Codex usage packets sent from macOS to StickS3.
- Portrait usage dashboard.
- Landscape usage dashboard.
- Landscape GIF rendering through a small canvas to avoid slow direct LCD
  pixel drawing.
- Local Codex plugin startup on `SessionStart` and `UserPromptSubmit`.
- Local Codex `PermissionRequest` hook forwarding to StickS3.
- StickS3 approve/cancel handling for Codex permission prompts.
- Hook diagnostics and bridge diagnostics.

Testing:

- A polished public pet-generation pipeline. GIF pet creation is still a work
  in progress.

## Packet Format

The bridge sends compact JSON over BLE:

```json
{
  "state": "busy",
  "tokens": 57832,
  "primary": 1,
  "secondary": 16,
  "primary_resets_at": 1778673005,
  "secondary_resets_at": 1779159360,
  "now": 1778671200
}
```

| Field | Meaning |
| --- | --- |
| `state` | Pet state: `busy`, `idle`, `completed`, `attention`, `dizzy`, `heart`, or `sleep` |
| `tokens` | Total token usage value read by the bridge |
| `primary` | 5-hour usage percentage |
| `secondary` | 7-day usage percentage |
| `primary_resets_at` | Unix timestamp for primary reset |
| `secondary_resets_at` | Unix timestamp for secondary reset |
| `now` | Sender timestamp |

## GIF Character Pack Format

A character pack is a folder containing `manifest.json` and GIF files.

Pet state meanings:

| State | Meaning |
| --- | --- |
| `sleep` | Codex has not been used for a long time |
| `idle` | Normal state |
| `busy` | Codex is running |
| `attention` | Codex sent a permission request |
| `completed` | Task completed |
| `celebrate` | Reserved for pet upgrades; currently not called |
| `dizzy` | Triggered by shaking the device |
| `heart` | Triggered by pressing B on the normal screen |

Example:

```json
{
  "name": "Mao",
  "states": {
    "sleep": "sleep.gif",
    "idle": ["idle_0.gif", "idle_1.gif"],
    "busy": "busy.gif",
    "attention": "attention.gif",
    "completed": "completed.gif",
    "celebrate": "celebrate.gif",
    "dizzy": "dizzy.gif",
    "heart": "heart.gif"
  }
}
```

Place character folders under `data/characters/`, for example:

```text
codex-buddy/data/characters/Mao/
```

To update the pet assets, open Terminal in the `codex-buddy` directory
and run:

```bash
pio run -e m5stack-sticks3 -t uploadfs
```

When flashing firmware or uploading filesystem data, hold the lower-left side
button to enter flashing mode. Short-press twice to power off, and short-press
once to power on.

Recommended source animation target:

- 144x156 frames.
- Transparent background.
- Consistent character design across all states.
- No text, UI elements, shadows, or complex scenery inside the GIF.
- Keep the pack small enough for LittleFS.

## Troubleshooting

Use the full guide in [docs/USAGE.md](docs/USAGE.md#troubleshooting).

Common checks:

```bash
"$HOME/.codex/codex-usage-stick-venv/bin/python" plugins/codex-usage-stick/scripts/start_bridge.py --status
tail -n 20 ~/.codex/codex-usage-bridge/hook.log
tail -n 40 ~/.codex/codex-usage-bridge/bridge.log
```

If Codex shows a hook warning about async hooks, update to this version. The
plugin hooks in this repo are synchronous and quickly start a background bridge.

If first-time Bluetooth pairing fails, or the bridge log shows
`Peer removed pairing information`, reset the macOS BLE pairing record:

1. Open macOS `System Settings -> Bluetooth`.
2. Find the `Codex-XXXX` device and choose `Forget This Device`.
3. Turn Mac Bluetooth off and on again.
4. Restart the StickS3.
5. Submit a prompt in Codex to let the plugin reconnect.

## Credits

Made by OpenELAB Cris.

Forked from the Claude Desktop Buddy reference firmware by Felix Rieseberg and
Anthropic.

## License

This fork keeps the upstream project license. See [LICENSE](LICENSE).
