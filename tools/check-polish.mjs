// What Dylan had to point out himself on 28 Dec 2026, and must never have to again: it all runs before a build is packed
// (package-release.mjs), so nothing with one of these faults can reach him or Engine.
//
//   node tools/check-polish.mjs <game-id>        (starts the dev server itself when none is up)
//
//  1 the Free Spins and Total Win cards show the character acting on film, not a still that sways
//  2 those films, and the max win's, are filmed large enough: at 1920 x 1080 she is not drawn more than 1.35 times her size on film
//  3 the transition never goes grey (a fade between two far-apart colours), and the waiting reels have an animated tease
//    that really shows: 1 spin in 20 to 1 in 60, measured on the final maths by check-teases.py
//  4 what was bought stays picked after its round, and the bar names it with its price (Dylan, 31 Dec 2026; check-keeps.mjs too)
//  5 a multiplier badge is at most 0.42 of a symbol
//  7 the title screen's labels ("win up to", the names under the films) are painted things from the game's world, not outlined
//    pills, and nothing lies over them
//  6 the max win: she is there all the time, the title is under her face, and the title, amount and "x" are all on the screen
// It also writes release/<id>/polish.jpg: LOOK AT IT, full size, before sending anything.
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import sharp from 'sharp';
import { loadGame, pickFeature, root } from './lib.mjs';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');

const { gameId, gameDir, assetsDir, game } = await loadGame();
const rows = [];
const check = (name, ok, say) => { rows.push(ok); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}: ${say}`); };
const out = path.join(root, 'release', gameId);
fs.mkdirSync(out, { recursive: true });

// ---- without the game running ---------------------------------------------------------------------------------
const badge = +(fs.readFileSync(path.join(root, 'apps/shell/src/game/constants.ts'), 'utf8').match(/WILD_BADGE = ([\d.]+)/)?.[1] ?? 9);
check('multiplier badge', badge <= 0.42, `${badge} of a symbol (limit 0.42)`);
// (Dylan, 31 Dec 2026, for all games: "No tease animation for her or the reels". A game without one is right when its maths really never holds a reel back)
const held = (() => { const dir = path.join(gameDir, 'dev-books'); return fs.existsSync(dir) ? fs.readdirSync(dir).some((f) => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')).some((b) => b.events.some((e) => e.type === 'reveal' && e.anticipation?.some((n) => n > 0)))) : true; })();
const noTease = !game.tease?.style && !held;
check('tease', Boolean(game.tease?.style) || noTease, game.tease?.style ? `animated, '${game.tease.style}'` : noTease ? 'none, and no reel is ever held back (Dylan: no teases)' : 'reels are held back with no animated tease (game.tease.style)');
// a live rig (game.character.rig) acts on the cards itself: there is no film
const rig = game.character?.rig; const rigFile = rig && fs.existsSync(path.join(assetsDir, 'rigs', `${rig.file}.l2db`));
// a sharp scene behind the board (docs/STUDIO-RULES.md: "no blur unless asked"; Dylan on Full Service, 31 Dec 2026: "The background is incredibly blurry")
check('background is sharp', !game.polish?.backgroundBlur, game.polish?.backgroundBlur ? `game.polish.backgroundBlur is ${game.polish.backgroundBlur}: take it out` : 'no blur over it');
// (and it can draw: Full Service named the 'brew' tease for a day with neither of its pictures there, so nothing showed and this passed: Dylan, 31 Dec 2026)
const teaseArt = { brew: ['decor/brew.webp', 'decor/brew-bits.webp'], blaze: [game.tease?.fire?.src].filter(Boolean) }[game.tease?.style] ?? [];
const noArt = teaseArt.filter((file) => !fs.existsSync(path.join(assetsDir, file)));
if (teaseArt.length) check('the tease has its pictures', !noArt.length, noArt.length ? `missing: ${noArt.join(', ')}` : teaseArt.join(', '));
// (a tease that exists but shows once in 145 spins is no tease: Dice Yard, 29 Dec 2026)
const mathFile = (name) => { try { return JSON.parse(fs.readFileSync(path.join(gameDir, 'math', name), 'utf8')); } catch { return undefined; } };
const seen = mathFile('teases.json');
const stale = seen && (seen.from !== (game.tease?.teaseAt?.base ?? null) || seen.maths !== (mathFile('mode_stats.json')?.base?.profitChance ?? null));
if (!noTease) check('how often it teases', Boolean(seen?.pass) && !stale, !seen ? 'never measured: tools/check-teases.py <id> <maths library>' : stale ? 'the maths or game.tease changed since it was measured: run tools/check-teases.py again' : seen.oneIn ? `1 spin in ${seen.oneIn}, 1 in ${seen.realOneIn} of them a bonus (wanted: 1 in 20 to 1 in 60)` : 'never');
const labels = [game.titleScreen?.signs?.max, ...(game.titleScreen?.signs?.films ?? [])].filter(Boolean);
const named = game.titleScreen?.films ? (game.intro?.callouts ?? []).filter((c) => c.video).length : 0;
check('title labels', (game.titleScreen?.maxWin === false || Boolean(game.titleScreen?.signs?.max)) && (game.titleScreen?.signs?.films?.length ?? 0) >= named && labels.every((f) => fs.existsSync(path.join(assetsDir, f))), labels.length ? `painted: ${labels.join(', ')}` : 'outlined pills: paint them (game.titleScreen.signs, see games/cauldron-queen/source/tools/make_signs.py)');
const clips = game.cardScene?.clips ?? {};
const there = (clip) => clip && ['webm', 'webp'].every((kind) => fs.existsSync(path.join(assetsDir, 'character', `${clip}.${kind}`)));
for (const card of ['start', 'end']) check(`${card === 'start' ? 'Free Spins' : 'Total Win'} card`, rigFile ? Boolean(rig.clips[clips[card]]) : there(clips[card]), rigFile || there(clips[card]) ? `she acts there (${clips[card]})` : 'a still picture: give it a filmed clip (game.cardScene.clips)');
/** how tall she stands on the film itself, in pixels, and as a share of the clip as it is used */
const filmed = async (clip) => {
	// the film as it was shot: source/character/<clip>-green.mp4, or the game's own folder of films on another flat colour
	// (Hot Mess: source/gator/<clip>.mp4, on blue). Symbol films (source/live) are not hers.
	const name = clip.replace(/^hero-/, '');
	const folders = fs.existsSync(path.join(gameDir, 'source')) ? fs.readdirSync(path.join(gameDir, 'source'), { withFileTypes: true }).filter((d) => d.isDirectory() && !/^live/.test(d.name)).map((d) => d.name) : [];
	const film = [path.join(gameDir, 'source', 'character', `${name}-green.mp4`), ...folders.map((d) => path.join(gameDir, 'source', d, `${name}.mp4`))].find((f) => fs.existsSync(f));
	if (!film) {
		// a character drawn and moved in code has no film (Bad Ink): the clip the game ships is how large she was made, and the
		// rule is the same one, that no screen draws her bigger than that
		const shipped = path.join(gameDir, 'assets', 'character', `${name}.webm`);
		if (!fs.existsSync(shipped)) return undefined;
		const { stdout } = spawnSync('ffmpeg', ['-v', 'error', '-c:v', 'libvpx-vp9', '-i', shipped, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], { maxBuffer: 1 << 28 });
		const { data, info } = await sharp(stdout).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
		let top = -1; let bottom = 0;
		for (let y = 0; y < info.height; y++) { let n = 0; for (let x = 0; x < info.width; x++) if (data[(y * info.width + x) * 4 + 3] > 40) n++; if (n > info.width * 0.012) { if (top < 0) top = y; bottom = y; } }
		return { px: bottom - top, share: (bottom - top) / info.height, head: top / info.height };
	}
	const { stdout } = spawnSync('ffmpeg', ['-v', 'error', '-i', film, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], { maxBuffer: 1 << 28 });
	const { data, info } = await sharp(stdout).removeAlpha().raw().toBuffer({ resolveWithObject: true });
	let top = -1; let bottom = 0;
	// the flat colour behind her is the film's own corner: its strongest channel (green, or blue) stands 60 clear of the other two there, and not on her
	const k = [0, 1, 2].sort((a, b) => data[b] - data[a])[0]; const [o1, o2] = [0, 1, 2].filter((c) => c !== k);
	for (let y = 0; y < info.height; y++) { let n = 0; for (let x = 0; x < info.width; x++) { const i = (y * info.width + x) * 3; if (data[i + k] - Math.max(data[i + o1], data[i + o2]) < 60) n++; } if (n > info.width * 0.012) { if (top < 0) top = y; bottom = y; } }
	return { px: bottom - top, share: (bottom - top) / info.height, head: top / info.height };
};
const sizes = {};
for (const clip of new Set([clips.start, clips.end, ...(game.winShow?.hero ?? [])].filter(Boolean))) sizes[clip] = await filmed(clip);

// ---- in the game ----------------------------------------------------------------------------------------------
const up = () => fetch('http://localhost:3001/').then(() => true, () => false);
let server;
if (!(await up())) {
	server = spawn('pnpm', ['dev'], { cwd: path.join(root, 'apps', 'shell'), env: { ...process.env, DNL_GAME: gameId }, stdio: 'ignore', detached: true });
	for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 1000));
	await new Promise((r) => setTimeout(r, 6000));
}
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const books = (mode) => { const file = path.join(gameDir, 'dev-books', `${mode}.json`); return fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : []; };
const bonus = game.features.find((f) => books(f.mode).length && books(f.mode).every((b) => b.events.some((e) => /freeSpinTrigger/.test(e.type))) && f.kind !== 'chance');
let top; for (const f of game.features) { const b = books(f.mode).filter((x) => x.events.some((e) => e.type === 'wincap')).sort((x, y) => x.events.length - y.events.length)[0]; if (b && (!top || b.events.length < top.book.events.length)) top = { f, book: b }; }
const sheet = [];
const start = async (page, feature, book) => {
	await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
	await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 180000 });
	await page.waitForTimeout(2500); await page.locator('.intro').click({ force: true }); await page.waitForSelector('.hud .bar', { timeout: 60000 }); await page.waitForTimeout(6000);
	const bet = await page.evaluate(() => document.querySelector('.betBtn')?.innerText.trim());
	await page.locator('.bonus-btn').click(); await page.waitForTimeout(1500); await pickFeature(page, feature.name); await page.waitForTimeout(900);
	await page.getByRole('button', { name: 'CONFIRM' }).click(); await page.waitForTimeout(900); await page.locator('.spin').first().click();
	return bet;
};
/** she is on the card, and moving */
const acts = async (page, card, label) => {
	await page.waitForTimeout(2500);
	const look = () => page.evaluate(() => { const v = document.querySelector('.backdrop video'); const i = document.querySelector('.backdrop img.film'); const r = (v ?? i)?.getBoundingClientRect(); return { time: v?.currentTime, picture: Boolean(i), h: r?.height ?? 0 }; });
	if (rig) {
		// her rig is a canvas: two pictures of where she stands, a moment apart, must differ, and she must fill a real part of it
		const box = await page.evaluate(() => { const r = document.querySelector('.backdrop .rig canvas')?.getBoundingClientRect(); return r && { x: Math.max(0, r.x), y: Math.max(0, r.y), width: Math.min(innerWidth, r.right) - Math.max(0, r.x), height: Math.min(innerHeight, r.bottom) - Math.max(0, r.y), h: r.height }; });
		if (!box) { check(`${label}: she moves on the ${card} card`, false, 'her rig is not on it'); return 0; }
		const clip = { x: box.x, y: box.y, width: box.width, height: box.height }; const take = async () => sharp(await page.screenshot({ type: 'png', clip })).resize(120, 200, { fit: 'fill' }).removeAlpha().raw().toBuffer();
		sheet.push(await page.screenshot({ type: 'png' })); const one = await take(); await page.waitForTimeout(900); const two = await take(); sheet.push(await page.screenshot({ type: 'png' }));
		let n = 0; for (let i = 0; i < one.length; i += 3) if (Math.abs(one[i] - two[i]) + Math.abs(one[i + 1] - two[i + 1]) + Math.abs(one[i + 2] - two[i + 2]) > 40) n++;
		check(`${label}: she moves on the ${card} card`, n / (one.length / 3) > 0.02, `her live rig: ${(n / (one.length / 3) * 100).toFixed(1)}% of her picture changed in a second`);
		return box.h;
	}
	const a = await look(); sheet.push(await page.screenshot({ type: 'png' })); await page.waitForTimeout(900); const b = await look(); sheet.push(await page.screenshot({ type: 'png' }));
	check(`${label}: she moves on the ${card} card`, a.picture || (a.time !== undefined && a.time !== b.time), a.time === undefined && !a.picture ? 'no film on it' : `film at ${a.time?.toFixed(1)} s, then ${b.time?.toFixed(1)} s`);
	return b.h;
};
/** the title screen: nothing over the painted labels, and all of them on the screen */
const title = async (page, label) => {
	await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev'); await page.waitForSelector('.title .tap.on', { timeout: 180000 }); await page.waitForTimeout(3000);
	sheet.push(await page.screenshot({ type: 'png' }));
	const r = await page.evaluate(() => { const b = (q) => [...document.querySelectorAll(q)].map((e) => e.getBoundingClientRect()).filter((x) => x.width); const logo = b('.tlogo')[0]; const sign = b('.sign img')[0]; return { sign: sign && [sign.top + sign.height * 0.5, sign.bottom, sign.left, sign.right], logo: logo?.bottom, films: b('.wood').map((f) => [f.left, f.right, f.top]), tags: b('.tag').map((t) => [t.left, t.right, t.top, t.bottom]), bar: b('.title .bar')[0]?.top, barLeft: b('.title .bar')[0]?.left, barRight: b('.title .bar')[0]?.right, w: innerWidth, h: innerHeight }; });
	if (r.sign) check(`${label}: title sign clear of the logo`, r.sign[0] >= r.logo - r.h * 0.012 && r.sign[1] <= r.bar && r.sign[2] >= 0 && r.sign[3] <= r.w, `its words start at ${Math.round(r.sign[0])} px, the logo ends at ${Math.round(r.logo)}`);
	if (r.sign && r.films.length) check(`${label}: title sign clear of the films`, r.films.every((f) => f[1] < r.sign[2] || f[0] > r.sign[3] || f[2] > r.sign[1] - r.h * 0.01), 'no frame over it'); // (left of it, right of it, or below it)
	if (r.tags.length) check(`${label}: title labels on the screen`, r.tags.every((t) => t[0] >= 0 && t[1] <= r.w && t[3] <= r.h && (t[3] <= r.bar || t[1] < r.barLeft || t[0] > r.barRight)), `${r.tags.length} labels`);
};
const sharpEnough = (label, clip, drawn) => { const size = sizes[clip]; if (!clip) return; if (rig) { const k = drawn / rig.frame[3]; check(`${label}: sharp`, k > 0 && k <= 1.35, `her rig is drawn at ${k.toFixed(2)} times its painted size (limit 1.35)`); return; } check(`${label}: sharp`, Boolean(size) && (drawn * size.share) / size.px <= 1.35, size ? `drawn ${Math.round(drawn * size.share)} px tall from ${size.px} px of film, ${((drawn * size.share) / size.px).toFixed(2)} times (limit 1.35)` : `no film source/character/${clip.replace(/^hero-/, '')}-green.mp4 to measure`); };

for (const [label, W, H, phone] of [['desktop', 1920, 1080, false], ['phone', 390, 844, true]]) {
	if (labels.length && phone) { const page = await browser.newPage({ viewport: { width: 820, height: 1180 } }); await title(page, 'tablet'); await page.close(); }
	if (labels.length) { const page = await browser.newPage({ viewport: { width: W, height: H }, ...(phone ? { isMobile: true, hasTouch: true, deviceScaleFactor: 2 } : {}) }); await title(page, label); await page.close(); }
	if (bonus) {
		const page = await browser.newPage({ viewport: { width: W, height: H }, ...(phone ? { isMobile: true, hasTouch: true, deviceScaleFactor: 2 } : {}) });
		page.on('pageerror', (e) => check(`${label}: no errors`, false, e.message.slice(0, 160)));
		const bet = await start(page, bonus, books(bonus.mode)[0].id);
		await page.waitForSelector('button.start', { timeout: 180000 });
		const h = await acts(page, 'Free Spins', label); if (!phone) sharpEnough('Free Spins card', clips.start, h);
		// the transition, looked at as fast as this machine can
		// (a colour change of 0.3 s slips between two looks here: it is held half-way for a moment, where a fade is at its greyest)
		await page.evaluate(() => addEventListener('transitionrun', (e) => { if (!e.target.closest?.('.tide, .wipe')) return; for (const a of e.target.getAnimations()) { const d = a.effect.getComputedTiming().duration; if (!(d > 100)) continue; a.pause(); a.currentTime = d / 2; setTimeout(() => a.play(), 900); } }, true));
		await page.locator('button.start').click();
		let dull = 1; let seen = 0;
		for (let i = 0; i < 40; i++) {
			if (!(await page.locator('.tide, .wipe').count())) { if (seen) break; await page.waitForTimeout(60); continue; }
			const shot = await page.screenshot({ type: 'jpeg', quality: 60 }); seen++;
			const { data } = await sharp(shot).resize(64, 64, { fit: 'fill' }).removeAlpha().raw().toBuffer({ resolveWithObject: true });
			let s = 0; for (let k = 0; k < data.length; k += 3) { const hi = Math.max(data[k], data[k + 1], data[k + 2]); s += hi ? (hi - Math.min(data[k], data[k + 1], data[k + 2])) / hi : 0; } s /= data.length / 3;
			if (s < dull) dull = s; if (seen % 3 === 1 && sheet.length < 60 && !phone) sheet.push(shot);
		}
		if (seen) check(`${label}: transition keeps its colour`, dull >= 0.4, `least colourful moment ${dull.toFixed(2)} (grey is 0, limit 0.4), ${seen} looks`);
		// on to the total, then the next spin
		await page.waitForSelector('.bonus-btn.skip, button.skip', { timeout: 120000 });
		for (let i = 0; i < 24 && !(await page.locator('button.card').count()); i++) { await page.waitForTimeout(2500); if (await page.evaluate(() => { const yes = [...document.querySelectorAll('button')].find((x) => x.offsetWidth && x.innerText.trim().toUpperCase() === 'SKIP'); if (yes) { yes.click(); return true; } document.querySelector('.bonus-btn.skip, button.skip')?.click(); return false; })) break; }
		await page.waitForSelector('button.card', { timeout: 180000 });
		const e = await acts(page, 'Total Win', label); if (!phone) sharpEnough('Total Win card', clips.end, e);
		await page.locator('button.card').click(); await page.waitForTimeout(6000);
		const after = await page.evaluate(() => document.querySelector('.betBtn')?.innerText.trim());
		check(`${label}: what was bought stays picked`, Boolean(after) && after !== bet, `the bar says \"${after?.replace(/\n/g, ' ')}\" after a bought bonus, \"${bet?.replace(/\n/g, ' ')}\" before it`);
		await page.close();
	}
	if (top && game.winShow?.hero) {
		const page = await browser.newPage({ viewport: { width: W, height: H }, ...(phone ? { isMobile: true, hasTouch: true, deviceScaleFactor: 2 } : {}) });
		await start(page, top.f, top.book.id);
		await page.waitForFunction(() => document.querySelector('.show.max.lit'), null, { timeout: 180000 });
		await page.waitForTimeout(1500);
		let gone = 0; let looks = 0; let off = ''; let over = 0; let tall = 0; let last;
		for (; looks < 60; looks++) {
			const r = await page.evaluate(() => {
				if (!document.querySelector('.show.max.lit')) return null;
				const box = (q) => { const b = document.querySelector(q)?.getBoundingClientRect(); return b && b.height ? [b.top, b.bottom, b.left, b.right] : null; };
				const film = document.querySelector('.hero video.up, .hero img'); const f = film?.getBoundingClientRect();
				return { film: f && [f.top, f.height, film.src.split('/').pop().replace(/\.web.*/, '')], title: box('.inner.max .lettering, .inner.max h2'), amount: box('.inner.max .amount'), times: box('.inner.max .times.done'), h: innerHeight, w: innerWidth };
			});
			if (!r) break;
			if (!r.film) gone++; else { tall = r.film[1]; last = r.film[2]; const size = sizes[last]; if (size && r.title) { const chin = r.film[0] + r.film[1] * (size.head + size.share * 0.42); over = Math.max(over, chin - (r.title[0] + (r.title[1] - r.title[0]) * 0.12)); } }
			for (const [name, b] of [['title', r.title], ['amount', r.amount], ['x', r.times]]) if (b && (b[1] > r.h + 2 || b[2] < -r.w * 0.02 || b[3] > r.w * 1.02)) off = name;
			if (looks % 14 === 4) sheet.push(await page.screenshot({ type: 'png' }));
			await page.waitForTimeout(120);
		}
		// the board behind it, with every badge the round left on it
		await page.waitForFunction(() => !document.querySelector('.show.max'), null, { timeout: 60000 }).catch(() => undefined); await page.waitForTimeout(2500); sheet.push(await page.screenshot({ type: 'png' })); fs.writeFileSync(path.join(out, `polish-board-${label}.png`), sheet.at(-1));
		check(`${label}: max win, she is always there`, gone === 0, `${gone} of ${looks} looks without her`);
		check(`${label}: max win, title under her face`, over <= H * 0.02, over > 0 ? `reaches ${Math.round(over)} px above her chin (limit ${Math.round(H * 0.02)})` : 'clear');
		check(`${label}: max win, all on the screen`, !off, off ? `the ${off} runs off` : 'title, amount and multiple');
		if (!phone && last) sharpEnough('max win', last, tall);
		await page.close();
	}
}
await browser.close();
if (server) try { process.kill(-server.pid); } catch {}
const cells = await Promise.all(sheet.map((s) => sharp(s).resize(480, 480, { fit: 'contain', background: '#111' }).jpeg().toBuffer()));
const cols = 5;
await sharp({ create: { width: cols * 484, height: Math.ceil(cells.length / cols) * 484, channels: 3, background: '#111' } }).composite(cells.map((input, i) => ({ input, left: (i % cols) * 484, top: Math.floor(i / cols) * 484 }))).jpeg({ quality: 88 }).toFile(path.join(out, 'polish.jpg'));
const ok = rows.every(Boolean);
console.log(`LOOK  release/${gameId}/polish.jpg: every picture, full size, as the harsh reviewer`);
console.log(ok ? 'POLISH PASS' : 'POLISH FAIL');
process.exit(ok ? 0 : 1);
