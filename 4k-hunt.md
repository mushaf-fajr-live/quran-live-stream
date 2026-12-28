# 4K background hunt — working notes (28 Dec, 18:50 Cairo)

Goal: nine portrait 1080x1920 background segments built from 4K sources, so nothing is upscaled.
Bar: Commons, CC0 or CC BY only, nothing share-alike, page states a licence we can quote.
Source must be >= 2160 px tall to fill 1080x1920 by cropping. Nature that changes: water, sky,
forest, mountains, dawn/dusk, and variety across the nine segments.

## What works in the Commons API

- Do NOT ask for `iiprop=url|size|extmetadata` in one call: the response blows past the fetcher's
  ~50 kB limit and the JSON arrives truncated. Ask for `size|url` first, shortlist, then ask for
  the licence on the shortlist only with
  `iiprop=extmetadata&iiextmetadatafilter=LicenseShortName|License|Artist`.
- Search (`generator=search`) often returns `cirrussearch-too-busy-error`. Category listing works:
  `generator=categorymembers&gcmtitle=Category:Videos_of_waterfalls&gcmtype=file&gcmlimit=50`.
- Space calls about four seconds apart.

## Found so far

- Athirapally falls.webm — 3840x2160, **CC0**. Waterfall, India. Good candidate.
  https://upload.wikimedia.org/wikipedia/commons/a/a0/Athirapally_falls.webm
- Prut falls, Cherrapunji Meghalaya, India.webm — **2160x3840, already portrait 4K**. Licence not
  yet read (the title needs the comma encoded). Worth checking first: a native portrait 4K clip is
  the cleanest possible source.
  https://upload.wikimedia.org/wikipedia/commons/6/69/Prut_falls%2C_Cherrapunji_Meghalaya%2C_India.webm
- Rejected: Black grouse waterfall in Lagodekhi (CC BY-SA 4.0), Svartifoss by Giles Laurent
  (share-alike family, and already rejected once by the outgoing agent for that reason).

## Categories still to mine

Videos_of_waterfalls (done, one keeper), Timelapse_videos (empty at 4K), then look for:
Category:Videos_of_clouds, Category:Videos_of_the_sea, Category:Videos_of_forests,
Category:Videos_of_mountains, Category:Time-lapse_videos_of_sunsets, Category:Videos_of_rain.

## Current assets (for reference)

seg/b*.mp4 in the repo: 720x1280, built from sea2.ogv 1920x1080, forest.webm 1920x1080,
falls.webm 1280x720, iss.ogv 1280x720. Nothing is 4K, which is why a rebuild at 1080x1920
from these would be upscaling.
