// Where a spin's stalls come from: plays one book in real time and reports the longest script stalls, the busiest functions and how evenly
// the character's picture moves.   DNL_GAME=<id> pnpm dev (running); [TURBO=1|2] node tools/profile-spin.mjs "<feature name>"|base <book> <seconds>
import { chromium } from '../node_modules/playwright/index.mjs';
const [mode, book, secs] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--mute-audio', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGE ERROR', e.message));
await p.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book}`);
await p.waitForSelector('.title .tap.on', { timeout: 120000 }); await p.waitForTimeout(1500);
await p.locator('.intro').click({ force: true }); await p.waitForSelector('.hud .bar'); await p.waitForTimeout(12000);
await p.evaluate(([mode, turbo]) => { const d = window.__dnl; if (mode !== 'base') d.arm(mode); d.setTurbo(turbo); }, [mode, Number(process.env.TURBO ?? 0)]);
await p.waitForTimeout(500);
const cdp = await p.context().newCDPSession(p); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
await p.evaluate(() => { const L = (window.__log = { long: [], clip: [], t0: performance.now() }); new PerformanceObserver((l) => l.getEntries().forEach((e) => L.long.push([Math.round(e.startTime - L.t0), Math.round(e.duration)]))).observe({ entryTypes: ['longtask'] }); let was; let film; const f = () => { const c = window.__dnl.stateShell.characterClip; const s = window.__dnl.stateShell.spraying; if (c + s !== was) L.clip.push([Math.round(performance.now() - L.t0), c, s ? 'water' : '']); was = c + s; const n = window.__dnl.characterFilm?.name?.(); if (n !== film) (L.film ??= []).push([Math.round(performance.now() - L.t0), n]); film = n; requestAnimationFrame(f); }; f(); });
await cdp.send('Profiler.start'); await p.keyboard.press('Space'); await p.waitForTimeout(Number(secs) * 1000);
const { profile } = await cdp.send('Profiler.stop'); const own = new Map(); const by = new Map(profile.nodes.map((n) => [n.id, n]));
profile.samples.forEach((id, i) => { const n = by.get(id).callFrame; const k = `${n.functionName || '(anon)'} ${n.url.split('/').pop().split('?')[0]}:${n.lineNumber + 1}`; own.set(k, (own.get(k) ?? 0) + (profile.timeDeltas[i] ?? 0) / 1000); });
const log = await p.evaluate(() => window.__log); console.log('clips', JSON.stringify(log.clip)); if (log.film) console.log('films', JSON.stringify(log.film)); console.log('stalls over 50 ms', log.long.length, JSON.stringify(log.long.filter((l) => l[1] > 80)));
console.log([...own].sort((a, c) => c[1] - a[1]).slice(0, 16).map(([k, v]) => `${v.toFixed(0)} ms  ${k}`).join('\n')); await b.close();
