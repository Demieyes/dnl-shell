// Dumpster Fire: builds all eleven symbol rigs. Nine from the symbol template as it reads their layers, each
// with its own glow colour and the shared win body (shared.ts); the scatter and the multiplier with their own
// clips (specials.ts).
//   npx tsx subjects/dumpster-fire/build.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { composite, readLayers } from '../../src/rigbuild/layers.ts';
import { symbolTemplate } from '../../templates/symbol.ts';
import { noShine, winBody } from './shared.ts';

const HERE = import.meta.dirname;
const GLOW: Record<string, [number, number, number]> = {
	pizza: [255, 190, 70], fish: [190, 230, 255], donut: [255, 130, 200], bin: [255, 215, 80],
	cap_A: [90, 165, 255], cap_K: [255, 95, 85], cap_Q: [195, 115, 255], cap_J: [110, 235, 125], cap_10: [255, 165, 60],
};
for (const [name, glow] of Object.entries(GLOW)) {
	const src = join(HERE, 'layers', name);
	const art = readLayers(src);
	const t = symbolTemplate(art, { name, glow });
	const parts = art.layers.filter((l) => !l.hidden);
	const H = Math.max(...parts.map((l) => l.y + l.image.height)) - Math.min(...parts.map((l) => l.y));
	winBody(t.clips.find((c) => c.name === 'win')!, H * 0.8, name.startsWith('cap') ? 5 : 4);
	noShine(t.clips.find((c) => c.name === 'idle')!);
	const out = join(HERE, name, 'rig');
	mkdirSync(out, { recursive: true });
	composite(art).write(join(out, 'source.png'));
	const { summary } = t.rig.write(out, t.clips);
	writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'symbol+shared win', source: src, origin: t.rig.origin, roles: t.roles }, null, 1));
	console.log(`${name}: ${summary}`);
}
await import('./specials.ts');
