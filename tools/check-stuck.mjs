// Does he come back to rest out of every reaction?   DNL_GAME=<id> pnpm dev (running), then: node tools/check-stuck.mjs <game-id>
// (God of Dice, 1 Jan 2027: a look-up played on the tease's film, which goes round, never ended. He stood in it for good and answered to nothing.)
import { chromium } from 'playwright';
const { default: game } = await import(`../games/${process.argv[2]}/game.js`);
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev');
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 }); await page.waitForTimeout(1500);
await page.locator('.intro').click({ force: true }); await page.waitForSelector('.hud .bar'); await page.waitForTimeout(9000);
let bad = 0;
for (const clip of ['anticipate', 'smallwin', 'win', 'bigwin', 'bonus', 'letdown', ...(game.character.extras ?? [])].filter((c, i, a) => a.indexOf(c) === i)) {
	const ms = await page.evaluate(async (clip) => {
		const s = window.__dnl.stateShell; const t0 = performance.now(); const idle = async (max) => { const t = performance.now(); while (s.characterClip !== 'idle' && performance.now() - t < max) await new Promise((r) => setTimeout(r, 20)); return s.characterClip === 'idle'; };
		s.characterClip = 'idle'; await new Promise((r) => setTimeout(r, 900)); s.characterClip = clip; const t = performance.now(); while (s.characterClip === clip && performance.now() - t < 14000) await new Promise((r) => setTimeout(r, 20));
		return Math.round(performance.now() - t);
	}, clip);
	const ok = ms < 13500; bad += !ok; console.log(`${ok ? 'ok  ' : 'FAIL'} ${clip.padEnd(12)} over after ${(ms / 1000).toFixed(1)} s`);
}
console.log('STUCK', bad ? 'FAIL' : 'PASS'); await browser.close(); process.exit(bad ? 1 : 0);
