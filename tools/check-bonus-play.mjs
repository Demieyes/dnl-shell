// Bonus checks at three sizes: where the Skip button sits, that turbo is switched off on
// the way into a bought bonus, and that clicking the scene hurries the free spins.
//   pnpm dev   (in another terminal), then: DNL_GAME=vampire-husband node tools/check-bonus-play.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { pickFeature } from './lib.mjs';

// Past the title screen: wait for its bar to finish, tap, then let the entrance (board, logo, goat, bar) play out.
const enterGame = async (page) => {
	await page.waitForSelector('.intro', { timeout: 60000 });
	if (await page.locator('.title.intro').count()) await page.waitForSelector('.title .tap.on', { timeout: 60000 });
	await page.waitForTimeout(400);
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar', { timeout: 60000 });
	await page.waitForFunction(() => !document.querySelector('.entering'), null, { timeout: 15000 });
	await page.waitForTimeout(600);
};

const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(here, 'shots');
const gameId = process.env.DNL_GAME || 'sample-lines';
const { default: game } = await import(`../games/${gameId}/game.js`);
const buy = game.features.find((feature) => feature.slot === 7);
const index = JSON.parse(fs.readFileSync(path.join(here, `../games/${gameId}/dev-books/${buy.mode}.json`), 'utf8'));
// a plain bonus: no big wins, so no banners hold it up
const book = index.filter((b) => b.payoutMultiplier > 0 && b.payoutMultiplier < 3000).sort((a, b) => b.events.length - a.events.length)[0];
const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const report = {};
const buySkip = Boolean(game.hud?.skipCoin); // the skip button is one of the bar's own (it stands where the buy coin does)
const run = async (name, width, height, clicking) => {
	const page = await browser.newPage({ viewport: { width, height } });
	const errors = [];
	page.on('pageerror', (error) => errors.push(String(error)));
	const press = (label) => page.getByRole('button', { name: label }).first().click();
	await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book.id}`, { waitUntil: 'load' });
	await enterGame(page);
	await press(/^Turbo/);
	const turboBefore = await page.getByRole('button', { name: /turbo/i }).first().getAttribute('aria-label');
	await press('Bonus menu');
	await pickFeature(page, buy.name);
	await press('CONFIRM');
	await press(/^Buy$|^Play$/);
	await page.waitForSelector('.start .spins, .start .num', { timeout: 30000 });
	await page.waitForSelector('.start .tap.ready', { timeout: 20000 }); // a press before the card is ready is ignored
	await page.waitForTimeout(300);
	await page.keyboard.press('Enter');
	await page.waitForSelector('.skip', { timeout: 30000 });
	const started = Date.now();
	await page.waitForTimeout(700);
	const turboIn = await page.getByRole('button', { name: /turbo/i }).first().getAttribute('aria-label');
	const boxes = await page.evaluate(() => {
		const r = (s) => { const b = document.querySelector(s)?.getBoundingClientRect(); return b && { top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height) }; };
		return { skip: r('.skip'), bar: r('.hud .bar') };
	});
	if (!clicking) await page.screenshot({ path: path.join(out, `bonus-${name}-skip.png`) });
	for (let i = 0; i < 2000; i += 1) {
		if (await page.locator('.card .amount').count()) break;
		if (await page.locator('.banner').count()) await page.keyboard.press('Enter');
		else if (clicking) await page.mouse.click(width / 2, height * 0.4);
		await page.waitForTimeout(clicking ? 120 : 250);
	}
	const clipAtSummary = await page.evaluate(() => document.querySelector('.character video')?.currentSrc.split('/').pop() ?? null);
	report[`${name}${clicking ? ' clicking' : ''}`] = { clipAtSummary, turboBefore, turboIn, ...boxes, overlapsBar: !buySkip && boxes.skip.bottom > boxes.bar.top, bonusSeconds: Math.round((Date.now() - started) / 100) / 10, errors };
	await page.close();
};
await run('desktop', 1200, 675, false);
await run('desktop', 1200, 675, true);
await run('laptop', 1024, 576, false);
await run('popout-s', 400, 225, false);
await run('mobile-m', 375, 667, false);

console.log(JSON.stringify(report, null, 1));
await browser.close();
