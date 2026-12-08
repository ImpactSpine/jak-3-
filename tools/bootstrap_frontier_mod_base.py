#!/usr/bin/env python3
"""Bootstrap a pinned Jak 3 OpenGOAL mod-base checkout and stage Forgotten Frontier.

This downloads source code only. It does not download a game ISO, compile OpenGOAL,
build a DGO, create a release archive, or launch the game.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

BASE_URL = "https://github.com/whozghiar/jak-project.git"
BASE_BRANCH = "master-dev"
BASE_COMMIT = "693a6e9a6808d9585e71016584f691b73401f0b3"
ROOT = Path(__file__).resolve().parents[1]
STAGER = ROOT / "tools" / "prepare_frontier.py"


def run(command: list[str], cwd: Path | None = None) -> None:
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def validate_destination(destination: Path) -> None:
    if destination.exists():
        raise SystemExit(
            f"Destination already exists: {destination}\n"
            "Choose a new, empty path. The bootstrapper never overwrites an existing checkout."
        )
    if not destination.parent.is_dir():
        raise SystemExit(f"Destination parent directory does not exist: {destination.parent}")


def bootstrap(destination: Path, check_only: bool = False) -> None:
    destination = destination.expanduser().resolve()
    validate_destination(destination)
    if not STAGER.is_file():
        raise SystemExit(f"Missing staging helper: {STAGER}")

    run([
        "git", "clone", "--filter=blob:none", "--depth", "1", "--no-checkout",
        "--single-branch", "--branch", BASE_BRANCH, BASE_URL, str(destination)
    ])
    run(["git", "fetch", "--depth", "1", "origin", BASE_COMMIT], cwd=destination)
    run(["git", "checkout", "--detach", BASE_COMMIT], cwd=destination)

    actual = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=destination, check=True,
        capture_output=True, text=True
    ).stdout.strip()
    if actual != BASE_COMMIT:
        raise SystemExit(f"Base revision mismatch: expected {BASE_COMMIT}, got {actual}")

    mode = ["--check"] if check_only else []
    run([sys.executable, str(STAGER), str(destination), *mode])
    print()
    print(f"Jak 3 mod base pinned at {BASE_COMMIT}")
    if check_only:
        print("Read-only preflight passed. No Frontier files were staged.")
    else:
        print("Forgotten Frontier source staged into the separate mod-base checkout.")
        print("Next: use docs/FIRST_BOOT_JAK3.md in the Forgotten Frontier source repository; after bootstrap, skip its manual copy/registration steps and continue at Build.")
    print("The user's vanilla Jak 3 installation and this repository were not modified.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory for the separate Jak 3 mod-base checkout")
    parser.add_argument("--check-only", action="store_true", help="Clone the pinned base and run read-only Frontier preflight")
    args = parser.parse_args()
    try:
        bootstrap(args.destination, args.check_only)
    except FileNotFoundError as exc:
        raise SystemExit(f"Required executable not found: {exc.filename}") from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Command failed with exit code {exc.returncode}: {exc.cmd}") from exc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
