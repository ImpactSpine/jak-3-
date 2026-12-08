#!/usr/bin/env python3
"""Validate the OpenGOAL Launcher Mod Source draft and release readiness."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "mod-source/index.json"


def validate(data: dict, require_release: bool = False) -> list[str]:
    errors: list[str] = []
    for field in ("schemaVersion", "sourceName", "lastUpdated", "mods", "texturePacks"):
        if field not in data:
            errors.append(f"missing root field: {field}")
    if data.get("schemaVersion") != "1.0.0":
        errors.append("schemaVersion must be 1.0.0")
    try:
        datetime.fromisoformat(data["lastUpdated"].replace("Z", "+00:00"))
    except (KeyError, AttributeError, ValueError):
        errors.append("lastUpdated must be an ISO-8601 timestamp")

    mods = data.get("mods")
    if not isinstance(mods, dict) or "forgotten-frontier" not in mods:
        return errors + ["mods must contain forgotten-frontier"]
    mod = mods["forgotten-frontier"]
    for field in ("displayName", "description", "authors", "tags", "supportedGames", "versions"):
        if field not in mod:
            errors.append(f"forgotten-frontier missing {field}")
    if mod.get("supportedGames") != ["jak3"]:
        errors.append("Forgotten Frontier must target Jak 3 only")
    if not isinstance(mod.get("authors"), list) or "ImpactSpine" not in mod.get("authors", []):
        errors.append("authors must include ImpactSpine")
    if "externalLink" in mod:
        errors.append("externalLink must not be set: it makes the Launcher open an external browser page")

    versions = mod.get("versions")
    if not isinstance(versions, list):
        errors.append("versions must be a list")
        return errors
    if require_release and not versions:
        errors.append("no installable release: publish a real Jak 3 archive before enabling the Launcher listing")

    for index, version in enumerate(versions):
        prefix = f"versions[{index}]"
        for field in ("version", "publishedDate", "assets"):
            if field not in version:
                errors.append(f"{prefix} missing {field}")
        assets = version.get("assets", {})
        windows = assets.get("windows") if isinstance(assets, dict) else None
        if not isinstance(windows, str) or urlparse(windows).scheme != "https":
            errors.append(f"{prefix}.assets.windows must be a real HTTPS release archive URL")
        try:
            datetime.fromisoformat(version["publishedDate"].replace("Z", "+00:00"))
        except (KeyError, AttributeError, ValueError):
            errors.append(f"{prefix}.publishedDate must be an ISO-8601 timestamp")
        if version.get("supportedGames") != ["jak3"]:
            errors.append(f"{prefix}.supportedGames must contain only jak3")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Require a real installable release archive")
    args = parser.parse_args()
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    errors = validate(data, require_release=args.release)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Launcher Mod Source metadata is valid.")
    if not args.release:
        print("Draft only: no release is published, so do not add this URL to Launcher yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
