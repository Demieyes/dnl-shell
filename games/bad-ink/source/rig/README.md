# Bad Ink: the tattoo artist on a rig (a test, not in the game yet)

Made 30 Dec 2026 with LLM2D (the rigger Dylan owns; the tool itself is not in this repo and must not be).
These files are ours. They run inside the LLM2D folder as `subjects/bad-ink/`:

```
python3 subjects/bad-ink/cut.py <repo>/games/bad-ink/source/art/artist-idle.png subjects/bad-ink/layers 0.6
npx tsx subjects/bad-ink/build.ts                                  # rig + clips + clips.json -> subjects/bad-ink/out/rig/
npx tsx tools/charcheck.ts subjects/bad-ink/out/rig/artist.l2db /tmp/char \
    --ref subjects/bad-ink/out/rig/source.png --origin 498,1061    # bend test, rest pose, lint of every clip, film + trails
npx tsx subjects/bad-ink/holecheck.ts subjects/bad-ink/out/rig/artist.l2db /tmp/holes   # is a flagged gap the drawing's own?
npx tsx subjects/bad-ink/overlap.ts subjects/bad-ink/out/rig/artist.l2db                # does an arm pass behind a part?
npx tsx tools/render/filmstrip.ts subjects/bad-ink/out/rig/artist.l2db win_big --every 1 --cols 10 --cell 400 --out /tmp/strip
```

- `cut.py` scales his one flat drawing to the rig's size, then cuts it into head, body, each arm (with what it holds)
  and his legs: a seeded flood that stops at the ink lines; the ink between two parts goes to the part in front; what
  a part hides is painted on in flat colour (60 px).
- `build.ts` rigs the parts with LLM2D's character template. His legs are crossed and planted, so they are one still
  piece on the root and he moves from the belt up. Joints are measured on the picture. It writes each clip's brief to
  `clips.json`, where the tool's character check looks for it.
- `clips.ts` holds his moves (idle, win_small, win_big, near_miss, tease) and the **human limits**: every joint turn
  goes through `turn()`, which stops the build if a joint goes further from the drawn pose than a person could
  (studio rule 19). `IN` names the direction toward the reels for the chest and the head (studio rule 20: the first
  set had it backwards).
- `holecheck.ts` and `overlap.ts` are our own probes (studio rule 20, checks 3 and 4). They replace none of the
  tool's checks.

State (test 3, 30 Dec 2026): the build is inside every joint limit. The tool's character check **exits 1**: its bend
test flags the two chest poses (43 and 45 px against 30). `holecheck.ts` shows why: the drawing has a see-through gap
of its own beside his neck, and it travels when he leans; no hole opens in the art in any pose. Rest pose 0.01 of 765.
Lint: 0 blocking, 0 warnings on all five clips. `overlap.ts`: at most 30 px more hidden than at rest (allowance 40).
All five filmstrips were looked at large. The describe-back (a fresh reader describes each clip) has not been done.
Dylan has not approved the clips. Not exported into the game.

What the rig cannot do from this one drawing: change his face (no blink, no grin: that needs face drawings as hidden
layers) or make big moves (what the arms and head hide was never drawn). The drawn lunge the game uses for wins is
stronger than the rig's fist pump.

To put clips in the game without changing the shell, render each clip to frames and encode them as the clip files the
game already plays (`assets/character/*.webm` + `.webp`), then run check-crisp and check-character.
