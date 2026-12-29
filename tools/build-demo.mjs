// Builds a demo of one game: the real shell and maths, played from the sample rounds in
// games/<id>/dev-books with pretend money and no server. For showing and testing only.
//
//   DNL_GAME=vampire-husband node tools/build-demo.mjs
//
// Output: apps/shell/build/<id>-demo. Open its index.html from any static host.
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const gameId = process.env.DNL_GAME || 'sample-lines';
const { default: game } = await import(`../games/${gameId}/game.js`);
const { default: studio } = await import(`../studios/${game.studio ?? 'dnl'}/studio.js`);
const out = path.join(root, 'apps', 'shell', 'build', `${gameId}-demo`);

execSync('pnpm --filter shell build', { cwd: root, stdio: 'inherit', env: { ...process.env, DNL_GAME: gameId, VITE_DNL_DEMO: '1' } });

const books = path.join(root, 'games', gameId, 'dev-books');
fs.mkdirSync(path.join(out, 'demo-books'), { recursive: true });
// (a round kept only for tests, such as the max win for check-polish, never turns up in the demo)
for (const file of fs.readdirSync(books)) fs.writeFileSync(path.join(out, 'demo-books', file), JSON.stringify(JSON.parse(fs.readFileSync(path.join(books, file), 'utf8')).filter((book) => !book.test)));

// Some hosts reserve file names starting with an underscore: rename any, and every mention of them.
const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]));
for (const file of walk(out).filter((f) => path.basename(f).startsWith('_'))) {
	const from = path.basename(file);
	const to = from.replace(/^_+/, '');
	fs.renameSync(file, path.join(path.dirname(file), to));
	for (const text of walk(out).filter((f) => /\.(html|js|css|json)$/.test(f) && !f.includes('demo-books'))) {
		const body = fs.readFileSync(text, 'utf8');
		if (body.includes(from)) fs.writeFileSync(text, body.split(from).join(to));
	}
}

// A title and a short description, for hosts that list or search their pages.
const index = path.join(out, 'index.html');
const title = `${game.title} demo`;
const about = `A playable demo of the slot game ${game.title} by ${studio.name}. Spin the reels, try the bonus menu and features, and hear the game's sounds. It plays with pretend money from a small sample of rounds and takes no real bets. Also called a slot demo or free-play build.`;
let html = fs.readFileSync(index, 'utf8');
html = html.replace('<meta charset="utf-8" />', `<meta charset="utf-8" />\n\t\t<title>${title}</title>\n\t\t<meta name="claude:search" content="${about}" />`);
fs.writeFileSync(index, html);

const files = fs.readdirSync(out, { recursive: true }).filter((f) => fs.statSync(path.join(out, f)).isFile());
const bytes = files.reduce((sum, f) => sum + fs.statSync(path.join(out, f)).size, 0);
console.log(`${title}: ${files.length} files, ${(bytes / 1e6).toFixed(1)} MB, in ${path.relative(root, out)}`);
