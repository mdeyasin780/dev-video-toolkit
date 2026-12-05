# 2026-12-05: Media quality gates for editor/developer workflows

## Research summary

Modern media pipelines increasingly move validation earlier: before an editor imports a handoff and before CI or an automation job publishes an artifact. This reduces late discovery of unreadable, undersized, silent, or unexpectedly short clips. The useful open-source pattern is a small, explainable gate that consumes machine-readable metadata and returns a process status that automation can understand.

- [FFprobe documentation](https://ffmpeg.org/ffprobe.html) describes `ffprobe` as producing human- and machine-readable multimedia information, including container and stream details, and documents JSON output, `-show_format`, and `-show_streams`.
- [GitHub Actions: Setting exit codes for actions](https://docs.github.com/actions/creating-actions/setting-exit-codes-for-actions) documents that exit code `0` means success and any nonzero exit code means failure. That makes a CLI exit status a portable CI quality-gate contract.
- The existing toolkit already creates inventory JSON and records unreadable media as an `error`, so a new feature can add policy checks without rescanning or altering source footage.

## Implemented feature

`media_gate.py` validates inventory JSON using configurable rules:

- minimum duration in seconds;
- minimum width and height;
- required audio stream;
- inventory errors and missing duration as explicit failures.

It emits a JSON report with per-asset reason codes and a summary. It returns `0` when every asset passes, `1` when an asset fails, and `2` when the inventory cannot be read or parsed. It never copies, transcodes, uploads, or modifies media.

This is an original dependency-free implementation. It uses the repository’s own inventory schema and delegates media inspection to the separately installed FFmpeg/ffprobe project; no third-party source code is bundled.

## Limitations

The checks are metadata preflight rules, not a complete broadcast QC system. They do not decode every frame, measure loudness, verify color, or guarantee a platform-specific delivery pass. Teams should set thresholds from the actual edit or delivery specification and review the JSON report.
