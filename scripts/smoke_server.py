"""Khởi động runner với key giả, kiểm tra UI localhost, không kết nối phiên AI."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    log = ROOT / "logs/server-smoke.log"
    log.parent.mkdir(exist_ok=True)
    with log.open("w", encoding="utf-8") as output:
        proc = subprocess.Popen(
            [sys.executable, "-m", "voice_agent.bot", "--host", "127.0.0.1", "--port", str(port)],
            cwd=ROOT,
            env={
                **os.environ,
                "OPENAI_API_KEY": "sk-smoke-not-a-real-key",
                "OPENROUTER_API_KEY": "sk-smoke-not-a-real-key",
                "PYTHONIOENCODING": "cp1252",
            },
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 40
            while time.monotonic() < deadline and proc.poll() is None:
                try:
                    with urlopen(f"http://127.0.0.1:{port}/client", timeout=2) as response:
                        body = response.read()
                        if response.status == 200 and b"<html" in body.lower():
                            print("PASS: /client serves HTML; no AI session or API call created.")
                            return 0
                except (URLError, TimeoutError):
                    pass
                time.sleep(0.3)
            print("FAIL: browser UI not ready; inspect logs/server-smoke.log")
            return 1
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    raise SystemExit(main())
