# Final review: wicker-husband

Judged against the 10 most-played Engine games on Stake (tools/review/benchmark.json).
Any category under 7 is a fail. The game passes only with no fail and an average of 8 or more.

## Measured

| Category | Score | Value | Why |
|---|---|---|---|
| Idle life (share of the screen moving) | 9/10 | 9.7% | inside the top-10 range (1.4-20.0%, median 3.7%) |
| Brightness | 9/10 | 44% | inside the top-10 range (25-53%) |
| Errors in the browser console | 10/10 | 0 | none |
| Assets complete and the right sizes | 10/10 | ok | validate-assets --ship |

## Looked at (graded from review-contact.jpg next to the benchmark notes)

| Category | Score | Why |
|---|---|---|
| First impression: intro (max win stated, real symbols, tap to continue) | 9/10 | Max win stated, real symbols in two films, big readable character, tap to continue. He strolls in and burps: nobody else opens like that. |
| Layout: logo, framed board, character grounded and clear of symbols, buy button | 8/10 | Big framed board, grounded character, logo clear. Was failing on short phones (logo cut off at the top): fixed and now a hard check. Buy coin is plain next to the rest. |
| Symbols: readable at phone size, one design per object, specials stand out | 8/10 | Every symbol reads at phone size and sits on a plate; bonus and wild stand out. They do not animate one by one on a win, only swell and flare. |
| Spin and slow-spin tease | 8/10 | Was a plain pink tint (6, fail). Now the waiting reels burn, bonus symbols stay lit, the rest goes dark, and he leans in clear of the reels. |
| Wins: banners, count-up, feature focus (the rest dims) | 9/10 | Five tiers of fire, fireworks and flying food; the max win is a scene of its own. Better than most of the top 10. |
| Bonus: buy menu, trigger, transition, bonus scene, end | 8/10 | Clear menu with odds, big start card, its own light and frame per tier, resumes where it was left. CONFIRM and BUY were white on yellow: fixed. |
| Phone portrait | 8/10 | Whole board, mascot 74-91% visible, sharp scene. He is small on the shortest phones. |
| Theme committed everywhere (no leftovers from another game) | 8/10 | Was failing (6): title lines and buy coin still used Goat of Valhalla's Viking lettering, now the game's own. Reel stop, win and bonus sounds are still the shared studio set. |

## Verdict: PASS, average 8.7, nothing under 7 (after the fixes below)

Fixed during this review: pink tease; Viking lettering; white-on-yellow buttons; logo cut off on short phones; grey halo
beside his mouth in the burp clip; his elbow over the first reel in the tease.
Accepted: check-loops flags M1-M5 and bigwin for touching the picture's edge. Looked at frame by frame: hands graze it for
a few frames in fast motion; no limb is left visibly sliced at rest.
Not judged here: sound, and smoothness on a real phone.
