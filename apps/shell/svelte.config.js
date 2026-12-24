import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const game = process.env.DNL_GAME || 'sample-lines';
const gameDir = path.join(root, 'games', game);
// a build serves the small copies made by tools/shrink-assets.mjs, the dev server the full-quality originals
const shrunk = path.join(root, 'out', 'shrunk', game, 'files');
const assets = process.argv.includes('build') && fs.existsSync(shrunk) ? shrunk : path.join(gameDir, 'assets');
// A demo build (tools/build-demo.mjs) plays from bundled sample rounds and goes to its own folder.
const out = process.env.VITE_DNL_DEMO === '1' ? `build/${game}-demo` : `build/${game}`;

/** @type {import('@sveltejs/kit').Config} */
export default {
	preprocess: vitePreprocess(),
	kit: {
		adapter: adapter({ pages: out, assets: out, fallback: undefined }),
		// The game's asset folder is served as the site's static files,
		// so a slot at assets/symbols/H1.png is fetched from ./symbols/H1.png.
		files: { assets },
		alias: {
			$game: path.join(gameDir, 'game.js'),
			$gameMath: path.join(gameDir, 'math', 'config_fe.json'),
			$gameStats: path.join(gameDir, 'math', 'mode_stats.json'),
			$manifest: path.join(root, 'manifest', 'slots.js'),
			$ladder: path.join(root, 'manifest', 'ladder.js'),
		},
		paths: { relative: true },
		// Some hosts reserve names starting with an underscore, so a demo keeps its code in app/.
		...(process.env.VITE_DNL_DEMO === '1' ? { appDir: 'app' } : {}),
		output: { bundleStrategy: 'single' },
	},
};
