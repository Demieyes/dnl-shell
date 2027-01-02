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

## 31 Dec 2026: God of Dice created on Engine for DiceDad to test (dice-studios/god-of-dice), not submitted
- Math v1 + front v1 (0.2.0), then front v2 (0.2.1: feature films on the title screen, bonus card symbols fit; 5 files changed, 230 reused). On Dylan's yes.
- Through Claude in Chrome alone: 65 parts of 3.75 MB, joined in the page, SHA-256 matched, Engine's own uploader. The books were squeezed again at zstd level 15
  first (same content, 376 MB to 175 MB). Any file missing from the folder is removed on Engine, so a front update sends the whole front end (16 parts).
- Played on Engine: a spin took $1.00; a bought bonus collected 4 dice over 14 spins and paid $2.90 x 13 = $37.70; the round resumed right in front v2.
- Front v3 (0.2.2), same day: **money bug found while testing on Engine.** Leave a bought bonus half-way, come back, let it finish: the next plain spin was sent as the bonus
  again ($100.00 charged, the bar said $1.00). Authenticate.svelte puts the resumed round's mode in stateBet.activeBetModeKey and nothing took it back. Fixed in
  components/Game.svelte (every spin is sent as the bar shows it); `tools/check-resume-mode.mjs` fails without the fix. Seen right on Engine in v3: $1.00.
  EVERY game on this shell has it: Dice Yard front v8 on Engine still does (fix it before resubmitting), and the DNL games on main.
- The test wallet starts at the link's balance again at every launch, so a balance does not add up across a resumed round there.
- God of Dice front v4 (0.2.3): on phones the "win up to" sign sat under the title films (Dylan's phone, 31 Dec 2026). Look at the title screen at 360x606 too:
  Engine's own pane on a phone is that short.
- God of Dice front v5 (0.2.4) uploaded 31 Dec 2026 with maths v1: low symbols are A, K, Q, J, 10 dice, title films refilmed. 26 files changed, 209 unchanged. One spin: $0.50 won, adds up. Not submitted.
- Dice Yard front v9 (0.8.1) uploaded 31 Dec 2026 with maths v3: the spin after a resumed bought bonus is charged as a plain spin. 5 files changed, 290 unchanged. One spin: $0.30 won, adds up. Not submitted.
- God of Dice media, 31 Dec 2026: 19 stills (`games/god-of-dice/source/tools/make_store_art.py`), three films (`make_store_films.py`, trailer 41 s), both tiles saved on the Media page through Claude in Chrome. Films over 3.8 MB: parts
  into a temporary input, joined in the page (SHA-256), a File set on the page's own input (3 thumbnail, 9 trailer, 10 vertical).
- Dice Studios may have ONE review open until its first game is live: God of Dice in review blocks Dice Yard's resubmission (Dylan chose God of Dice first, Stake only, Guaranteed 7.5%).
- The form was filled up to Review (v5, maths v1); the licence contract tick and Submit are Dylan's own. `film-game.mjs` froze the board in one upright film (recorder only; a live run on two phone sizes was right): look at every film.
- **God of Dice SUBMITTED 31 Dec 2026, 10:20 PM ET** (front v5, maths v1, Stake only, Guaranteed 7.5%), on Dylan's "Submit it". "With Engine, Waiting for a reviewer". No new version or change there without his yes. Dice Yard waits for the result (one open review).
- **God of Dice failed review, 31 Dec 2026, 11:32 PM ET: one label, "Poor animations"** (no "Low quality assets"). Locked until 3 Jan 2027, 11:32 PM ET. Found in the game: `calmWin.strong` sent every win down the 'calm' way, which never
  played the symbols' filmed acts (they only squashed); the winners went in Hot Mess's sauce splats; the scene moved on 0 to 8% of its area. Fixed in 0.3.0: `calmWin.acts`, `calmWin.ground: 'shock'` with dice bits, `sceneLife` with `bobs`.
  `tools/check-acts.py <id>` fails on the old game. Speed was fine (70 to 80 ms a frame). Not proven to be all the reviewers meant: they give no written reason.
- God of Dice front v6 (0.3.1) uploaded 1 Jan 2027 with maths v1, for testing: filmed wins, living scene, throw and whirl as spin beats (in the bonus too), second hand film (dice/hand-up.mp4). 17 files changed, 230 unchanged. One spin: nothing won, $1.00 taken, right. Not submitted (locked until 3 Jan, 11:32 PM ET). The store films still show the old animations. Not watched: a whole bonus with the rising hand as its last roll.
- 1 Jan 2027, Dice Studios store pages (Dylan's OK): **Dice Yard** Media page has the 0.8.0 art: 21 stills, both tiles (pieces from `games/dice-yard/source/tools/make_tiles.py`), three films; the 31 old pieces deleted. **God of Dice** has three films of 0.3.1 (`-New.mp4`); the three old ones deleted. `film-game.mjs` draws nothing while it skips with WAIT_FOR, so a film of a bonus's end takes minutes. A film that starts with a frozen board is the recorder's fault (four real-clock starts were fine): film it again. Neither game is in review.
- 1 Jan 2027, "a ton of lag between animations again" (Dylan, both Dice Studios games). Measured on his computer in God of Dice v6: 60 pictures a second, 5 slow ones in a minute, none over 42 ms, so not speed. Three causes, all in the clips and the shell:
  ten of God of Dice's 14 films held every drawing for two frames (12 moves a second next to clips of 24); clips stood still before and after the move (his win 1.8 s, Dice Yard's rest clip 1.2 s every loop);
  and a look-up played on the tease's film never ended, so after two bonus symbols he stayed in it for good and answered to nothing (tumbling boards without an anticipate clip: God of Dice only).
  Mended in God of Dice 0.3.2 and Dice Yard 0.8.2 (its waiting dice also 48 pictures, about 22 a second, were 13 to 18). Tools: `between.py`, `check-flow.py` (in packing), `check-stuck.mjs`. Neither game uses LLM2D: character and symbols are films or sheets. Packed, not uploaded.
- 1 Jan 2027: **God of Dice front v7 (0.3.2), maths v1** and **Dice Yard front v10 (0.8.2), maths v3** uploaded for testing; one spin each, paid right. Not submitted. Dice Yard's three store films recorded again from 0.8.2 (`-New.mp4`), old ones deleted.
  God of Dice's symbols are cut into layers and rigged (`games/god-of-dice/source/layers`, `source/rig`, README there); lint clean; waiting for the describe-back, so not in the game. Its store films wait for that too.
- 1 Jan 2027, Dylan on God of Dice v7/v8: "still bad and lagging with after affects ... the same amount of animations as GOAT ... when the hand comes down the character shouldn't be there". Measured: his rest moved 6.9 a frame against Goat's 2.0; 14 clips against 6;
  a throw or a whirl (blurred in the films themselves) at every spin; clips faded over each other mid-pose. Now (0.4.0): six clips (idle, win, bigwin, bonus, letdown, tease), the rest made of his two quiet films with a breath and sway, smeared drawings left out,
  `character.cut: true` (never two of him), no spinBeats; `diceStage.hand` drops him out of sight 230 ms before the slash opens and brings him back as the dice land. **Rule for the next character: count and calm as Goat; nothing at every spin that is not sharp on every frame.**
- 1 Jan 2027: studio intro (Dice Studios): his GIF is 498 px wide and was enlarged 3.9 times; now 56% of the size and smoothed (`tools/make-dice-studios-intro.py`). Each game has its own copy in assets/titles: copy it over after a change.
- 1 Jan 2027 uploads for testing, one spin each, paid right: **God of Dice front v8 (0.3.3: layered symbols)**, **front v9 (0.4.0)**, maths v1; **Dice Yard front v11 (0.8.3: new intro)**, maths v3. Not submitted.
  The uploader script compares with the file list of the page it stands on: open the game's own Files page first (on the wrong page it says "same 0").
- 1 Jan 2027: God of Dice store films recorded again from 0.4.0 (`-V2.mp4`), old ones deleted.
- 1 Jan 2027, afternoon (Dylan): **God of Dice 0.5.0, front v10, maths v1** and **Dice Yard 0.9.0, front v12, maths v3** uploaded for testing; one spin each, paid right. Not submitted.
  God of Dice: `game.lightning: 'gold'` (game/lightning.ts: forked, tapering bolts with a shockwave and sparks; the old storm was a thin blue line) at the entrance, the bonus card and sky, every dice that lands and the big win titles; the painted pink bolts turned gold by
  `source/tools/gold_bolts.py`; tease style `'aura'` (TeaseAura.svelte: inked flat flames, speed lines, bolts) in place of the filmed fire; his rest bounces on his knees (`bob` in key_dad.py, 3% of his height: a filmed bounce of 7% was "to much" and pulled the chain off its pendant);
  his tease is a filmed power-up, held for as long as the tease lasts (`character.teaseHold`). A rest that moves is left at the top of a bounce (`springInto`). About 7 Layer credits.
  Dice Yard: six clips; the rest is four quiet ones in a row. 38.7 MB from 58.6.
- 1 Jan 2027, teases (Dylan: "Game should only tease if theres a chance to get the bonus and force the spins even on turbo to slow down and show the tease"): **God of Dice 0.5.1, front v11** and **Dice Yard 0.9.1, front v13** uploaded for testing, one spin each, paid right. Not submitted.
  A tumbling board's tease starts once the bonus symbol that makes it possible is down, runs at its own speed in every turbo, and ends the moment it is decided (won, or no longer possible); no look-up on the tease's film; a character still busy hurries out of it and joins in. Check: `tools/check-tease-live.mjs`.
  Uploading only what changed: give Engine's uploader the changed files alone, then take every name but the truly gone ones out of `UP.deleted` before `UP.sync()` (3 files instead of 272).
  The store films of both games are still from 0.4.0 and 0.8.2: record them again once Dylan is happy with the look, before a submission (about an hour).
- 1 Jan 2027, Dylan: "Dont tease unless its 3 bonus symbols on the board and a 4th can land". God of Dice 0.5.2: `teaseEarly` gone, `tease.rare` (1 first drop in 140, 1 in 2.5 of them the bonus). It also teases on a refill with 3 down (1 spin in 111; the 4th came in on 1 such refill in 56).
  Uploaded for testing as front v12, maths v1; one spin, paid right. Not submitted.
- 1 Jan 2027, Dylan on God of Dice's Free Spins card on his phone: "He shouldn't be there". `cardScene.startAlone` (upright: no character, the card in the middle; check-polish.mjs asks for nobody there); Dice Yard's stands smaller on that card (`uprightStart`), clear of the words.
  Uploaded for testing, one spin each, paid right: **God of Dice 0.5.3, front v13, maths v1**; **Dice Yard 0.9.2, front v14, maths v3**. Not submitted.
- 1 Jan 2027, Dylan on Dice Yard: "The eggs and coins being tossed in the air ... Looks bad" and "eggs being spinning in a single reel at a time and actually slow tease the eggs dropping in if they are actually going to land". 0.10.0: `polish.throwCoins: false` (no WinPunch); the bonus turns one reel after another (`turnReels` in game/yard.svelte.ts):
  0.43 s for a reel with nothing, 1.5 s (2.1 on the last spin, at least three quarters of it in turbo) for one with an egg that stays, its frame gold. Uploaded for testing as front v15, maths v3: one spin and one bought bonus, paid right ($40.00). Not submitted.
  Dylan also confirmed God of Dice's tease on refills: as long as a 4th can come.
- 1 Jan 2027, Dylan on Dice Yard's wagon wheel: "Even if its by chance there should be a indication so players can get excited". 0.10.1: on a bonus spin whose next event is `yardWheel`, a small wheel rolls along the lower rail with the reels, the board's frame goes gold, he leans in, and it jumps up into the big wheel (`stateYard.coming`). It never shows without a wheel coming.
  Uploaded for testing as front v16, maths v3; one base spin, paid right; the sign itself was filmed locally, desktop and phone. Not submitted.
- 1 Jan 2027, Dylan: "fix the dicedad logo so its not pixelated? On intro". Two causes: his GIF is 498 px wide, and the packer cut the film to 1920 (1280 on phones). The GIF is redrawn four times as large (`tools/upscale-dice-logo.py`, free), the film is 2560 x 1440, and `shrink-assets.mjs` leaves `titles/studio-intro.mp4` whole (1920 on phones). Still logo and menu mark remade too.
  Uploaded for testing: **Dice Yard 0.10.2, front v17, maths v3**; **God of Dice 0.5.4, front v14, maths v1**. Not submitted.
- 1 Jan 2027, Dylan: "Why is he moving with every spin. Take what we have learned in the dnl studio and apply it here." Dice Yard: no hop, acts wait for a pause, tease eased; both: no stall at the first spin, fewer soft glows; God of Dice: big win and power-up eased, specks cleaned.
  Uploaded for testing: **Dice Yard 0.10.4, front v19, maths v3**; **God of Dice 0.5.5, front v15, maths v1**. Not submitted. (v18 of Dice Yard still had the acts in every spin.)
- **Dice Yard RESUBMITTED 2 Jan 2027, about 3:40 AM ET** (0.10.5, front v20, maths v3, exclusive to Stake), on Dylan's "Go ahead and submit yard". "With Engine, Waiting for a reviewer". No new version or change there without his yes. God of Dice waits for the result (one open review), and is locked until 3 Jan, 11:32 PM ET.
  v20 against v19: 25 smeared pictures of egg and hen in the two win clips replaced (`tools/ease-pops.py`). On Engine: one spin and one whole Egg Bonus ($196.00) paid right. Store films recorded again (`-V20.mp4`); the three `-New.mp4` deleted on his yes, 2 Jan, 4 AM ET.
  The old details comment (front 0.7.0) stays in the thread after a resubmission; its rules still hold. `make-clip-rest.py` reads the .webp: Dice Yard's idle.webp is the breathing alone, so keep the 196-step idle row.
- **Dice Yard FAILED review again, 2 Jan 2027, 5:23 AM ET** (front v20): "Poor animations x2, Low quality assets". Resubmission from **5 Jan 2027, 5:23 AM ET**. Every check of ours passed: check-crisp 11 of 11, speed 93/117 ms (Goat, which passed: 92/119). So our checks do not see what the reviewers see (main's rule 29 says the same).
- **2 Jan 2027, about 7 AM ET: Dice Yard 0.11.0, front v21, maths v3** uploaded for testing on Dylan's "Yes" to the new look. Not submitted (resubmission from 5 Jan, 5:23 AM ET, and only on his yes). Dice Dad and all eleven dice are redrawn by hand as vector parts
  (`games/dice-yard/source/rig`: draw.py, sym.py + sym2.py, scenes.py, then the two LLM2D builds, then install.py) and posed live on rigs (`game.rigs`, `game.character.rig`): no AI film of him and no sheets of pictures any more. No plates, a plain dark board, calm scenes;
  the scarecrow moved to the left. 94 files up, 43 removed, 166 unchanged; the build is 17.6 MB (36.3 before); speed 87/100 ms (93/117 before). One spin on Engine: $1.00 taken, nothing won, right. Whole bonuses, Hen Stampede and the max win were looked at locally.
  Left for a submission: new store pictures, tiles and the three store films (they all show the old art). Uploading a change only: `tools/engine-uploader/delta.py`.
