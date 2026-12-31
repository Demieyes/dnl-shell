// How long an ordinary spin takes, by the game's own clock (stepped 1/60 s, so a slow computer does not count).
//   DNL_GAME=<id> pnpm dev (running);  node tools/check-timing.mjs <losing book> <winning book>
// Aims (Full Service brief, 31 Dec 2026): a losing spin 1,200-1,400 ms, turbo 550-650, super turbo 350-450; a win on show at least 1,100, 700, 500.
const { chromium } = await import(process.env.PW || 'playwright');
const [, , lose, win] = process.argv;
const AIM = [[1200, 1400, 1100], [550, 650, 700], [350, 450, 500]];
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
let fails = 0;
for (const [kind, book] of [['losing', lose], ['winning', win]]) {
	const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
	await page.clock.install();
	await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
	await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
	await page.waitForTimeout(2500);
	await page.locator('.intro').click({ force: true });
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(6000);
	await page.clock.pauseAt((await page.evaluate(() => Date.now())) + 1500);
	for (const turbo of [0, 1, 2]) {
		await page.evaluate((turbo) => window.__dnl.setTurbo(turbo), turbo);
		await page.locator('.spin').first().click();
		let t = 0, stopped = 0, on = false;
		for (; t < 12000; t += 1000 / 60) {
			await page.clock.runFor(1000 / 60);
			const [turning, busy] = await page.evaluate(() => { const c = document.querySelector('button.spin').classList; return [c.contains('turning'), c.contains('is-stop')]; });
			if (busy) on = true;
			if (on && turning) stopped = t;
			if (on && !busy) break;
		}
		const [lo, hi, show] = AIM[turbo];
		const ok = kind === 'losing' ? t >= lo - 30 && t <= hi + 30 : t - stopped >= show - 30;
		fails += !ok;
		console.log(`${ok ? 'PASS' : 'FAIL'}  ${['normal', 'turbo', 'super turbo'][turbo].padEnd(12)}${kind} spin: reels ${Math.round(stopped)} ms, whole round ${Math.round(t)} ms${kind === 'winning' ? `, win on show ${Math.round(t - stopped)} ms (at least ${show})` : ` (aim ${lo}-${hi})`}`);
		await page.clock.runFor(600);
	}
	await page.close();
}
await browser.close();
console.log(fails ? `TIMING FAIL (${fails})` : 'TIMING PASS');
process.exit(fails ? 1 : 0);
