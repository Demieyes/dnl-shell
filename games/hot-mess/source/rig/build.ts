// Hot Mess: every symbol rigged from its own layers (tools/layerize.py makes them from the flat picture, in code).
// The way Exoframe Labs showed for their Yokai Lantern scatter (Spinner on X, 24 Nov 2026), which is also how Trash
// Alley was made: split the picture into the parts that move on their own, keep the body still, pin the roots, let the
// loose ends follow, and give the face a blink. Their brief, kept here: say what moves, what does not and how far
// (every part below has its joint and its widest turn in degrees), give it beats (idle: breathe -> blink -> settle),
// and close the loop on the pose it started from.
//   copy this folder to <llm2d>/subjects/hot-mess, games/hot-mess/source/layers to subjects/hot-mess/layers, then
//   npx tsx subjects/hot-mess/build.ts [SYMBOL ...]
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { composite, readLayers } from '../../src/rigbuild/layers.ts';
import { symbolTemplate } from '../../templates/symbol.ts';
import { Clip, ease } from '../../src/author/clip.ts';

const HERE = import.meta.dirname;
const U = 512; // the layers' canvas
type Kind = 'feature' | 'attached';
/** how it moves, its joint (picture units: 0,0 top left), its widest turn in a win (degrees; at rest a quarter of it) */
type Part = [Kind, [number, number], number?];
type Acts = { idle: Clip; land: Clip; win: Clip; calm: Clip };
type Sym = {
	about: string;
	glow: [number, number, number];
	parts: Record<string, Part>;
	/** parts that flicker like a flame: [part, how strongly] */
	flicker?: [string, number][];
	act?: (c: Acts) => void;
};
const EYES: Record<string, Part> = { eye_l: ['feature', [0, 0]], eye_r: ['feature', [0, 0]] }; // their joints are found from the layers

export const SYMBOLS: Record<string, Sym> = {
	H1: { about: 'hot sauce bottle with a crown', glow: [232, 48, 26], parts: { crown: ['attached', [0.5, 0.245], 7], flame: ['feature', [0.5, 0.8]] }, flicker: [['flame', 1]] },
	H2: { about: 'sauced drumstick', glow: [255, 138, 42], parts: { bone: ['attached', [0.36, 0.7], 5] } },
	H3: {
		about: 'crawfish with raised claws',
		glow: [240, 67, 46],
		parts: { feeler_l: ['attached', [0.487, 0.29], 8], feeler_r: ['attached', [0.535, 0.285], 8], claw_l: ['attached', [0.215, 0.505], 9], claw_r: ['attached', [0.785, 0.505], 9], ...EYES },
	},
	H4: { about: 'corn with melting butter', glow: [255, 210, 58], parts: { leaf_l: ['attached', [0.44, 0.9], 4], leaf_r: ['attached', [0.56, 0.9], 4], butter: ['attached', [0.55, 0.33], 3] } },
	S: { about: 'boiling pot marked FS', glow: [255, 176, 42], parts: { fire: ['attached', [0.5, 0.42], 1.5], letter_f: ['feature', [0.3, 0.72]], letter_s: ['feature', [0.65, 0.72]] }, flicker: [['fire', 0.7]] },
	L1: { about: 'chili with a burning tail', glow: [240, 64, 42], parts: { flame: ['attached', [0.33, 0.72], 5], stem: ['attached', [0.62, 0.27], 4], ...EYES }, flicker: [['flame', 1]] },
	L2: { about: 'frozen pepper', glow: [79, 180, 255], parts: { stem: ['attached', [0.6, 0.25], 4], ...EYES } },
	L3: { about: 'green pepper with a bolt in his head', glow: [125, 220, 58], parts: { bolt: ['attached', [0.47, 0.31], 6], ...EYES } },
	L4: { about: 'ghost pepper sticking his tongue out', glow: [180, 85, 255], parts: { stem: ['attached', [0.5, 0.26], 4], tongue: ['attached', [0.42, 0.59], 8], ...EYES } },
	L5: { about: 'scorpion pepper', glow: [255, 154, 42], parts: { stem: ['attached', [0.52, 0.31], 4], ...EYES } },
};

type Loose = { tracks: Map<string, unknown>; sequences: { slot: string }[]; attachments: unknown[]; events: unknown[]; deforms: unknown[] };
const drop = (c: Clip, ...ids: string[]) => {
	const l = c as unknown as Loose;
	for (const id of ids) for (const k of [...l.tracks.keys()]) if (k === id || k.startsWith(`${id}:`)) l.tracks.delete(k);
};
const noShine = (c: Clip) => {
	const l = c as unknown as Loose;
	drop(c, 'slot:shine');
	for (let i = l.sequences.length - 1; i >= 0; i--) if (l.sequences[i].slot === 'shine') l.sequences.splice(i, 1);
};
/** Eyes shut and open again, with the closed-eye layer tools/layerize.py drew (lid_l over eye_l): half down on frame f,
 *  shut on f + 1, held `hold` frames, half up, gone. A blink is fast on purpose, so each is declared as a snap. */
const blink = (c: Clip, rig: any, lids: string[], at: number[], hold = 2) => {
	for (const lid of lids) {
		const slot = rig.slots.find((x: any) => x.name.endsWith(`_${lid}`)).name;
		drop(c, `bone:${lid}:scale`, `bone:${lid}:translate`, `slot:${slot}`);
		const b = c.bone(lid).scale(0, 1, 0.5, ease.stepped);
		const a = c.slot(slot).alpha(0, 0, ease.stepped);
		for (const f of at) {
			a.alpha(f, 1, ease.stepped).alpha(f + 3 + hold, 0, ease.stepped);
			b.scale(f, 1, 0.5, ease.stepped).scale(f + 1, 1, 1, ease.stepped).scale(f + 2 + hold, 1, 0.5, ease.stepped);
			const d = ((c.declares ??= {}).snaps ??= []);
			for (let k = -1; k <= 4 + hold; k++) d.push(`${lid}@${f + k}`);
		}
		a.alpha(c.frames, 0, ease.stepped);
		b.scale(c.frames, 1, 0.5, ease.stepped);
	}
};

const want = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SYMBOLS);
for (const id of want) {
	const s = SYMBOLS[id];
	const name = id.toLowerCase();
	const art = readLayers(join(HERE, 'layers', id));
	const at: Record<string, [number, number]> = {};
	const kinds: Record<string, Kind> = {};
	for (const l of art.layers) {
		if (l.name === 'body') continue;
		const given = s.parts[l.name];
		// an eye turns about its own middle; its closed-eye layer hangs from the eye's top edge and comes down like a lid
		if (l.name.startsWith('lid')) at[l.name] = [l.x + l.image.width / 2, l.y + 2];
		else if (l.name.startsWith('eye')) at[l.name] = [l.x + l.image.width / 2, l.y + l.image.height / 2];
		else if (given) at[l.name] = [given[1][0] * U, given[1][1] * U];
		else throw new Error(`${id}: the layer ${l.name} has no part in build.ts`);
		kinds[l.name] = given && !l.name.startsWith('eye') ? given[0] : 'feature';
	}
	const names = Object.keys(at);
	const W = 40; // a win's frames (1.33 s)
	const t = symbolTemplate(art, { name, glow: s.glow, winFrames: W, tree: { base: 'body', parents: Object.fromEntries(names.map((n) => [n, 'body'])), pivots: at, kinds } });
	const clip = (n: string) => t.clips.find((c) => c.name === n)!;
	const [idle, land, win] = [clip('idle'), clip('land'), clip('win')];
	const M = idle.frames;
	// Hot Mess plays its drawn sheet when a symbol wins big, so the shell's own squash and jump stay as they are: the rig
	// keeps the body still on a landing and the board alive at rest. `calm` is the face and the loose ends reacting to a small win.
	const calm = new Clip('calm', 24);
	// calm at rest: no light sweeping over flat art, no twinkles on every symbol of a full board
	for (const c of [idle, win]) noShine(c);
	for (let i = 0; i < 4; i++) drop(idle, `slot:spark${i}`, `bone:spark${i}`);
	drop(land, 'bone:main:scale');

	// every loose part: its own turn about its own joint, never further than its range (the template's swing is retired)
	const swingers = names.filter((n) => kinds[n] === 'attached');
	swingers.forEach((n, k) => {
		const a = (s.parts[n][2] ?? 4) * (at[n][0] < U / 2 ? 1 : -1);
		for (const c of [idle, land, win]) drop(c, `bone:${n}:rotate`);
		const rest = Math.sign(a) * Math.max(1.2, Math.abs(a) * 0.25);
		const p = (k * 8) % 21;
		idle.bone(n).rotate(0, 0).rotate(21 + p, rest).rotate(63 + p > M ? M : 63 + p, -rest).rotate(M, 0);
		land.bone(n).rotate(0, 0).rotate(Math.min(16, 4 + k), a * 0.5, ease.out).rotate(Math.min(16, 9 + k), -a * 0.22, ease.inOut).rotate(14, 0, ease.inOut).rotate(17, 0);
		win.bone(n).rotate(0, 0).rotate(3 + k, -a * 0.5, ease.inOut).rotate(8 + k, a, ease.inOut).rotate(15 + k, -a * 0.7, ease.inOut).rotate(22 + k, a * 0.4, ease.inOut).rotate(29 + k, -a * 0.2, ease.inOut).rotate(36, 0, ease.inOut).rotate(W, 0);
		calm.bone(n).rotate(0, 0).rotate(4 + (k % 3), a * 0.8, ease.out).rotate(10 + (k % 3), -a * 0.45, ease.inOut).rotate(16 + (k % 3), a * 0.18, ease.inOut).rotate(22, 0, ease.inOut).rotate(24, 0);
	});
	// flames: they stand on their foot and lick upward, never still
	for (const [n, k] of s.flicker ?? []) {
		for (const c of [idle, land, win]) drop(c, `bone:${n}:scale`);
		// a real flame never beats in time: uneven gaps, uneven heights, now and then a tall lick
		const GAPS = [5, 9, 4, 11, 6, 8, 3, 10, 7, 5, 12, 4];
		const TALL = [1, -0.35, 0.55, -0.6, 1.25, -0.2, 0.4, -0.75, 0.85, -0.3, 1.1, -0.5];
		const lick = (c: Clip, pace: number, by: number) => {
			const b = c.bone(n).scale(0, 1, 1);
			for (let f = Math.round(GAPS[0] * pace), i = 0; f < c.frames - 2; i++, f += Math.max(2, Math.round(GAPS[i % GAPS.length] * pace))) {
				const h = TALL[(i + n.length) % TALL.length];
				b.scale(f, 1 - by * 0.45 * h, 1 + by * h, h > 0 ? ease.out : ease.inOut);
			}
			b.scale(c.frames, 1, 1);
		};
		lick(idle, 1, 0.06 * k);
		lick(win, 0.55, 0.12 * k);
		lick(calm, 0.55, 0.1 * k);
	}
	// the closed-eye layers are hidden at rest
	const lids = art.layers.filter((l) => l.name.startsWith('lid')).map((l) => l.name);
	const eyes = art.layers.filter((l) => l.name.startsWith('eye')).map((l) => l.name);
	for (const lid of lids) (t.rig as any).slots.find((x: any) => x.name.endsWith(`_${lid}`)).color = [1, 1, 1, 0];
	// idle: breathe -> blink -> settle. land: eyes squeeze shut on the hit. win: wide eyes on the pop, then a slow, mean blink.
	blink(idle, t.rig, lids, [44]);
	blink(land, t.rig, lids, [1], 3);
	blink(win, t.rig, lids, [19], 4);
	blink(calm, t.rig, lids, [13], 2);
	for (const e of eyes) {
		drop(win, `bone:${e}:scale`, `bone:${e}:translate`);
		win.bone(e).scale(0, 1, 1).scale(3, 1, 1).scale(7, 1.14, 1.2, ease.out).scale(14, 1.06, 1.08, ease.inOut).scale(19, 1, 1, ease.inOut).scale(W, 1, 1);
		calm.bone(e).scale(0, 1, 1).scale(4, 1.12, 1.18, ease.out).scale(11, 1.04, 1.05, ease.inOut).scale(13, 1, 1, ease.inOut).scale(24, 1, 1);
	}
	// the other features (letters, a printed flame) answer a win with a small pop of their own, one after the other
	names.filter((n) => kinds[n] === 'feature' && !n.startsWith('eye') && !n.startsWith('lid') && !(s.flicker ?? []).some(([f]) => f === n)).forEach((n, k) => {
		calm.bone(n).scale(0, 1, 1).scale(4 + 3 * k, 1.1, 1.1, ease.out).scale(10 + 3 * k, 0.98, 0.98, ease.inOut).scale(15 + 3 * k, 1, 1, ease.inOut).scale(24, 1, 1);
		idle.bone(n).scale(0, 1, 1).scale(20 + 30 * k, 1, 1).scale(26 + 30 * k, 1.045, 1.045, ease.out).scale(34 + 30 * k, 1, 1, ease.inOut).scale(M, 1, 1);
	});
	s.act?.({ idle, land, win, calm });
	const clips = [...t.clips, calm];
	const out = join(HERE, id, 'rig');
	mkdirSync(out, { recursive: true });
	composite(art, (l) => !l.name.startsWith('lid')).write(join(out, 'source.png'));
	const { summary } = t.rig.write(out, clips);
	writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'symbol + hot mess acting', origin: t.rig.origin, roles: t.roles }, null, 1));
	console.log(`${id}: ${summary}; ${t.roles.map((r) => `${r.layer} ${r.role}`).join(', ')}`);
}
