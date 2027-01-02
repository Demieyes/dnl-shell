// npx tsx subjects/film.mts <rig dir> <name> <out> "idle:7,win:2.4" w h scale x y
import { build } from 'esbuild'; import { createServer } from 'node:http'; import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
import { chromium } from '/home/claude/demieyes/dnl-shell/node_modules/playwright/index.mjs';
const [dir, name, out, list, ...n] = process.argv.slice(2), [w, h, s, x, y] = n.map(Number); mkdirSync(out, { recursive: true });
const js = (await build({ entryPoints: [join(import.meta.dirname, 'dad/film_page.ts')], bundle: true, write: false, format: 'iife', target: 'es2022' })).outputFiles[0].text;
const srv = createServer((q, r) => { const u = q.url!; if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end('<body></body>'); } if (u === '/p.js') { r.setHeader('content-type', 'text/javascript'); return r.end(js); } try { r.end(readFileSync(join(dir, u.split('?')[0]))); } catch { r.statusCode = 404; r.end(); } }).listen(0); const port = (srv.address() as any).port;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', (e: any) => console.log('ERR', e.message)); p.on('console', (m: any) => m.type() === 'error' && console.log(m.text()));
await p.goto(`http://127.0.0.1:${port}/`); await p.addScriptTag({ url: '/p.js' }); await p.evaluate((a) => (window as any).W.start(`/${a[0]}.l2db`, `/${a[0]}.atlas`, a[1], a[2], a[3], a[4], a[5]), [name, w, h, s, x, y] as const);
let k = 0; for (const part of list.split(',')) { const [c, sec] = part.split(':'); await p.evaluate((a) => (window as any).W.play(a[0], a[1], 0.15), [c, c === 'idle'] as const);
	for (let left = Math.round(+sec * 60); left > 0; left -= 20) for (const f of await p.evaluate((m) => (window as any).W.frames(m, 1 / 60), Math.min(20, left))) writeFileSync(join(out, `${String(k++).padStart(5, '0')}.png`), Buffer.from(f as string, 'base64')); }
console.log(k, 'pictures'); await b.close(); srv.close();
