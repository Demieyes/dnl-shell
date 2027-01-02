// Is he calm?   DNL_GAME=<id> pnpm dev (running), then: node tools/check-calm.mjs [spins]
// (Dylan, 1 Jan 2027, Dice Yard: "Why is he moving with every spin".) Plays ordinary spins one after another and counts those on which the character does
// anything but rest: a hop of his whole figure (any animation put on it), or a clip. Fails at a hop on a spin with no clip (the squash between two clips is fine), or a clip on more than 1 spin in 4.
import { chromium } from 'playwright';
const N = Number(process.argv[2] ?? 40);
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev');
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 }); await page.waitForTimeout(1500);
await page.locator('.intro').click({ force: true }); await page.waitForSelector('.hud .bar'); await page.waitForTimeout(9000);
const { default: game } = await import(`../games/${process.env.DNL_GAME}/game.js`); await page.evaluate((q) => { window.__quiet = q; }, game.character.quiet ?? []);
await page.evaluate(() => {
	const L = (window.__calm = { clips: [], hops: 0 }); const own = Element.prototype.animate;
	Element.prototype.animate = function (...a) { if (this.classList?.contains('character')) L.hops += 1; return own.apply(this, a); };
	const acts = window.__quiet ?? []; let was = 'idle'; const f = () => { const v = [...document.querySelectorAll('.character video')].find((x) => x.src.includes('/idle')); if (v && window.__dnl.stateShell.characterClip === 'idle') { L.rest = (L.rest ?? 0) + 1; if (acts.some(([a, b]) => v.currentTime > a + 0.15 && v.currentTime < b)) L.act = (L.act ?? 0) + 1; } const c = window.__dnl.stateShell.characterClip; if (c !== was && c !== 'idle') L.clips.push(c); was = c; requestAnimationFrame(f); }; f();
});
let hopped = 0, acted = 0, dead = 0, bonus = 0; const all = {};
for (let i = 0; i < N; i++) {
	await page.evaluate(() => { window.__calm.clips = []; window.__calm.hops = 0; });
	const before = await page.evaluate(() => window.__dnl.stateShell.spins);
	await page.keyboard.press('Space'); await page.waitForTimeout(700);
	for (let k = 0; k < 200; k++) { // over when nothing moves for a moment: the button takes the next press
		const s = await page.evaluate(() => ({ busy: window.__dnl.stateShell.canStop || Boolean(window.__dnl.stateShell.overlay), scene: window.__dnl.stateShell.scene }));
		if (s.scene === 'bonus') bonus = 1;
		if (!s.busy) break; await page.waitForTimeout(150);
	}
	if (bonus) { console.log('a bonus came in: stopped there'); break; }
	await page.waitForTimeout(600);
	const r = await page.evaluate(() => ({ ...window.__calm, win: window.__dnl.stateShell.roundWin, spins: window.__dnl.stateShell.spins }));
	if (r.spins === before) { i -= 1; continue; }
	dead += 1; hopped += r.hops > 0 && !r.clips.length; acted += r.clips.length > 0; for (const c of r.clips) all[c] = (all[c] ?? 0) + 1;
}
const r = await page.evaluate(() => window.__calm); const busy = Math.round((100 * (r.act ?? 0)) / (r.rest || 1)); console.log(`in a big act of his rest film ${busy}% of the time he rests`);
const bad = busy > 15 || hopped > 0 || acted > dead / 4;
console.log(`${dead} spins: he hopped on ${hopped}, played a clip on ${acted}`, JSON.stringify(all)); console.log('CALM', bad ? 'FAIL' : 'PASS'); await browser.close(); process.exit(bad ? 1 : 0);
