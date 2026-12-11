import path from 'node:path';
import { fileURLToPath } from 'node:url';
import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const game = process.env.DNL_GAME || 'sample-lines';
const gameDir = path.join(root, 'games', game);

/** @type {import('@sveltejs/kit').Config} */
export default {
	preprocess: vitePreprocess(),
	kit: {
		adapter: adapter({ pages: `build/${game}`, assets: `build/${game}`, fallback: undefined }),
		// The game's asset folder is served as the site's static files,
		// so a slot at assets/symbols/H1.png is fetched from ./symbols/H1.png.
		files: { assets: path.join(gameDir, 'assets') },
		alias: {
			$game: path.join(gameDir, 'game.js'),
			$gameMath: path.join(gameDir, 'math', 'config_fe.json'),
			$gameStats: path.join(gameDir, 'math', 'mode_stats.json'),
			$manifest: path.join(root, 'manifest', 'slots.js'),
			$ladder: path.join(root, 'manifest', 'ladder.js'),
		},
		paths: { relative: true },
		output: { bundleStrategy: 'single' },
	},
};
