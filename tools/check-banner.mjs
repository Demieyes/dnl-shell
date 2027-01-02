// The big-win sign on every screen size, from a real max-win round: the sign and its amount stay off the spin button and the bar,
// and (for a sign made to sit on the board) inside the board. Found by eye in a film on 2 Jan 2027: the max win's sign
// sat on the spin button on phones only.
//   DNL_GAME=<id> pnpm dev (running);  node tools/check-banner.mjs "<menu name of a bonus | base>" <max win book>
import { pickFeature } from './lib.mjs';
const { chromium } = await import(process.env.PW || 'playwright');
const [, , mode, book] = process.argv;
const SIZES = [['desktop', 1280, 720], ['small', 1024, 576], ['phone', 390, 844], ['phone-s', 375, 667], ['phone-b', 390, 664], ['phone-16:9', 432, 768], ['tablet', 1024, 1024], ['landscape', 844, 390]];
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
let fails = 0;
for (const [name, width, height] of SIZES.filter(([n]) => !process.env.ONLY || process.env.ONLY.split(',').includes(n))) {
	const page = await browser.newPage({ viewport: { width, height } });
	await page.clock.install();
	await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
	await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
	await page.waitForTimeout(2500);
	await page.locator('.intro').click({ force: true });
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(4000);
	if (mode !== 'base') { await page.locator('.bonus-btn').click(); await page.waitForTimeout(1200); await pickFeature(page, mode); await page.waitForTimeout(900); await page.getByRole('button', { name: 'CONFIRM' }).click(); await page.waitForTimeout(900); }
	await page.clock.pauseAt((await page.evaluate(() => Date.now())) + 1000);
	await page.locator('.spin:visible').first().click();
	const seen = {};
	for (let t = 0; t < 60000 && !seen.max; t += 200) {
		await page.clock.runFor(200);
		if (await page.locator('.start .tap.ready').count()) await page.mouse.click(width / 2, height * 0.3);
		const got = await page.evaluate(() => {
			const b = document.querySelector('.banner'); if (!b) return null;
			const box = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
			for (const a of b.getAnimations({ subtree: true })) if (a.effect?.getComputedTiming().iterations !== Infinity) { try { a.finish(); } catch {} }
			const s = getComputedStyle(b), n = (k) => parseFloat(s.getPropertyValue(k));
			const probe = Object.assign(document.createElement('i'), { style: 'position:absolute;left:var(--board-left);top:var(--board-top);width:var(--board-width);height:var(--board-height)' }); b.append(probe);
			const board = box(probe); probe.remove();
			const spin = [...document.querySelectorAll('.spin')].find((e) => e.getBoundingClientRect().width > 8);
			const parts = [...b.querySelectorAll('.lettering img, .amount')].map(box);
			return { tier: b.dataset.tier, plain: b.classList.contains('plain'), board, spin: box(spin), sign: [Math.min(...parts.map((p) => p[0])), Math.min(...parts.map((p) => p[1])), Math.max(...parts.map((p) => p[2])), Math.max(...parts.map((p) => p[3]))] };
		});
		if (got) seen[got.tier] = got;
	}
	if (!seen.max) { console.log(`FAIL  ${name.padEnd(11)}no max win came up (is the book right?)`); fails++; }
	for (const [tier, { plain, board, spin, sign }] of Object.entries(seen)) {
		const onSpin = sign[0] < spin[2] && spin[0] < sign[2] && sign[1] < spin[3] && spin[1] < sign[3];
		const off = plain && (sign[1] < board[1] - 4 || sign[3] > board[3] + 4);
		const out = sign[0] < 0 || sign[2] > width || sign[1] < 0;
		const ok = !onSpin && !off && !out;
		fails += !ok;
		console.log(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(11)}${tier} win sign ${onSpin ? 'lies on the spin button' : off ? `leaves the board (${Math.round(sign[1])}-${Math.round(sign[3])} against ${Math.round(board[1])}-${Math.round(board[3])})` : out ? 'is cut off by the screen' : 'clear of the spin button, on screen' + (plain ? ', on the board' : '')}`);
	}
	await page.close();
}
await browser.close();
console.log(fails ? `BANNER FAIL (${fails})` : 'BANNER PASS');
process.exit(fails ? 1 : 0);
