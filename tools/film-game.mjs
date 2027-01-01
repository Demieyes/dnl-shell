// Films a real round of a game for its intro cards, free: the game's clock is stepped 1/24 s at a time and each step is
// photographed, so the film is smooth however slow this computer is (CSS animations and the character's clips step along).
//   DNL_GAME=<id> pnpm dev (running)
//   node tools/film-game.mjs <out folder> <mode's name on the menu | base> <book id | -> <from s> <seconds> <x> <y> <w> <h> [width height]
// from: seconds after the spin is pressed (a card that waits for a press is pressed on the way). x y w h: what is filmed.
import fs from 'node:fs';
import { pickFeature } from './lib.mjs';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const [, , out, mode, book, from, seconds, x, y, w, h, W = 1280, H = 720] = process.argv;
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1.5 });
page.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 200)));
if (process.env.NO_MONEY) await page.addInitScript(() => (window.__noMoney = true)); // no amounts of money on the board
await page.addInitScript(() => {
	const at = (window.__films = new Map());
	const { play, pause } = HTMLMediaElement.prototype;
	window.__step = false;
	HTMLMediaElement.prototype.play = function () { if (!window.__step) return play.call(this); at.set(this, this.currentTime); queueMicrotask(() => this.dispatchEvent(new Event('playing'))); return Promise.resolve(); };
	HTMLMediaElement.prototype.pause = function () { at.delete(this); return pause.call(this); };
	window.__hold = () => { window.__step = true; for (const v of document.querySelectorAll('video')) if (!v.paused) { at.set(v, v.currentTime); pause.call(v); } };
	// an effect that starts between two steps waits at its first moment for the next one
	addEventListener('animationstart', (e) => { if (window.__step) for (const a of e.target.getAnimations({ subtree: true })) if (a.animationName === e.animationName && !a.__held) { a.__held = true; a.pause(); a.currentTime = 0; } }, true);
	window.__tick = async (dt) => {
		for (const a of document.getAnimations()) { if (a.playState === 'running') a.pause(); if (a.playState === 'paused') { const end = a.effect?.getComputedTiming().endTime ?? Infinity; const t = (a.currentTime ?? 0) + dt; if (t >= end) a.finish(); else a.currentTime = t; } }
		for (const [v, was] of [...at]) {
			let t = (Math.abs(v.currentTime - was) > 0.2 ? v.currentTime : was) + (dt / 1000) * v.playbackRate;
			if (v.duration && t >= v.duration - 0.01) { if (v.loop) t %= v.duration; else { at.delete(v); v.dispatchEvent(new Event('ended')); continue; } }
			at.set(v, t);
			await new Promise((r) => { const go = () => { v.removeEventListener('seeked', go); r(); }; v.addEventListener('seeked', go); v.currentTime = t; setTimeout(go, 0); });
		}
	};
});
// while it skips to the good part nothing is drawn, which is most of the work
await page.addInitScript(() => { for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) for (const n of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) { const f = C?.prototype[n]; if (f) C.prototype[n] = function (...a) { if (!window.__blind) return f.apply(this, a); }; } });
await page.clock.install();
await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev${book === '-' ? '' : `&book=${book}`}`);
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
await page.waitForTimeout(2500);
await page.locator('.intro').click({ force: true });
await page.waitForSelector('.hud .bar');
if (process.env.ALONE) await page.addStyleTag({ content: '.stage .character { visibility: hidden !important; } .stage .character * { visibility: hidden !important; }' }); // the board without him: a hand of his at the edge of a small film looks cut off
await page.waitForTimeout(4000);
if (mode !== 'base') {
	await page.locator('.bonus-btn').click(); await page.waitForTimeout(1200);
	await pickFeature(page, mode); await page.waitForTimeout(900);
	await page.getByRole('button', { name: 'CONFIRM' }).click(); await page.waitForTimeout(900);
}
const now = await page.evaluate(() => Date.now());
await page.clock.pauseAt(now + 1500);
await page.evaluate(() => window.__hold());
await page.locator('.spin').first().click();
fs.mkdirSync(out, { recursive: true });
// WAIT_FOR: a selector; the film starts `from` seconds after it first shows (a wheel that turns up in the middle of a bonus)
let base = process.env.WAIT_FOR ? null : 0;
// SKIP: steps this many times longer until the film starts (4 = quick to the good part)
const DT0 = 1000 / +(process.env.STEP ?? 24); let k = 0; let t = 0; let wasBlind = false;
while (base === null || t < base + +from + +seconds) {
	const DT = base === null || t < base + +from - 0.5 ? DT0 * +(process.env.SKIP ?? 1) : DT0;
	if (base === null && t > 200) throw new Error('never showed: ' + process.env.WAIT_FOR);
	if (base === null && (await page.locator(process.env.WAIT_FOR).count())) base = t;
	const blind = base === null; if (blind !== wasBlind) { wasBlind = blind; await page.evaluate((b) => (window.__blind = b), blind); }
	await page.clock.runFor(DT);
	await page.evaluate((dt) => window.__tick(dt), DT);
	const card = page.locator('.start .tap.ready');
	if (await card.count()) { await page.mouse.click(+W / 2, +H * 0.3); await page.clock.runFor(DT); continue; }
	t += DT / 1000;
	if (process.env.EVERY && t >= (base ?? 0) + +from && Math.round(t * 24) % +process.env.EVERY === 0) await page.screenshot({ path: `${out}/look-${t.toFixed(2).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 70 });
	if (!process.env.EVERY && base !== null && t >= base + +from) { await page.screenshot({ path: `${out}/${String(k++).padStart(4, '0')}.png`, clip: { x: +x, y: +y, width: +w, height: +h } }); }
}
console.log(k, 'frames');
await browser.close();
