// The character through every clip (reviewer, Dec 2026: Cauldron Queen stood 30% bigger at rest than in every reaction, and
// was gone from the screen while a clip was still loading), and every picture file game.js names is really there.
//   DNL_GAME=<id> pnpm dev (running); node tools/check-character.mjs <id>
import { chromium } from 'playwright';
import fs from 'node:fs';
const id = process.argv[2];
const { default: game } = await import(`../games/${id}/game.js`);
let failed = 0;
const say = (ok, text) => { if (!ok) failed += 1; console.log(`${ok ? 'PASS' : 'FAIL'}  ${text}`); };
const named = [...JSON.stringify(game).matchAll(/"((?:ui|decor|fx|cards|effects|character|titles)\/[\w./-]+\.(?:png|webp|jpg|mp4|webm))"/g)].map((m) => m[1]);
const gone = [...new Set(named)].filter((f) => !fs.existsSync(new URL(`../games/${id}/assets/${f}`, import.meta.url)));
say(!gone.length, `files named in game.js: ${named.length}, missing ${gone.length} ${gone.join(' ')}`);
if (game.character?.film) {
	// on one canvas (shell/CharacterFilm.svelte): every clip asked for is on within a quarter of a second, and she is never gone between two
	const browser = await chromium.launch({ executablePath: process.env.CHROME });
	const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
	await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev&book=1'); await page.waitForSelector('.title .tap.on', { timeout: 120000 }); await page.locator('.intro').click(); await page.waitForSelector('.hud .bar'); await page.waitForTimeout(16000);
	const out = await page.evaluate(async (clips) => {
		const d = window.__dnl; const canvas = document.querySelector('.character canvas'); const small = Object.assign(document.createElement('canvas'), { width: 36, height: 64 }); const c = small.getContext('2d', { willReadFrequently: true });
		const seen = () => { c.clearRect(0, 0, 36, 64); c.drawImage(canvas, 0, 0, 36, 64); const p = c.getImageData(0, 0, 36, 64).data; let n = 0; for (let i = 3; i < p.length; i += 4) if (p[i] > 128) n += 1; return n / (36 * 64); };
		const wait = (ms) => new Promise((r) => setTimeout(r, ms)); const late = []; let least = 1; let on = true;
		(async () => { while (on) { least = Math.min(least, seen()); await wait(30); } })();
		for (const clip of clips) { for (let i = 0; i < 40 && !d.characterFilm.name().startsWith('rest'); i += 1) await wait(300); const t = performance.now(); d.stateShell.characterClip = clip; while (d.characterFilm.name() !== clip && performance.now() - t < 3000) await wait(10); if (performance.now() - t > 250) late.push(`${clip}: ${Math.round(performance.now() - t)} ms`); await wait(700); d.stateShell.characterClip = 'idle'; await wait(1500); }
		on = false; return { late, least };
	}, [...game.character.extras, 'tease', 'bigwin']);
	say(!out.late.length, `every clip starts when it is asked for ${out.late.join(', ')}`); say(out.least > 0.08, `she is always there: the least of her seen is ${(out.least * 100).toFixed(0)}% of her picture`);
	await browser.close();
} else if (game.character?.handOver) {
	const browser = await chromium.launch({ executablePath: process.env.CHROME });
	const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
	// one reaction arrives late, as on a slow line
	await page.route(/character\/(tease|bonus)\.webm/, async (route) => { await new Promise((r) => setTimeout(r, 14000)); await route.continue().catch(() => undefined); });
	await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev&book=1');
	await page.waitForSelector('.title .tap.on', { timeout: 120000 });
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(6000);
	const set = (clip) => page.evaluate(async (c) => { (await import('/src/shell/stateShell.svelte.ts')).stateShell.characterClip = c; }, clip);
	// (a road game's trucker, .driver, shows his still until his first clip runs)
	const look = () => page.evaluate(() => document.querySelector('.driver > img') ? [['idle', 1]] : [...document.querySelectorAll('.character video, .driver video')].filter((v) => { const c = getComputedStyle(v); return c.visibility !== 'hidden' && +c.opacity > 0.5 && v.readyState >= (v.classList.contains("throwclip") ? 2 : 1); }).map((v) => [v.currentSrc.split('/').pop().replace('.webm', ''), +(getComputedStyle(v).scale === 'none' ? 1 : getComputedStyle(v).scale)]));
	let blank = 0;
	await set('tease');
	for (let i = 0; i < 12; i += 1) { await page.waitForTimeout(150); if (!(await look()).length) { blank += 1; console.log('      nothing at look', i + 1, JSON.stringify(await page.evaluate(() => [...document.querySelectorAll('.character video')].map((v) => [v.currentSrc.split('/').pop(), v.className.replace(/s-\S+/, ''), getComputedStyle(v).opacity, getComputedStyle(v).visibility, v.readyState])))); } }
	await set('idle');
	say(!blank, `on screen while a clip is still loading: gone in ${blank} of 12 looks`);
	await page.waitForTimeout(14000);
	await page.waitForFunction(() => [...document.querySelectorAll('.throwclip')].every((v) => v.readyState >= 3 || v.error), null, { timeout: 90000 }).catch(() => undefined);
	if (game.road) { await page.unrouteAll({ behavior: 'ignoreErrors' }); await page.waitForFunction(() => [...document.querySelectorAll('.driver video')].every((v) => v.readyState >= 3), null, { timeout: 60000 }).catch(() => undefined); }
	const wrong = [];
	// (game.character.calm: her clips are her extras and the one celebration)
	for (const clip of [...(game.character.calm ? [...(game.character.extras ?? []), 'bigwin'] : ['win', 'bigwin', 'bonus', 'letdown', 'tease']), ...Object.keys(game.moves ?? {}).slice(0, 2)]) {
		// (waits for the picture itself: a computer with no graphics card is slow to draw it)
		const see = async (name) => { for (let i = 0; i < 60; i += 1) { await page.waitForTimeout(120); const found = (await look()).find(([n]) => n === name); if (found) return found; } };
		await set(clip);
		const now = await see(clip);
		if (!now || Math.abs(now[1] - (game.character.clipZoom?.[clip] ?? 1)) > 0.01) wrong.push(`${clip}:${now}`);
		await set('idle');
		await page.waitForTimeout(900);
		const rest = await see('idle');
		if (!rest || Math.abs(rest[1] - (game.character.clipZoom?.idle ?? 1)) > 0.01) wrong.push(`idle after ${clip}:${rest}`);
	}
	say(!wrong.length, `the same size in every clip and at rest between them ${wrong.join(' ')}`);
	await browser.close();
}
console.log(failed ? 'CHARACTER FAIL' : 'CHARACTER PASS');
process.exit(failed ? 1 : 0);
