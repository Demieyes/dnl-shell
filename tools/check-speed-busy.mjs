// How smoothly the heavy moments run on a slow machine, phone shape: a whole bonus is played (ms a frame, lower is smoother), split by what is
// on screen. The worst half second of each is given too.  DNL_GAME=<id> pnpm dev (running); node tools/check-speed-busy.mjs <book id with a bonus> [mode's name on the menu]
import { pickFeature } from './lib.mjs';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const [, , book, mode] = process.argv;
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const p = await b.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
await p.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`); await p.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 90000 }); await p.waitForTimeout(2000); await p.mouse.click(195, 500); await p.waitForTimeout(8000);
if (mode) { await p.locator('.bonus-btn').click(); await p.waitForTimeout(1200); await pickFeature(p, mode); await p.waitForTimeout(900); await p.getByRole('button', { name: 'CONFIRM' }).click(); await p.waitForTimeout(1500); }
await p.evaluate(() => {
	const log = (window.__log = {}); let last = performance.now();
	const what = () => document.querySelector('.wipe') ? 'change of scene' : document.querySelector('.banner') ? 'big win' : document.querySelector('.start, .card') ? 'card' : document.querySelector('.dnl')?.textContent.match(/FREE SPINS/i) ? 'bonus spins' : 'main game';
	const f = (t) => { (log[what()] ??= []).push(t - last); last = t; requestAnimationFrame(f); }; requestAnimationFrame(f);
});
await p.locator('.spin').first().click({ force: true }).catch(() => 0);
const until = Date.now() + +(process.env.SECONDS ?? 100) * 1000;
while (Date.now() < until) { const card = p.locator('.start .tap.ready'); if (await card.count()) await p.mouse.click(195, 250); if (await p.locator('.card .tap.ready').count()) { await p.waitForTimeout(1500); break; } await p.waitForTimeout(400); }
const log = await p.evaluate(() => window.__log);
for (const [name, d] of Object.entries(log)) { const mean = d.reduce((a, c) => a + c, 0) / d.length; let worst = 0; for (let i = 0; i + 5 < d.length; i++) worst = Math.max(worst, d.slice(i, i + 5).reduce((a, c) => a + c, 0) / 5); console.log(`${process.env.DNL_GAME}: ${name.padEnd(16)} ${mean.toFixed(0)} ms a frame, worst stretch ${worst.toFixed(0)} (${d.length} frames)`); }
await b.close();
