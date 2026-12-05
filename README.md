# Media Inspector CLI

[![CI](https://github.com/mdeyasin780/dev-video-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/mdeyasin780/dev-video-toolkit/actions/workflows/ci.yml)

A small, original developer utility for video editors: inspect one or more media files with `ffprobe` and export a stable JSON or CSV report for asset tracking and batch workflows.

## Features

- Reports container format, duration, size, bitrate, video and audio streams.
- Supports multiple files in one command.
- Emits JSON by default and compact CSV with `--csv`.
- Keeps the core implementation dependency-free; only FFmpeg/`ffprobe` is required.

## Recursive asset inventory

For a footage folder, `media_inventory.py` scans nested directories and creates a machine-readable inventory. This is useful for editor hand-offs, batch review, and automation or agent workflows.

```bash
python3 media_inventory.py ./footage > footage-inventory.json
python3 media_inventory.py ./footage --extensions mp4 mov webm > footage-inventory.json
```

Unreadable media is recorded with an `error` field instead of stopping the entire inventory run.

## Compare two inventory snapshots

Use `media_diff.py` to identify new, removed, changed, and unchanged assets between two scans. Compare snapshots generated from the same footage root so their `file` paths remain stable.

```bash
python3 media_inventory.py ./footage > inventory-before.json
# Add, remove, or replace footage, then scan again.
python3 media_inventory.py ./footage > inventory-after.json
python3 media_diff.py inventory-before.json inventory-after.json -o inventory-diff.json
```

The diff output contains a summary plus the full before/after records for changed assets. This makes it suitable for editor handoffs, review checklists, and automated pipeline decisions.

## Proxy readiness analysis

Use `media_proxy.py` to flag footage that may benefit from a proxy workflow. It uses explainable metadata thresholds: 1920 pixels on the long edge, 500 MB file size, or 50 Mbps bitrate by default. It does not transcode, overwrite, or upload media, and it never treats an audio-only asset as a proxy candidate.

```bash
python3 media_proxy.py footage-inventory.json -o proxy-review.json
python3 media_proxy.py footage-inventory.json --min-long-edge 2560 --min-size-mb 1000 --min-bitrate-mbps 80
```

The JSON report includes the thresholds, counts, status for every asset, and reason codes such as `high_resolution`, `large_file`, and `high_bitrate`. Thresholds are recommendations rather than hardware-specific guarantees, so review them against the target editing system before transcoding.

## Timeline handoff

Use `media_timeline.py` to export readable inventory records as a minimal OpenTimelineIO-compatible JSON timeline. The exporter creates one sequential video track, references source media with `file://` URLs, preserves durations, and skips unreadable records. It does not copy media or require the OpenTimelineIO package.

```bash
python3 media_timeline.py footage-inventory.json --name "Monday Rushes" --rate 24 -o rushes.otio
```

The output is intended as an interchange starting point. Validate it in the target editor or OTIO adapter before using it in a production conform, especially when the project contains multiple tracks, speed changes, transitions, or timecode.

## Loudness compliance review

Use `media_loudness.py` to review JSON measurements produced by FFmpeg's `loudnorm` filter. The report checks integrated loudness and true peak without changing the source media. Defaults are -16 LUFS with a one-LU tolerance and -1 dBTP maximum true peak; override them for the actual delivery specification.

```bash
python3 media_loudness.py loudnorm-measurements.json -o loudness-review.json
python3 media_loudness.py loudnorm-measurements.json --target-lufs -14 --max-true-peak -1
```

The input is a JSON list with `file`, `input_i`/`measured_I`, and `input_tp`/`measured_TP` fields. Each asset receives `pass` or `review` plus reason codes, so missing measurements are not silently treated as compliant. This is an analysis report, not a substitute for the target platform's delivery specification.

## Media integrity manifest

Use `media_hash.py` to create a local SHA-256 manifest for an inventory. It reads each file incrementally, records its digest and current size, and reports missing or previously unreadable assets without uploading or modifying media.

```bash
python3 media_hash.py footage-inventory.json --base-dir . -o footage-sha256.json
```

This is useful after copying footage between drives or handing it to another editor. A matching hash supports integrity checking, but it is not a malware scan, cryptographic signature, or proof that media is safe; verify the manifest through a trusted workflow before relying on it.

Verify a copied folder against the manifest without modifying any media:

```bash
python3 media_verify.py footage-sha256.json --base-dir /path/to/copied-footage -o verification.json
```

The result distinguishes `match`, `mismatch`, `missing`, `unreadable`, and `invalid_manifest`. A mismatch means the bytes differ from the recorded manifest; it is not a security verdict.

## Media quality gate

Use `media_gate.py` as a deterministic preflight or CI gate over an inventory. It checks minimum duration, dimensions, audio presence, and inventory errors without changing source media. It prints a JSON report and returns exit code `1` when any asset fails, which lets GitHub Actions or another shell pipeline stop on bad inputs.

```bash
python3 media_gate.py footage-inventory.json --min-duration 1 --min-width 1920 --min-height 1080 --require-audio -o quality-report.json
```

Rules default to zero/no minimum, so teams can adopt only the checks required by a delivery specification. A missing duration is always reported as a failure; review the report before relaxing rules for unusual source formats.

## Storyboard thumbnail plan

Use `media_storyboard.py` to create a review plan with evenly spaced interior timestamps and explicit FFmpeg commands for each video asset. It does not execute FFmpeg or write thumbnails, so you can review the plan before choosing output names and storage locations.

```bash
python3 media_storyboard.py footage-inventory.json --count 6 --output-dir storyboard -o storyboard-plan.json
```

The plan skips unreadable and audio-only records and avoids the first and last frame, which are often less useful for a visual overview. Run the emitted commands only after checking the paths and output policy for the project.

## Markdown handoff report

Turn an inventory into a concise report for a client, editor, or issue tracker:

```bash
python3 media_report.py footage-inventory.json --title "Monday Footage" -o footage-report.md
```

The report includes asset counts, duration, codecs, resolution, and a separate section for files that need attention.

## Requirements

- Python 3.10+
- FFmpeg installed and available as `ffprobe` on `PATH`

## Usage

```bash
python3 media_inspector.py input.mp4
python3 media_inspector.py clips/*.mov --csv > media-report.csv
```

## Development and CI

Run the same checks locally that GitHub Actions runs automatically on every push and pull request:

```bash
python3 -m compileall -q media_inspector.py media_inventory.py media_report.py media_diff.py media_proxy.py media_timeline.py media_loudness.py media_hash.py media_verify.py media_storyboard.py media_gate.py tests
python3 -m unittest discover -s tests -v
```

The CI workflow tests Python 3.10 through 3.13. See [CHANGELOG.md](CHANGELOG.md) for project history.

## License and provenance

This repository is an original implementation created for the repository owner. It is released under the MIT License. It does not copy code, assets, or documentation from the existing `ETFinix-Tool` repository. The tool delegates media parsing to the separately installed FFmpeg project; FFmpeg remains under its own license.
