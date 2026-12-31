// After a bought bonus is picked up again (a reload in the middle of it), a plain spin must be sent and charged as a plain spin.
//   DNL_GAME=<id> pnpm dev (running), then: node tools/check-resume-mode.mjs <game-id>
// The operator's answer sets the round's mode as Authenticate.svelte does; what is then sent with the next spin is read off.
// (31 Dec 2026: God of Dice sent the bonus again, $100.00, while the bar said $1.00. Every game on this shell did.)
import { chromium } from 'playwright';
const { default: game } = await import(`../games/${process.argv[2]}/game.js`);
const bought = game.features.find((f) => f.kind !== 'chance' && f.slot >= 7) ?? game.features.at(-1);
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev');
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
await page.waitForTimeout(2000);
await page.locator('.intro').click({ force: true });
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(5000);
const read = () => page.evaluate(() => { const s = window.__dnl.stateBet; return { mode: s.activeBetModeKey, balance: s.balanceAmount, bet: s.betAmount }; });
await page.evaluate((mode) => { window.__dnl.stateBet.activeBetModeKey = mode; }, bought.mode.toUpperCase());
const before = await read();
await page.locator('.spin').first().click();
await page.waitForTimeout(900);
const after = await read();
const paid = +(before.balance - after.balance).toFixed(2);
const ok = after.mode.toUpperCase() === 'BASE' && paid <= before.bet;
console.log(`${ok ? 'PASS' : 'FAIL'}  the spin after a picked-up ${bought.name} is sent as ${after.mode} and costs ${paid} (bet ${before.bet})`);
await browser.close();
process.exit(ok ? 0 : 1);
