# Live state

Current YouTube live entity: **_PJgOxD5tsA**
(`https://studio.youtube.com/video/_PJgOxD5tsA/livestreaming`)

- As of 28 Dec 2026, 20:39 Cairo. The previous entity `yB6W6uQ_KFw` was deleted with the
  two-minute test broadcast and is dead; do not dispatch, bookmark or link against it.
- Deleting rolled the stream to a new entity that kept the same title, description,
  category and Privacy **Public**. Check the title and description on the control room
  before the next real broadcast rather than assuming.
- Stream key: the channel default key, unchanged.

## What renders what

- `stream/compose.py` — 1080x1920 portrait, for Facebook. Segments in `stream/seg/`.
- `stream/compose169.py` — 1920x1080 landscape, for YouTube, with the verse kept inside
  the central 9:16 band so a vertical crop still shows text. Segments in `stream/seg169/`.
- `.github/workflows/fajr.yml` takes a `shape` input: `portrait` (default) or `landscape`.
- Segment sources and the exact windows used are listed at the top of
  `stream/mkseg916.py` and `stream/mkseg169.py`. Every window was checked frame by frame
  for burned-in text, logos, timestamps, watermarks, buildings and people.
- The composed background beds (`stream/bed*.mp4`, `stream/live.mp4`) are build artifacts,
  gitignored, and rebuilt by the render step.
