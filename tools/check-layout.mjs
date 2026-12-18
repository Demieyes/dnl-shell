// Layout checks from Dylan's notes (Dec 2026), run on every game before review:
//   1. nothing on the control bar (snow caps, trims, plates) lies over the spin button;
//   2. on phones the mascot stands mostly clear of the control bar, so he is seen.
//
//   DNL_GAME=<id> pnpm dev          (running)
//   node tools/check-layout.mjs <id>
import { chromium } from 'playwright';
import sharp from 'sharp';

const gameId = process.argv[2] || process.env.DNL_GAME;
const base = process.env.DNL_URL || 'http://localhost:3001/';
const SIZES = [['desktop', 1920, 1080], ['laptop', 1280, 720], ['small', 1024, 576], ['phone', 390, 844], ['phone-s', 375, 667], ['tablet', 1024, 1024]];
const MIN_SEEN = 0.7; // share of the mascot's picture above the bar's highest button

const { default: game } = await import(`../games/${gameId}/game.js`);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const rows = [];
let fails = 0;

/** Pixels inside the spin button's circle, as raw RGB. */
const insideSpin = async (page, box) => {
	const png = await page.screenshot({ clip: box });
	const { data, info } = await sharp(png).removeAlpha().raw().toBuffer({ resolveWithObject: true });
	return { data, info };
};
const differ = (a, b) => {
	const { width, height } = a.info, r = width / 2;
	let changed = 0, total = 0;
	for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
		if ((x - r) ** 2 + (y - r) ** 2 > (r * 0.97) ** 2) continue;
		total++;
		const i = (y * width + x) * 3;
		if (Math.abs(a.data[i] - b.data[i]) + Math.abs(a.data[i + 1] - b.data[i + 1]) + Math.abs(a.data[i + 2] - b.data[i + 2]) > 60) changed++;
	}
	return changed / total;
};

for (const [name, width, height] of SIZES) {
	const phone = width < height && width < 500;
	const page = await browser.newPage({ viewport: { width, height }, ...(phone ? { isMobile: true, hasTouch: true } : {}) });
	await page.goto(`${base}?rgs_url=local&sessionID=dev`);
	await page.waitForSelector('.intro', { timeout: 60000 });
	if (await page.locator('.title.intro').count()) await page.waitForSelector('.title .tap.on', { timeout: 60000 });
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	// wait until the bar has settled on screen (entrances and the mascot's arrival can move it for a few seconds)
	let last = '';
	for (let i = 0; i < 40; i++) {
		await page.waitForTimeout(500);
		const r = await page.locator('.spin:visible').first().boundingBox();
		const now = r && r.y + r.height <= height + 1 ? `${Math.round(r.x)},${Math.round(r.y)}` : '';
		if (now && now === last && i >= 4) break;
		last = now;
	}

	// 1. the spin button: the same picture with every bar decoration hidden must look the same inside the button
	const s = await page.locator('.spin:visible').first().boundingBox();
	const side = Math.floor(Math.min(s.width, s.height, width - s.x, height - s.y));
	const box = { x: Math.max(0, Math.round(s.x)), y: Math.max(0, Math.round(s.y)), width: side, height: side };
	if (side < 8) { rows.push(`FAIL  ${name.padEnd(8)} spin button off screen ${JSON.stringify(s)}`); fails++; await page.close(); continue; }
	const normal = await insideSpin(page, box);
	const again = await insideSpin(page, box);
	const style = await page.addStyleTag({ content: '.bar::after, .footer::after, .bar .cap, .bar .trim { visibility: hidden !important; }' });
	const bare = await insideSpin(page, box);
	await style.evaluate((node) => node.remove());
	const noise = differ(normal, again), covered = Math.max(0, differ(normal, bare) - noise);
	const spinOk = covered < 0.01;
	rows.push(`${spinOk ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} spin button clear: ${(covered * 100).toFixed(1)}% of it covered by bar decoration`);
	fails += !spinOk;

	// 2. the mascot on phones
	if (phone && game.character) {
		const seen = await page.evaluate(() => {
			const who = document.querySelector('.character.port video, .character.port img, .character.port');
			if (!who) return null;
			const c = who.getBoundingClientRect();
			const tops = [...document.querySelectorAll('.hud .bar button, .hud .bar .spin')].map((b) => b.getBoundingClientRect()).filter((r) => r.right > c.left && r.left < c.right).map((r) => r.top);
			const barTop = tops.length ? Math.min(...tops) : innerHeight;
			return { share: Math.max(0, Math.min(1, (barTop - c.top) / c.height)), top: c.top, height: c.height, barTop };
		});
		if (seen) {
			const ok = seen.share >= MIN_SEEN;
			rows.push(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} mascot seen: ${(seen.share * 100).toFixed(0)}% above the bar's buttons (need ${MIN_SEEN * 100}%)`);
			fails += !ok;
		}
	}
	await page.close();
}
await browser.close();
console.log(rows.join('\n'));
console.log('LAYOUT', fails ? `FAIL (${fails})` : 'PASS');
process.exit(fails ? 1 : 0);
