# DNL shell

The reusable slot game shell for DNL Studios on Stake Engine. A game is one
folder under `games/`: a definition file, the maths output, and art dropped
into fixed, named slots. The shell code does not change from game to game.

## Run it

```
pnpm install
pnpm dev            # http://localhost:3001, plays games/sample-lines against local books
pnpm build          # static build in apps/shell/build/<game-id>/
DNL_GAME=<game-id> pnpm dev     # another game
```

Node 22.16 or later and pnpm 10.

## Layout

| Path | What it is |
| --- | --- |
| `manifest/slots.js` | The asset manifest: every slot a game fills. |
| `manifest/ladder.js` | The feature ladder: nine bonus menu slots and their prices, the same in every game. |
| `games/<id>/game.js` | Questionnaire answers, palette, features, rules text. |
| `games/<id>/math/` | Front-end config written by the Math SDK. |
| `games/<id>/assets/` | The game's art and audio, one file per slot. |
| `games/<id>/dev-books/` | A small set of books for local play. Never in a build. |
| `apps/shell/src/shell/` | The DNL screens (HTML): intro, control bar, features, cards, rules. |
| `apps/shell/src/components/`, `src/game/` | Reels (Pixi) and book playback. |
| `packages/` | Stake Engine Web SDK packages (see NOTICE.md). |
| `tools/` | Asset validator, placeholder and mobile exporters, screen check. |

## Start here

| Read | For |
| --- | --- |
| `docs/STUDIO-RULES.md` | Every standing choice: how a DNL game plays, looks, sounds and is submitted. |
| `docs/PLAYBOOK.md` | The steps to make the next game, in order, with the checks. |
| `docs/NEW-GAME-BRIEF.md` | The questions answered for each new game. |

```
node tools/new-game.mjs <id> "<Title>"                      a new game that runs at once on stand-ins
node tools/package-release.mjs <id> <math library dir>      front end and maths zips, packed for Engine
python3 tools/make-media.py <id>                            tile pictures in Engine's two shapes
python3 tools/make-game-details.py <id> <math library dir>  the description with replay IDs
```

## Asset tools

```
node tools/validate-assets.mjs <game-id>          # which slots are filled
node tools/validate-assets.mjs <game-id> --ship   # also requires audio and character clips
node tools/make-placeholders.mjs <game-id>        # labelled stand-ins for empty image slots
node tools/make-mobile.mjs <game-id>              # half-size copies for phones
node tools/check-screens.mjs desktop|portrait     # screenshots of every screen (dev server running)
```

`node tools/check-symbols.mjs <game-id>` checks a symbol set against `docs/SYMBOL-STANDARD.md`.

See `docs/ASSET-MANIFEST.md` for the slot list and `docs/STATUS.md` for what is
and is not done.
