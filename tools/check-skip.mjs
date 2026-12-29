// A tap stops a bonus spin at once (Dylan, Vampire Husband, Dec 2026: with the bats walking between spins, the tap
// was lost and each spin needed a second one). Buys the game's first free-spins bonus with a known dev book, taps
// the scene once just after each spin starts, and times every spin that pays nothing (a win still shows in full).
//
//   DNL_GAME=<id> pnpm dev          (running)
//   node tools/check-skip.mjs <id>
import { chromium } from 'playwright';
import { pickFeature } from './lib.mjs';
import fs from 'node:fs';

const gameId = process.argv[2] || process.env.DNL_GAME;
const base = process.env.DNL_URL || 'http://localhost:3001/';
const LIMIT = 1.6; // seconds a tapped spin with no win may take, bat flight included
const { default: game } = await import(`../games/${gameId}/game.js`);

// the bought bonus: the first feature whose mode has free spins in its dev books
const feature = (game.features ?? []).find((f) => {
	const file = new URL(`../games/${gameId}/dev-books/${f.mode}.json`, import.meta.url);
	if (!fs.existsSync(file)) return false;
	const books = JSON.parse(fs.readFileSync(file, 'utf8'));
	return books[0]?.events.some((e) => e.type === 'freeSpinTrigger') && books[0].events[0]?.gameType !== 'freegame' && f.line && /free spins|brewing spins/i.test(f.line); // Cauldron Queen: Brewing, then Pouring
});
if (!feature) { console.log('SKIP no bought free-spins bonus to check'); process.exit(0); }
const books = JSON.parse(fs.readFileSync(new URL(`../games/${gameId}/dev-books/${feature.mode}.json`, import.meta.url), 'utf8'));
// which free spins pay (or play a character's move): a winInfo between one updateFreeSpin and the next
const payingIn = (book) => {
	const paying = new Set();
	let spin = -1;
	const first = Math.min(1, book.events.find((e) => e.type === 'updateFreeSpin')?.amount ?? 0); // the first one shows as 1 whichever way the maths counts
	for (const e of book.events) {
		if (e.type === 'updateFreeSpin') spin = (e.amount ?? spin) - first + 1; // the counter shows amount + 1 (FREE SPINS 1 / 10 is amount 0)
		if ((e.type === 'winInfo' || e.type === 'move' || e.type === 'airHorn' || (e.type === 'setWin' && e.amount > 0)) && spin >= 0) paying.add(spin); // a coin grab (setWin) pays too
	}
	return paying;
};
// the round with the most spins that pay nothing (those are the ones timed), then the longest
const deadIn = (book) => book.events.filter((e) => e.type === 'updateFreeSpin').length - payingIn(book).size;
const book = books.reduce((a, b) => (deadIn(b) - deadIn(a) || b.events.length - a.events.length) > 0 ? b : a);
const paying = payingIn(book);

const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
await page.goto(`${base}?rgs_url=local&sessionID=dev&book=${book.id}`);
await page.waitForSelector('.intro', { timeout: 90000 });
if (await page.locator('.title.intro').count()) await page.waitForSelector('.title .tap.on', { timeout: 90000 });
await page.locator('.intro').click();
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(5000);
await page.locator('.bonus-btn').click();
await page.waitForTimeout(1200);
await pickFeature(page, feature.name);
await page.waitForTimeout(1000);
await page.getByRole('button', { name: 'CONFIRM' }).click();
await page.waitForTimeout(800);
await page.locator('.spin').first().click();

const counter = () => page.evaluate(() => document.querySelector('.betBtn')?.innerText.replace(/\n/g, ' ') ?? '');
const t0 = Date.now();
let last = '', lastAt = 0, lastSpin = -1, seen = false, goneSince = 0;
const rows = [];
let fails = 0;
while (Date.now() - t0 < 120000) {
	const text = await counter();
	if (process.env.DEBUG_SKIP && text !== last) console.log(((Date.now() - t0) / 1000).toFixed(1), JSON.stringify(text));
	const m = text.match(/(?:FREE SPINS|POURING) (\d+) \/ (\d+)/); // Cauldron Queen's paying spins are its Pouring spins
	if (text !== last) {
		const now = (Date.now() - t0) / 1000;
		if (m) {
			const n = +m[1];
			if (seen && lastSpin >= 1 && !paying.has(lastSpin)) {
				const took = now - lastAt;
				const ok = took <= LIMIT;
				rows.push(`${ok ? 'PASS' : 'FAIL'}  spin ${String(lastSpin).padStart(2)}  stopped ${took.toFixed(1)} s after it began (tapped once, no win)`);
				fails += !ok;
			}
			seen = true;
			lastSpin = n;
			lastAt = now;
			if (n >= 1) { await page.waitForTimeout(150); await page.mouse.click(640, 300); }
		}
		last = text;
	}
	// the bonus is over once the bar has shown something else for 6 s (a big-win banner can hide the count for a moment)
	if (seen && !m) { goneSince ||= Date.now(); if (Date.now() - goneSince > 6000) break; } else goneSince = 0;
	// the bonus's start and end cards wait for a tap
	if (!m || /(FREE SPINS|POURING) 0 /.test(text)) await page.mouse.click(640, 300);
	await page.waitForTimeout(100);
}
await browser.close();
if (!seen) { console.log(`FAIL  ${feature.name}: the bonus never started`); process.exit(1); }
if (!rows.length) { console.log(`SKIP  ${feature.name} (book ${book.id}): every spin paid, so none to time`); process.exit(0); }
console.log(`${feature.name} (book ${book.id}):`);
console.log(rows.join('\n'));
console.log('SKIP', fails ? `FAIL (${fails})` : 'PASS');
process.exit(fails ? 1 : 0);
