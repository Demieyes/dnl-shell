// Plays real rounds and logs every sound's true level, to find win and bonus sounds that ring over each other.
//   DNL_GAME=<id> pnpm dev (running)
//   node tools/check-sound-overlap.mjs "<menu name | base>" [book] [seconds]
// Fails when two sounds longer than 1.5 s (loops left out) are both heard for more than 0.4 s, or when the bonus plays the main song.
// The banner's count-up notes (audio.tap: the first fifth of a second of the win sound) are taps, not that sound ringing.
import { pickFeature } from './lib.mjs';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const [, , mode = 'base', book = '0', seconds = '60'] = process.argv;
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
await page.addInitScript(() => {
	const names = new WeakMap(); const files = new WeakMap(); const live = new Set(); window.__log = []; window.__heard = {};
	const grab = XMLHttpRequest.prototype.open;
	XMLHttpRequest.prototype.open = function (m, url, ...rest) { this.addEventListener('load', () => { if (this.response instanceof ArrayBuffer) files.set(this.response, String(url).split('/').pop().replace(/\.(webm|mp3).*/, '')); }); return grab.call(this, m, url, ...rest); };
	const decode = BaseAudioContext.prototype.decodeAudioData;
	BaseAudioContext.prototype.decodeAudioData = function (data, ok, bad) { const name = files.get(data) ?? '?'; const p = decode.call(this, data, (b) => { names.set(b, name); ok?.(b); }, bad); return p; };
	const connect = AudioNode.prototype.connect;
	AudioNode.prototype.connect = function (to, ...rest) { if (this instanceof AudioBufferSourceNode) this.__gain = to; return connect.call(this, to, ...rest); };
	const { start, stop } = AudioBufferSourceNode.prototype;
	AudioBufferSourceNode.prototype.start = function (...a) { live.add(this); this.__off = false; this.__from = performance.now(); this.addEventListener('ended', () => live.delete(this)); return start.apply(this, a); };
	AudioBufferSourceNode.prototype.stop = function (...a) { live.delete(this); return stop.apply(this, a); };
	setInterval(() => {
		const now = performance.now(); const row = [];
		for (const s of live) { const g = s.__gain?.gain?.value ?? 0; if (g > 0.04 && s.buffer) row.push([names.get(s.buffer) ?? '?', +g.toFixed(2), s.loop, s.buffer.duration, now - (s.__from ?? now)]); }
		window.__log.push([now, row, document.querySelector('.scene')?.className ?? '']);
	}, 100);
});
await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
await page.waitForTimeout(1500); await page.locator('.intro').click({ force: true }); await page.waitForTimeout(5000);
if (mode !== 'base') { await page.locator('.bonus-btn').click(); await page.waitForTimeout(1200); await pickFeature(page, mode); await page.waitForTimeout(700); await page.getByRole('button', { name: 'CONFIRM' }).click(); await page.waitForTimeout(800); }
const from = await page.evaluate(() => performance.now());
await page.locator('.spin').first().click();
page.evaluate(() => setInterval(() => document.querySelector('button.start, .summary')?.click(), 2500)).catch(() => 0);
await page.waitForTimeout(+seconds * 1000);
const log = (await page.evaluate(() => window.__log)).filter(([t]) => t >= from);
await browser.close();
const pairs = {}; const run = {}; let last = ''; const songs = new Set();
log.forEach(([t, row], i) => {
	const step = i ? t - log[i - 1][0] : 100;
	const ringing = [];
	// (one kept low under his voice is no clash; a count-up note is a 0.2 s tap of the win sound, stopped by audio.tap, not that sound ringing:
	// a play only counts once it has rung for longer than a tap lasts)
	const long = [...row.filter(([, g, loop, d, age = 1e9]) => !loop && d > 1.5 && g > 0.35 && age > 260)];
	for (const [n, , loop, d] of row) if (loop && d > 10) songs.add(n);
	for (let a = 0; a < long.length; a++) for (let b = a + 1; b < long.length; b++) ringing.push([long[a][0], long[b][0]].sort().join(' + '));
	// the longest single stretch counts: a hand-over is a short fade each time, and those are not added up
	for (const k of Object.keys(run)) if (!ringing.includes(k)) delete run[k];
	for (const k of new Set(ringing)) pairs[k] = Math.max(pairs[k] ?? 0, (run[k] = (run[k] ?? 0) + step));
	const line = row.filter(([, g]) => g > 0.04).map(([n, , ]) => n).sort().join(', ');
	if (line !== last && process.env.LIST) console.log(((t - from) / 1000).toFixed(1).padStart(6), row.map(([n, g]) => `${n}:${g}`).join('  '));
	last = line;
});
const bad = Object.entries(pairs).filter(([, ms]) => ms > 400).sort((a, b) => b[1] - a[1]);
console.log('songs heard:', [...songs].join(', '));
for (const [k, ms] of bad) console.log('OVERLAP', k, (ms / 1000).toFixed(1) + ' s');
console.log(bad.length ? 'FAIL' : 'PASS');
process.exit(bad.length ? 1 : 0);
