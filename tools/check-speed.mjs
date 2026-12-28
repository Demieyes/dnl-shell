// How smoothly a game runs on a slow machine, phone shape: at rest and through ordinary spins (ms a frame, lower is smoother).
// Compare with the games that passed review, measured on the same machine.  DNL_GAME=<id> pnpm dev (running); node tools/check-speed.mjs
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
const p = await b.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
await p.goto('http://localhost:3001/?rgs_url=local&sessionID=dev&book=0'); await p.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 90000 }); await p.waitForTimeout(2000); await p.mouse.click(195, 500); await p.waitForTimeout(9000);
const run = (ms) => p.evaluate((ms) => new Promise((done) => { const t0 = performance.now(); let n = 0; const f = (t) => { n++; t - t0 < ms ? requestAnimationFrame(f) : done((t - t0) / n); }; requestAnimationFrame(f); }), ms);
const rest = await run(6000); const spins = []; for (let i = 0; i < 3; i++) { await p.locator('.spin').first().click({ force: true }).catch(() => 0); spins.push(await run(3000)); await p.waitForTimeout(3500); }
console.log(`${process.env.DNL_GAME}: at rest ${rest.toFixed(0)} ms a frame, spinning ${(spins.reduce((a, c) => a + c, 0) / spins.length).toFixed(0)} ms a frame`); await b.close();
