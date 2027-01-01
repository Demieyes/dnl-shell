// Films a real round of a game for its intro cards, free: the game's clock is stepped 1/24 s at a time and each step is
// photographed, so the film is smooth however slow this computer is (CSS animations and the character's clips step along).
//   DNL_GAME=<id> pnpm dev (running)
//   node tools/film-game.mjs <out folder> <mode's name on the menu | base> <book id | -> <from s> <seconds> <x> <y> <w> <h> [width height]
// TITLE=1 films the title screen instead (from, seconds: from the moment it is ready). DPR=<n>: pixels to a css pixel (1.5). SOUND=<file.json>: also logs
// every sound with its loudness at each frame, for tools/film-sound.py to mix the film's own sound track from the game's files.
// JPG=1: saves frames as jpg, a fifth of the size (long films).
// from: seconds after the spin is pressed (a card that waits for a press is pressed on the way). x y w h: what is filmed.
import fs from 'node:fs';
import { pickFeature } from './lib.mjs';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const [, , out, mode, book, from, seconds, x, y, w, h, W = 1280, H = 720] = process.argv;
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: +(process.env.DPR ?? 1.5) });
page.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 200)));
if (process.env.NO_MONEY) await page.addInitScript(() => (window.__noMoney = true)); // no amounts of money on the board
await page.addInitScript(() => {
	const at = (window.__films = new Map());
	const { play, pause } = HTMLMediaElement.prototype;
	window.__step = false;
	HTMLMediaElement.prototype.play = function () { if (!window.__step) return play.call(this); at.set(this, this.currentTime); return Promise.resolve(); };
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
			if (v.readyState < 1) continue; // (not loaded yet: it has nowhere to go, and would never say it got there)
			await new Promise((r) => { const go = () => { v.removeEventListener('seeked', go); r(); }; v.addEventListener('seeked', go); v.currentTime = t; setTimeout(go, 0); });
		}
	};
});
if (process.env.SOUND) await page.addInitScript(() => {
	const names = new WeakMap(); const files = new WeakMap(); const live = new Set(); let id = 0; window.__sounds = {};
	const grab = XMLHttpRequest.prototype.open;
	XMLHttpRequest.prototype.open = function (m, url, ...rest) { this.addEventListener('load', () => { if (this.response instanceof ArrayBuffer) files.set(this.response, String(url).split('/').pop().replace(/\.(webm|mp3).*/, '')); }); return grab.call(this, m, url, ...rest); };
	const decode = BaseAudioContext.prototype.decodeAudioData;
	BaseAudioContext.prototype.decodeAudioData = function (data, ok, bad) { const name = files.get(data) ?? '?'; return decode.call(this, data, (b) => { names.set(b, name); ok?.(b); }, bad); };
	const connect = AudioNode.prototype.connect;
	AudioNode.prototype.connect = function (to, ...rest) { if (this instanceof AudioBufferSourceNode) this.__gain = to; return connect.call(this, to, ...rest); };
	const { start, stop } = AudioBufferSourceNode.prototype;
	AudioBufferSourceNode.prototype.start = function (...a) { this.__id = id++; live.add(this); return start.apply(this, a); };
	AudioBufferSourceNode.prototype.stop = function (...a) { live.delete(this); return stop.apply(this, a); };
	// (a sound that is not stopped is taken to play to its end: the page's clock and the sound card's are not the same one here)
	window.__listen = (frame) => { for (const s of live) { const one = (window.__sounds[s.__id] ??= { name: names.get(s.buffer) ?? '?', from: frame, rate: s.playbackRate.value, loop: s.loop, gains: [] }); one.gains.push(+(s.__gain?.gain?.value ?? 1).toFixed(3)); if (!s.loop && one.gains.length > (s.buffer.duration / s.playbackRate.value) * 24 + 2) live.delete(s); } };
});
await page.clock.install();
await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev${book === '-' ? '' : `&book=${book}`}`);
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
await page.waitForTimeout(2500);
if (!process.env.TITLE) {
await page.locator('.intro').click({ force: true });
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(4000);
if (mode !== 'base') {
	await page.locator('.bonus-btn').click(); await page.waitForTimeout(1200);
	await pickFeature(page, mode); await page.waitForTimeout(900);
	await page.getByRole('button', { name: 'CONFIRM' }).click(); await page.waitForTimeout(900);
}
}
const now = await page.evaluate(() => Date.now());
await page.clock.pauseAt(now + 1500);
await page.evaluate(() => window.__hold());
if (!process.env.TITLE) await page.locator('.spin').first().click();
fs.mkdirSync(out, { recursive: true });
const DT = 1000 / +(process.env.STEP ?? 24); let k = 0; let t = 0; let cardFor = 0;
const last = +from + +seconds;
while (t < last) {
	await page.clock.runFor(DT);
	await page.evaluate((dt) => window.__tick(dt), DT);
	if (process.env.SOUND && t + DT / 1000 >= +from) await page.evaluate((f) => window.__listen(f), k);
	const card = page.locator('.start .tap.ready');
	// CARD=<s>: the bonus's start card is filmed that long before it is pressed away (a launch film shows it; an intro film does not)
	if (await card.count() && (cardFor += DT / 1000) >= +(process.env.CARD ?? 0)) { await page.mouse.click(+W / 2, +H * 0.3); await page.clock.runFor(DT); continue; }
	t += DT / 1000;
	if (process.env.EVERY && t >= +from && Math.round(t * 24) % +process.env.EVERY === 0) await page.screenshot({ path: `${out}/look-${t.toFixed(2).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 70 });
	if (!process.env.EVERY && t >= +from) { await page.screenshot({ path: `${out}/${String(k++).padStart(4, '0')}.${process.env.JPG ? 'jpg' : 'png'}`, ...(process.env.JPG ? { type: 'jpeg', quality: 96 } : {}), clip: { x: +x, y: +y, width: +w, height: +h } }); }
}
if (process.env.SOUND) fs.writeFileSync(process.env.SOUND, JSON.stringify({ frames: k, sounds: Object.values(await page.evaluate(() => window.__sounds)) }));
console.log(k, 'frames');
await browser.close();
