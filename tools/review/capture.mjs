// Captures a game the way the top-10 benchmark was captured: Stake's desktop game area (980 x 550),
// the intro and the idle as short bursts (one frame every ~1.3 s, like the benchmark), a spin, a
// slow-spin tease if the dev books have one, and a phone portrait view. Writes tools/review/shots/.
//   DNL_GAME=<id> pnpm dev   (running)      node tools/review/capture.mjs <id>
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const id = process.argv[2];
const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(here, 'shots', id);
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
const base = process.env.DNL_URL || 'http://localhost:3001/';
const books = JSON.parse(fs.readFileSync(path.join(here, '..', '..', 'games', id, 'dev-books', 'base.json'), 'utf8'));
const tease = books.find((book) => book.events.find((e) => e.type === 'reveal')?.anticipation?.some((x) => x > 0) && book.events.some((e) => e.type === 'freeSpinTrigger'));
const bigWin = books.filter((book) => !book.events.some((e) => e.type === 'freeSpinTrigger')).sort((a, b) => b.payoutMultiplier - a.payoutMultiplier)[0];
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const errors = [];
const burst = async (page, name, count, gap = 1300) => {
	for (let i = 0; i < count; i += 1) {
		await page.screenshot({ path: path.join(out, `${name}-${i}.png`) });
		if (i < count - 1) await page.waitForTimeout(gap);
	}
};
const open = async (width, height, query = '') => {
	const page = await browser.newPage({ viewport: { width, height } });
	page.on('pageerror', (e) => errors.push(String(e)));
	page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
	await page.goto(`${base}?rgs_url=local&sessionID=dev${query}`);
	await page.waitForSelector('.intro', { timeout: 60000 });
	await page.waitForTimeout(1500);
	return page;
};
let page = await open(980, 550);
await burst(page, 'intro', 3);
await page.locator('.intro').click();
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(7000); // past the entrance (some characters open with a move)
await burst(page, 'idle', 4);
await page.getByRole('button', { name: /spin/i }).first().click();
await burst(page, 'spin', 4, 600);
await page.close();
if (tease) {
	page = await open(980, 550, `&book=${tease.id}`);
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(1500);
	await page.getByRole('button', { name: /spin/i }).first().click();
	await burst(page, 'tease', 6, 700);
	// it lands the bonus: the trigger, the transition and the bonus scene
	await burst(page, 'bonus', 3, 1500);
	// past the start card, so the free spins themselves are looked at too (31 Dec 2026: all eight pictures were of the card)
	await page.keyboard.press('Space');
	for (let i = 3; i < 11; i += 1) { await page.waitForTimeout(1500); await page.screenshot({ path: path.join(out, `bonus-${i}.png`) }); }
	await page.close();
}
if (bigWin) {
	page = await open(980, 550, `&book=${bigWin.id}`);
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(1500);
	await page.getByRole('button', { name: /spin/i }).first().click();
	await burst(page, 'bigwin', 4, 900);
	// the dev books' best win can be small: the great win's own show is called up
	await page.waitForTimeout(3000);
	await page.evaluate(() => void window.__dnl?.present({ type: 'banner', tier: 'epic', amount: 7200, per: 1 }));
	for (let i = 4; i < 8; i += 1) { await page.waitForTimeout(1100); await page.screenshot({ path: path.join(out, `bigwin-${i}.png`) }); }
	await page.close();
}
page = await open(390, 844);
await page.screenshot({ path: path.join(out, 'phone-intro.png') });
await page.locator('.intro').click();
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(8000);
await page.screenshot({ path: path.join(out, 'phone-idle.png') });
await page.close();
await browser.close();
fs.writeFileSync(path.join(out, 'errors.json'), JSON.stringify([...new Set(errors)].slice(0, 20), null, 1));
console.log(JSON.stringify({ shots: fs.readdirSync(out).length, errors: [...new Set(errors)].length, tease: tease?.id ?? null }));
