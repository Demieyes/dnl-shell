// Pictures of every big win show, each at four moments, so they can be compared: five shows, not one with five titles.
//   DNL_GAME=<id> pnpm dev (running);  node tools/check-tiers.mjs <out folder> [width height] [tier ...]
import fs from 'node:fs';
const { chromium } = await import(process.env.PW || 'playwright');
const [, , out, W = 1280, H = 720, ...only] = process.argv;
const AMOUNT = { nice: 1640, amazing: 3880, epic: 7250, mega: 16400, insane: 48250, max: 2500000 };
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: +W, height: +H } });
page.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 200)));
await page.clock.install();
await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev');
await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
await page.waitForTimeout(2500);
await page.locator('.intro').click({ force: true });
await page.waitForSelector('.hud .bar');
await page.waitForTimeout(6000);
fs.mkdirSync(out, { recursive: true });
let now = await page.evaluate(() => Date.now()) + 1500;
await page.clock.pauseAt(now);
for (const tier of only.length ? only : Object.keys(AMOUNT)) {
	await page.evaluate(([tier, amount]) => { window.__dnl.stateShell.scene = 'base'; window.__dnl.react(['nice', 'amazing'].includes(tier) ? 'win' : 'bigwin'); void window.__dnl.present({ type: 'banner', tier, amount, per: 1 }); }, [tier, AMOUNT[tier]]);
	let t = 0;
	const total = { nice: 2.2, amazing: 3.2, epic: 4.4, mega: 5.6, insane: 7, max: 8.5 }[tier];
	for (const [n, at] of [0.35, total * 0.5, total * 0.8, total + 0.5].entries()) {
		while (t < at) { await page.clock.runFor(1000 / 24); t += 1 / 24; }
		await page.screenshot({ path: `${out}/${Object.keys(AMOUNT).indexOf(tier) + 1}-${tier}-${n + 1}.jpg`, type: 'jpeg', quality: 80 });
	}
	await page.clock.runFor(200); await page.keyboard.press('Space'); await page.clock.runFor(900);
	if (await page.locator('.banner').count()) { console.log(tier, 'banner still up'); await page.keyboard.press('Space'); await page.clock.runFor(500); }
}
await browser.close();
