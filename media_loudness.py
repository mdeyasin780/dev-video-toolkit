#!/usr/bin/env python3
"""Evaluate FFmpeg loudnorm measurements against delivery targets."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _number(value: Any) -> float | None:
    try:
        number = float(value)
        return number if number == number else None
    except (TypeError, ValueError):
        return None


def assess_loudness(
    record: dict[str, Any],
    *,
    target_i: float = -16.0,
    tolerance_i: float = 1.0,
    max_true_peak: float = -1.0,
) -> dict[str, Any]:
    """Return an explainable loudness status from loudnorm-style measurements."""
    integrated = _number(record.get("input_i", record.get("measured_I")))
    true_peak = _number(record.get("input_tp", record.get("measured_TP")))
    reasons: list[str] = []
    if integrated is None:
        reasons.append("missing_integrated_loudness")
    elif abs(integrated - target_i) > tolerance_i:
        reasons.append("integrated_loudness_out_of_range")
    if true_peak is None:
        reasons.append("missing_true_peak")
    elif true_peak > max_true_peak:
        reasons.append("true_peak_too_high")
    return {
        "file": record.get("file"),
        "status": "review" if reasons else "pass",
        "integrated_lufs": integrated,
        "true_peak_dbtp": true_peak,
        "reasons": reasons,
    }


def loudness_report(
    records: list[dict[str, Any]],
    *,
    target_i: float = -16.0,
    tolerance_i: float = 1.0,
    max_true_peak: float = -1.0,
) -> dict[str, Any]:
    assets = [assess_loudness(record, target_i=target_i, tolerance_i=tolerance_i, max_true_peak=max_true_peak) for record in records]
    summary = {"total": len(assets), "pass": 0, "review": 0}
    for asset in assets:
        summary[asset["status"]] += 1
    return {
        "targets": {"integrated_lufs": target_i, "tolerance_lufs": tolerance_i, "max_true_peak_dbtp": max_true_peak},
        "summary": summary,
        "assets": assets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate loudnorm measurement JSON records.")
    parser.add_argument("measurements", type=Path, help="JSON list containing loudnorm measurement fields")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--target-lufs", type=float, default=-16.0)
    parser.add_argument("--tolerance-lufs", type=float, default=1.0)
    parser.add_argument("--max-true-peak", type=float, default=-1.0)
    args = parser.parse_args()
    try:
        records = json.loads(args.measurements.read_text())
        result = loudness_report(records, target_i=args.target_lufs, tolerance_i=args.tolerance_lufs, max_true_peak=args.max_true_peak)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Could not read loudness measurements: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
