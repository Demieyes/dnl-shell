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

## 29 Dec 2026: two games in one go (Hot Mess front v6, Wicker Husband front v10)
- Parts (25,000,000 bytes) went to `D:\Slot\Downloads\<Name>-r<N>-parts\`; one bat (`Start-DNL-HotMess-Wicker.bat`, also in
  `D:\Slot\Downloads`, found in File Explorer by its name and opened there) unpacked both and started a helper for each.
  Helpers take the first free port of 47321-47325; another session's helper (Daddy Issues) already held the first.
- In the page: set `globalThis.__dnlFolder` to the exact folder name before running `engine-upload.js`, so only that folder
  is taken. Open a tab of your own for it; the first tab may be another session's.
- Publish (Files page) opens "Publish new version" with Math and Front end as separate ticks: tick Front end only when the
  maths has not changed. It makes a Studio test version, not a submission.
- Then launch with `?launch=true&...&math=<n>&front=<n>` and spin once: both took the bet and landed.

## 29 Dec 2026, second upload the same day (Hot Mess front v7, Wicker Husband front v11)
- File Explorer was still granted from the morning (click only), so no new approval was needed. Its view of
  `D:\Slot\Downloads` does not show a file just written there until Refresh is pressed.
- The helpers answer `/quit`: after the upload each helper this session started was closed from the Engine page
  (`fetch('http://localhost:<port>/quit')`, after checking `/info` names the folder it is meant to be), so no window is left
  for Dylan to close. A helper lending another session's folder is never touched.
- A helper started with a folder reads its file list once: a new build needs a new folder and a new helper, files written
  into the old folder are not seen.
- Engine's page refuses `eval` and scripts from a blob, so the uploader's text is run in each game's Files page anew
  (it cannot be kept in sessionStorage and woken up on the next page).
- In a browser pane that is not on show the page gets no animation frames (`requestAnimationFrame` ran 0 times in a second):
  a tumbling board then looks stuck empty for seconds after a spin. That is the pane, not the game; a screenshot forces a
  frame. Judge timing in the studio's own filmed checks, not there.
- Only the files that changed went up: 25 for Wicker Husband (the three character clips, 13 sheets, the code), 8 for Hot Mess.

## 29 Dec 2026: Wicker Husband resubmitted (front v11, math v3), on Dylan's "Do it"
- Before pressing it: package-release (art, polish, crisp, weight) passed, polish.jpg looked at, check-guidelines 31 of 31,
  check-bonus-play and check-wins passed. check-parity is a comparison with Goat, not a gate (Trash Alley passed review
  with 9 items missing); Wicker Husband has 4 missing, three of them things the check does not yet know the newer form of
  (painted digits, scene life, per-clip lengths).
- Approval page, "Resubmit Game": one dialog, "Update to the latest version? Your approval request is set to front v9, but
  you've since uploaded front v11", with Cancel / Resubmit without updating / Update to latest & resubmit. No terms to
  accept and no readiness step on a resubmission. After it the page says "With Engine, Waiting for a reviewer".
- The earlier comment with the game details stays in the thread (the page says the conversation is cleared; it was not) and
  is now tagged "Math v3 - Front v11". Its heading still says front v8 and one testing note is out of date (a bought bonus
  is one round since the "one buy, one round" fix). A new comment needs Dylan's yes.
- The last round's result, for the record: "Low quality assets x2, Poor animations x2" on front v9.


## 29 Dec 2026, evening: Wicker Husband front v11 failed review

- Dylan, the same evening: "Wicker failed but that makes sense, its animations are choppy and laggy and have so many after images
  etc. it's really bad, and should never have been submitted." (The reviewers' own tags were not read off the page that day.)
- What was found in the build that was submitted: 20 double-image frames in 5 character clips (both spin beats at each end, so on
  every spin; win twice; letdown; the Lawn Mower move), and a tease clip that starts and ends 46% away from the rest pose. See
  docs/STUDIO-RULES.md rule 18 and `tools/check-crisp.py` measures 8 and 9, which now stop a pack with either fault.
- The lesson for this file: "resubmit whenever you say" was offered on the strength of checks that measured how much moved, and of
  stills. Do not offer a submit again until the last rejection's reason is answered by a measure or a film made after the change.
- Wicker Husband must not be resubmitted as it is. Its faked clips have to go first (rule 18).

## 29 Dec 2026, evening: Bad Ink created on Engine and put up as test version 1 (math v1, front v1), not submitted

- Dylan's yes covered: create the game under the name Bad Ink, upload it as an unsubmitted test version.
- Create new game (Games page): one field, the name; the page says titles must be unique and must not imply another
  publisher or series. No terms to accept. The slug came out `bad-ink`. Start Approval was never opened.
- One bat (`Start-DNL-BadInk-r1.bat`) joined the parts and started three helpers: maths (`BadInk-math-v1`, 21 files, 359 MB,
  16 parts), front end (`BadInk-frontend-r1`, 220 files), tile pictures (`BadInk-media-v1`, which needs the stub index.html
  to be lent). File Explorer's grant had lapsed and was asked for again (click only, background).
- Files page: the uploader text run twice, `__dnlKind = 'math'` then `'front'`, each with `__dnlFolder`. The maths took about
  two minutes to go up. Publish: tick Math and Front end both the first time. Front v1 was there at once, math v1 about half
  a minute later (`/api/teams/dnl-studios/games/bad-ink/versions`), though the page's own panel still said "Publishing".
- Media Editor (`/media/tile?ratio=3:4` and `16:9`): two file inputs, background then foreground; a File made from the
  helper's bytes is set on each with a change event. Title lines are typed (BAD / INK, 2 lines, widest font fits); the
  gradient colour is a colour input (set to the game's pink). Save on 3:4 also sets the game cover.
  On the wide tile the character is enlarged by dragging a corner handle: it scales about the middle, not the far corner.
- Engine's editor says of tile pictures: "Do not use images with wording or multipliers". The shop is full of signs, so the
  tiles use a wordless copy (games/bad-ink/source/tools/plain_shop.py); the game itself keeps its signs.
- A file written into a helper's folder after it started is served (the helper reads bytes when asked; only its list is fixed),
  so the retouched tile pictures went into the same folder without a new helper.
- Checked on Engine: Play game launched `?launch=true&...&math=1&front=1`, the title screen loaded, one spin took $1.00 from
  $1,000.00 and a board landed.
- Maths: every mode 96.70%; the SDK's risk checks 5 of 6. Max Ink is a 1 in 33 chance at the max win, as Max Husband is, and
  fails the big-win frequency check, which lowers that mode's bet template (docs/MATHS-RULES.md).
- Still to do before any submit: the pre-submission checks (check-guidelines, check-bonus-play, check-wins), Dylan's own look,
  and his yes.

## 30 Dec 2026: Hot Mess front v8 (test version, not submitted)
- 58 files up, 275 unchanged, 3 removed; Publish with Front end only; one spin took the bet and paid. Helper closed after.
- The launch link needs every parameter: `?launch=true&team=&game=&currency=USD&language=en&deviceType=desktop&balance=1000000000&social=false&math=1&front=8&checklist=false&replay=false&amount=1000000`. The public `/share/...` link stays off unless Dylan turns it on.

## 31 Dec 2026: Hot Mess front v9, Bad Ink front v2, Captain Squawk front v16 (test versions, none submitted)
- One bat (`Start-DNL-three-31Dec.bat`) unpacked the three and started a helper each. 11, 46 and 77 files up; Front end only each time; one spin on each took the bet.
- Pack an older game in the background (check-polish alone is about 7 minutes): the 595 s limit cut Captain Squawk's build off after its checks had passed.

- 31 Dec 2026, later: Bad Ink's page on Engine answers Not Found; Dylan said to ignore it for now. Its front r3 (real menu cards) was never uploaded.

## 31 Dec 2026: Full Service created on Engine, test version 1 (math v1, front v1), not submitted
- One bat, three helpers (maths 9 files, front 234, tiles). Both uploads at once broke the maths ("Failed to fetch"): `r.blob()` on files over about 20 MB
  fails in the pane now; `new File([await r.arrayBuffer()], ...)` works. The uploader in tools/engine-uploader reads that way since.
- One spin on Engine took $1.00 of the test balance and paid out a Pressure Wash. Both tiles saved.

## 31 Dec 2026, later: Full Service test version 2 (maths and front), not submitted
- Same way as version 1; the four old books came out identical (same seeds), so only nine maths files went up.

## 31 Dec 2026, evening: Full Service test version 3 (front only, maths v2), not submitted
- 32 files up, 213 unchanged. One Double Wash on Engine: she sprayed, it paid $160 and stayed picked at $250.
- Her canvas player on Dylan's PC (RX 580), measured on Engine's own page: 1.4 ms a picture, 63 of 63 film frames shown, none dropped.
- A minimised File Explorer cannot be reached in the background: full control was asked for, once, to bring it back.

## 31 Dec 2026, night: Full Service submitted (front v6, maths v2)

- Start Approval has five steps: Readiness, Distribution, Compliance, Details, Review. Distribution: tick Stake alone for 7.5%.
- The details box takes Markdown. Engine's review prompt is at /docs-content/prompt.md (52 guidelines, three reviewers, under 2 stars = 3 days' wait).
- The terms box on the last step is a licence agreement: Dylan's yes every time.

## 1 January 2027: Ribbit Ronin v1 (maths 1, front 1), a new game page, not submitted
- Maths (553 MB) and front end (260 files) went up together from one page script, each from its own helper: about three minutes. Maths takes half a minute longer than the front end to publish.
- A minimized File Explorer window cannot be used in the background: full-screen control for one click on the taskbar, then background again.
- Played on Engine with test money: title, one spin, a bought Swamp Duel into the free spins.

## 1 January 2027, later: Ribbit Ronin front v4 and maths v2 (the Golden Cut), not submitted
- Maths went up after the front end from the same page script (20 files, about two and a half minutes). Both ticked in Publish.

## 1 January 2027, evening: Ribbit Ronin front v5 and all the media, not submitted
- The Media page has a "Requested art" panel: 12 kinds, 4 needed. Each row's hidden file input follows its button ("Upload Background" ...); several files at once are taken
  (bonus buy art, symbols). Engine tags them by the row they came in by. Thumbnail and cover are made in the tile editor and Save puts them on the game at once.
- Every item says "In review" until Engine has looked at it, and the panel's count went back to "4 needed, 0 of 12 added" with all 31 files in it: it may count only what has been reviewed.

## 1 January 2027, night: Ribbit Ronin front v6, v7 and maths v3, not submitted
- Free spins that build, faster spins, the frog's clips repaired (rule 28). v7: his still picture stands on the bonus card until his clip runs, and the cut keeps true time on a slow device.
- With Claude's browser pane hidden the page is slowed right down, so clips that do not start and effects that lag there are not proof of a fault. They do show what a very slow device would.

## 1 January 2027, night: Ribbit Ronin submitted (front v8, maths v3)
- v8: the studio crest on the bonus button. Submitted on Dylan's yes, licence terms included; Stake alone, 7.5%.
- The trailer, vertical clip and other media still show the earlier swing and bonus button.
- The approval page can be opened straight at /approval; afterwards it is /approval/thread.

## 2 January 2027: Seven Dead Husbands v1 (maths 1, front 1), a new game page, not submitted
- Dylan's yes covered: create the page, put up a test version. Maths 15 files (333 MB) and front end 265 files from one page script, two helpers: about two minutes.
- Played on Engine with test money: title, one spin, a bought Funeral; refreshed in free spin 2 of 10 and it came back on spin 2 with the same husband seated.

## 2 Jan 2027: Seven Dead Husbands front v2 and all its media (not submitted)
- Media: the ten plain rows took files set on their own hidden inputs; thumbnail and cover came from the tile editor.
- New in the tile editor: it measures the background and warns under 40% brightness. `make_launch.py` `bright()` lifts it to
  about 50% in the middle tones with the colour kept; the editor's own Lighten greys it.
- The editor shrinks the foreground to about 80%: on 16:9 click it and drag a corner handle to the canvas corner, or a figure
  cut at the picture's foot hangs in the air. Put the character in the middle square ("Foreground focus") and on 3:4 keep
  everything that matters above the title (the top 58%).
- Typing in the title fields: set the inputs' values with an input event; the width slider takes arrow keys.
- After the tiles are saved the panel's heading can read "4 needed, 0 of 12 added" although no row is marked Needed and every row shows its art.
- A file with the same name written over one in a helper's folder is served at once; a new name is not.
- Found in the phone film: the max win's sign lay on the spin button in the bonus. Fixed, and `tools/check-banner.mjs` now measures it.
