God of Dice symbols in layers (1 Jan 2027). Status: all ten rigged, lint clean, every clip's frames looked at; NOT in the game yet.
Waiting for: the blind describe-back (rule 21), 30 clips, by a fresh assistant or Dylan. The exporter refuses until it is in; not worked round.
1. ../layers/split.py <sheets> <out> cuts the layers from the painted symbols (parts.py says what comes loose); out/ holds the result.
2. In the LLM2D tool (Dylan's own, never commit it here): out -> subjects/god-of-dice/layers, build.ts + film.ts -> subjects/god-of-dice, set.json -> subjects/sets/god_of_dice.json.
3. npx tsx subjects/god-of-dice/build.ts; film.ts <folder> for a film of all ten; pnpm l2d batch set subjects/sets/god_of_dice.json; describe-backs; batch record; export as in hot-mess/source/rig/README.md.
4. game.js: board { l2d: 'god_of_dice', l2dRest: true }. Big wins stay the filmed sheets.
