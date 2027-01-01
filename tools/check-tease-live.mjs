// What a tease really does on the screen, at every speed (Dylan, 1 Jan 2027: "only tease if theres a chance to get the bonus and force the spins even on turbo to slow down").
//   DNL_GAME=<id> pnpm dev (running);  node tools/check-tease-live.mjs <book id>[:yes|:no] ...      (yes: this book must tease, no: it must not)
// Each book is spun twice in normal, turbo and super turbo (the second spin comes straight after the first, while he may still be busy).
const { chromium } = await import(process.env.PW || 'playwright');
let bad = 0;
for (const arg of process.argv.slice(2)) {
	const [book, want] = arg.split(':');
	for (const turbo of [0, 1, 2]) {
		const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
		const page = await browser.newPage({ viewport: { width: 800, height: 450 } });
		page.on('pageerror', (e) => { bad += 1; console.log('ERR', e.message.slice(0, 200)); });
		await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
		await page.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 });
		await page.waitForTimeout(1500);
		await page.locator('.intro').click({ force: true });
		await page.waitForSelector('.hud .bar');
		await page.waitForTimeout(5000);
		for (const go of [1, 2]) {
			await page.evaluate((turbo) => {
				const s = window.__dnl.stateShell; s.turbo = turbo; window.__dnl.stateBet.isTurbo = turbo > 0;
				window.__log = []; const t0 = performance.now(); clearInterval(window.__iv); let was = '';
				window.__iv = setInterval(() => { const now = `${s.zoom ? 'TEASE ' : ''}${s.characterClip}`; if (now !== was) { window.__log.push([Math.round(performance.now() - t0), now]); was = now; } }, 15);
			}, turbo);
			await page.locator('.spin').first().click();
			await page.waitForTimeout(go === 1 ? 7000 : 9500);
			const log = await page.evaluate(() => window.__log);
			const on = log.findIndex(([, now]) => now.startsWith('TEASE')); const off = on < 0 ? -1 : log.findIndex(([, now], i) => i > on && !now.startsWith('TEASE'));
			const ms = on < 0 ? 0 : (off < 0 ? NaN : log[off][0] - log[on][0]); const acts = on >= 0 && log.some(([, now]) => now.includes('tease'));
			const wrong = (want === 'no' && (on >= 0 || log.some(([, now]) => now.includes('tease') || now.includes('anticipate')))) || (want === 'yes' && (on < 0 || !acts || ms < 1100));
			if (wrong) bad += 1;
			console.log(wrong ? 'FAIL' : 'ok  ', `book ${book} speed ${turbo} spin ${go}: ${on < 0 ? 'no tease' : `tease ${ms} ms, he ${acts ? 'acts' : 'does NOT act'}`}  ${log.map(([t, n]) => `${t}:${n}`).join('  ')}`);
			if (go === 1 && (await page.locator('.start,.banner,.spin.is-stop').count())) break; // (it won the bonus)
		}
		await browser.close();
	}
}
console.log(bad ? `TEASE FAIL (${bad})` : 'TEASE PASS');
process.exit(bad ? 1 : 0);
