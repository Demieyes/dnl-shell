# Final review (harsh)

Every game goes through this before Dylan sees a build and again before it is submitted.
It is judged against the 10 most-played Engine games on Stake (`tools/review/benchmark.json`,
played in Fun Play on 14 Dec 2026: numbers and notes only, nothing copied).

```
DNL_GAME=<id> pnpm dev                        (running)
node tools/review/capture.mjs <id>            intro, idle, spin, tease into a bonus, big win, phone
python3 tools/review/score.py <id>            measured scores + release/<id>/review-contact.jpg
```

Then Claude grades the looked-at categories in `release/<id>/REVIEW.md` from the contact sheet,
next to the benchmark notes, bluntly. Any category under 7 is a fail; the game passes only with
no fail and an average of 8 or more. A fail lists the fixes in order of impact.

Re-capture the benchmark every month or so (the top 10 changes), and grow it to 50 games.
