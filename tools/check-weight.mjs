// Is the built game light, and does it have what a build easily goes out without? (DNL, Dec 2026: Wicker Husband was
// submitted at 90 MB, with one picture for both scenes and a replay card wider than a phone.)
//
//   DNL_GAME=<id> pnpm build && node tools/check-weight.mjs <id>          (or package-release.mjs, which builds)
//
// Fails when: a phone has to fetch more than 10 MB before it can tap to continue (15 MB on a desktop); the build is over
// 75 MB (our own limit, not Engine's; it was 60 until sharper win-screen clips, 28 Dec 2026); the bonus scene is the main scene's picture; a paying symbol has no win move (game.react, or its own clip);
// the replay card does not fit one of Engine's sizes.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { chromium } from 'playwright';
import sharp from 'sharp';

import { loadGame, root } from './lib.mjs';

const { gameId, assetsDir, game, symbolIds } = await loadGame();
const build = path.join(root, 'apps', 'shell', 'build', gameId);
if (!fs.existsSync(path.join(build, 'index.html'))) throw new Error(`No build in apps/shell/build/${gameId}: build it first`);
const MB = 1e6;
const rows = [];
const check = (name, ok, say) => rows.push([ok ? 'PASS' : 'FAIL', name, say]);

const all = fs.readdirSync(build, { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile()).reduce((sum, entry) => sum + fs.statSync(path.join(entry.parentPath, entry.name)).size, 0);
check('whole build', all <= 75 * MB, `${(all / MB).toFixed(1)} MB (limit 75)`);

// the two scenes, side by side: how different are they on average, colour by colour
for (const name of ['', '.portrait']) {
	const tiny = (file) => sharp(path.join(assetsDir, 'backgrounds', `${file}${name}.jpg`)).resize(48, 48, { fit: 'fill' }).removeAlpha().raw().toBuffer();
	const [base, bonus] = await Promise.all([tiny('base'), tiny('bonus')]);
	const apart = base.reduce((sum, value, i) => sum + Math.abs(value - bonus[i]), 0) / base.length;
	check(`bonus scene${name ? ' upright' : ''} is its own picture`, apart >= 18, `${apart.toFixed(0)} apart (needs 18; the same picture is 0)`);
}

const pays = symbolIds.filter((id) => /^[HL]\d|^W$|^S$/.test(id));
// (a live rig moves it: its own file, or one for each face a wild wears, each with a `win` clip inside)
const rigs = (id) => (game.rigs?.symbols ?? []).filter((name) => name === id || new RegExp(`^${id}\\d+$`).test(name)).map((name) => path.join(assetsDir, 'rigs', `${name}.l2db`));
const rigged = (id) => rigs(id).length > 0 && rigs(id).every((file) => fs.existsSync(file) && fs.readFileSync(file).includes('win'));
const still = pays.filter((id) => !rigged(id) && !game.react?.[id] && !game.liveSymbols?.clips?.[id] && !game.board?.l2d);
check('every symbol moves when it wins', !still.length, still.length ? `nothing for ${still.join(', ')}` : `${pays.length} symbols`);

const TYPES = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', mp4: 'video/mp4', webm: 'video/webm', mp3: 'audio/mpeg', woff2: 'font/woff2', woff: 'font/woff' };
const server = http.createServer((req, res) => {
	const file = path.join(build, decodeURIComponent(new URL(req.url, 'http://x').pathname));
	if (!file.startsWith(build) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
	const size = fs.statSync(file).size;
	const range = /bytes=(\d+)-(\d*)/.exec(req.headers.range ?? '');
	const start = range ? Number(range[1]) : 0;
	const end = range && range[2] ? Number(range[2]) : size - 1;
	res.writeHead(range ? 206 : 200, { 'content-type': TYPES[file.split('.').pop()] ?? 'application/octet-stream', 'content-length': end - start + 1, 'accept-ranges': 'bytes', 'cache-control': 'max-age=600', ...(range ? { 'content-range': `bytes ${start}-${end}/${size}` } : {}) });
	fs.createReadStream(file, { start, end }).pipe(res);
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const address = `http://localhost:${server.address().port}/index.html?replay=true&game=check&version=1&mode=base&event=1&currency=USD&amount=1000000&lang=en&device=desktop&social=false&demo=true&rgs_url=localhost`;
const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });

for (const [name, viewport, mobile, limit] of [['phone', { width: 375, height: 667 }, true, 10], ['desktop', { width: 1200, height: 675 }, false, 15]]) {
	const context = await browser.newContext({ viewport, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: mobile ? 3 : 1 });
	const page = await context.newPage();
	const seen = new Map();
	page.on('request', (request) => {
		const file = path.join(build, decodeURIComponent(new URL(request.url()).pathname));
		if (request.url().startsWith('http://localhost') && fs.existsSync(file) && fs.statSync(file).isFile()) seen.set(path.relative(build, file), fs.statSync(file).size);
	});
	const sum = () => [...seen.values()].reduce((a, b) => a + b, 0);
	// the page itself notes the moment the title appears: seen from here, a slow computer notices it seconds late and counted
	// what only starts behind it (Cauldron Queen, Dec 2026)
	await page.addInitScript(() => {
		performance.setResourceTimingBufferSize(1000);
		const watch = new MutationObserver(() => { if (document.querySelector('.title, .intro')) { window.__titleAt = performance.now(); watch.disconnect(); } });
		watch.observe(document, { childList: true, subtree: true });
	});
	await page.goto(address);
	await page.waitForSelector('.title, .intro', { timeout: 60000 });
	const started = await page.evaluate(() => performance.getEntriesByType('resource').filter((e) => e.startTime > window.__titleAt).map((e) => new URL(e.name).pathname.slice(1)));
	const after = new Set(started.map((file) => decodeURIComponent(file)));
	// (a request still under way has no entry yet: only what is known to have finished before, or to have begun before, counts)
	const before = new Set(await page.evaluate(() => performance.getEntriesByType('resource').filter((e) => e.startTime <= window.__titleAt).map((e) => decodeURIComponent(new URL(e.name).pathname.slice(1)))));
	await page.waitForTimeout(9000);
	for (const file of await page.evaluate(() => performance.getEntriesByType('resource').filter((e) => e.startTime <= window.__titleAt).map((e) => decodeURIComponent(new URL(e.name).pathname.slice(1))))) before.add(file);
	before.add('index.html');
	const early = [...seen].filter(([file]) => before.has(file) && !after.has(file));
	const first = early.reduce((a, [, size]) => a + size, 0);
	const heavy = early.sort((a, b) => b[1] - a[1]).slice(0, 6).map(([file, size]) => `${file} ${(size / MB).toFixed(1)}`).join(', ');
	await page.waitForTimeout(12000);
	check(`${name}: before the title screen`, first <= limit * MB, `${(first / MB).toFixed(1)} MB (limit ${limit}), ${(sum() / MB).toFixed(1)} MB once everything is in. Heaviest: ${heavy}`);
	await context.close();
}

if (game.titleScreen) {
	const SIZES = { desktop: [1200, 675], laptop: [1024, 576], 'popout-s': [400, 225], 'popout-l': [800, 450], 'mobile-l': [425, 812], 'mobile-m': [375, 667], 'mobile-s': [320, 568] };
	const bad = [];
	fs.mkdirSync(path.join(root, 'tools', 'shots'), { recursive: true });
	for (const [name, [width, height]] of Object.entries(SIZES)) {
		const page = await browser.newPage({ viewport: { width, height } });
		await page.goto(address);
		const box = await (await page.waitForSelector('.replayCard', { timeout: 60000 })).boundingBox();
		const text = await page.$$eval('.replayCard dt, .replayCard dd, .replayCard .note, .replayCard .startReplay', (nodes) => nodes.filter((node) => node.scrollWidth > node.clientWidth + 1 && getComputedStyle(node).display !== 'inline').length);
		if (box.x < 4 || box.y < 2 || box.x + box.width > width - 4 || box.y + box.height > height - 2 || text) bad.push(`${name} ${Math.round(box.x)},${Math.round(box.y)} ${Math.round(box.width)}x${Math.round(box.height)}`);
		await page.screenshot({ path: path.join(root, 'tools', 'shots', `replay-${name}.png`) });
		await page.close();
	}
	check('replay card fits every size', !bad.length, bad.length ? bad.join('; ') : `${Object.keys(SIZES).length} sizes`);
}
await browser.close();
server.close();
console.log(`${gameId}\n${rows.map((row) => `${row[0]}  ${row[1]}: ${row[2]}`).join('\n')}`);
process.exitCode = rows.some((row) => row[0] === 'FAIL') ? 1 : 0;
