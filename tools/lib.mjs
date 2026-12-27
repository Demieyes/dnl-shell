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
	// frame art that states its own size and window (game.frameArt) is checked at that size
	// a board drawn as cells brings its own panel (300 px a cell), and a 2x2 symbol its own bigger picture (Gear Jammer)
	if (game.road) for (const slot of manifest) if (slot.id === 'frame.backing') slot.size = [1800, 1500]; else if (slot.id === 'symbol.R') slot.size = [1024, 1024];
	// (a board wider than five reels has a panel of its own shape, 200 px a cell)
	if (!game.road && math.numReels !== 5) for (const slot of manifest) if (slot.id === 'frame.backing') slot.size = [200 * math.numReels, 200 * math.numRows[0]];
	if (game.frameArt) for (const slot of manifest) if (slot.id === 'frame.reels') slot.size = game.frameArt.size;
	// win banners drawn taller than the default (game.bannerSize)
	if (game.bannerSize) for (const slot of manifest) if (slot.id.startsWith('banner.')) slot.size = game.bannerSize;
	// the poster is the first frame of the clips, so it has their canvas (game.character.canvas)
	if (game.character?.canvas) for (const slot of manifest) if (slot.id === 'character.poster') slot.size = game.character.canvas;
	return { gameId, gameDir, assetsDir: path.join(gameDir, 'assets'), game, math, symbolIds, manifest };
};

/** With the bonus menu open, opens a feature's confirm card: straight from the grid, or by turning the card deck to it. */
export const pickFeature = async (page, name) => {
	const go = page.getByRole('button', { name: new RegExp(`^(BUY|PLAY|ACTIVATE|ACTIVE) .*${name}`, 'i') });
	const tabs = page.locator('.dlg [role=tab]');
	for (let t = 0; t < Math.max(1, await tabs.count()); t++) {
		if (await tabs.count()) await tabs.nth(t).click();
		for (let i = 0; i < 6; i++) {
			if (await go.count()) return go.first().click();
			if (!(await page.locator('.dlg .arrow.next').count())) break;
			await page.locator('.dlg .arrow.next').click();
			await page.waitForTimeout(60);
		}
	}
	throw new Error(`the bonus menu has no "${name}"`);
};
