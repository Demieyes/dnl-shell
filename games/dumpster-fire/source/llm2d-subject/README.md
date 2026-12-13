# Dumpster Fire symbols for LLM2D

The layer art, drawn flame frames and build scripts for the eleven animated symbols.
They run inside a local LLM2D install (copy this folder to `subjects/dumpster-fire`, the set file to
`subjects/sets/dumpster_fire.json`), then `npx tsx subjects/dumpster-fire/build.ts`, `pnpm l2d batch set`
and `pnpm l2d export --target apps/shell --set subjects/sets/dumpster_fire.json --assets l2d-assets --base ./l2d`;
copy `apps/shell/l2d-assets/dumpster_fire` to `games/dumpster-fire/assets/l2d/`.
LLM2D itself is licensed to Dylan only and is not in this repo.
