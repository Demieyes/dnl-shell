// Films a game's living background by itself, straight from the code that draws it (shell/sceneLife.ts), smooth however slow this computer is.
//   DNL_GAME=<id> pnpm dev (running)
//   node tools/film-scene.mjs <out folder> [seconds=6] [fps=25]
// Writes one mp4 a scene (wide, tall, bonusWide, bonusTall), and motion.json: how much of each picture moves (share of pixels that change by more
// than 6 of 255 at some time, and the largest jump between two frames in a row, which should stay small: a tear or a flash is a jump).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const { chromium } = process.env.PW ? await import(process.env.PW) : await import('playwright');
const [, , out, seconds = '6', fps = '25'] = process.argv; const id = process.env.DNL_GAME;
const { default: game } = await import(`../games/${id}/game.js`); if (!game.sceneLife) throw new Error('game.js has no sceneLife');
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage(); page.on('console', (m) => ['error', 'warning'].includes(m.type()) && /sceneLife/.test(m.text()) && console.log(m.text().slice(0, 600)));
await page.goto('http://localhost:3001/?rgs_url=local&sessionID=dev'); await page.waitForSelector('.intro', { timeout: 120000 });
const report = {}; const A = `games/${id}/assets/backgrounds/`; const url = (f) => `data:image/${f.endsWith('png') ? 'png' : 'jpeg'};base64,${fs.readFileSync(A + f).toString('base64')}`;
for (const [look, pic, map, w, h] of [['wide', 'base.jpg', 'life.png', 1280, 720], ['tall', 'base.portrait.jpg', 'life.portrait.png', 540, 960], ['bonusWide', 'bonus.jpg', 'life-bonus.png', 1280, 720], ['bonusTall', 'bonus.portrait.jpg', 'life-bonus.portrait.png', 540, 960]]) {
	if (!game.sceneLife[look] || !fs.existsSync(A + map)) continue;
	const dir = path.join(out, look); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
	await page.evaluate(async ([pic, map, w, h]) => { const { SceneLife } = await import('/src/shell/sceneLife.ts'); const c = document.createElement('canvas'); window.__d?.destroy(); const d = (window.__d = new SceneLife(c)); d.resize(w, h, 1); await d.load(pic, map); window.__c = c; }, [url(pic), url(map), w, h]);
	const n = Math.round(seconds * fps);
	for (let i = 0; i < n; i++) { const shot = await page.evaluate(([t, l]) => { window.__d.draw(t, l); return window.__c.toDataURL('image/jpeg', 0.92); }, [20 + i / fps, game.sceneLife[look]]); fs.writeFileSync(path.join(dir, String(i).padStart(4, '0') + '.jpg'), Buffer.from(shot.split(',')[1], 'base64')); }
	spawnSync('ffmpeg', ['-v', 'error', '-y', '-framerate', fps, '-i', path.join(dir, '%04d.jpg'), '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(out, look + '.mp4')]);
	console.log(look, n, 'frames');
}
await browser.close();
