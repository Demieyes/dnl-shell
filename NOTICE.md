# Third-party code

## Stake Engine Web SDK

- Source: https://github.com/StakeEngine/web-sdk
- Commit: 1843d60cedb94b390e641b563f32ad64353bec5e (28 November 2025)
- Copied: `packages/` only. The sample games and their art and audio are not in this repository.

Licence position, checked 11 December 2026: the repository has no LICENSE
file and no copyright notice. Every one of its 36 `package.json` files, the
root included, declares `"license": "MIT"`. That declaration is the only
licence statement in the repository.

Changes made to the copied packages:

- `packages/pixi-svelte/src/lib/utils.svelte.ts`: `preloadFont` no longer
  loads a Typekit font from use.typekit.net. The shell bundles its fonts.

`apps/shell/src/game/` and `apps/shell/src/components/` follow the structure
of the SDK's `apps/lines` sample (same MIT declaration) and call its helpers.

## Stake Engine Math SDK

- Source: https://github.com/StakeEngine/math-sdk
- Commit: 141b4e89065ac4400769709a919259a923430c4d (2 November 2026)
- Licence: MIT, with a LICENSE file ("Copyright (c) 2025 Stake Engine").
- Not copied. `games/sample-lines/math/` and `dev-books/` are output of its
  `games/0_0_lines` sample.

## Fonts

Cinzel and Barlow Condensed, SIL Open Font License, bundled from the
`@fontsource` npm packages.
