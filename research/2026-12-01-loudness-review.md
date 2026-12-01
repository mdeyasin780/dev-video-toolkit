# 2026-12-01 research: loudness compliance review

FFmpeg's official `loudnorm` filter implements EBU R128 loudness normalization and supports integrated loudness, loudness range, maximum true peak, and single- or double-pass workflows. Adobe's current Media Encoder documentation likewise describes loudness correction, true-peak limits, and loudness reports for broadcast delivery.

The contribution adds a safe analysis-only report. It evaluates loudnorm-style measurement JSON and does not alter media or claim that one target fits every platform. The default target is -16 LUFS integrated loudness with a one-LU tolerance and -1 dBTP maximum true peak; users can override these values for their delivery specification.

GitHub's workflow-artifact guidance supports preserving generated analysis output after a CI run. The current repository remains dependency-free, so the report can be generated locally and optionally uploaded by a future workflow without adding a runtime package.

Sources:

- https://ffmpeg.org/ffmpeg-filters.html
- https://helpx.adobe.com/media-encoder/desktop/encoding-and-exporting/automatic-loudness-correction.html
- https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
