# 2026-11-30 research: timeline interchange

OpenTimelineIO is an API and interchange format for editorial cut information. Its documentation describes timelines, clips, tracks, timing, and external media references, while explicitly noting that media itself is not embedded. That makes a small JSON exporter a safe fit for this repository: it creates an interchange manifest but does not copy media or vendor-specific editor code.

The official OpenTimelineIO repository is Apache-2.0 licensed and provides Python bindings plus adapters for formats such as Final Cut Pro XML, AAF, and CMX 3600 EDL. This contribution does not bundle OpenTimelineIO or copy its implementation. It emits a minimal, documented OTIO-compatible JSON structure using only the Python standard library.

Sources:

- https://opentimelineio.readthedocs.io/en/latest/
- https://github.com/AcademySoftwareFoundation/OpenTimelineIO
