#!/usr/bin/env python3
"""Verify media files against a SHA-256 manifest."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from media_hash import sha256_file


def verify_asset(asset: dict[str, Any], *, base_dir: Path = Path(".")) -> dict[str, Any]:
    filename = asset.get("file")
    expected = asset.get("sha256")
    result = {"file": filename}
    if not filename or not expected:
        return {**result, "status": "invalid_manifest", "reason": "missing_file_or_sha256"}
    path = Path(str(filename))
    path = path if path.is_absolute() else base_dir / path
    if not path.is_file():
        return {**result, "status": "missing", "reason": "file_not_found"}
    try:
        actual = sha256_file(path)
    except OSError as exc:
        return {**result, "status": "unreadable", "reason": str(exc)}
    status = "match" if actual == expected else "mismatch"
    return {**result, "status": status, "expected_sha256": expected, "actual_sha256": actual}


def verify_manifest(manifest: dict[str, Any], *, base_dir: Path = Path(".")) -> dict[str, Any]:
    assets = [verify_asset(asset, base_dir=base_dir) for asset in manifest.get("assets", [])]
    summary = {"total": len(assets), "match": 0, "mismatch": 0, "missing": 0, "unreadable": 0, "invalid_manifest": 0}
    for asset in assets:
        summary[asset["status"]] += 1
    return {"algorithm": manifest.get("algorithm", "unknown"), "summary": summary, "assets": assets}


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify media files against a SHA-256 manifest.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--base-dir", type=Path, default=Path("."), help="Base directory for relative manifest paths")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        result = verify_manifest(manifest, base_dir=args.base_dir)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not verify manifest: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
