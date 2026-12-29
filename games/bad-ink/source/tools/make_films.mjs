// Bad Ink's two title-screen films are the game itself being played (free; no drawn stand-ins): a Cover-Up free spin where a
// needle lands and a colour is inked over, and a Max Ink spin with all five colours covered. Each is filmed off the running
// game in a headless browser, cut round the moment the meter changes, and put back to real speed (the recorder here runs slow).
//   cd apps/shell && DNL_GAME=bad-ink pnpm dev        (port 3001)
//   PW=<playwright index.mjs> CHROME=<chrome> node games/bad-ink/source/tools/make_films.mjs
import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const { chromium } = await import(process.env.PW); const { pickFeature } = await import(new URL('../../../../tools/lib.mjs', import.meta.url));
// feature, the round to play (a dev book), the meter reading that marks the moment, seconds kept before and after it
const FILMS = [
	['intro-1', 'Cover-Up', 7739, /^2 of 5/, 2.6, 3.4],
	['intro-2', 'Max Ink', 24304, /^5 of 5/, 2.4, 3.6],
];
const size = { width: 1200, height: 675 };
for (const [name, feature, book, mark, before, after] of FILMS) {
	const dir = `/tmp/bi_film_${name}`; fs.rmSync(dir, { recursive: true, force: true });
	const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'] });
	const c = await b.newContext({ viewport: size, recordVideo: { dir, size } });
	const p = await c.newPage(); const t0 = Date.now(); const now = () => (Date.now() - t0) / 1000;
	await p.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`); await p.waitForSelector('.title .tap.on, .intro:not(.title)', { timeout: 120000 }); await p.waitForTimeout(1500);
	await p.locator('.intro').click({ force: true }); await p.waitForSelector('.hud .bar'); await p.waitForTimeout(6000);
	await p.locator('.bonus-btn').click(); await p.waitForTimeout(1200); await pickFeature(p, feature); await p.waitForTimeout(700);
	await p.getByRole('button', { name: 'CONFIRM' }).click(); await p.waitForTimeout(800); await p.locator('.spin').first().click();
	p.evaluate(() => setInterval(() => document.querySelector('button.start')?.click(), 1500)).catch(() => 0);
	let at = 0; const until = Date.now() + 110000;
	while (!at && Date.now() < until) { const m = await p.evaluate(() => document.querySelector('.meter')?.getAttribute('aria-label') ?? '').catch(() => ''); if (mark.test(m)) at = now(); else await p.waitForTimeout(120); }
	await p.waitForTimeout((after + 2) * 1000); const end = now(); await c.close(); await b.close();
	if (!at) { console.log(name, 'the moment never came'); continue; }
	const video = dir + '/' + fs.readdirSync(dir).find((f) => f.endsWith('.webm'));
	const long = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video]).toString());
	const slow = long / end; // the film's seconds for one real second
	execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String((at - before) * slow), '-t', String((before + after) * slow), '-i', video, '-vf', `setpts=PTS/${slow.toFixed(4)},crop=960:600:60:0,scale=768:480:flags=lanczos,fps=24`, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', `games/bad-ink/assets/cards/${name}.mp4`]);
	console.log(name, `moment at ${at.toFixed(1)} s, film ${slow.toFixed(2)}x slow, ${Math.round(fs.statSync(`games/bad-ink/assets/cards/${name}.mp4`).size / 1024)} KB`);
}
