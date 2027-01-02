# The Widow's rig (ours; runs inside the LLM2D folder as `subjects/widow/`, the tool itself is not in this repo)
    python3 cut.py <folder with Widow.png, Widow-Body.png and the faces>   # layers
    npx tsx subjects/widow/build.ts                                        # rig and clips
    npx tsx subjects/widow/film.mts <out> "idle:7,win_small:2.4" 470 720 0.405 235 700   # 60 fps pictures
State, 1 Jan 2027: rest pose 0 of 765. Lint clean except win_big's length (3.6 s, the tool's band for a symbol win ends at 2.6 s; kept on purpose: he finds
quick moves fake). Bend test: 3 of 28 poses flagged for stretch (hip, hair_r, hand_r, each past what the clips use). Describe-back not done. To do: an outline
under the far arm's hidden root. Originals: `D:\Slot\Downloads\SevenDeadHusbands-Art.zip` on Dylan's computer.
