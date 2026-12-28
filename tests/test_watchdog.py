"""Isolated checks. No real BLE, hook sockets or Codex account reads."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import signal
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/codex-usage-stick/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True
import codex_usage_ble_bridge as m


def child(folder, mode):
    m.STATE_DIR = folder
    m.SNAPSHOT_CACHE_PATH = folder / "snapshot"
    sys.argv = ["worker", "--verbose", "--no-approval-proxy", "--interval", "0.15",
                "--chunk-delay", "0", "--hook-approval-sock", str(folder / "unused.sock")]
    if mode == "once":
        sys.argv.append("--once")
    if mode == "dry":
        sys.argv += ["--once", "--dry-run"]
    if mode in ("stall", "hang", "read"):
        m._usage_deadline = lambda args: 1

    class Client:
        def __init__(self, dev, timeout):
            self.buffer = b""
            self.count = 0

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def start_notify(self, *args):
            pass

        async def write_gatt_char(self, uuid, chunk, response):
            assert response and uuid == m.NUS_RX_UUID
            if chunk == b'\n{"prompt":null}\n':
                assert mode not in ("once", "dry")
                print("reset prompt", flush=True)
                return
            self.buffer += chunk
            if (mode in ("hang", "long") or (mode == "stall" and self.count >= 12)) and len(self.buffer) > 20:
                print("stuck on partial write", flush=True)
                await asyncio.Event().wait()
            if self.buffer.endswith(b"\n"):
                packet = json.loads(self.buffer)
                assert packet["primary"] == 13 and packet["secondary"] == 32
                self.count += 1
                self.buffer = b""

    async def fake_io(*args):
        pass

    def usage(args):
        if mode == "read":
            time.sleep(15)
        now = int(time.time())
        return m.UsageSnapshot(123, 13, 32, now + 60, now + 600, Path("mock"), now, None, None)

    m.read_usage = usage
    m.BleakClient = Client
    m.BleakScanner = object()
    m.find_device = fake_io
    m.CodexApprovalProxy.start_ipc_server = fake_io
    m.CodexApprovalProxy.close_ipc_server = fake_io
    raise SystemExit(m.main())


@unittest.skipUnless(hasattr(signal, "SIGALRM"), "requires POSIX alarms")
class WatchdogTest(unittest.TestCase):
    def test_deadline(self):
        from unittest.mock import patch
        def deadline(*flags):
            return m._usage_deadline(m.build_parser().parse_args(flags))
        with tempfile.TemporaryDirectory() as temp, patch.object(m, "STATE_DIR", Path(temp)), patch.dict(os.environ):
            key = "CODEX_USAGE_STICK_SUPERVISOR_PID"
            os.environ.pop(key, None)
            self.assertEqual(deadline(), 0)
            pid = Path(temp) / "bridge.pid"
            pid.write_text("bad pid")
            self.assertEqual(deadline(), 0)
            os.environ[key] = str(os.getppid())
            self.assertEqual(deadline(), 60)
            pid.write_text(str(os.getppid()))
            os.environ[key] = str(os.getpid())
            self.assertEqual(deadline(), 0)
            del os.environ[key]
            self.assertEqual(deadline("--scan-timeout", "3"), 60)
            self.assertGreater(deadline("--interval", "105"), 105)
            self.assertGreater(deadline("--scan-timeout", "40"), 100)
            for option in ("--once", "--pair", "--dry-run", "--test-approval"):
                self.assertEqual(deadline(option), 0)

    def test_subprocesses(self):
        with tempfile.TemporaryDirectory() as temp:
            for mode in ("once", "dry", "stall", "hang", "read"):
                with self.subTest(mode=mode):
                    p = subprocess.run([sys.executable, "-B", __file__, "--child", temp, mode],
                                       env=dict(os.environ, CODEX_USAGE_STICK_SUPERVISOR_PID=str(os.getpid())),
                                       capture_output=True, text=True, timeout=12)
                    normal = mode in ("once", "dry")
                    self.assertEqual(p.returncode, 0 if normal else 124, p.stderr)
                    self.assertEqual("Usage send timed out" in p.stderr, not normal)
                    self.assertEqual("reset prompt" in p.stdout, not normal)
                    self.assertEqual(p.stdout.count("sent {"), {"once": 1, "stall": 12}.get(mode, 0))
                    if mode == "dry":
                        self.assertEqual(json.loads(p.stdout)["primary"], 13)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(Path(sys.argv[2]), sys.argv[3])
    else:
        unittest.main()
