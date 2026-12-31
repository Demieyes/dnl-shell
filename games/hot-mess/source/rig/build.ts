// Hot Mess: every symbol rigged from its own layers (tools/layerize.py makes them from the flat picture, in code).
// The way Exoframe Labs showed for their Yokai Lantern scatter (Spinner on X, 24 Nov 2026), which is also how Trash
// Alley was made: split the picture into the parts that move on their own, keep the body still, pin the roots, let the
// loose ends follow, and give the face a blink. Their brief, kept here: say what moves, what does not and how far
// (every part below has its joint and its widest turn in degrees), give it beats (idle: breathe -> blink -> settle),
// and close the loop on the pose it started from.
// Seven rounds of blind readers (30 Dec 2026) shaped the rest. What held up, and is all that is used here:
//   - a loose end that stands free of the body (a stalk, a crown, flames, two feelers) is cut THROUGH ITS OWN MATERIAL along
//     a row and leans or stretches from exactly that row, which never moves; so does a run of sauce or butter from its neck;
//   - a blink goes through a drawn half-closed eye, never a squashed one; the eyes do nothing else (a glance left a second
//     outline behind, a widening was not seen at this size);
//   - the body breathes; a rigid thing (a drumstick) rocks as a whole.
// What did not, on flat art split in code: anything that lies against the body (claws beside a head, husk leaves round a
// cob, a bone in the meat) or turns on a joint inside it. Those stay still. Nothing glows or swells at rest.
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
/** how it moves, where it is pinned (picture units: 0,0 top left), its widest lean or turn in degrees (a small win; at rest
 *  half of that).
 *  'lean': cut along the row below it (tools/layerize.py clip, the same number): it leans from that row (a shear, not a
 *  turn: a turn opened nicks at the cut). 'stand': cut the same way, it only stretches and flickers (flames). 'hang': cut
 *  along the row above it, it only stretches down (a run of sauce). 'attached': a decal that turns about a joint (a tongue). */
type Part = [Kind | 'lean' | 'stand' | 'hang', [number, number], number?];
type Acts = { idle: Clip; land: Clip; calm: Clip };
type Sym = {
	about: string;
	glow: [number, number, number];
	parts: Record<string, Part>;
	/** parts that flicker like a flame, standing on their row: [part, how strongly, 'down' when it may only dip (a flame
	 *  printed on a label has no room above it) or 'up' when it may only rise, and not lean (a flame right beside a face: when
	 *  it sank or leaned away, the dark between them came apart)] */
	flicker?: [string, number, ('down' | 'up')?][];
	/** this symbol's own acting, on top of what every symbol gets */
	act?: (c: Acts) => void;
};
const M = 84; // the rest loop's frames (2.8 s)
const C = 24; // a small win's reaction (0.8 s)

export const SYMBOLS: Record<string, Sym> = {
	H1: {
		about: 'hot sauce bottle with a crown',
		glow: [232, 48, 26],
		parts: { crown: ['lean', [0.5, 0.25], 11], flame: ['feature', [0.5, 0.83]] },
		flicker: [['flame', 1.3, 'down']],
		// the crown also stretches up from its foot once in a loop, as if the bottle were under pressure
		act: ({ idle, land, calm }) => {
			idle.bone('crown').scale(0, 1, 1).scale(30, 1, 1).scale(35, 1, 1.14, ease.out).scale(41, 1, 0.98, ease.in).scale(45, 1, 1.04, ease.out).scale(49, 1, 1, ease.inOut).scale(M, 1, 1);
			land.bone('crown').scale(0, 1, 1).scale(2, 1, 0.9, ease.out).scale(6, 1, 1.1, ease.out).scale(11, 1, 1, ease.inOut).scale(17, 1, 1);
			calm.bone('crown').scale(0, 1, 1).scale(4, 1, 1.18, ease.out).scale(9, 1, 0.97, ease.in).scale(13, 1, 1.05, ease.out).scale(18, 1, 1, ease.inOut).scale(C, 1, 1);
		},
	},
	H2: {
		about: 'sauced drumstick',
		glow: [255, 138, 42],
		parts: { drip: ['hang', [0.72, 0.345]] },
		// the drop of sauce runs further down from its neck and eases back; the drumstick itself rocks on its bone end
		act: ({ idle, land, calm }) => {
			idle.bone('drip').scale(0, 1, 1).scale(14, 1, 1).scale(40, 1, 1.12, ease.inOut).scale(62, 1, 1.04, ease.inOut).scale(M, 1, 1, ease.inOut);
			land.bone('drip').scale(0, 1, 1).scale(5, 1, 1.2, ease.out).scale(10, 1, 1.03, ease.inOut).scale(14, 1, 1, ease.inOut).scale(17, 1, 1);
			calm.bone('drip').scale(0, 1, 1).scale(6, 1, 1.28, ease.out).scale(11, 1, 1.04, ease.inOut).scale(16, 1, 1.1, ease.inOut).scale(22, 1, 1, ease.inOut).scale(C, 1, 1);
			const drop_ = (c: Clip) => { const l = c as unknown as Loose; for (const k of [...l.tracks.keys()]) if (k.startsWith('bone:root:rotate')) l.tracks.delete(k); };
			drop_(idle);
			idle.bone('root').rotate(0, 0).rotate(22, 2.4, ease.inOut).rotate(52, -2.1, ease.inOut).rotate(70, 0.6, ease.inOut).rotate(M, 0, ease.inOut);
			land.bone('root').rotate(0, 0).rotate(3, 3, ease.out).rotate(7, -1.8, ease.inOut).rotate(11, 0.7, ease.inOut).rotate(15, 0, ease.inOut).rotate(17, 0);
			calm.bone('root').rotate(0, 0).rotate(4, 4, ease.out).rotate(9, -2.6, ease.inOut).rotate(14, 1.2, ease.inOut).rotate(19, -0.4, ease.inOut).rotate(23, 0, ease.inOut).rotate(C, 0);
		},
	},
	H3: { about: 'crawfish with raised claws', glow: [240, 67, 46], parts: { feelers: ['lean', [0.5, 0.235], 11] } },
	H4: {
		about: 'corn with melting butter',
		glow: [255, 210, 58],
		parts: { drip: ['hang', [0.565, 0.335]] },
		// the run of butter goes a little further down the cob and eases back
		act: ({ idle, land, calm }) => {
			idle.bone('drip').scale(0, 1, 1).scale(18, 1, 1.02, ease.inOut).scale(46, 1, 1.1, ease.inOut).scale(66, 1, 1.03, ease.inOut).scale(M, 1, 1, ease.inOut);
			land.bone('drip').scale(0, 1, 1).scale(4, 1, 1.16, ease.out).scale(9, 1, 1.03, ease.inOut).scale(15, 1, 1, ease.inOut).scale(17, 1, 1);
			calm.bone('drip').scale(0, 1, 1).scale(5, 1, 1.22, ease.out).scale(10, 1, 1.03, ease.inOut).scale(15, 1, 1.09, ease.inOut).scale(21, 1, 1, ease.inOut).scale(C, 1, 1);
		},
	},
	S: { about: 'boiling pot marked FS', glow: [255, 176, 42], parts: { fire: ['stand', [0.5, 0.3072]], letter_f: ['feature', [0.3, 0.72]], letter_s: ['feature', [0.65, 0.72]] }, flicker: [['fire', 1.5]] },
	L1: { about: 'chili with a burning tail', glow: [240, 64, 42], parts: { flame: ['stand', [0.26, 0.655]], stem: ['lean', [0.7, 0.16], 12] }, flicker: [['flame', 0.8, 'up']] },
	L2: { about: 'frozen pepper', glow: [79, 180, 255], parts: { stem: ['lean', [0.585, 0.165], 12] } },
	L3: { about: 'green pepper with a bolt in his head', glow: [125, 220, 58], parts: { bolt: ['lean', [0.49, 0.235], 10] } },
	L4: { about: 'ghost pepper sticking his tongue out', glow: [180, 85, 255], parts: { stem: ['lean', [0.585, 0.14], 12] } },
	L5: { about: 'scorpion pepper', glow: [255, 154, 42], parts: { stem: ['lean', [0.545, 0.205], 12] } },
};

/** what its loose parts do at rest, in words (for the briefs) */
const LOOSE: Record<string, string> = {
	H1: 'the crown leans from side to side on the cap and stretches up once, and the flame printed on the label flickers',
	H2: 'the whole drumstick rocks gently and the drop of sauce runs a little further down and eases back',
	H3: 'his two feelers sway',
	H4: 'the run of butter down the cob stretches a little further and eases back',
	S: 'the flames over the pot flicker and the letters F and S pulse in turn',
	L1: 'the flame at his tail flickers and his stalk sways',
	L2: 'his stalk sways',
	L3: 'the lightning bolt in his head rocks',
	L4: 'his stalk sways',
	L5: 'his stalk sways',
};

/** what a player should see of it just after it lands, and again (a little bigger) in a small win. The game itself squashes a
 *  landing and jumps a winner, so in these two clips the body stays as it is and only the loose parts act. */
const JOLT: Record<string, string> = {
	H1: 'the crown is knocked to one side, stretches up and wobbles back upright',
	H2: 'the drumstick rocks and the drop of sauce runs further down and eases back',
	H3: 'his two feelers are flung to one side and spring back',
	H4: 'the run of butter stretches down the cob and eases back',
	S: 'the flames flare and the letters F and S pop one after the other',
	L1: 'his stalk whips aside and the flame at his tail flares',
	L2: 'his stalk whips aside and settles',
	L3: 'the lightning bolt in his head rocks and settles',
	L4: 'his stalk whips aside and settles',
	L5: 'his stalk whips aside and settles',
};

type Loose = { tracks: Map<string, unknown>; sequences: { slot: string }[] };
const drop = (c: Clip, ...ids: string[]) => {
	const l = c as unknown as Loose;
	for (const id of ids) for (const k of [...l.tracks.keys()]) if (k === id || k.startsWith(`${id}:`)) l.tracks.delete(k);
};
const noShine = (c: Clip) => {
	const l = c as unknown as Loose;
	drop(c, 'slot:shine');
	for (let i = l.sequences.length - 1; i >= 0; i--) if (l.sequences[i].slot === 'shine') l.sequences.splice(i, 1);
};
const slotOf = (rig: any, layer: string): string => rig.slots.find((x: any) => x.name.endsWith(`_${layer}`)).name;
/** One eye's acting in a clip. It widens (`wide`: [frame, how much, frames held]), glances sideways (`look`: [frame, pixels,
 *  frames held]) and blinks (`blinks`: frames). A blink is drawn, not squashed: two frames of the half-closed eye
 *  (half_l), three of the closed one (lid_l), two of the half-closed again. Fast on purpose: declared as snaps. */
const eyeActs = (c: Clip, rig: any, eye: string, o: { wide?: [number, number, number][]; look?: [number, number, number][]; blinks?: number[] }) => {
	const [half, lid] = [slotOf(rig, eye.replace('eye', 'half')), slotOf(rig, eye.replace('eye', 'lid'))];
	for (const n of [eye, eye.replace('eye', 'half'), eye.replace('eye', 'lid')]) drop(c, `bone:${n}:scale`, `bone:${n}:translate`, `bone:${n}:rotate`);
	drop(c, `slot:${half}`, `slot:${lid}`);
	const b = c.bone(eye);
	if (o.wide?.length) {
		b.scale(0, 1, 1);
		for (const [f, by, hold] of o.wide) b.scale(f, 1, 1).scale(f + 3, 1 + by * 0.8, 1 + by, ease.out).scale(f + 3 + hold, 1 + by * 0.6, 1 + by * 0.75, ease.inOut).scale(f + 8 + hold, 1, 1, ease.inOut);
		b.scale(c.frames, 1, 1);
	}
	if (o.look?.length) {
		b.move(0, 0, 0);
		for (const [f, px, hold] of o.look) b.move(f, 0, 0).move(f + 3, px, 0, ease.out).move(f + 3 + hold, px, 0).move(f + 7 + hold, 0, 0, ease.inOut);
		b.move(c.frames, 0, 0);
	}
	const [ha, la] = [c.slot(half).alpha(0, 0, ease.stepped), c.slot(lid).alpha(0, 0, ease.stepped)];
	const snaps = ((c.declares ??= {}).snaps ??= []);
	for (const f of o.blinks ?? []) {
		ha.alpha(f, 1, ease.stepped).alpha(f + 2, 0, ease.stepped).alpha(f + 5, 1, ease.stepped).alpha(f + 7, 0, ease.stepped);
		la.alpha(f + 2, 1, ease.stepped).alpha(f + 5, 0, ease.stepped);
		for (let k = -1; k <= 8; k++) for (const n of [eye, eye.replace('eye', 'half'), eye.replace('eye', 'lid')]) snaps.push(`${n}@${f + k}`);
	}
	ha.alpha(c.frames, 0, ease.stepped);
	la.alpha(c.frames, 0, ease.stepped);
};

const want = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SYMBOLS);
for (const id of want) {
	const s = SYMBOLS[id];
	const name = id.toLowerCase();
	const art = readLayers(join(HERE, 'layers', id));
	const at: Record<string, [number, number]> = {};
	const kinds: Record<string, Kind> = {};
	const face = (n: string) => /^(eye|half|lid)_/.test(n);
	for (const l of art.layers) {
		if (l.name === 'body') continue;
		const given = s.parts[l.name];
		if (face(l.name)) {
			// an eye acts about its own middle; its half-closed and closed layers sit exactly over it
			const eye = art.layers.find((x) => x.name === l.name.replace(/^(half|lid)/, 'eye'))!;
			at[l.name] = [eye.x + eye.image.width / 2, eye.y + eye.image.height / 2];
			kinds[l.name] = 'feature';
		} else if (given) {
			// a part cut along a row is pinned on the very edge of that cut: under its last row of pixels ('lean', 'stand'),
			// over its first ('hang'); tools/layerize.py reads the same number the same way
			const row = Math.round(given[1][1] * (U - 1));
			const y = given[0] === 'lean' || given[0] === 'stand' ? row + 1 : given[0] === 'hang' ? row : given[1][1] * U;
			at[l.name] = [given[1][0] * U, y];
			kinds[l.name] = given[0] === 'attached' ? 'attached' : 'feature';
		} else throw new Error(`${id}: the layer ${l.name} has no part in build.ts`);
	}
	const names = Object.keys(at);
	const t = symbolTemplate(art, { name, glow: s.glow, tree: { base: 'body', parents: Object.fromEntries(names.map((n) => [n, 'body'])), pivots: at, kinds } });
	const clip = (n: string) => t.clips.find((c) => c.name === n)!;
	const [idle, land] = [clip('idle'), clip('land')];
	// `calm`: the face and the loose ends reacting to a small win. Hot Mess plays its drawn sheet when a symbol wins big, and
	// the shell squashes a landing and jumps a winner itself, so the rig never pops the symbol's size.
	const calm = new Clip('calm', C);
	// At rest: no glow breathing round every symbol, no light sweep, no twinkles (blind readers: "a mechanical outline pulse").
	noShine(idle);
	for (let i = 0; i < 4; i++) drop(idle, `slot:spark${i}`, `bone:spark${i}`);
	drop(idle, 'bone:main:scale', 'slot:glow');
	drop(land, 'bone:main:scale');
	// the body is not frozen: it breathes from its foot and leans a hair, on its own slow time, apart from the parts and the blink
	idle.bone('root').scale(0, 1, 1).scale(26, 0.988, 1.018, ease.inOut).scale(58, 1.006, 0.993, ease.inOut).scale(M, 1, 1, ease.inOut);
	idle.bone('root').rotate(0, 0).rotate(34, 0.9, ease.inOut).rotate(70, -0.8, ease.inOut).rotate(M, 0, ease.inOut);

	// every loose part: its own turn about its own joint, never further than its range, each out of step with the others
	const swingers = names.filter((n) => s.parts[n]?.[0] === 'attached' || s.parts[n]?.[0] === 'lean');
	const eyes = art.layers.filter((l) => l.name.startsWith('eye')).map((l) => l.name);
	swingers.forEach((n, k) => {
		const a = (s.parts[n][2] ?? 6) * (at[n][0] < U / 2 ? 1 : -1);
		const how = s.parts[n][0];
		for (const c of [idle, land]) drop(c, `bone:${n}:rotate`, `bone:${n}:shear`);
		// a turn about its joint, or for a pinned end a lean from its cut row
		const turn = (c: Clip) => {
			const b = c.bone(n);
			return (f: number, v: number, e: unknown = ease.inOut) => (how === 'lean' ? b.shear(f, 0, v, e as never) : b.rotate(f, v, e as never));
		};
		// at rest: a slow sway to both sides, each part with its own mix of one, two and three swings to the loop, so no two
		// parts peak together (a character's loose end sways wider: at half its range blind readers did not see it move); every term is nought on the first and last frame, so the loop closes on the rest pose
		// (a character's loose end swings twice to the body's one breath, wide: in time with the breath it was not seen to move)
		const MIX = eyes.length ? [0.45, 0.75, 0.2] : [0.8, 0.3, 0];
		const sway = (f: number) => a * (eyes.length ? 0.95 : 0.5) * (MIX[0] * Math.sin((2 * Math.PI * f) / M) + MIX[1] * Math.sin((4 * Math.PI * f) / M) + MIX[2] * Math.sin((6 * Math.PI * f) / M));
		const r = turn(idle);
		for (let f = 0; f <= M; f += 6) r(f, f === M ? 0 : sway(f), ease.linear);
		// on landing: knocked over at once (the hit is its wind-up), back past rest, settle; one part two frames after the other
		const d = 2 * k;
		const l = turn(land);
		const [l1, l2, l3, l4] = d ? [4, 7, 10, 13] : [2, 6, 10, 15]; // the second part starts later and must still be at rest in time
		l(0, 0); l(l1, a * 0.8, ease.out); l(l2, -a * 0.4); l(l3, a * 0.15); l(l4, 0); l(17, 0);
		// in a small win: a small wind-up the other way, the flick, back past rest twice, settle; three frames apart
		const q = 3 * k;
		const cm = turn(calm);
		cm(0, 0); cm(2 + q, -a * 0.15, ease.out); cm(6 + q, a, ease.out); cm(10 + q, -a * 0.5); cm(14 + q, a * 0.22); cm(Math.min(20, 18 + q), -a * 0.08); cm(Math.min(23, 21 + q), 0); cm(C, 0);
	});
	// flames: they stand on their foot and only stretch and lean from it, never in time: uneven gaps, uneven heights, now and
	// then a tall lick. Their foot never moves, so nothing shows where they were cut.
	for (const [n, k, only] of s.flicker ?? []) {
		for (const c of [idle, land]) drop(c, `bone:${n}:scale`, `bone:${n}:shear`);
		const GAPS = [6, 9, 4, 11, 6, 8, 3, 10, 7, 5, 12, 4];
		const TALL = [0.6, -0.35, 0.55, -0.6, 1.25, -0.2, 0.4, -0.75, 0.85, -0.3, 1.1, -0.5];
		const LEAN = [1, -0.6, 0.3, -1, 0.5, 0.9, -0.4, 0.2, -0.9, 0.6, -0.2, 0.8];
		const lick = (c: Clip, pace: number, by: number) => {
			const b = c.bone(n).scale(0, 1, 1);
			const sh = c.bone(n).shear(0, 0, 0);
			for (let f = Math.round(GAPS[0] * pace), i = 0; f <= c.frames - 3; i++, f += Math.max(2, Math.round(GAPS[(i + 1) % GAPS.length] * pace))) {
				const calmer = f > c.frames - 12 * pace ? 0.5 : 1; // it eases toward the clip's end, where the next clip takes over
				const raw = TALL[(i + n.length) % TALL.length] * calmer;
				const h = only === 'down' ? -Math.abs(raw) * 0.8 : only === 'up' ? Math.abs(raw) : raw;
				b.scale(f, 1, 1 + by * h, h > 0 ? ease.out : ease.inOut);
				sh.shear(f, 0, only === 'up' ? 0 : LEAN[(i + 2 * n.length) % LEAN.length] * by * 38 * calmer, ease.inOut);
			}
			b.scale(c.frames, 1, 1);
			sh.shear(c.frames, 0, 0);
		};
		lick(idle, 1, 0.075 * k);
		lick(land, 0.5, 0.1 * k);
		lick(calm, 0.55, 0.12 * k);
	}
	// faces: the half-closed and closed eye layers are hidden at rest. Idle: he blinks once. On a landing and in a small win
	// the face is left alone: thirty symbols shutting their eyes at once read as a glitch, a blink straight after a flare read
	// as a flinch, a widening of the eyes was not seen at all at this size, and a glance left a second outline behind.
	for (const e of eyes) for (const n of [e.replace('eye', 'half'), e.replace('eye', 'lid')]) (t.rig as any).slots.find((x: any) => x.name === slotOf(t.rig, n)).color = [1, 1, 1, 0];
	for (const e of eyes) {
		eyeActs(idle, t.rig, e, { blinks: [44] });
		eyeActs(land, t.rig, e, {});
		eyeActs(calm, t.rig, e, {});
	}
	// the letters on the pot pulse in turn at rest and pop one after the other in a small win
	names.filter((n) => n.startsWith('letter')).forEach((n, k) => {
		calm.bone(n).scale(0, 1, 1).scale(4 + 4 * k, 1.12, 1.12, ease.out).scale(10 + 4 * k, 0.99, 0.99, ease.inOut).scale(15 + 4 * k, 1, 1, ease.inOut).scale(C, 1, 1);
		land.bone(n).scale(0, 1, 1).scale(3 + 2 * k, 1.06, 1.06, ease.out).scale(9 + 2 * k, 1, 1, ease.inOut).scale(17, 1, 1);
		idle.bone(n).scale(0, 1, 1).scale(16 + 32 * k, 1, 1).scale(23 + 32 * k, 1.07, 1.07, ease.out).scale(33 + 32 * k, 1, 1, ease.inOut).scale(M, 1, 1);
	});
	s.act?.({ idle, land, calm });
	// what each clip is for, in one sentence, written before anyone reads it blind (the describe-back is judged against this)
	const hasFace = eyes.length > 0;
	const faceActs = hasFace ? ', he blinks once' : '';
	const briefs: [Clip, 'idle' | 'land' | 'other', string][] = [
		[idle, 'idle', `A ${s.about} resting on the reels: ${LOOSE[id]}${faceActs}, while the body only breathes a little; calm, and it ends as it began.`],
		[land, 'land', `A ${s.about} just after it has landed on the reels: ${JOLT[id]}; the rest of it stays still, and it is over in half a second.`],
		[calm, 'other', `A ${s.about} reacting to a small win: ${JOLT[id]}, a little more than on landing; the rest of it stays still.`],
	];

	for (const [c, category, intent] of briefs) c.declares = { ...(c.declares ?? {}), brief: { category, kind: 'symbol', loop: c === idle, intent } };
	// the template's own win is not kept: this game's wins are its drawn sheets
	const clips = [...t.clips.filter((c) => c.name !== 'win'), calm];
	const out = join(HERE, id, 'rig');
	mkdirSync(out, { recursive: true });
	composite(art, (l) => !/^(half|lid)_/.test(l.name)).write(join(out, 'source.png'));
	const { summary } = t.rig.write(out, clips);
	writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'symbol + hot mess acting', origin: t.rig.origin, roles: t.roles }, null, 1));
	console.log(`${id}: ${summary}; ${t.roles.map((r) => `${r.layer} ${r.role}`).join(', ')}`);
}
