# Changelog

## 2026-12-05

- Added `media_gate.py` for dependency-free media quality gates over inventory JSON.
- Added configurable duration, resolution, audio-presence, and inventory-error checks with CI-friendly exit codes, tests, and official-source research documentation.

## 2026-12-04

- Added `media_verify.py` to verify copied media against SHA-256 manifests.
- Added match, mismatch, missing, unreadable, and invalid-manifest statuses with tests and research documentation.

## 2026-12-03

- Added `media_storyboard.py` to plan representative interior thumbnail timestamps.
- Added explicit FFmpeg extraction commands without executing or overwriting source media.
- Added tests, README usage, and official-source storyboard research notes.

## 2026-12-02

- Added `media_hash.py` to create incremental SHA-256 integrity manifests for inventory assets.
- Added explicit missing and unreadable statuses, base-directory support, tests, and research documentation.

## 2026-12-01

- Added `media_loudness.py` for analysis-only loudness and true-peak compliance review.
- Added configurable integrated loudness target, tolerance, and maximum true-peak thresholds.
- Added tests, README usage, and official-source research notes without modifying source media.

## 2026-11-30

- Added `media_timeline.py` to export inventory records as a minimal OTIO-compatible timeline.
- Added external `file://` media references, sequential video clips, configurable frame rate, and filtering of unreadable records.
- Added tests, documentation, and source-backed OpenTimelineIO research notes without bundling third-party code.

## 2026-11-29

- Added `media_proxy.py` to identify explainable proxy candidates from inventory metadata.
- Added configurable resolution, file-size, and bitrate thresholds without changing source media.
- Added unit tests, README usage, and source-backed research notes.

## 2026-11-28

- Added `media_diff.py` to compare two inventory snapshots.
- Added detection for added, removed, changed, and unchanged assets.
- Added tests and documented a repeatable footage handoff workflow.

## 2026-11-27

- Added GitHub Actions CI for Python 3.10, 3.11, 3.12, and 3.13.
- Added module compilation checks and automated unit-test execution on pushes and pull requests.
- Limited the workflow token to read-only repository contents.
