// A finger anywhere on the board stops the reels on a phone (Dylan, Dec 2026: Cauldron Queen's clip box lay over the board
// and kept the taps). DNL_GAME=<id> pnpm dev (running); node tools/check-tap.mjs
import { chromium } from 'playwright';
const browser = await chromium.launch({ executablePath: process.env.CHROME });
let failed = 0;
for (const [name, width, height] of [['phone', 390, 844], ['small phone', 375, 667], ['phone sideways', 844, 390]]) {
	const context = await browser.newContext({ viewport: { width, height }, isMobile: true, hasTouch: true });
	const page = await context.newPage();
	await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev&book=1');
	await page.waitForSelector('.title .tap.on', { timeout: 120000 });
	await page.locator('.intro').tap();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(9000);
	const points = await page.evaluate(() => {
		window.__taps = 0;
		document.querySelector('.stage').addEventListener('click', () => (window.__taps += 1));
		const css = getComputedStyle(document.querySelector('.dnl'));
		const [l, t, w, h] = ['left', 'top', 'width', 'height'].map((k) => parseFloat(css.getPropertyValue(`--board-${k}`)));
		return [0.1, 0.3, 0.5, 0.7, 0.9].flatMap((x) => [0.1, 0.5, 0.9].map((y) => [l + w * x, t + h * y]));
	});
	let heard = 0;
	for (const [x, y] of points) {
		const before = await page.evaluate(() => window.__taps);
		await page.touchscreen.tap(x, y);
		await page.waitForTimeout(80);
		if ((await page.evaluate(() => window.__taps)) > before) heard += 1;
	}
	if (heard < points.length) failed += 1;
	console.log(`${heard === points.length ? 'PASS' : 'FAIL'}  ${name}: ${heard} of ${points.length} taps on the board reach the reels`);
	await context.close();
}
await browser.close();
console.log(failed ? 'TAP FAIL' : 'TAP PASS');
process.exit(failed ? 1 : 0);
