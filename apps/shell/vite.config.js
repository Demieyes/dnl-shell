import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const game = process.env.DNL_GAME || 'sample-lines';
const gameDir = path.join(root, 'games', game);
const assetsDir = path.join(gameDir, 'assets');

const listFiles = (dir, base = dir) =>
	fs.existsSync(dir)
		? fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
				const full = path.join(dir, entry.name);
				return entry.isDirectory()
					? listFiles(full, base)
					: [path.relative(base, full).split(path.sep).join('/')];
			})
		: [];

// virtual:dnl-assets lists the files present in the game's asset folder,
// so the shell knows which optional slots are filled without probing the network.
const dnlAssets = () => ({
	name: 'dnl-assets',
	resolveId: (id) => (id === 'virtual:dnl-assets' ? '\0virtual:dnl-assets' : undefined),
	load: (id) =>
		id === '\0virtual:dnl-assets'
			? `export const gameId = ${JSON.stringify(game)};\nexport const files = ${JSON.stringify(listFiles(assetsDir))};`
			: undefined,
});

// Dev server only: serves the small book sets used by the local stand-in for the RGS.
const dnlDevBooks = () => ({
	name: 'dnl-dev-books',
	apply: 'serve',
	configureServer(server) {
		server.middlewares.use('/__dev-books', (req, res) => {
			const name = path.basename((req.url || '').split('?')[0]);
			const file = path.join(gameDir, 'dev-books', name);
			if (!name.endsWith('.json') || !fs.existsSync(file)) {
				res.statusCode = 404;
				return res.end('not found');
			}
			res.setHeader('content-type', 'application/json');
			fs.createReadStream(file).pipe(res);
		});
	},
});

export default defineConfig({
	plugins: [dnlAssets(), dnlDevBooks(), sveltekit()],
	server: { fs: { allow: [root] } },
	build: { sourcemap: false },
});
