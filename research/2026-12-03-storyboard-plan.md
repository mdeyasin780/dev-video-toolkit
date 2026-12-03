# 2026-12-03 research: storyboard thumbnail planning

FFmpeg's official filter documentation describes filter graphs and frame-processing capabilities that can be used to extract representative frames. A contact sheet or storyboard is a practical editor handoff because it lets an editor review footage visually before opening every source file.

The new utility is intentionally a planning layer. It calculates interior timestamps, avoids the first and last frame, and emits explicit FFmpeg commands without executing them. This keeps the repository safe for unattended runs and avoids overwriting source media. Users can review or adapt the commands for their own naming, codec, and storage policy.

The repository's existing inventory metadata supplies duration and video presence, so no additional third-party dependency or proprietary editor code is needed.

Source:

- https://ffmpeg.org/ffmpeg-filters.html
