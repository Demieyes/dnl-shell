// Exports the half-size copies phones load.
//
//   node tools/make-mobile.mjs [game-id]
//
// Every image slot marked mobile in the manifest is written at half size to
// assets/mobile/<same path>. Run it after the art set changes.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

import { loadGame } from './lib.mjs';

const { gameId, assetsDir, manifest } = await loadGame();
let written = 0;

for (const slot of manifest) {
	if (!slot.mobile || slot.kind !== 'image' || !slot.size) continue;
	const source = path.join(assetsDir, slot.path);
	if (!fs.existsSync(source)) continue;
	const target = path.join(assetsDir, 'mobile', slot.path);
	fs.mkdirSync(path.dirname(target), { recursive: true });
	// the upright scene fills a phone whose screen is about 1,170 px wide: half size showed as blurred (Dylan, Dec 2026)
	const k = /^background.*portrait$/.test(slot.id) ? 0.75 : 0.5;
	// a logo keeps its own shape (it may be any): forced into the slot's it was cut off (Cauldron Queen, Dec 2026)
	// (so does the panel behind the reels: Gear Jammer's 6 x 5 pockets lost half a column; and it stays sharp on a phone)
	const shape = slot.id === 'frame.backing' ? [Math.min(960, (await sharp(source).metadata()).width)] : slot.id === 'title.logo' ? [Math.round(slot.size[0] * k)] : [Math.round(slot.size[0] * k), Math.round(slot.size[1] * k)];
	await sharp(source)
		.resize(...shape)
		.toFile(target);
	written += 1;
}

console.log(`${gameId}: wrote ${written} half-size files to assets/mobile/`);
