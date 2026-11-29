#!/usr/bin/env python3
"""Recommend proxy candidates from a media inventory JSON file."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def proxy_assessment(
    record: dict[str, Any],
    *,
    min_long_edge: int = 1920,
    min_size_bytes: int = 500_000_000,
    min_bit_rate: int = 50_000_000,
) -> dict[str, Any]:
    """Return an explainable proxy recommendation for one inventory record."""
    if "error" in record:
        return {"file": record.get("file"), "status": "unreadable", "reasons": ["inventory_error"]}

    video = record.get("video") or {}
    width, height = video.get("width"), video.get("height")
    if not width or not height:
        return {"file": record.get("file"), "status": "not_applicable", "reasons": ["no_video_stream"]}

    reasons: list[str] = []
    if max(width, height) >= min_long_edge:
        reasons.append("high_resolution")
    if (record.get("size_bytes") or 0) >= min_size_bytes:
        reasons.append("large_file")
    if (record.get("bit_rate") or 0) >= min_bit_rate:
        reasons.append("high_bitrate")
    return {
        "file": record.get("file"),
        "filename": record.get("filename"),
        "status": "recommended" if reasons else "not_needed",
        "reasons": reasons,
    }


def proxy_report(
    records: list[dict[str, Any]],
    *,
    min_long_edge: int = 1920,
    min_size_bytes: int = 500_000_000,
    min_bit_rate: int = 50_000_000,
) -> dict[str, Any]:
    assessments = [
        proxy_assessment(
            record,
            min_long_edge=min_long_edge,
            min_size_bytes=min_size_bytes,
            min_bit_rate=min_bit_rate,
        )
        for record in records
    ]
    counts = {"total": len(assessments), "recommended": 0, "not_needed": 0, "not_applicable": 0, "unreadable": 0}
    for item in assessments:
        counts[item["status"]] += 1
    return {"thresholds": {"min_long_edge": min_long_edge, "min_size_bytes": min_size_bytes, "min_bit_rate": min_bit_rate}, "summary": counts, "assets": assessments}


def main() -> int:
    parser = argparse.ArgumentParser(description="Find proxy candidates from a media inventory JSON file.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--min-long-edge", type=int, default=1920)
    parser.add_argument("--min-size-mb", type=float, default=500)
    parser.add_argument("--min-bitrate-mbps", type=float, default=50)
    args = parser.parse_args()
    try:
        records = json.loads(args.inventory.read_text())
        result = proxy_report(
            records,
            min_long_edge=args.min_long_edge,
            min_size_bytes=int(args.min_size_mb * 1_000_000),
            min_bit_rate=int(args.min_bitrate_mbps * 1_000_000),
        )
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not read inventory: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
