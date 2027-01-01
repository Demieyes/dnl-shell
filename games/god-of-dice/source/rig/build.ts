// God of Dice: every symbol rigged from its own layers (1 Jan 2027, Dylan: "do it for the layers too"). The loose parts are the
// painting's own pixels (../layers), the picture behind them was painted for this. The body holds still and breathes; what is loose
// bends on its joint: snakes writhe one after the other, wings beat, the ring swings, the sun crown turns, flames lick, the straps blow.
// Faces blink through a drawn closed eye. Big wins stay the filmed sheets (board.l2dRest): these clips are rest, landing, small win.
//   copy to <llm2d>/subjects/god-of-dice with ../layers as layers, then: npx tsx subjects/god-of-dice/build.ts [SYMBOL ...]
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { composite, readLayers } from '../../src/rigbuild/layers.ts';
import { RigBuilder } from '../../src/rigbuild/assemble.ts';
import { Clip, ease } from '../../src/author/clip.ts';
type P = [number, number];
const HERE = import.meta.dirname, U = 512, M = 84, L = 17, C = 24;
/** a bending end: its joint, its tip, its widest turn in degrees (small win; about 60% of it at rest), its place in the order */
type Bend = { at: P; tip: P; deg: number; lag?: number; twice?: boolean };
type Part = { pin?: P[]; bends?: Record<string, Bend>; rigid?: Bend; pulse?: [P, number]; flicker?: Record<string, { at: P; tip: P; px: number }>; shake?: { at: P; deg: number; grow: number } };
type Sym = { about: string; rest: string; jolt: string; parts: Record<string, Part>; blink?: number };
export const SYMBOLS: Record<string, Sym> = {
	H1: { about: 'golden sun god dice with a crown of spikes', rest: 'the crown of golden spikes behind him turns a little to one side and the other and swells once', jolt: 'the crown of spikes swings to one side, swells and settles', blink: 46,
		parts: { crown: { rigid: { at: [0.52, 0.6], tip: [0.52, 0], deg: 5.5 }, pulse: [[0.52, 0.6], 0.025] } } },
	H2: { about: 'teal Medusa dice with green snakes for hair', rest: 'her snakes sway, each in its own time', jolt: 'her snakes are flung to one side and spring back', blink: 58,
		parts: { snakes: { pin: [[0.26, 0.42], [0.42, 0.4], [0.5, 0.36], [0.6, 0.35], [0.72, 0.42]], bends: {
			left: { at: [0.2, 0.34], tip: [0.05, 0.27], deg: 17 }, mid: { at: [0.37, 0.24], tip: [0.25, 0.1], deg: 15, lag: 2 }, loop: { at: [0.6, 0.24], tip: [0.63, 0.07], deg: 11, lag: 4 }, right: { at: [0.78, 0.3], tip: [0.93, 0.19], deg: -17, lag: 1 },
			low_l: { at: [0.1, 0.52], tip: [0.07, 0.7], deg: -18, lag: 3 }, low_r: { at: [0.88, 0.5], tip: [0.86, 0.68], deg: 8, lag: 5 } } } } },
	H3: { about: 'pink one-eyed cyclops dice with a horn and a gold earring', rest: 'his gold earring swings', jolt: 'his earring is flung up and swings until it settles, and the horn rocks', blink: 50,
		parts: { ring: { rigid: { at: [0.83, 0.585], tip: [0.83, 0.78], deg: 17, twice: true } }, horn: { pin: [[0.33, 0.37], [0.43, 0.38], [0.53, 0.36]], bends: { horn_tip: { at: [0.43, 0.27], tip: [0.45, 0.02], deg: 3.5, lag: 2 } } } } },
	H4: { about: 'white Hermes dice in a gold helmet with two wings', rest: 'the two wings on his helmet beat slowly, out and in together', jolt: 'both wings beat out hard and settle', blink: 40,
		parts: { wing_l: { pin: [[0.2, 0.44], [0.17, 0.47]], bends: { wl: { at: [0.17, 0.36], tip: [0.08, 0.04], deg: 14 } } }, wing_r: { pin: [[0.62, 0.44], [0.68, 0.5]], bends: { wr: { at: [0.7, 0.36], tip: [0.9, 0.02], deg: -14 } } } } },
	S: { about: 'dice head in an orange coat collar behind a BONUS sign', rest: 'the dice head nods to one side and the other and the dark straps blow behind it', jolt: 'the dice head is jolted to one side and back and the straps whip', parts: {
		head: { rigid: { at: [0.42, 0.5], tip: [0.42, 0.05], deg: 7 } },
		straps: { pin: [[0.2, 0.42], [0.72, 0.3], [0.72, 0.42]], bends: { st_r: { at: [0.78, 0.17], tip: [0.95, 0.28], deg: 9 }, st_r2: { at: [0.84, 0.36], tip: [0.86, 0.6], deg: -9, lag: 3 }, st_l: { at: [0.08, 0.33], tip: [0.04, 0.45], deg: -7, lag: 2 } } } } },
	L1: { about: 'red dice with a gold letter A and flames along its top edge', rest: 'the flames along its edge flicker', jolt: 'the flames flare up and calm down',
		parts: { flame: { pin: [[0.05, 0.42], [0.14, 0.33], [0.26, 0.28], [0.4, 0.23], [0.55, 0.18], [0.7, 0.17]], flicker: { f1: { at: [0.1, 0.33], tip: [0.13, 0.22], px: 15 }, f2: { at: [0.3, 0.24], tip: [0.33, 0.13], px: 18 }, f3: { at: [0.5, 0.15], tip: [0.53, 0.02], px: 24 }, f4: { at: [0.63, 0.14], tip: [0.65, 0.08], px: 17 } } } } },
	L2: { about: 'blue dice with a gold letter K and a splash of water at its corner', rest: 'the splash of water rolls gently and its drops bob', jolt: 'the splash leaps up and falls back',
		parts: { wave: { pin: [[0.45, 0.95], [0.6, 0.93]], flicker: { crest: { at: [0.78, 0.8], tip: [0.84, 0.68], px: 26 }, drops: { at: [0.76, 0.62], tip: [0.8, 0.57], px: 32 }, drop_l: { at: [0.39, 0.92], tip: [0.38, 0.9], px: 17 } } } } },
	L3: { about: 'purple dice with a gold letter Q and two lightning bolts', rest: 'its two lightning bolts twitch and flash bigger in turn', jolt: 'both bolts jerk and flash bigger',
		parts: { bolt_l: { shake: { at: [0.13, 0.2], deg: 5, grow: 0.16 } }, bolt_r: { shake: { at: [0.72, 0.82], deg: 6, grow: 0.15 } } } },
	L4: { about: 'green dice with a gold letter J and a sprig of laurel on its corner', rest: 'the sprig of laurel sways on its stem', jolt: 'the sprig whips aside and settles',
		parts: { leaf: { pin: [[0.06, 0.42]], bends: { sprig: { at: [0.08, 0.37], tip: [0.33, 0.02], deg: 8 } } } } },
	L5: { about: 'grey stone dice with a gold number 10 and moss on its top', rest: 'the moss on its top edge stirs', jolt: 'the moss is shaken and settles',
		parts: { moss: { pin: [[0.05, 0.25], [0.28, 0.2], [0.5, 0.1]], flicker: { m1: { at: [0.14, 0.18], tip: [0.16, 0.13], px: 24 }, m2: { at: [0.36, 0.08], tip: [0.38, 0.02], px: 26 } } } } },
};
const TAU = Math.PI * 2;
const want = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SYMBOLS);
for (const id of want) {
	const s = SYMBOLS[id], art = readLayers(join(HERE, 'layers', id)), rig = new RigBuilder(id.toLowerCase(), art, [U / 2, U * 0.97]);
	const px = (p: P): P => [p[0] * U, p[1] * U];
	rig.bone({ name: 'root', parent: null, at: [U / 2, U * 0.97] }).bone({ name: 'main', parent: 'root', at: [U / 2, U / 2] });
	const statik = new Clip('static', 0), idle = new Clip('idle', M), land = new Clip('land', L), calm = new Clip('calm', C);
	// it breathes from its foot; thirty of them never in step (the shell gives each its own time)
	// (blind readers, 1 Jan 2027: a breath of one pixel reads as a still picture, so it swells and rocks enough to see at 110 px)
	idle.bone('root').scale(0, 1, 1).scale(24, 0.975, 1.036).scale(54, 1.014, 0.982).scale(M, 1, 1); idle.bone('root').rotate(0, 0).rotate(30, 2).rotate(66, -1.8).rotate(M, 0);
	calm.bone('root').scale(0, 1, 1).scale(3, 1.05, 0.94, ease.out).scale(8, 0.965, 1.055, ease.out).scale(13, 1.015, 0.985).scale(18, 1, 1).scale(C, 1, 1);
	let order = 0;
	const turn = (bone: string, b: Bend) => {
		const k = order++, lag = b.lag ?? 0, a = b.deg, w = [0.62, 0.34, 0.12], ph = (lag * TAU) / 9;
		// at rest: one and two slow swings to the loop, each part with its own start; taken from its first value so the loop closes on the pose
		const v = (f: number) => a * 0.75 * (b.twice ? (0.62 + 0.38 * Math.cos((TAU * (f - 24)) / M)) * Math.sin((2 * TAU * f) / M + 0.35 * Math.sin((TAU * f) / M)) : w[0] * Math.sin((TAU * f) / M + ph) + w[1] * Math.sin((2 * TAU * f) / M + ph * 1.7) + w[2] * Math.sin((3 * TAU * f) / M));
		for (let f = 0; f <= M; f += 6) idle.bone(bone).rotate(f, f === 0 || f === M ? 0 : v(f) - v(0) * (1 - Math.sin((Math.PI * f) / M)), ease.linear);
		const d = Math.min(3, Math.floor(lag / 2)); land.bone(bone).rotate(0, 0).rotate(2 + d, a * 0.85, ease.out).rotate(6 + d, -a * 0.45).rotate(10 + d, a * 0.18).rotate(13 + d, 0).rotate(L, 0);
		const q = Math.min(4, lag); calm.bone(bone).rotate(0, 0).rotate(2, -a * 0.25, ease.out).rotate(6 + q, a * 1.15, ease.out).rotate(10 + q, -a * 0.6).rotate(14 + q, a * 0.28).rotate(18 + q, -a * 0.08).rotate(C, 0);
	};
	const lids: string[] = []; const backs: [string, (typeof art.layers)[number]][] = [];
	art.layers.forEach((l, i) => {
		const slot = `${String(i).padStart(2, '0')}_${l.name}`, p = s.parts[l.name];
		if (l.name === 'body') return void rig.region(slot, l, 'main');
		if (l.name === 'lids') { rig.region(slot, l, 'main'); lids.push(slot); return; }
		if (l.name === 'front') return void rig.region(slot, l, 'main');
		if (l.name.endsWith('_back')) { backs.push([slot, l]); return; }
		if (!p) throw new Error(`${id}: no acting for ${l.name}`);
		if (p.rigid || p.shake) {
			const at = (p.rigid ?? p.shake)!.at; rig.bone({ name: l.name, parent: 'main', at: px(at) }); rig.region(slot, l, l.name);
			if (p.rigid) turn(l.name, p.rigid);
			if (p.pulse) { const g = p.pulse[1]; idle.bone(l.name).s(0, 1).s(20, 1).s(34, 1 + g).s(52, 1, ease.inOut).s(M, 1); land.bone(l.name).s(0, 1).s(3, 1 + g * 1.4, ease.out).s(10, 1).s(L, 1); calm.bone(l.name).s(0, 1).s(6, 1 + g * 1.4, ease.out).s(13, 1 + g * 0.5).s(C, 1); }
			if (p.shake) {
				const { deg, grow } = p.shake, o = l.name.endsWith('_r') ? 38 : 8;
				idle.bone(l.name).s(0, 1).s(o, 1).s(o + 3, 1 + grow, ease.out).s(o + 7, 1 + grow * 0.3).s(o + 10, 1 + grow * 0.8, ease.out).s(o + 18, 1).s(M, 1); idle.bone(l.name).rotate(0, 0).rotate(o, 0).rotate(o + 3, deg, ease.out).rotate(o + 7, -deg).rotate(o + 10, deg * 0.6).rotate(o + 18, 0).rotate(M, 0);
				land.bone(l.name).s(0, 1).s(3, 1 + grow * 1.3, ease.out).s(11, 1).s(L, 1); land.bone(l.name).rotate(0, 0).rotate(3, deg * 1.3, ease.out).rotate(7, -deg).rotate(12, 0).rotate(L, 0);
				calm.bone(l.name).s(0, 1).s(4, 1 + grow * 2, ease.out).s(9, 1 + grow * 0.5).s(13, 1 + grow * 1.4, ease.out).s(21, 1).s(C, 1); calm.bone(l.name).rotate(0, 0).rotate(4, deg * 1.6, ease.out).rotate(9, -deg * 1.3).rotate(13, deg).rotate(21, 0).rotate(C, 0);
			}
			return;
		}
		const bones: [string, P][] = [];
		(p.pin ?? []).forEach((q, k) => { const n = `${l.name}_pin${k}`; rig.bone({ name: n, parent: 'main', at: px(q) }); bones.push([n, px(q)]); });
		for (const [n, b] of Object.entries(p.bends ?? {})) { rig.bone({ name: n, parent: 'main', at: px(b.at) }); bones.push([n, px(b.tip)]); turn(n, b); }
		Object.entries(p.flicker ?? {}).forEach(([n, b], k) => {
			rig.bone({ name: n, parent: 'main', at: px(b.at) }); bones.push([n, px(b.tip)]);
			const GAPS = [7, 9, 5, 11, 7, 8, 6, 10, 7], UP = [0.7, -0.4, 0.9, -0.5, 1, -0.2, 0.6, -0.6, 0.8], SIDE = [0.5, -0.4, 0.2, -0.6, 0.4, 0.5, -0.3, 0.2, -0.5];
			const lick = (c: Clip, pace: number, by: number) => { const t = c.bone(n).move(0, 0, 0); const sgn = k % 2 ? -1 : 1; for (let i = k * 4, f = Math.round((GAPS[i % 9] - (k % 3)) * pace); f <= c.frames - 4; i++, f += Math.max(2, Math.round(GAPS[i % 9] * pace))) t.move(f, SIDE[(i + k) % 9] * b.px * by * 0.7, sgn * UP[i % 9] * b.px * by, sgn * UP[i % 9] > 0 ? ease.out : ease.inOut); t.move(c.frames, 0, 0); };
			lick(idle, 1, 1);
			for (const [c, by] of [[land, 1.3], [calm, 2.1]] as [Clip, number][]) { const d = k % 2 ? 2 : 0; c.bone(n).move(0, 0, 0).move(2 + d, b.px * 0.3 * by, b.px * 0.8 * by, ease.out).move(6 + d, -b.px * 0.4, -b.px * 0.4).move(9 + d, b.px * 0.2, b.px * 0.45 * by, ease.out).move(12 + d, 0, -b.px * 0.15).move(c.frames, 0, 0); };
		});
		for (const [b, bl] of backs.filter(([, x]) => x.name === l.name + '_back')) { rig.mesh(b, bl, bones, 64); rig.drawBefore(b, rig.slots[0].name as string); }
		rig.mesh(slot, l, bones, 64);
	});
	for (const n of lids) {
		rig.slots.find((x) => x.name === n)!.color = [1, 1, 1, 0]; const f = s.blink!;
		idle.slot(n).alpha(0, 0, ease.stepped).alpha(f, 0, ease.stepped).alpha(f + 1, 1, ease.stepped).alpha(f + 4, 1, ease.stepped).alpha(f + 5, 0, ease.stepped).alpha(M, 0, ease.stepped);
		land.slot(n).alpha(0, 0, ease.stepped).alpha(L, 0, ease.stepped); calm.slot(n).alpha(0, 0, ease.stepped).alpha(C, 0, ease.stepped);
		idle.declares = { ...(idle.declares ?? {}), snaps: Array.from({ length: 9 }, (_, k) => `${n}@${f - 1 + k}`) };
	}
	const face = lids.length ? ', and the face blinks once' : '';
	idle.declares = { ...(idle.declares ?? {}), brief: { category: 'idle', kind: 'symbol', loop: true, intent: `A ${s.about} resting on the reels: ${s.rest}${face}, while the whole dice breathes and rocks gently; calm, and it ends as it began.` } } as never;
	land.declares = { ...(land.declares ?? {}), brief: { category: 'land', kind: 'symbol', loop: false, intent: `A ${s.about} just after it has landed on the reels: ${s.jolt}; the rest of it stays still, and it is over in half a second.` } } as never;
	calm.declares = { brief: { category: 'other', kind: 'symbol', loop: false, intent: `A ${s.about} reacting to a small win: ${s.jolt}, a little more than on landing, and the whole dice squashes and springs back.` } } as never;
	const out = join(HERE, id, 'rig'); mkdirSync(out, { recursive: true }); composite(art, (l) => l.name !== 'lids').write(join(out, 'source.png'));
	const { summary } = rig.write(out, [statik, land, idle, calm]); writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'god of dice', origin: rig.origin }, null, 1)); console.log(`${id}: ${summary}`);
}
