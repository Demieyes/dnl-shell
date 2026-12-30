# Bad Ink: the tattoo artist on a rig (a test, not in the game yet)

Made 30 Dec 2026 with LLM2D (the rigger Dylan owns; the tool itself is not in this repo and must not be).
These three files are ours. They run inside the LLM2D folder as `subjects/bad-ink/`:

```
python3 subjects/bad-ink/cut.py <repo>/games/bad-ink/source/art/artist-idle.png subjects/bad-ink/layers 0.6
npx tsx subjects/bad-ink/build.ts                                  # rig + clips -> subjects/bad-ink/out/rig/artist.l2db
npx tsx src/cli.ts lint subjects/bad-ink/out/rig/artist.l2db       # must print 0 blocking for every clip
npx tsx tools/render/filmstrip.ts subjects/bad-ink/out/rig/artist.l2db win_big --every 5 --cols 5 --cell 380 --out /tmp/strip
```

- `cut.py` cuts his one flat drawing into head, body, each arm (with what it holds) and his legs, free: a seeded
  flood that stops at the ink lines; the ink between two parts goes to the part in front; what a part hides is
  painted on in flat colour.
- `build.ts` rigs the parts with LLM2D's character template. His legs are crossed and planted, so they are one still
  piece on the root and he moves from the hips up. Joints are measured on the picture.
- `clips.ts` holds his moves (idle, win_small, win_big, near_miss, tease) and the **human limits**: every joint turn
  goes through `turn()`, which stops the build if a joint goes further from the drawn pose than a person could
  (studio rule 19). The build prints how far each joint went against its limit.

State: all five clips pass LLM2D's lint and were looked at as filmstrips. Dylan has not approved them. Not exported
into the game. To put them in the game without changing the shell, render each clip to frames and encode them as the
clip files the game already plays (`assets/character/*.webm` + `.webp`), then run check-crisp and check-character.
