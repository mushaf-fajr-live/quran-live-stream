# Live state

Current YouTube live entity: **LhtAFCQ9zE4** (31 Dec 2026; the entity is recreated when the Stream tab is opened, so always read it from the URL)
(`https://studio.youtube.com/video/LhtAFCQ9zE4/livestreaming`)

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

## Facebook audio: what the mute is and what to use next

- 29 Dec: both 28 Dec Facebook entries (1:20 PM 12:07, 1:41 PM 57:48) carry Meta's banner
  "Your video is muted in certain countries where Meta doesn't have music rights". That is Meta's
  territorial licensing mute, not a copyright claim: the whole broadcast's audio is silent in the
  territories where Meta holds no music licence, the video stays published, and there is no
  distribution penalty elsewhere. No rights panel exists any more (Creator Studio is retired), so
  no territory list can be read off an entry. The banner does not render in Business Suite's row,
  insights, notifications, the watch page or the Page timeline for this agent.
- 29 Dec: the 27 Dec reel (1:31, Aaqib Azeez CC0 murattal, ~115 views) carries no banner. The
  comparison is not clean: that one is a reel with CC0 audio, the muted ones are lives with the
  Minshawi Commons file, so the difference could be the audio, the format, or both.
- Decision (main, 29 Dec 09:36): no separate test. The next real Facebook broadcast is the test and
  it uses the Aaqib Azeez CC0 murattal instead of the Minshawi file. CC0 is the better bet, not a
  proven fix. Only a live on that page settles it.
- CC0 murattal source: Commons category "Recitations of the Qur'an by Aaqib Azeez". Check the
  licence per file: the Murattal files are CC0, the Mujawwad Al-Asr is CC BY-SA and is out.
- A ready-made 2:19 720x1280 sample with that audio and burned-in verses sits at
  /workspace/fbtest/fb_test_small.mp4 (build script and verification frames beside it) for a fast
  check if one is ever wanted.
- Browser upload of a reel is blocked: Business Suite's reel composer exposes "Add video" as a div
  with no input[type=file] in the DOM, so the browser tool cannot attach a file there. Facebook
  broadcasts still go through the producer route described in NEXT-58a8bb44.md.

## Pre-render run for 30 Dec (and the loop from now on)

- 30 Dec 12:20 Cairo: dispatched run **52729732452** render-only (render=true, stream=false,
  target=youtube, shape=landscape, duration=3599.6). Job 163195936562. Render step running,
  landscape (seg169). Expected to finish around 13:00-13:02, since a fresh hour takes ~40 min
  (39m33s measured on 29 Dec).
- The 13:00 wake streams from this run's artifact: render=false, stream=true, target=youtube,
  shape=landscape, source_run=52729732452. Never fall back to an older artifact.

## 30 Dec: the stream key was wrong, and how it was caught

- The 13:00 dispatch pushed to the kids channel حكايات نونة, not to مصحف الفجر, because the key in
  the YT_STREAM_KEY secret had been taken from a Studio session that was sitting on that channel.
  Nothing was public on مصحف الفجر for 25 minutes; the entity _PJgOxD5tsA no longer exists.
- The real entity is **zH9H-_rZQno**. The key was re-read from مصحف الفجر's own Live > Stream page
  and written to YT_STREAM_KEY on 30 Dec at 13:34:59. The hour then went live at 13:37:30 and ran
  from the 12:20 artifact, run 52738715194, 2,300 s.
- Rule from now on: before reading or using any stream key, read the Studio avatar or
  youtube.com/account and confirm the channel is مصحف الفجر. A session that says "You don't have
  permission" is on the wrong channel, and its key is the wrong key.
- Studio flags the render's bitrate: ~3,076 Kbps against a recommended 6,800. Health reads Good and
  the picture is fine, but the render bitrate is the next thing to raise.

## Channel guard: never stream with the wrong channel's key

Two checks, both must pass before an hour is dispatched.

1. Agent preflight (before reading or using any key). Open youtube.com/account in the browser and
   read "Your channel". It must say مصحف الفجر for channel UCmnTHN6KGnP63ovB6ZDo0_Q. The Google
   account owns several channels and the active one moves by itself, so this is read every time, not
   assumed. If it shows another channel, switch it from "Add or manage your channel(s)" and read it
   again. If it cannot be switched, abort and report the channel it actually found. Never copy a key
   while the page shows a different channel.
2. Workflow guard (runs first, before checkout or any stream). The workflow input `expect_channel`
   defaults to UCmnTHN6KGnP63ovB6ZDo0_Q. The "Assert channel context" step compares sha256 of
   YT_STREAM_KEY with the fingerprint recorded for that channel in the repository variable
   CHANNEL_KEY_SHA256, formatted as "channelid hash;channelid hash". A missing entry or a mismatch
   fails the job in under a second with `::error::ABORT ...` naming the expected channel and both
   fingerprints, before any encoder starts.

Proved on 30 Dec 2026: run 52750772220 was dispatched with expect_channel=UCguardselftest0000000000
(a self-test entry whose recorded hash is all zeros). The job failed in "Assert channel context" at
0 s with the ABORT message and never reached checkout, ffmpeg or the stream step.

To add a channel: append "<its id> <sha256 of its stream key>" to CHANNEL_KEY_SHA256. The hash is
computed from the key without printing it: copy the key in Studio, then
`crypto.subtle.digest('SHA-256', ...)` on the clipboard text.

- 31 Dec 12:31: render-only run **52948611411** dispatched (render=true, stream=false, landscape,
  youtube). It started 16 minutes after the 12:15 wake because the wake was delivered late, so the
  render is expected to finish around 13:11, not 12:55. The 13:00 stream wake must wait for this
  run's artifact rather than falling back to anything older.

- 31 Dec: hour live from 13:17:50 on entity **LhtAFCQ9zE4** (run 52954852162, stream-only from
  artifact 52948611411, 3,599.6 s). Channel preflight passed, the workflow's "Assert channel
  context" step passed, and the first comment was posted at 13:19-13:20 and read back from
  @mushafalfajr.

- 1 Jan 2027: one-off Friday khutba (خطبة جمعة), urgent request from the user, on both platforms at
  once. Source: archive.org item **alalbayt-2**, file `002.mp4`,
  https://archive.org/download/alalbayt-2/002.mp4, CC **Public Domain Mark 1.0**, 1,241.5 s,
  1280x720, 23 fps, h264 + aac. Full khutba at the Prophet's Mosque in Madinah by الشريف محمد بن
  حسين الصمداني. Frames checked at 15 s, 400 s and 1000 s: no logos, no music, no third-party
  branding. The licensed Egyptian khutbas found first (Kishk uploads) were a static card carrying a
  third-party channel logo, which disqualifies them under the reuse rule.
  The new workflow input `source_url` (commit 7fa3cb4) streams a direct mp4 URL as given and skips
  the render and the artifact.
  YouTube: entity **1AcSF4dYSMU**, title «خطبة الجمعة — المسجد النبوي الشريف | مصحف الفجر», Public.
  Run **53122385461** (stream-only, target=youtube, source_url, duration 1240): "Assert channel
  context" passed, encoder connected, live at 11:59:40. First comment posted 12:00 and read back
  from @mushafalfajr (both messages).
  Facebook: broadcast **1181468644478575**, live at 12:03,
  https://www.facebook.com/watch/live/?v=1181468644478575. First comment posted as the page at 12:04
  and 12:05, both messages, read back from the post.
  **Facebook stream key trap (new):** run **53122517407** failed at 12:01 with
  `Server error: Publish Rejected: Invalid URL` - the `FB_STREAM_KEY` repository secret was stale.
  A Facebook stream key is issued per broadcast in Live Producer, so the repo secret cannot carry a
  new broadcast; the key must be read from that day's Live Producer and used immediately. This
  broadcast was carried by a local ffmpeg push (`-re -i 002.mp4 -c copy -f flv`) using the key read
  from Live Producer minutes earlier, which connected and went live in seconds.

- 1 Jan, correction on the Facebook side of the khutba: the broadcast **ended after 3:18**, not the full
  20:41. The encoder was a local ffmpeg push from the agent sandbox (needed because the Actions run had
  failed on the stale stream key); the sandbox paused and restarted at 12:06 and killed it, and Facebook
  ended the broadcast when the feed stopped. The page now carries a "Recorded live" 3:18 fragment at
  https://www.facebook.com/watch/live/?v=1181468644478575 with both comment messages on it. YouTube was
  unaffected (GitHub-hosted encoder) and ran the full sermon.
  **Rule from this:** a page broadcast must never be carried by a process in the agent sandbox. Facebook
  goes out through a GitHub Actions run with a key read from Live Producer immediately before the
  dispatch, and the run is watched. A local push is acceptable only for a throwaway test that never
  touches the page.

- 1 Jan, Facebook retry (same day, on main's instruction): new broadcast **1889601442357383**, live at
  12:31, https://www.facebook.com/watch/live/?v=1889601442357383, title «خطبة الجمعة — المسجد النبوي
  الشريف», Public, full 20:41 khutba. Key read from Live Producer at 12:29, written straight into the
  repo secret FB_STREAM_KEY, then workflow run **53125847660** dispatched (stream=true, render=false,
  duration 1240, source_url the archive.org file). Both first-comment messages posted as the page at
  12:32 and read back. The 3:18 fragment (1181468644478575) was then deleted from its live dashboard
  ("Delete video & return to Feed") and the old link confirmed dead.
  **Flow that works for Facebook:** create the broadcast, read the key, update the secret, dispatch,
  press Go live when the preview appears, comment, then read the post back. The key must be written to
  the secret in the same pass it is read; do not reopen the producer page in between.

- 1 Jan 12:36: the 12:15 pre-render wake was delivered late (12:36), so today's hour render was
  dispatched then as run **53126623300** (render=true, stream=false, target=youtube, landscape,
  duration 3599.6, expect_channel default). Channel preflight passed (youtube.com/account showed
  مصحف الفجر). The job log shows `seg169/` inputs, confirming the 16:9 path. Expected artifact around
  13:17; the 13:00 wake now waits for this run instead of falling back to an older artifact.
  Note: the YouTube khutba run 53122385461 took 36m 3s to finish rather than 21 minutes, because the
  runner could not hold realtime while pushing 720p to YouTube. A one-off broadcast timed by `-t`
  therefore runs long by whatever the runner falls behind; budget for it instead of assuming the
  source length.

- 1 Jan end state: the YouTube one-off khutba (entity 1AcSF4dYSMU) finished as a **full 20:39** video
  (player duration 1,239 s, "Streamed"). The retried Facebook broadcast (1889601442357383) was still
  live at 12:56 with 958 s of the 1,240 s source received - the GitHub runner pushes at roughly
  0.6-0.65x realtime, so a `-t 1240` broadcast lasts about 32 minutes of wall time, not 21. Expected
  end about 13:04; a check is set. **Budget the runner's realtime deficit** when timing any broadcast.

- 1 Jan 13:05: the retried Facebook khutba finished. Run 53125847660 completed successfully in
  34m 35s of wall time (12:30 to 13:05) for a 20:41 source - the runner held about 0.6x realtime, as
  with the YouTube khutba run. The finished post is **19:56** long (1,196 s), so about 45 s of the
  tail did not land; both comment messages are still on it. Facebook run cost of the realtime
  deficit: the broadcast takes ~1.7x the source length and loses a few seconds at the end. If a
  broadcast must be complete to the last second, give the ffmpeg step a duration above the source
  length rather than exactly it.

- 1 Jan 13:30: the daily hour went live from render run **53126623300** (success, 40m 58s) as entity
  **l47bwMW9bBU**, stream run **53132107520** (stream-only, target youtube, landscape, duration 3599.6,
  source_run 53126623300). Channel preflight passed at 13:03 and again implicitly through the workflow
  guard. The new entity had inherited the khutba's title, so the title and description were corrected
  to «تلاوة مسجلة مسبقاً — سورة الرحمن | يس | الكهف | مصحف الفجر» before dispatch; Privacy Public.
  Stream health read "Excellent" at 13:30:38. First comment posted at 13:31 as two messages and read
  back from @mushafalfajr on the watch page.
  Note: the hour started 30 minutes late because the 12:15 wake arrived at 12:36 and the render took
  41 minutes. A late pre-render wake pushes the whole hour late; the render must start by about 12:15
  to have the artifact ready for 13:00.

- 1 Jan 15:12: the khutba video on YouTube is still served as a live archive, not a finished video. The
  public player response reports isLive true, isLiveNow true and lengthSeconds 0 three hours after the
  encoder finished, while Studio's control room says "Stream Finished" and the watch page says "Chat is
  disabled for this live stream". Because of that state the Editor keeps answering "The live stream is
  being processed", so Trim & cut is not offered and the 13-minute padded tail cannot be removed yet.
  Page metadata length is 34:02 against 20:40:22 of media. The trim stays pending until YouTube
  publishes the archive.
  Also seen this afternoon: the Google account's active channel drifted to «حكايات نونة» between 13:34
  and 14:25 and Studio refused the مصحف الفجر pages. Switched back before any edit. Check
  youtube.com/account before every Studio edit, not only before stream work.

- 1 Jan hour, end state: run **53132107520** completed successfully in 1h 1m 10s, and the broadcast
  finished as a normal **60:04** video (player media 3,597 s, page length 3,604 s, isLiveNow false,
  "Streamed 1h ago") - no padded tail, unlike the one-off khutba. So the slow delivery was specific to
  the khutba runs (720p mp4 fetched over the network in the same job), not to the hour render artifact:
  the hour's 1080p artifact streamed at essentially realtime. Both first-comment messages were posted
  and read back at 13:31.

- 1 Jan 16:56: the daily hour is now teed to both platforms, on main's instruction. Workflow change
  **28570db**: a new "Stream to Facebook and YouTube together" step for target=both runs the two
  encoders in parallel (Facebook backgrounded, YouTube in front, then `wait` on Facebook), because the
  two single-platform steps run sequentially and target=both would have put the page an hour behind the
  channel. The single-platform steps now only fire for their own target.
  Schedule moved for slack: the pre-render wake is **12:00 daily** (was 12:15) so a 40-minute render
  lands by about 12:45, and the dual-platform hour wake is **12:50 daily** (was 13:00) so the Facebook
  key refresh, the Studio entity check and the dispatch are all done by 13:00. The hour wake carries the
  full order of work: channel preflight, render run from this file, Live Producer broadcast with title
  and description, key read then written straight into FB_STREAM_KEY, Studio entity check, dispatch
  target=both duration 3620, Go live press at the preview, first comment on both, read back.
  First real run: 2 Jan.

- 1 Jan 18:18: the khutba archive published (isLiveNow false, "Streamed", player media 1,239 s). There is
  **no watchable tail**: seeking the player to 31:40 clamps to 20:37 and the player UI reads 20:38 total,
  so a viewer watches the whole sermon and playback ends there. The 34:02 is only the page metadata
  (lengthSeconds), and the Editor's Trim & cut timeline is the media itself (ends 20:40:22) with the
  extra not present in it, so a trim would cut at most a second and change nothing. Left the video and
  its comments as they are. The only way to change that metadata label is a fresh upload, which loses
  the link and the comments.
  Lesson: for a live archive, judge length by the player's media duration and the seek clamp, not by the
  page metadata, before treating a padded length as a fault.

- 2 Jan 11:23: TikTok check, on the user's ask to take مصحف الفجر live there. Findings:
  no مصحف الفجر account exists publicly (tiktok.com/@mushafalfajr returns "Couldn't find this
  account"); the vault entry "TikTok mushafalfajr" holds 0himsu@mail.instinct.com and TikTok answers
  "Account doesn't exist" for it; the other four TikTok vault entries use vortex20252@gmail.com (three)
  and ahmedg9c4@gmail.com, and one sign-in attempt with vortex20252@gmail.com returned "Username or
  password doesn't match our records" - stopped after one attempt to avoid a lockout. The browser is not
  signed in to TikTok. Public user search found lookalike handles (sirwatareekh 564 followers,
  hekayat_akher_elleil 2,007, hkayat.akher.ellel 1,660) that cannot be confirmed as ours from outside.
  Note for later: TikTok LIVE, and the RTMP key an encoder needs, requires 1,000 followers, so live may
  not be available on the account at all. Waiting on the user for the handle or a working credential.

- 2 Jan 11:26: TikTok account recovered. The one real account is **@hakayatakherelleil** on
  vortex20252@gmail.com - the dormant حكايات آخر الليل one, 1 follower, 1 like, 52 following. The
  handle came from two account.tiktok.com mails in that Gmail in December that address the account by
  name; the other vault TikTok entries are dead (the mushafalfajr entry points at
  0himsu@mail.instinct.com, which TikTok says does not exist). All stored TikTok passwords were stale,
  so access was recovered through the email reset: code sent to the Gmail, read from the mailbox, new
  password generated into the vault entry "TikTok - حكايات آخر الليل" (copy link given to the user).
  **Live is not available on it**: TikTok's help requires 1,000 followers to go LIVE (may vary by
  region), the account has 1, and its creator tools show only video and photo upload - no LIVE entry,
  so no RTMP key for our encoder. Renaming to مصحف الفجر is possible (@mushafalfajr is free on TikTok);
  username changes are limited to once per 30 days, so it waits on the user's word.

- 2 Jan 11:34: TikTok account renamed to **@mushafalfajr** (display name مصحف الفجر, Arabic bio). The
  username is locked until 1 Feb 2027 and the nickname cooldown reads 9 Jan. Pressing LIVE, as the user
  asked: the Go LIVE button on tiktok.com/live opens "Open LIVE Studio" plus a Download LIVE Studio
  page - TikTok live is a desktop app, not a browser page - and Creator tools > LIVE Center opens but
  says "Get your LIVE access and start building an audience today!" with every LIVE metric empty and no
  recordings. So the account has no LIVE access and no stream key exists for our encoder. The profile
  still shows twelve AI-tools clips and a lantern avatar under the مصحف الفجر name; both wait on the
  user's word.

- 2 Jan 11:51-11:55: **two-hour live on both platforms** on the user's "two hours, now" ask, then
  "YouTube too". Facebook: new broadcast **2596275894230955**, key read from Live Producer at 11:49 and
  written into FB_STREAM_KEY, encoder run **53280752741** (stream=true, render=false, duration 7300,
  source_run 53126623300, loop=true), Go live pressed 11:51:58.
  YouTube: account had drifted to «حكايات آخر الليل» again, switched back to مصحف الفجر; the Stream
  control room already held the title, description and Public visibility, so only a dispatch was needed:
  run **53281230858** (target=youtube, duration 7300, loop=true), live at 11:55 as **B-La4fDMqj4**.
  Live URLs: https://www.facebook.com/watch/live/?v=2596275894230955 and
  https://www.youtube.com/watch?v=B-La4fDMqj4

- 2 Jan 12:00: **hour A has verses only in its first 9 minutes.** compose169.py loads only
  t55_full.json (الرحمن, 0-532 s) while the audio track is the full 60 minutes (a1 = الرحمن+يس,
  1484.8 s; a2 = الكهف, 2115.3 s; audio.m4a = 3600.1 s). Read off the live at 8 minutes: Rahman
  verse «لَمْ يَطْمَثْهُنَّ إِنسٌ قَبْلَهُمْ وَلَا جَانٌّ» on screen, and nothing after 532 s. So 51
  minutes of the hour carry footage and the credit line with no verse text. Hour B fixes this.

- 2 Jan 11:58: **hour B** built on main's instruction ("the second hour must carry different surahs"),
  commit **9d26e14**: stream/compose169b.py plays **الكهف, then الرحمن, then يس** (audioB.m4a =
  a2 then a1) and burns in all three surahs' verses at their real offsets (0, 2115.344, 2647.344), with
  the surah title card at each boundary and no prev-verse carry-over across a boundary. New workflow
  input **hour_set** (A default, B selects compose169b.py). Render run for hour B dispatched 11:58 with
  hour_set=B, duration 3600, shape=landscape.
  The swap at the hour boundary needs the encoder to reconnect, so Facebook should keep the same post
  and YouTube may end the broadcast; that boundary is to be tested and reported as it happens, not assumed.

- 2 Jan 12:00: the two daily wakes (12:00 pre-render, 12:50 dual-platform hour) were **deleted** because
  they collide with today's two-hour live, which runs to about 13:52. They are to be re-created with a
  guard line ("if a live is already running today, skip") from the 12:45 swap wake.

- 2 Jan 12:49-12:56: **hour A to hour B swap, and neither live dropped.** The hour B render (run
  53281516352) finished at 12:51 in 53m 10s - longer than hour A's 41 minutes because it burns in
  three surahs' verses (2416 ass events instead of about 240). Then, in order: cancelled the hour A
  encoders (53280752741 Facebook, 53281230858 YouTube, both read back as Cancelled), and dispatched
  run **53287355676** with render=false, stream=true, **target=both**, duration 3600, loop=true,
  source_run=53281516352, which streams hour B to both platforms from the two parallel encoders.
  Read off the platforms afterwards: **Facebook kept the same post** (2596275894230955, still LIVE,
  same URL, 1 comment) and **YouTube kept the same watch id** (B-La4fDMqj4, isLive true, chat intact
  with both first-comment messages). Both players were showing الكهف verses, i.e. hour B, on the same
  posts the audience was already watching.
  So the reconnect does not end either broadcast: Facebook holds the post through the gap and YouTube
  keeps the same id. The gap was about 2 minutes, the time the new job needs to download the 1.1 GB
  artifact before its encoders connect.
  Lesson for the next swap: a 60-minute hour B render takes 53 minutes, not 41, so the render has to be
  dispatched by about 11:58 for a 12:52 boundary, and the boundary itself should be planned as a
  two-minute gap rather than a seamless cut.

- 2 Jan 13:28-13:50: **YouTube suspended the stream for a copyright match.** The notice email landed at
  13:28 Cairo ("Due to a copyright match, your stream was interrupted"). Read off the platform at 13:50:
  the public watch page of B-La4fDMqj4 shows **"Stream unavailable — Stream suspended for policy
  violations"**, while Studio's Live row still reads "Live now", Public, with no notice against it, and
  the video's own **Claims tab reads "No claims were found in this video"**. The channel's Content
  detection > Copyright page shows nothing for takedowns. So the suspension is real for viewers and the
  claim detail is not yet visible in Studio; for a live broadcast the claim normally attaches when the
  broadcast ends, so it is to be read from the Claims tab after the stream stops.
  Facebook was unaffected and still live at 13:50; the two platforms are independent streams.
  Prime suspect, to be confirmed from the claim rather than assumed: the **recitation audio**. Facebook
  muted earlier broadcasts carrying this same Minshawi recording for "territorial licensing", which is a
  rights-holder action on the recording, and the Commons footage had run for hours before without a match.
  Consequence for the fix: re-uploading or restarting with the same file will be suspended again, because
  YouTube re-enables a stream only once the matched material stops being sent and our file loops. A
  durable fix needs a different recitation recording, tested on a private stream before it goes public.

- 2 Jan 14:11-14:14: **end of the two-hour live, and the claim hunt.** Facebook finished as a normal
  video, player length **2:01:42**, no LIVE badge, the page's comment still there. YouTube finished as a
  **59:58** public replay, "Streamed", with the last 28 minutes suspended from 13:28.
  Claim hunt result: **Studio shows nothing**. The video's Claims tab reads "No claims were found in this
  video", the channel's Content detection > Copyright page shows no takedowns and points at the video
  list, the video details page has no Restrictions/Blocked/Copyright row, and the Live list "Notices"
  column reads "—". So the suspension is real to viewers while the owner-facing claim record is absent;
  for a live, an interruption from a copyright match does not appear to persist as a claim on the video.
- 2 Jan 14:02-14:09: **first Content ID test with the candidate reciter.** Wikimedia Commons has a
  category of recitations by عاقب عزيز (Aaqib Azeez) whose own description states the files are CC0 and
  "NOT registered with YouTube Content ID"; he has الكهف 39:20, يس 19:47, الرحمن 11:23 (Murattal), enough
  for a full hour. Workflow commit **d6dac57** adds an `audio_url` input and `stream/compose_test.py` that
  renders a short clip of any supplied audio over our bed with no verse text. Test run 53294142101 streamed
  300 s of his يس to a **Private** stream entity (video **nhTwxj2ONQ8**, 5:01). Its Claims tab also reads
  "No claims were found in this video" - but so does the suspended live, so an empty Claims tab proves
  nothing either way. The decisive test is a 20-30 minute private stream watched for an interruption,
  since the suspended stream ran 93 minutes before the match.
  Housekeeping: the stream entity's visibility was set to Private for the test and **restored to Public at
  14:13** (Edit settings > Visibility > Public, read back as Public). The Private route for the visibility
  radio is a custom component, not an input[type=radio]; it is selected by clicking the label text.
