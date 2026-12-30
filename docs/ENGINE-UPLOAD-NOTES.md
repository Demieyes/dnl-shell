# Engine upload — notes for our own uploader

Seen in Dylan's own signed-in Engine Studio tab (studio.engine.io), 2026-12-13,
while uploading Dumpster Fire. These are notes on the site's API shape only;
the uploader will be written fresh.

## Auth
- Same-origin calls to `https://studio.engine.io/api/...` using the signed-in
  browser session (cookie). Our tool must run on Dylan's PC and keep the
  session there.

## Games
- `GET  /api/teams/{team}/games` — list games
- `GET  /api/teams/{team}/games/{game}` — one game
- `GET  /api/teams/{team}/games/{game}/versions` — uploaded math/front versions
- Create game: the "Create new game" form (name → slug), endpoint not captured yet.

## Files (the site uploads one file at a time, ~215 calls for the front end)
- `POST /api/file/upload` — per-file upload start (body shape not captured yet)
- `POST /api/file/multiupload` — big files in parts. Body:
  `{filename, team, game, path, size (> ChunkSize), parts:[{etag, number, size}]}`
  → `{key, uploadID, parts:[{url, size, number, complete}]}` (url = presigned part PUT)
- `POST /api/file/complete` — `{team, game, uploadID, key, parts:[{etag,size,number}]}` → `{etag}`
- `POST /api/file/copy`, `/api/file/multicopy` — reuse already-uploaded files (skip unchanged)
- `POST /api/file/delete`
- `GET  /api/file/game/{team}/{game}/scratch/{path}` — what's on the server now
- `POST /api/file/publish/math`, `POST /api/file/publish/front` — the "Publish"
  button (makes a new version). Never call without Dylan's yes.

## Media
- `GET /api/asset/{team}/{game}/media` — list; tiles have ratio, background/
  foreground asset, x/y/scale/brightness fields.

## Seen during the Dumpster Fire upload
- Big files go straight to S3 (`stake-engine-scratch.s3.eu-west-1.amazonaws.com/<id>/math/<file>`)
  with presigned UploadPart URLs, then `POST /api/file/complete` per file.
- When a folder finishes, the site itself calls `POST /api/file/publish/math`
  (or `/front`) → 303, then polls `GET /api/task/poll/{taskId}`. This makes
  version v1 — a Studio version, not a public release. Approval is separate.
- Media tiles save with `PUT /api/asset/{team}/{game}/media/tiles` (204).
  Images load from `GET /api/asset/image/{id}`.
- Game profile: `GET /api/teams/{team}/games/{game}/profile` (save call not seen yet).

## Still to capture
- `/api/file/upload` body and the ChunkSize value
- create-game and media-upload endpoints
- publish bodies

## Plan
A small script on Dylan's PC (run by Claude through the desktop app's folder
link): create game → upload math folder → upload front folder → upload media →
stop before Publish / Start Approval for Dylan to confirm.

## Uploading without the PC helper (Dice Yard v1, 2026-12-29)
- Works from Claude in Chrome alone, no bat to double-click: split both release zips into 3.75 MB parts, add a
  temporary file input to the game's Files page, send the parts one call each, join and check the SHA-256, unzip in
  the page, then hand the files to Engine's own uploader the way `engine-upload.js` does (`setDirectory`, `sync`).
- Files alone cannot be played or shared: Files > Publish makes a numbered version inside the studio. It is not a
  release; `isLive` stays false until Start Approval passes.
- Files > Share makes demo links pinned to a version, for people outside the studio.
- Media page, "Requested art" (seen 29 Dec 2026): 12 pieces, 4 needed. 3:4 tile 1440x1920 and 16:9 cover from the Media Editor; background 1920x1080, character 1080x1080,
  logo and banner 1920x640, square 1080x1080, bonus buy art 1920x960, symbols 1080x1080, animated thumbnail and trailer 1920x1080, vertical clip 1080x1920.
  Each has its own hidden file input; several files at once work, but wait for one batch to land before the next or it is dropped.
  Stills: `games/dice-yard/source/tools/make_store_art.py`. Films: `tools/film-game.mjs` (about 2 s a frame at full size).
- Dice Yard v2 uploaded 29 Dec 2026 (Hen Stampede, teases, after the harsh review). Not submitted.
- Dice Yard front end v3 (0.3.0) uploaded 29 Dec 2026 with maths v2: special spins stay chosen, title films show only the board. 13 files changed, 249 reused. Not submitted.
- Dice Yard maths v3 + front end v4 (0.4.0) uploaded 29 Dec 2026: Bumper Crop, metal coins. Engine: 6 of 6, $1,000 top bet. Its $1,000 template allows a mode to cost 500x at most: anything dearer lowers the top bet. Not submitted. (The scratch files cannot be read back: 403, so send the whole set.)
## 29 Dec 2026: two games in one go (Hot Mess front v6, Wicker Husband front v10)
- Parts (25,000,000 bytes) went to `D:\Slot\Downloads\<Name>-r<N>-parts\`; one bat (`Start-DNL-HotMess-Wicker.bat`, also in
  `D:\Slot\Downloads`, found in File Explorer by its name and opened there) unpacked both and started a helper for each.
  Helpers take the first free port of 47321-47325; another session's helper (Daddy Issues) already held the first.
- In the page: set `globalThis.__dnlFolder` to the exact folder name before running `engine-upload.js`, so only that folder
  is taken. Open a tab of your own for it; the first tab may be another session's.
- Publish (Files page) opens "Publish new version" with Math and Front end as separate ticks: tick Front end only when the
  maths has not changed. It makes a Studio test version, not a submission.
- Then launch with `?launch=true&...&math=<n>&front=<n>` and spin once: both took the bet and landed.

- Dice Yard front end v5 (0.5.0) uploaded 29 Dec 2026 with maths v3: smooth clips, idle acts, landings. 44 files changed, 239 reused. Not submitted.
- Dice Yard front end v6 (0.6.0) uploaded 29 Dec 2026 with maths v3: a paid nest shows x64 and the coin worth, the pay jumps out on its own. 5 files changed, 278 unchanged. Bumper Crop played on Engine: $230.40, adds up. Not submitted. Store films still show the old nests.
- Dice Yard store films refilmed 29 Dec 2026 from 0.6.0 (Trailer-v2 54 s, Vertical-v2, Animated-Thumbnail-v2) and Store-Buy-Bumper-Crop added on the Media page. The page has no replace: a new file lands beside the old one; the three old films were deleted the same day on his yes (click the tile, bin icon, Delete file). `film-game.mjs` SKIP=4 steps quickly to the part to film.
- Dice Yard front end v7 (0.7.0) uploaded 29 Dec 2026 with maths v3: he stands in, big dice idles, moving farmyard. 21 files changed, 272 unchanged. Seen moving and spun once on Engine. Not submitted. The v2 store films are older than this look: refilm once DiceDad approves it.
- **Dice Yard SUBMITTED for approval 29 Dec 2026** by Dylan (front v7, maths v3, Only on Stake, Guaranteed 7.5%, his choices). "Waiting for a reviewer". Do not make a new version without his yes. Films v3 (the 0.7.0 look) added; v2 films still on the Media page.
- Approval form (seen 29 Dec 2026): Readiness, Payment (first game only), Distribution (tick Stake alone = exclusive), Compliance (2 ticks), Details (paste the game-details text), Review (licence contract tick and Submit: Dylan's own to press). A game needs 6 of 9 points from 3 reviewers; below that the thread is locked for 3 days, then it can go in again. No feedback is given.
- **Dice Yard NOT PASSED 29 Dec 2026** (front v7, maths v3). Only feedback: "Low quality assets". No issues raised. Resubmission opens 1 Jan 2027, 10:28 PM ET. My own look: the dice read as emoji faces on one repeated flat cube; flat dice beside glossy lettering; big-win confetti hides the mascot. Never submit again with a known open art worry unsaid.
- Dice Yard front end v8 (0.8.0, all new art) uploaded 30 Dec 2026 with maths v3 for DiceDad to test: 179 files changed, 116 unchanged. One spin played on Engine: $1.40 won, adds up. Not submitted. Media page still holds the old store art and films: put the new ones up (release/dice-yard/media) and ask before deleting the old, once DiceDad approves the look and before resubmitting.
