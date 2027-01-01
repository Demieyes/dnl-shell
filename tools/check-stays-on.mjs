// A special spin stays on until the player switches it off, also after he left in the middle of one; a bought bonus does not (one buy, one round).
//   DNL_GAME=<id> pnpm dev (running), then: node tools/check-stays-on.mjs <game-id>
import fs from 'node:fs';
import { chromium } from 'playwright';
const id = process.argv[2];
const { default: game } = await import(`../games/${id}/game.js`);
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
let bad = 0;
for (const [mode, stays] of [[game.features.find((f) => f.slot === 4)?.mode, Boolean(game.polish?.keepSpins)], [game.features.find((f) => f.slot === 7)?.mode, false]]) {
	if (!mode) continue;
	const books = Object.values(JSON.parse(fs.readFileSync(new URL(`../games/${id}/dev-books/${mode}.json`, import.meta.url))));
	const book = books.sort((a, b) => a.events.length - b.events.length)[0];
	const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
	await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev');
	await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
	await page.waitForTimeout(1500);
	await page.evaluate(({ mode, events }) => { const s = window.__dnl.stateBet; s.activeBetModeKey = mode.toUpperCase(); s.betToResume = { active: true, mode: mode.toUpperCase(), event: String(Math.max(0, events.length - 2)), state: events, amount: 1000000, payoutMultiplier: 1 }; }, { mode, events: book.events });
	await page.locator('.intro').click({ force: true });
	await page.waitForSelector('.hud .bar');
	// (a bonus ends on its total, which waits for a press)
	for (let i = 0; i < 40 && (i < 6 || (await page.locator('.spin').first().isDisabled())); i += 1) { await page.waitForTimeout(1500); if (await page.locator('.spin').first().isDisabled()) await page.mouse.click(640, 250); }
	await page.waitForTimeout(2500);
	const before = await page.evaluate(() => ({ armed: window.__dnl.stateShell.armedMode, balance: window.__dnl.stateBet.balanceAmount }));
	await page.locator('.spin').first().click();
	await page.waitForTimeout(1200);
	const paid = before.balance - (await page.evaluate(() => window.__dnl.stateBet.balanceAmount));
	const ok = (before.armed === mode) === stays && (stays ? paid > 1.5 : paid < 1.5);
	if (!ok) bad += 1;
	console.log(`${ok ? 'PASS' : 'FAIL'}  after coming back to an unfinished ${mode}: ${before.armed} is on, the next spin costs ${paid.toFixed(2)} (${stays ? 'stays on' : 'one buy, one round'})`);
	await page.close();
}
await browser.close();
process.exit(bad ? 1 : 0);
