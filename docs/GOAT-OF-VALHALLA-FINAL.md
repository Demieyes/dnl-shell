# Goat of Valhalla: what finished it (passed Engine's rating queue, 15 Dec 2026)

Goat of Valhalla passed Engine's rating queue on the first submission and moved on to the 52-item
submission checklist. This page records what was done to get it there, so the next games start from
the same place.

## Frozen

Goat is **frozen** at what was submitted. Do not rebuild, repackage, re-upload or republish it, and do
not edit `games/goat-of-valhalla/`, unless Dylan asks for a change to Goat itself.

- Front end **v20**, built from commit `f3e514a` ("Shell: replay start screen names the mode..."), maths **v1**.
- The exact zip: `GoatofValhalla-frontend.zip`, SHA-256 `c670209b056b7cc5e0edaae132a01d3ccf6ecdd5f0af3be5c236a2bb1cb437f9`
  (a copy is kept outside the repo; `release/` is rebuilt by `package-release.mjs` and must not be trusted for Goat).
- Shell changes made after `f3e514a` reach Goat only if Goat is rebuilt, and it is not.
- If a reviewer asks for a fix: fix it from `f3e514a` on a branch, change only what the reviewer named,
  and tell Dylan before uploading.

## The steps, in the order they happened

1. **Concept and style test**: Dylan picked a cocky cartoon viking goat, Norse theme, Only on Stake.
2. **Maths first** (v1, never changed): 6x5, 15,625 ways, 96.70% in all ten modes, 50,000x, Goat Zap
   (wilds zapped in with x2/x3/x5 that multiply together), sticky charging hammers in the bonus, three
   bonus tiers (10/12/15 spins), Valhalla Storm floored at 1,000x, Stake's risk checks 6 of 6.
3. **Media straight after the character and scene** (now playbook step 4a): 3:4 tile with the game's
   name as the Game Title (set as cover) and the 16:9 cover, both made in Engine's Media Editor.
4. **Living symbols**: every symbol a hand-drawn animated clip in the mascot's style; runes kept.
5. **Mascot clips** (thunder hammer in hand): idle, win, big win, letdown, tease; the bonus clip reuses
   the win clip. Clips rank so a smaller reaction never cuts a bigger one (`CLIP_RANK`).
6. **Tease (slow spin)**: storm tease when one more bonus symbol would start a bonus; the goat leans in
   and loops; hit -> back to idle after 1.5 s, miss -> letdown. Enhancers that need 4 or 5 symbols
   tease from 3.
7. **Flow between moments**: big win, no win, tease and bonus hand over without flashes or cuts.
8. **Harsh final review against the top Only on Stake slots** (`docs/FINAL-REVIEW.md`, `tools/review/`):
   first run failed, every fix made, passed (average 8.0).
9. **Start like the top games**: a title screen (logo, "WIN UP TO 50,000x", idle goat, loading bar,
   TAP TO CONTINUE), then an entrance after the tap: board drops in, logo slams, goat arrives, bar rises,
   with lightning.
10. **Goat Zap timing**: the multiplier only appears once the bolt has landed (`ZAP_REACH_MS`). Watched in play.
11. **Phone layout**: symbols scaled to clear the frame corners (`symbolScale 0.86`); frame drawn over
    the spinning reels (`frameOnTop`); buy coin on the left, goat on the right; goat sized to the gap
    between frame and bar and never hidden (at least 160 px, legs behind the bar).
12. **iPhone/Safari**: WebKit drops the see-through edge of webm video, so the goat plays as animated
    WebP there (no teal box).
13. **Mystery odds shown**: Mystery Gate's chance of each bonus (50.2 / 40.0 / 9.8 %, measured from the
    maths' lookup table) on its card, its confirm card and in the info page.
14. **Win banners by spin cost**: on enhancers Nice Win counts from what one spin costs, free spins included.
15. **Every Stake preview size**: buy coin kept on screen at Popout S/L; Skip Bonus moved clear of the
    Thunder multiplier sign.
16. **Replay mode**: start screen naming the mode, bet x multiplier and amount spent; no wallet calls;
    no betting; total win kept on screen; a Replay button plays the same round again; currency, language
    and social mode taken from the link; an error shown if the round cannot load.
17. **Social mode**: the coin reads GET BONUS; every visible word scanned against Engine's banned list;
    social mode also on from `social=true` in the launch link.
18. **Engine's own AI review prompt** run before submitting (Start Approval -> Readiness -> AI review).
19. **Submission**: Only on Stake (7.5% guaranteed), disclaimer and social-wording confirmations,
    the game details in the agreed format (features, modes and prices, replay round IDs per mode, notes
    for testing), terms accepted by Dylan.

## What the first reviewer ticks show

Ticked first (9 of 52, 15 Dec): authentication, zero-win rounds sending no end-round, insufficient
balance sending no play request, no scrolling, space bar bound to the bet button, invalid language
not breaking the game, social mode naming, replay window wording, replay links loading and playing.
The full list and how every game meets it: `docs/ENGINE-GUIDELINES.md`.
