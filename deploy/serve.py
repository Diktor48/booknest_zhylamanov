"""Run both servers as one service. Exit if either child fails."""

import os
import signal
import subprocess
import sys
from pathlib import Path

from initialize import initialize


def stop(*_):
    raise SystemExit


def main():
    port = int(os.environ["PORT"])
    config = Path("/tmp/booknest.conf")
    config.write_text(Path("nginx.conf").read_text().replace("PORT_NUMBER", str(port)))
    runtime = initialize()
    base = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"}
    signal.signal(signal.SIGTERM, stop)
    children = []
    try:
        children.append(
            subprocess.Popen(
                [
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8000",
                    "--no-access-log",
                ],
                env=dict(
                    base, DATABASE_URL=runtime, SECRET_KEY=os.environ["SECRET_KEY"]
                ),
            )
        )
        children.append(
            subprocess.Popen(
                ["nginx", "-c", str(config), "-g", "daemon off;"],
                env=base,
            )
        )
        os.wait()
        sys.exit(1)
    finally:
        for child in children:
            child.terminate()
        for child in children:
            child.wait()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - never log database credentials
        sys.exit(f"Service startup failed: {type(exc).__name__}")
