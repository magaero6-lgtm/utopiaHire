from __future__ import annotations

import argparse
import subprocess
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="UtopiaHire developer helper")
    parser.add_argument("command", choices=["serve", "migrate"], help="Command to execute")
    args = parser.parse_args()

    if args.command == "serve":
        subprocess.run([sys.executable, "start_backend.py"], check=True)
    elif args.command == "migrate":
        # Use module invocation to avoid PATH issues with alembic.exe on Windows
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)


if __name__ == "__main__":
    main()
