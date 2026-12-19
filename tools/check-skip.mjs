// A tap stops a bonus spin at once (Dylan, Vampire Husband, Dec 2026: with the bats walking between spins, the tap
// was lost and each spin needed a second one). Buys the game's first free-spins bonus with a known dev book, taps
// the scene once just after each spin starts, and times every spin that pays nothing (a win still shows in full).
//
//   DNL_GAME=<id> pnpm dev          (running)
//   node tools/check-skip.mjs <id>
import { chromium } from 'playwright';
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
	return books[0]?.events.some((e) => e.type === 'freeSpinTrigger') && books[0].events[0]?.gameType !== 'freegame' && f.line && /free spins/i.test(f.line);
});
if (!feature) { console.log('SKIP no bought free-spins bonus to check'); process.exit(0); }
const books = JSON.parse(fs.readFileSync(new URL(`../games/${gameId}/dev-books/${feature.mode}.json`, import.meta.url), 'utf8'));
// the longest book, for the most spins
const book = books.reduce((a, b) => (b.events.length > a.events.length ? b : a));
// which free spins pay: a winInfo between one updateFreeSpin and the next
const paying = new Set();
let spin = -1;
for (const e of book.events) {
	if (e.type === 'updateFreeSpin') spin = e.amount ?? spin + 1;
	if (e.type === 'winInfo' && spin >= 0) paying.add(spin);
}

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
await page.goto(`${base}?rgs_url=local&sessionID=dev&book=${book.id}`);
await page.waitForSelector('.intro', { timeout: 90000 });
if (await page.locator('.title.intro').count()) await page.waitForSelector('.title .tap.on', { timeout: 90000 });
await page.locator('.intro').click();
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(5000);
await page.locator('.bonus-btn').click();
await page.waitForTimeout(1200);
await page.getByRole('button', { name: new RegExp(`(BUY|ACTIVATE) ${feature.name}$`) }).click();
await page.waitForTimeout(1000);
await page.getByRole('button', { name: 'CONFIRM' }).click();
await page.waitForTimeout(800);
await page.locator('.spin').first().click();

const counter = () => page.evaluate(() => document.querySelector('.betBtn')?.innerText.replace(/\n/g, ' ') ?? '');
const t0 = Date.now();
let last = '', lastAt = 0, lastSpin = -1, seen = false;
const rows = [];
let fails = 0;
while (Date.now() - t0 < 120000) {
	const text = await counter();
	const m = text.match(/FREE SPINS (\d+) \/ (\d+)/);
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
		} else if (seen) break;
		last = text;
	}
	// the bonus's start and end cards wait for a tap
	if (!m || /FREE SPINS 0 /.test(text)) await page.mouse.click(640, 300);
	await page.waitForTimeout(100);
}
await browser.close();
if (!rows.length) { console.log(`FAIL  ${feature.name}: no spins seen`); process.exit(1); }
console.log(`${feature.name} (book ${book.id}):`);
console.log(rows.join('\n'));
console.log('SKIP', fails ? `FAIL (${fails})` : 'PASS');
process.exit(fails ? 1 : 0);
