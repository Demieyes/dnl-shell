God of Dice symbols in layers (1 Jan 2027). In the game since 0.3.3.
Three rounds of blind readers (fresh assistants, 30 clips each; answers and verdicts in describe/): round 1 found ragged cuts, a grey patch, a see-through blink and hardly any movement; round 2 clean cuts, weak K and 10, eyes that snap open on landing; round 3 passed, after a hole under the 10's moss was closed (read again, passed).
Export: the tool on Dylan's D: drive is older than the shell's runtime (apps/shell/src/l2d/runtime/format/json.ts has keyTime, put in for other games): after an export, `git checkout apps/shell/src/l2d/runtime apps/shell/src/l2d/.l2d-owned.json`.
1. ../layers/split.py <sheets> <out> cuts the layers from the painted symbols (parts.py says what comes loose); out/ holds the result.
2. In the LLM2D tool (Dylan's own, never commit it here): out -> subjects/god-of-dice/layers, build.ts + film.ts -> subjects/god-of-dice, set.json -> subjects/sets/god_of_dice.json.
3. npx tsx subjects/god-of-dice/build.ts; film.ts <folder> for a film of all ten; pnpm l2d batch set subjects/sets/god_of_dice.json; describe-backs; batch record; export as in hot-mess/source/rig/README.md.
4. game.js: board { l2d: 'god_of_dice', l2dRest: true }. Big wins stay the filmed sheets.
