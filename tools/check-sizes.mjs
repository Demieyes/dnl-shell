// A quick look at the game in each size Stake Engine's preview offers: start screen,
// main game, features menu, info page, and a bought bonus's start card and bonus scene.
// Saves tools/shots/size-<name>-<screen>.png. The full walk is check-screens.mjs.
//
//   pnpm dev            (in another terminal)
//   node tools/check-sizes.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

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

export const STAKE_SIZES = {
	desktop: [1200, 675], laptop: [1024, 576], 'popout-s': [400, 225], 'popout-l': [800, 450],
	'mobile-l': [425, 812], 'mobile-m': [375, 667], 'mobile-s': [320, 568],
};
const out = path.join(path.dirname(fileURLToPath(import.meta.url)), 'shots');
fs.mkdirSync(out, { recursive: true });
const base = process.env.DNL_URL || 'http://localhost:3001/';
const browser = await chromium.launch({
	executablePath: process.env.CHROME || undefined,
	args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const report = {};
for (const [name, [width, height]] of Object.entries(STAKE_SIZES)) {
	const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
	const errors = [];
	page.on('pageerror', (error) => errors.push(String(error)));
	const shot = (screen) => page.screenshot({ path: path.join(out, `size-${name}-${screen}.png`) });
	const press = (label) => page.getByRole('button', { name: label }).first().click({ timeout: 8000 });
	const steps = [];
	const step = async (label, run) => {
		try { await run(); steps.push(label); } catch (error) { errors.push(`${label}: ${String(error).split('\n')[0]}`); }
	};
	await page.goto(`${base}?rgs_url=local&sessionID=dev`, { waitUntil: 'load' });
	await step('intro', async () => { await page.waitForSelector('.intro', { timeout: 60000 }); await page.waitForTimeout(700); await shot('1-intro'); });
	await step('main', async () => { await enterGame(page); await shot('2-main'); });
	await step('features', async () => { await press('Bonus menu'); await page.waitForTimeout(600); await shot('3-features'); await press('Close'); });
	await step('info', async () => { await press('Menu'); await press('Info'); await page.waitForTimeout(500); await shot('4-info'); await press('Close'); });
	// anything that sticks out past the screen edge is a layout fault
	const overflow = await page.evaluate(() => {
		const out = [];
		for (const el of document.querySelectorAll('.hud button, .hud .bar, .hud [class*=readout], .logo')) {
			const r = el.getBoundingClientRect();
			if (!r.width) continue;
			if (r.left < -1 || r.top < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1) out.push(`${el.className.toString().split(' ')[0]} ${Math.round(r.left)},${Math.round(r.top)} ${Math.round(r.width)}x${Math.round(r.height)}`);
			else if (el.tagName === 'BUTTON' && Math.min(r.width, r.height) < 24) out.push(`small button ${el.getAttribute('aria-label') || el.textContent.trim()} ${Math.round(r.width)}x${Math.round(r.height)}`);
		}
		return out;
	});
	report[name] = { size: `${width}x${height}`, layout: await page.locator('.dnl').getAttribute('data-layout'), steps, overflow, errors };
	await page.close();
}
console.log(JSON.stringify(report, null, 1));
await browser.close();
