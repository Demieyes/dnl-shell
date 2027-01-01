// Checks a game's asset folder against the manifest.
//
//   node tools/validate-assets.mjs [game-id] [--ship]
//
// Reports every slot as filled, empty, or wrong size, and lists files that
// are in the folder but match no slot. Exit code 1 when a required slot is
// empty or an image is the wrong size. With --ship, audio and character clips
// are required too.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

import { loadGame } from './lib.mjs';

const ship = process.argv.includes('--ship');
const { gameId, assetsDir, manifest } = await loadGame(process.argv.slice(2).find((arg) => !arg.startsWith('--')));

const walk = (dir, base = dir) =>
	fs.existsSync(dir)
		? fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
				const full = path.join(dir, entry.name);
				return entry.isDirectory() ? walk(full, base) : [path.relative(base, full).split(path.sep).join('/')];
			})
		: [];

const files = new Set(walk(assetsDir));
const rows = [];
let failures = 0;

const gameDef = await import(`../games/${process.argv[2]}/game.js`).then((m) => m.default).catch(() => null);
for (const slot of manifest) {
	const present = files.has(slot.path);
	// (a filmed character, game.character.film, wins in film/bigwin, not in win.webm: the film folder's own clips are checked below)
	const required = (slot.required && !files.has(slot.path.replace('cards/feature-', 'cards/deck-'))) || (ship && (slot.kind === 'audio' || slot.id === 'character.idle' || (slot.id === 'character.win' && !gameDef?.character?.film)));
	let status = present ? 'filled' : required ? 'EMPTY (required)' : 'empty';
	if (present && slot.kind === 'image' && slot.size) {
		const meta = await sharp(path.join(assetsDir, slot.path)).metadata();
		// the painted number sheet may be any size when game.js lists its own cuts for that size (game.digits)
		const own = slot.id === 'ui.digits' && gameDef?.digits && meta.width === gameDef.digits.width && meta.height === gameDef.digits.height;
		// a logo may be any shape: the game measures it (shell/Logo.svelte), so it only has to be sharp enough
		const logo = slot.id === 'title.logo' && meta.width >= 900 && meta.width / meta.height >= 1.3;
		if (!own && !logo && (meta.width !== slot.size[0] || meta.height !== slot.size[1])) {
			status = `WRONG SIZE ${meta.width}x${meta.height}, wants ${slot.size.join('x')}`;
		}
	}
	if (status.startsWith('EMPTY') || status.startsWith('WRONG')) failures += 1;
	rows.push({ slot: slot.id, file: slot.path, status });
}

if (ship && gameDef?.character?.film) for (const clip of (gameDef.character.calmPlays ? [...new Set(['rest', ...Object.values(gameDef.character.calmPlays)])] : ['rest', 'smallwin', 'tease', 'bigwin'])) for (const kind of ['mp4', 'webm']) {
	const file = `character/film/${clip}.${kind}`;
	if (!files.has(file)) { failures += 1; rows.push({ slot: 'character.film', file, status: 'EMPTY (required)' }); }
}

const known = new Set(manifest.flatMap((slot) => [slot.path, `mobile/${slot.path}`]));
const strays = [...files].filter((file) => !known.has(file));

const filled = rows.filter((row) => row.status === 'filled').length;
console.log(`\n${gameId}: ${filled} of ${rows.length} slots filled${ship ? ' (ship check)' : ''}\n`);
for (const row of rows.filter((row) => row.status !== 'filled')) {
	console.log(`  ${row.status.padEnd(20)} ${row.file}`);
}
if (strays.length) {
	console.log('\n  Files that match no slot:');
	for (const file of strays) console.log(`    ${file}`);
}
console.log(failures ? `\n${failures} problem(s).\n` : '\nNo problems.\n');
process.exit(failures ? 1 : 0);
