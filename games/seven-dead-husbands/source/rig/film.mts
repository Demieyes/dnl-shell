// npx tsx subjects/widow/film.mts <outdir> "idle:7,win_small:2.4,..." w h scale x y
import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { openHarness, bundlePage } from '../../tools/render/harness.ts';
const [out, list, ...n] = process.argv.slice(2); const [w, h, s, x, y] = n.map(Number); mkdirSync(out, { recursive: true });
const H = await openHarness({ '/own': join(import.meta.dirname, 'out/rig') }); await H.page.addScriptTag({ content: await bundlePage('subjects/widow/film_page.ts') });
await H.page.evaluate(([w, h, s, x, y]) => (window as any).W.start('/own/widow.l2db', '/own/widow.atlas', w, h, s, x, y), [w, h, s, x, y]);
let k = 0; for (const part of list.split(',')) { const [name, sec] = part.split(':'); await H.page.evaluate(([a, l]) => (window as any).W.play(a, l, 0.25), [name, name === 'idle'] as const);
	for (let left = Math.round(+sec * 60); left > 0; left -= 30) for (const f of await H.page.evaluate((m) => (window as any).W.frames(m, 1 / 60), Math.min(30, left))) writeFileSync(join(out, `${String(k++).padStart(5, '0')}.png`), Buffer.from(f, 'base64')); }
console.log(k, 'frames'); await H.close();
