import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const game = process.env.DNL_GAME || 'sample-lines';
const gameDir = path.join(root, 'games', game);
const assetsDir = path.join(gameDir, 'assets');
// whose game it is: game.studio names a folder in studios/ (DNL when it says nothing)
const { default: definition } = await import(pathToFileURL(path.join(gameDir, 'game.js')).href);
const { default: studio } = await import(pathToFileURL(path.join(root, 'studios', definition.studio ?? 'dnl', 'studio.js')).href);
// a build serves the small copies tools/shrink-assets.mjs has just made (see svelte.config.js); the dev server the originals
const namesFile = path.join(root, 'out', 'shrunk', game, 'names.json');
const names = process.argv.includes('build') && fs.existsSync(namesFile) ? JSON.parse(fs.readFileSync(namesFile, 'utf8')) : { renamed: {}, phone: {} };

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
			? `export const gameId = ${JSON.stringify(game)};\nexport const studioName = ${JSON.stringify(studio.name)};\nexport const files = ${JSON.stringify(listFiles(assetsDir))};\nexport const renamed = ${JSON.stringify(names.renamed)};\nexport const phone = ${JSON.stringify(names.phone)};`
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

// Dev server only: the page runs under the same content rules as on Engine (read off a live game, Dec 2026), so anything
// Engine would refuse fails here too: a video from a blob left the Wicker Husband frozen there and nowhere else.
const ENGINE_RULES =
	"default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; img-src 'self' data: blob:; font-src 'self' https://fonts.gstatic.com; connect-src 'self' data: ws: https://rgsd.engine.io; frame-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors *;";
const engineRules = () => ({
	name: 'dnl-engine-rules',
	apply: 'serve',
	configureServer(server) {
		server.middlewares.use((_req, res, next) => {
			res.setHeader('content-security-policy', ENGINE_RULES);
			next();
		});
	},
});

export default defineConfig({
	plugins: [dnlAssets(), dnlDevBooks(), engineRules(), sveltekit()],
	server: { fs: { allow: [root] } },
	build: { sourcemap: false },
});
