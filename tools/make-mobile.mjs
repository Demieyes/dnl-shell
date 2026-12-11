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
	await sharp(source)
		.resize(Math.round(slot.size[0] / 2), Math.round(slot.size[1] / 2))
		.toFile(target);
	written += 1;
}

console.log(`${gameId}: wrote ${written} half-size files to assets/mobile/`);
