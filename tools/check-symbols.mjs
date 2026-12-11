// Symbol set check (docs/SYMBOL-STANDARD.md, section 3).
//
//   node tools/check-symbols.mjs [game-id]
//
// Writes tools/shots/<game-id>-symbols.png: the whole set at reel size on the
// base and bonus backgrounds, at phone size, in grayscale and as silhouettes.
// Prints pairs of symbols whose silhouettes or grey tones are too alike.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

import { loadGame, root } from './lib.mjs';

const { gameId, assetsDir, symbolIds } = await loadGame();
const CELL = 150;
const SMALL = 70;
const N = 48; // comparison grid

const load = (id) => path.join(assetsDir, 'symbols', `${id}.png`);
const ids = symbolIds.filter((id) => fs.existsSync(load(id)));
const strip = async (transform, size = CELL) =>
	Promise.all(ids.map(async (id, index) => ({ input: await transform(sharp(load(id)).resize(size, size)).png().toBuffer(), left: index * CELL + (CELL - size) / 2, top: (CELL - size) / 2 })));

const width = ids.length * CELL;
const backdrop = async (name) => {
	const file = path.join(assetsDir, 'backgrounds', `${name}.jpg`);
	const base = fs.existsSync(file)
		? sharp(file).resize(width, CELL, { fit: 'cover', position: 'centre' })
		: sharp({ create: { width, height: CELL, channels: 3, background: '#222' } });
	// the reel backing darkens the scene behind the symbols
	return base.composite([{ input: { create: { width, height: CELL, channels: 4, background: { r: 7, g: 6, b: 10, alpha: 0.72 } } } }]).png().toBuffer();
};
const plain = (colour) => sharp({ create: { width, height: CELL, channels: 3, background: colour } }).png().toBuffer();

const silhouette = (image) => image.ensureAlpha().extractChannel('alpha').negate();
const rows = [
	[await backdrop('base'), await strip((image) => image)],
	[await backdrop('bonus'), await strip((image) => image)],
	[await backdrop('base'), await strip((image) => image, SMALL)],
	[await plain('#777'), await strip((image) => image.grayscale())],
	[await plain('#fff'), await strip(silhouette)],
];
const sheet = sharp({ create: { width, height: CELL * rows.length, channels: 3, background: '#000' } });
const layers = [];
for (const [index, [background, symbols]] of rows.entries()) {
	layers.push({ input: await sharp(background).composite(symbols).png().toBuffer(), left: 0, top: index * CELL });
}
const out = path.join(root, 'tools', 'shots', `${gameId}-symbols.png`);
fs.mkdirSync(path.dirname(out), { recursive: true });
await sheet.composite(layers).png().toFile(out);

// similarity: overlap of silhouettes, and distance between mean grey levels
const shape = async (id) => new Uint8Array(await sharp(load(id)).resize(N, N).ensureAlpha().extractChannel('alpha').raw().toBuffer()).map((v) => (v > 96 ? 1 : 0));
const grey = async (id) => {
	const { data } = await sharp(load(id)).resize(N, N).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
	let sum = 0, count = 0;
	for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 96) { sum += 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2]; count += 1; }
	return count ? sum / count : 0;
};
const shapes = Object.fromEntries(await Promise.all(ids.map(async (id) => [id, await shape(id)])));
const greys = Object.fromEntries(await Promise.all(ids.map(async (id) => [id, await grey(id)])));
const alike = [];
for (let a = 0; a < ids.length; a += 1) {
	for (let b = a + 1; b < ids.length; b += 1) {
		let both = 0, either = 0;
		for (let i = 0; i < N * N; i += 1) { both += shapes[ids[a]][i] & shapes[ids[b]][i]; either += shapes[ids[a]][i] | shapes[ids[b]][i]; }
		const overlap = either ? both / either : 0;
		const tone = Math.abs(greys[ids[a]] - greys[ids[b]]);
		if (overlap > 0.9) alike.push(`${ids[a]} and ${ids[b]}: same silhouette (${Math.round(overlap * 100)}% overlap)${tone < 18 ? ' and same grey tone' : ''}`);
	}
}

console.log(`${gameId}: ${ids.length} symbols -> ${path.relative(root, out)}`);
console.log('Rows: base scene, bonus scene, phone size, grayscale, silhouette');
console.log(alike.length ? `\nToo alike:\n  ${alike.join('\n  ')}\n` : '\nNo pair is too alike.\n');
process.exit(alike.length ? 1 : 0);
