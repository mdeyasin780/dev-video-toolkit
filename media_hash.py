#!/usr/bin/env python3
"""Create SHA-256 integrity records for media inventory assets."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def sha256_file(path: Path, *, chunk_size: int = 1024 * 1024) -> str:
    """Hash a file incrementally so large media is not loaded into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def hash_record(record: dict[str, Any], *, base_dir: Path = Path(".")) -> dict[str, Any]:
    """Return a stable integrity status for one inventory record."""
    filename = record.get("file")
    result = {"file": filename}
    if "error" in record:
        return {**result, "status": "unreadable", "reason": "inventory_error"}
    if not filename:
        return {**result, "status": "missing", "reason": "missing_file_path"}
    path = Path(str(filename))
    path = path if path.is_absolute() else base_dir / path
    if not path.is_file():
        return {**result, "status": "missing", "reason": "file_not_found"}
    try:
        return {
            **result,
            "status": "hashed",
            "sha256": sha256_file(path),
            "size_bytes": path.stat().st_size,
        }
    except OSError as exc:
        return {**result, "status": "unreadable", "reason": str(exc)}


def hash_inventory(records: list[dict[str, Any]], *, base_dir: Path = Path(".")) -> dict[str, Any]:
    assets = [hash_record(record, base_dir=base_dir) for record in records]
    summary = {"total": len(assets), "hashed": 0, "missing": 0, "unreadable": 0}
    for asset in assets:
        summary[asset["status"]] += 1
    return {"algorithm": "sha256", "summary": summary, "assets": assets}


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a SHA-256 manifest from media inventory JSON.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--base-dir", type=Path, default=Path("."), help="Base directory for relative inventory paths")
    args = parser.parse_args()
    try:
        records = json.loads(args.inventory.read_text())
        result = hash_inventory(records, base_dir=args.base_dir)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not hash inventory: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
