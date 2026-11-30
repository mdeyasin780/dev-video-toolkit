#!/usr/bin/env python3
"""Export a media inventory as a simple OpenTimelineIO-compatible timeline."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _rational_time(value: float, rate: float) -> dict[str, Any]:
    return {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": round(value * rate, 3)}


def _time_range(duration: float, rate: float) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "start_time": _rational_time(0, rate),
        "duration": _rational_time(duration, rate),
    }


def _file_url(filename: str) -> str:
    path = Path(filename).expanduser().resolve()
    return path.as_uri()


def timeline_from_inventory(
    records: list[dict[str, Any]],
    *,
    name: str = "Media Inventory Timeline",
    rate: float = 24.0,
) -> dict[str, Any]:
    """Build a sequential video-track timeline from readable inventory records."""
    if rate <= 0:
        raise ValueError("rate must be greater than zero")
    clips: list[dict[str, Any]] = []
    for record in records:
        duration = record.get("duration_seconds")
        filename = record.get("file")
        if "error" in record or not filename or duration is None:
            continue
        duration = float(duration)
        if duration < 0:
            continue
        clips.append({
            "OTIO_SCHEMA": "Clip.2",
            "name": record.get("filename") or Path(str(filename)).name,
            "media_reference": {
                "OTIO_SCHEMA": "ExternalReference.1",
                "target_url": _file_url(str(filename)),
                "available_range": _time_range(duration, rate),
            },
            "source_range": _time_range(duration, rate),
        })
    return {
        "OTIO_SCHEMA": "Timeline.1",
        "name": name,
        "global_start_time": _rational_time(0, rate),
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "name": "Tracks",
            "children": [{
                "OTIO_SCHEMA": "Track.1",
                "name": "Video 1",
                "kind": "Video",
                "children": clips,
            }],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Export media inventory JSON as an OTIO-compatible timeline.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--name", default="Media Inventory Timeline")
    parser.add_argument("--rate", type=float, default=24.0, help="Timeline frame rate (default: 24)")
    args = parser.parse_args()
    try:
        records = json.loads(args.inventory.read_text())
        result = timeline_from_inventory(records, name=args.name, rate=args.rate)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not export timeline: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
