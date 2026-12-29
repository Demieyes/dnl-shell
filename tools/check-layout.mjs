import fs from 'node:fs';
// Layout checks from Dylan's notes (Dec 2026), run on every game before review:
//   1. nothing on the control bar (snow caps, trims, plates) lies over the spin button;
//   2. on phones the mascot stands mostly clear of the control bar, so he is seen;
//   3. on the title screen the intro films never cover the character's face (Vampire Husband, Dec 2026);
//   4. the gold plates under high symbols leave a gap inside their cells, so they never meet the frame's rim;
//   5. the bonus menu: no card under the close button or the bar, none cut off (Vampire Husband on a phone, Dec 2026);
//   6. the DNL Studios intro and logo are the current ones (the Dec 2026 rebrand, as in Snowball Brawl);
//   7. the front decor (rose bushes) stays in front of the character, even while his clips cross-fade.
//
//   DNL_GAME=<id> pnpm dev          (running)
//   node tools/check-layout.mjs <id>
import { chromium } from 'playwright';
import sharp from 'sharp';

const gameId = process.argv[2] || process.env.DNL_GAME;
const base = process.env.DNL_URL || 'http://localhost:3001/';
const SIZES = [['desktop', 1920, 1080], ['laptop', 1280, 720], ['small', 1024, 576], ['phone', 390, 844], ['phone-s', 375, 667], ['phone-b', 390, 664], ['tablet', 1024, 1024]];
const MIN_SEEN = 0.7; // share of the mascot's picture above the bar's highest button

const { default: game } = await import(`../games/${gameId}/game.js`);
const { default: studio } = await import(`../studios/${game.studio ?? 'dnl'}/studio.js`);
// where the face is in the character's picture: the top fifth of what is drawn in his poster (0..1 of the canvas)
let face = null;
try {
	const { data, info } = await sharp(new URL(`../games/${gameId}/assets/character/poster.png`, import.meta.url).pathname).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
	let l = info.width, r = 0, t = info.height, b = 0;
	for (let y = 0; y < info.height; y += 2) for (let x = 0; x < info.width; x += 2) if (data[(y * info.width + x) * 4 + 3] > 128) { l = Math.min(l, x); r = Math.max(r, x); t = Math.min(t, y); b = Math.max(b, y); }
	if (r > l) face = { l: l / info.width, r: r / info.width, t: t / info.height, b: (t + (b - t) * 0.2) / info.height };
} catch {}
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const rows = [];
let fails = 0;
// 6. the studio intro and logo: byte for byte the current brand files (games/snowball-brawl/assets/titles)
{
	const { createHash } = await import('node:crypto');
	const fs = await import('node:fs');
	const hash = (f) => (fs.existsSync(f) ? createHash('md5').update(fs.readFileSync(f)).digest('hex') : 'missing');
	for (const file of ['studio-intro.mp4', 'studio.png']) {
		const mine = hash(new URL(`../games/${gameId}/assets/titles/${file}`, import.meta.url));
		const brand = hash(new URL(`../studios/${game.studio ?? 'dnl'}/assets/titles/${file}`, import.meta.url));
		const ok = mine === brand;
		rows.push(`${ok ? 'PASS' : 'FAIL'}  brand     ${file} is the current ${studio.name} ${file.endsWith('mp4') ? 'intro' : 'logo'}${ok ? '' : ' (old or missing: copy it from studios/)'}`);
		fails += !ok;
	}
}
// 4. plates: their share of the cell, after the board's symbol scale (game.plates.size, game.symbolScale)
if (game.plates) {
	const share = (game.plates.size ?? 0.95) * (typeof game.symbolScale === 'number' ? game.symbolScale : 1);
	const ok = share <= 0.86;
	rows.push(`${ok ? 'PASS' : 'FAIL'}  plates    gold plates fill ${(share * 100).toFixed(0)}% of a cell (at most 86%, so they stay off the frame)`);
	fails += !ok;
}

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

	// 3. the title screen's films against the character's face: the top fifth of the character's own picture
	if (face && await page.locator('.title .films').count()) {
		const hit = await page.evaluate((face) => {
			const hero = document.querySelector('.title .hero video, .title .hero img');
			if (!hero) return null;
			const h = hero.getBoundingClientRect();
			const box = { l: h.left + face.l * h.width, r: h.left + face.r * h.width, t: h.top + face.t * h.height, b: h.top + face.b * h.height };
			const area = (box.r - box.l) * (box.b - box.t);
			let covered = 0;
			for (const film of document.querySelectorAll('.title .film')) {
				const f = film.getBoundingClientRect();
				const w = Math.min(f.right, box.r) - Math.max(f.left, box.l), hh = Math.min(f.bottom, box.b) - Math.max(f.top, box.t);
				if (w > 0 && hh > 0) covered += w * hh;
			}
			// and no film covers another film's label
			let labels = 0;
			const films = [...document.querySelectorAll('.title .film')];
			for (const film of films) {
				const cap = film.querySelector('figcaption');
				if (!cap) continue;
				const c = cap.getBoundingClientRect();
				for (const other of films) {
					if (other === film) continue;
					const v = (other.querySelector('video, img') ?? other).getBoundingClientRect();
					if (c.left < v.right && v.left < c.right && c.top < v.bottom && v.top < c.bottom) labels++;
				}
			}
			window.__labelsCovered = labels;
			return area > 0 ? covered / area : 0;
		}, face);
		const labels = await page.evaluate(() => window.__labelsCovered ?? 0);
		rows.push(`${labels ? 'FAIL' : 'PASS'}  ${name.padEnd(8)} title film labels clear of the other film: ${labels} covered`);
		fails += labels > 0;
		if (hit !== null) {
			const ok = hit < 0.02;
			rows.push(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} title films clear of the face: ${(hit * 100).toFixed(0)}% of it covered`);
			fails += !ok;
		}
	}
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
	// the logo is whole: nothing of it past the top or the sides of the screen (short phones cut it, Wicker Husband, Dec 2026)
	const logo = await page.evaluate(() => {
		const r = document.querySelector('.logo')?.getBoundingClientRect();
		return r && { top: Math.round(r.top), left: Math.round(r.left), right: Math.round(innerWidth - r.right) };
	});
	if (logo) {
		const ok = Math.min(logo.top, logo.left, logo.right) >= 0;
		rows.push(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} logo whole on the screen: ${logo.top} px from the top, ${logo.left} and ${logo.right} from the sides`);
		fails += !ok;
	}
	// 8. symbol plates stay mounted under the symbol: a plate mounted later is drawn over it (the faint, empty-looking
	// board after a Vampire Husband bonus, Dec 2026)
	if (name === 'desktop') {
		const src = fs.readFileSync(new URL('../apps/shell/src/components/Symbol.svelte', import.meta.url), 'utf8');
		const ok = !/\{#if ps\b/.test(src) && /alpha=\{platesOn/.test(src);
		rows.push(`${ok ? 'PASS' : 'FAIL'}  static   symbol plates always mounted under the symbol`);
		fails += !ok;
	}
	// 7. front decor over the character: lift his clip layers the way a cross-fade does, then see what is on top
	if (await page.locator('.bush').count()) {
		const front = await page.evaluate(() => {
			const ch = document.querySelector('.character');
			if (!ch) return null;
			for (const el of ch.querySelectorAll('video, img')) el.style.zIndex = '3';
			// hit-testing skips anything with pointer-events: none, which both of them have: switch it on for the probe
			const probed = [ch, ...ch.querySelectorAll('*'), ...document.querySelectorAll('.ambient, .bush')];
			for (const el of probed) el.style.pointerEvents = 'auto';
			let tested = 0, behind = 0;
			const c = ch.getBoundingClientRect();
			for (const bush of document.querySelectorAll('.bush')) {
				const b = bush.getBoundingClientRect();
				const l = Math.max(b.left, c.left), r = Math.min(b.right, c.right), t = Math.max(b.top, c.top), bo = Math.min(b.bottom, c.bottom);
				if (r - l < 4 || bo - t < 4) continue;
				for (let i = 1; i < 4; i++) for (let j = 1; j < 4; j++) {
					const x = l + ((r - l) * i) / 4, y = t + ((bo - t) * j) / 4;
					const top = document.elementsFromPoint(x, y);
					const bi = top.indexOf(bush), ci = top.findIndex((e) => ch.contains(e));
					if (bi < 0 || ci < 0) continue;
					tested++;
					if (ci < bi) behind++;
				}
			}
			for (const el of ch.querySelectorAll('video, img')) el.style.zIndex = '';
			for (const el of probed) el.style.pointerEvents = '';
			return { tested, behind };
		});
		if (front && front.tested) {
			const ok = front.behind === 0;
			rows.push(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} rose bushes in front of the character: ${front.behind} of ${front.tested} points behind him`);
			fails += !ok;
		}
	}
	// 5. the bonus menu
	if (game.features?.length && (await page.locator('.bonus-btn:visible').count())) {
		await page.locator('.bonus-btn:visible').first().click();
		await page.waitForTimeout(1200);
		const menu = await page.evaluate(() => {
			const box = (e) => e.getBoundingClientRect();
			const cards = [...document.querySelectorAll('.dlg .card')].map(box);
			const close = document.querySelector('.dlg .close');
			const dock = document.querySelector('.dlg .dock');
			const c = close ? box(close) : null, d = dock ? box(dock) : null;
			const hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
			return {
				cards: cards.length,
				underClose: c ? cards.filter((r) => hit(r, c)).length : 0,
				underBar: d ? cards.filter((r) => r.bottom > d.top + 1).length : 0,
				offScreen: cards.filter((r) => r.top < -1 || r.bottom > innerHeight + 1 || r.left < -1 || r.right > innerWidth + 1).length,
			};
		});
		const ok = menu.cards > 0 && !menu.underClose && !menu.underBar && !menu.offScreen;
		rows.push(`${ok ? 'PASS' : 'FAIL'}  ${name.padEnd(8)} bonus menu: ${menu.cards} cards, ${menu.underClose} under the close button, ${menu.underBar} under the bar, ${menu.offScreen} off screen`);
		fails += !ok;
	}
	await page.close();
}
await browser.close();
console.log(rows.join('\n'));
console.log('LAYOUT', fails ? `FAIL (${fails})` : 'PASS');
process.exit(fails ? 1 : 0);
