#!/usr/bin/env python3
"""Validate media inventory records against configurable delivery rules."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def validate_record(
    record: dict[str, Any],
    *,
    min_duration: float = 0.0,
    min_width: int = 0,
    min_height: int = 0,
    require_audio: bool = False,
) -> dict[str, Any]:
    reasons: list[str] = []
    if "error" in record:
        reasons.append("inventory_error")
    duration = record.get("duration_seconds")
    if duration is None:
        reasons.append("missing_duration")
    elif duration < min_duration:
        reasons.append("duration_below_minimum")
    video = record.get("video") or {}
    if min_width and (video.get("width") or 0) < min_width:
        reasons.append("width_below_minimum")
    if min_height and (video.get("height") or 0) < min_height:
        reasons.append("height_below_minimum")
    if require_audio and not (record.get("audio") or {}).get("codec"):
        reasons.append("missing_audio")
    return {
        "file": record.get("file"),
        "status": "fail" if reasons else "pass",
        "reasons": reasons,
    }


def quality_gate(records: list[dict[str, Any]], **rules: Any) -> dict[str, Any]:
    assets = [validate_record(record, **rules) for record in records]
    summary = {"total": len(assets), "pass": 0, "fail": 0}
    for asset in assets:
        summary[asset["status"]] += 1
    return {"rules": rules, "summary": summary, "assets": assets}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate media inventory records as a quality gate.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--min-duration", type=float, default=0.0)
    parser.add_argument("--min-width", type=int, default=0)
    parser.add_argument("--min-height", type=int, default=0)
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()
    try:
        records = json.loads(args.inventory.read_text())
        result = quality_gate(
            records,
            min_duration=args.min_duration,
            min_width=args.min_width,
            min_height=args.min_height,
            require_audio=args.require_audio,
        )
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not validate inventory: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 1 if result["summary"]["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
