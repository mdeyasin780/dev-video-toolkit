#!/usr/bin/env python3
"""Plan representative thumbnail frames from a media inventory."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def sample_timestamps(duration: float, count: int) -> list[float]:
    """Return evenly spaced interior timestamps, avoiding the first and last frame."""
    if duration < 0:
        raise ValueError("duration must not be negative")
    if count < 1:
        raise ValueError("count must be at least one")
    return [round(duration * index / (count + 1), 3) for index in range(1, count + 1)]


def storyboard_plan(records: list[dict[str, Any]], *, count: int = 6, output_dir: str = "storyboard") -> dict[str, Any]:
    """Create extraction plans for readable video records without running FFmpeg."""
    assets: list[dict[str, Any]] = []
    for record in records:
        duration = record.get("duration_seconds")
        filename = record.get("file")
        video = record.get("video") or {}
        if "error" in record or not filename or duration is None or not video.get("width"):
            continue
        stem = Path(str(record.get("filename") or filename)).stem
        frames = []
        for index, timestamp in enumerate(sample_timestamps(float(duration), count), start=1):
            output = str(Path(output_dir) / f"{stem}-{index:02d}.jpg")
            frames.append({
                "timestamp_seconds": timestamp,
                "output": output,
                "command": ["ffmpeg", "-ss", f"{timestamp:.3f}", "-i", str(filename), "-frames:v", "1", output],
            })
        assets.append({"file": filename, "filename": record.get("filename"), "frames": frames})
    return {"frame_count_per_asset": count, "output_dir": output_dir, "summary": {"assets": len(assets), "frames": sum(len(asset["frames"]) for asset in assets)}, "assets": assets}


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan representative thumbnails from inventory JSON.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--count", type=int, default=6, help="Frames per video asset (default: 6)")
    parser.add_argument("--output-dir", default="storyboard")
    args = parser.parse_args()
    try:
        records = json.loads(args.inventory.read_text())
        result = storyboard_plan(records, count=args.count, output_dir=args.output_dir)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not create storyboard plan: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
