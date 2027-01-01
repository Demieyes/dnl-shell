// Builds a game for Stake Engine and packs the two uploads the way Engine wants them.
//
//   node tools/package-release.mjs <game-id> [math-sdk game library dir]
//
// Writes release/<id>/<Name>-frontend.zip (index.html at the top of the zip: Engine refuses a
// zip whose index.html sits inside a folder) and, when the library dir is given,
// release/<id>/<Name>-math.zip (index.json, the lookup tables and the compressed books at the top).
// The build makes its own small copies of the art (tools/shrink-assets.mjs) and must pass tools/check-weight.mjs, or
// nothing is packed (--unchecked packs anyway, for a test). Run tools/check-maths.py and the screen checks first.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

import { loadGame, root } from './lib.mjs';

const [id, library] = process.argv.slice(2);
const { game } = await loadGame(id);
const name = game.title.replace(/[^A-Za-z0-9]+/g, '');
const out = path.join(root, 'release', id);
fs.mkdirSync(out, { recursive: true });
const run = (command, args, options) => {
	const result = spawnSync(command, args, { stdio: 'inherit', ...options });
	if (result.status !== 0) throw new Error(`${command} ${args.join(' ')} failed`);
};
const zip = (folder, file, extra = []) => {
	fs.rmSync(file, { force: true });
	run('zip', ['-q', '-r', ...extra, file, '.'], { cwd: folder });
};

// Engine's "low quality assets" (generic or AI art, standard fonts, emoji, gradient fills): first, because it is quick and nothing with failing art is worth building
if (!process.argv.includes('--unchecked')) run('node', [path.join(root, 'tools', 'make-placeholders.mjs'), id, '--check']);
if (!process.argv.includes('--unchecked')) run('python3', [path.join(root, 'tools', 'check-art.py'), id]);
// everything Dylan has had to point out himself: cards that stand still, soft films, grey transitions, a bonus bought twice, badges too big
if (!process.argv.includes('--unchecked')) run('node', [path.join(root, 'tools', 'check-polish.mjs'), id]);
// the faults Engine's community named in Captain Squawk (29 Dec 2026): blurry clips, cut frame art, static or cut-off symbols
if (!process.argv.includes('--unchecked')) run('python3', [path.join(root, 'tools', 'check-crisp.py'), id]);
if (!process.argv.includes('--unchecked')) run('python3', [path.join(root, 'tools', 'check-joins.py'), id]);
if (!process.argv.includes('--unchecked')) run('python3', [path.join(root, 'tools', 'check-flow.py'), id]);
run('pnpm', ['build'], { cwd: root, env: { ...process.env, DNL_GAME: id, VITE_DNL_DEMO: '' } });
const build = path.join(root, 'apps', 'shell', 'build', id);
const index = path.join(build, 'index.html');
if (!fs.existsSync(index) || fs.statSync(index).size === 0) throw new Error('The build has no index.html');
const leaked = fs.readdirSync(build, { recursive: true }).filter((file) => /dev-books|\.map$/.test(String(file)));
// too heavy for a phone, one picture for both scenes, symbols that do not move, a replay card off the screen: not packed
if (!process.argv.includes('--unchecked')) run('node', [path.join(root, 'tools', 'check-weight.mjs'), id]);
if (leaked.length) throw new Error(`Dev files in the build: ${leaked.slice(0, 5).join(', ')}`);
zip(build, path.join(out, `${name}-frontend.zip`));
console.log(`release/${id}/${name}-frontend.zip  (version ${game.version})`);

if (library) {
	const publish = path.join(library, 'publish_files');
	if (!fs.existsSync(path.join(publish, 'index.json'))) throw new Error(`No publish_files/index.json in ${library}`);
	zip(publish, path.join(out, `${name}-math.zip`), ['-0']);
	console.log(`release/${id}/${name}-math.zip`);
}
