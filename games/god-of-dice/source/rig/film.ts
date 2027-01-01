// every symbol's rest, landing and small win as one film: npx tsx subjects/god-of-dice/film.ts <folder> [cell]
import { readFileSync, mkdirSync } from 'node:fs'; import { join } from 'node:path';
import { readSkeleton } from '../../runtime/format/load.ts'; import { poseAt } from '../../src/review/describe.ts'; import { render } from '../../src/see/soft.ts'; import { bindPages } from '../../src/critic/render.ts'; import { paste, canvas } from '../../src/see/draw.ts';
const [dir, c0] = process.argv.slice(2), c = +(c0 ?? 240), ids = ['H1','H2','H3','H4','S','L1','L2','L3','L4','L5']; mkdirSync(dir, { recursive: true });
const R = ids.map((id) => { const b = join(import.meta.dirname, id, 'rig', id.toLowerCase()); const d = readSkeleton(JSON.parse(readFileSync(b + '.l2d', 'utf8'))); return { d, p: bindPages(d, b + '.atlas').pages }; });
const V = { width: c, height: c, scale: c / 560, ox: c / 2, oy: c * 0.94, background: [24, 32, 74, 255] as [number, number, number, number] };
const order: [string, number][] = [['land', 17], ['idle', 84], ['calm', 24], ['idle', 84]]; let n = 0;
for (const [clip, len] of order) for (let f = 0; f < len; f++) { const img = canvas(c * 5, c * 2, [24, 32, 74, 255]); R.forEach((r, k) => paste(img, render(poseAt(r.d, r.d.animations.find((a) => a.name === clip)!, f), r.p, V), (k % 5) * c, Math.floor(k / 5) * c)); img.write(join(dir, String(n++).padStart(4, '0') + '.png')); }
