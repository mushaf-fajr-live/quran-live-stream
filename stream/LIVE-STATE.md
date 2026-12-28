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

## The daily hour (YouTube)

Owned by the live-operations agent, woken daily at 13:00 Cairo.

1. Confirm title, description and privacy on the live entity before dispatching.
2. Dispatch `fajr-live` fresh: `render=true, stream=true, target=youtube, shape=landscape,
   duration=3599.6`. Never stream a stored artifact — a render that predates a segment change
   puts rejected footage back on air.
3. Post the page's first comment (salawat, then the three channel links, two messages) within a
   minute of the broadcast starting, then read it back. Route: `/workspace/RUNBOOK-first-comment.md`.
4. Confirm the run reached "Stream to YouTube" and that the watch page shows a live broadcast.

Cost of one hour, measured 28 Dec 2026: about 61 runner minutes for a run that reuses a render
(60 streaming + ~30 s setup), plus the render when it renders fresh. The repo is public, so
minutes are free.

Facebook stays at scheduled sessions and is not part of this loop.

## First comment: agreed sequence

- 29 Dec: run the hour by hand exactly as today, first comment via the iframe route, read both
  messages back.
- 30 Dec, only if the 29th went clean: build the OAuth route (Google Cloud project,
  `youtube.force-ssl`, one consent by the channel owner, refresh token as a repo secret, a workflow
  step that posts the two messages seconds after the encoder connects). Switch only after a posted
  comment has been read back from the live chat.
- The OAuth pricing must answer two things: exactly what is granted, and what the daily hour does if
  the refresh token is revoked or expires. If the answer is "the comment silently stops", the step
  needs a check that notices a missing comment, not a step that fails quietly.
