// Shared by the asset tools: which game, where its files are, its manifest.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { buildManifest } from '../manifest/slots.js';

export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

export const loadGame = async (gameId = process.argv[2] || process.env.DNL_GAME || 'sample-lines') => {
	const gameDir = path.join(root, 'games', gameId);
	if (!fs.existsSync(gameDir)) throw new Error(`No game folder: games/${gameId}`);
	const game = (await import(pathToFileURL(path.join(gameDir, 'game.js')).href)).default;
	const math = JSON.parse(fs.readFileSync(path.join(gameDir, 'math', 'config_fe.json'), 'utf8'));
	const symbolEntries = Array.isArray(math.symbols) ? math.symbols.flatMap((s) => Object.keys(s)) : Object.keys(math.symbols);
	const rank = (id) => (id.startsWith('H') ? 0 : id.startsWith('L') ? 100 : 200) + Number(id.slice(1) || 0);
	const symbolIds = symbolEntries.sort((a, b) => rank(a) - rank(b));
	const manifest = buildManifest({ symbolIds, featureSlots: game.features.map((feature) => feature.slot), rows: math.numRows[0] });
	return { gameId, gameDir, assetsDir: path.join(gameDir, 'assets'), game, math, symbolIds, manifest };
};
