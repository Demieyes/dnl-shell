// Dumpster Fire: the scatter (burning dumpster) and the multiplier (petrol can) with their own clips.
// The symbol template rigs the layers (roles given here, not guessed); its static, land and idle clips are kept,
// its win is replaced, and one large clip that leaves the cell is added (scatter: trigger; multiplier: boost).
//   npx tsx subjects/dumpster-fire/specials.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { composite, readLayers, type Layer } from '../../src/rigbuild/layers.ts';
import { symbolTemplate } from '../../templates/symbol.ts';
import { Clip, ease } from '../../src/author/clip.ts';

const SRC = '/home/claude/df/layers';
const HERE = import.meta.dirname;

const box = (l: Layer) => {
	// Opaque bounds of a layer, in document pixels.
	let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
	const { width: w, height: h, data } = l.image;
	for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
	return { x0: l.x + x0, y0: l.y + y0, x1: l.x + x1, y1: l.y + y1 };
};

function build(name: string, make: (art: ReturnType<typeof readLayers>) => { tree: any; clips: (t: ReturnType<typeof symbolTemplate>, H: number) => Clip[]; drop: string[] }) {
	const art = readLayers(join(SRC, name));
	const m = make(art);
	const t = symbolTemplate(art, { name, tree: m.tree, glow: [255, 170, 60] });
	const parts = art.layers.filter((l) => !l.hidden).map(box);
	const H = Math.max(...parts.map((b) => b.y1)) - Math.min(...parts.map((b) => b.y0));
	const clips = [...t.clips.filter((c) => !m.drop.includes(c.name)), ...m.clips(t, H)];
	const out = join(HERE, name, 'rig');
	mkdirSync(out, { recursive: true });
	composite(art).write(join(out, 'source.png'));
	const { summary } = t.rig.write(out, clips);
	writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'symbol+specials', source: join(SRC, name), origin: t.rig.origin, roles: t.roles }, null, 1));
	console.log(`${name}: ${summary}; clips ${clips.map((c) => c.name).join(', ')}`);
	for (const r of t.roles) console.log(`  ${r.role.padEnd(9)} ${r.layer} -> ${r.bone}`);
}

/** A flame's flicker: tall-thin, short-wide, on a 6 frame beat, between two sizes. */
const flicker = (c: Clip, bone: string, from: number, to: number, lo: number, hi: number, endAt = 1) => {
	let k = 0;
	if (from === 0) c.bone(bone).scale(0, 1, 1);
	for (let f = from === 0 ? 3 : from; f < to; f += 3, k++) {
		const y = k % 2 ? hi : lo;
		c.bone(bone).scale(f, 1 + (1 - y) * 0.35 + (k % 4 === 1 ? 0.05 : 0), y, ease.inOut);
	}
	c.bone(bone).scale(to, 1, endAt, ease.inOut);
};

// --------------------------------------------------------------------------------------------------
// Scatter: lid (hinged at its lower left), flames (grow from their base), body (base), sign, two embers.
build('scatter', (art) => {
	const L = Object.fromEntries(art.layers.map((l) => [l.name, box(l)]));
	const tree = {
		base: 'body',
		parents: { lid: 'body', flames: 'body', sign: 'body' },
		pivots: { lid: [L.lid.x0 + 40, L.lid.y1 - 10], flames: [(L.flames.x0 + L.flames.x1) / 2, L.flames.y1 - 6], sign: [(L.sign.x0 + L.sign.x1) / 2, (L.sign.y0 + L.sign.y1) / 2] },
		kinds: { lid: 'feature', flames: 'feature', sign: 'feature' },
	};
	return {
		tree,
		drop: ['win', 'idle'],
		clips: (t, H) => {
			const sl = (n: string) => t.rig.slots.find((s) => s.name.endsWith(`_${n}`))!.name;
			const embers = ['ember_a', 'ember_b'];
			const emberOut = (c: Clip, f0: number, f1: number, far: number) =>
				embers.forEach((e, k) => {
					const dir = k ? 1 : -1;
					c.slot(sl(e)).alpha(0, 0).alpha(f0 + 2 * k, 0, ease.stepped).alpha(f0 + 3 + 2 * k, 1, ease.out).alpha(f1 - 6, 1).alpha(f1, 0, ease.in).alpha(c.frames, 0);
					c.bone(`pop_${e}`).s(0, 0.4).s(f0 + 2 * k, 0.4).s(f0 + 6 + 2 * k, 1.25, ease.out).s(f1, 0.7, ease.in).s(c.frames, 0.7);
					c.bone(`pop_${e}`).move(0, 0, 0).move(f0 + 2 * k, 0, 0).move(f0 + 12 + 2 * k, dir * H * 0.06 * far, H * 0.16 * far, ease.out).move(f1, dir * H * 0.1 * far, H * 0.1 * far, ease.in).move(f1 + 1, 0, 0, ease.stepped).move(c.frames, 0, 0);
					c.bone(`pop_${e}`).rotate(0, 0).rotate(f0, 0).rotate(f1, dir * 40, ease.out).rotate(f1 + 1, 0, ease.stepped).rotate(c.frames, 0);
				});

			// Idle (2.8 s): the fire never sits still; the lid ticks now and then.
			const idle = new Clip('idle', 84);
			idle.bone('main').scale(0, 1, 1).scale(42, 1.006, 1.012).scale(84, 1, 1);
			flicker(idle, 'flames', 0, 84, 0.95, 1.07);
			idle.bone('lid').rotate(0, 0).rotate(30, 0).rotate(34, 3, ease.out).rotate(40, -1, ease.inOut).rotate(46, 0, ease.inOut).rotate(84, 0);
			idle.slot('glow').alpha(0, 0).alpha(42, 0.14).alpha(84, 0);

			// Win (2.0 s): dip, pop up, the fire surges and the lid rattles, the sign bounces; back to rest.
			const win = new Clip('win', 60);
			win.bone('main').s(0, 1).s(2, 0.95, ease.in).s(6, 1.14, ease.out).s(44, 1.16, ease.inOut).s(50, 0.95, ease.in).s(56, 1.02, ease.out).s(60, 1, ease.inOut);
			win.bone('main').move(0, 0, 0).move(6, 0, H * 0.03, ease.out).move(44, 0, H * 0.035, ease.inOut).move(52, 0, 0, ease.in).move(60, 0, 0);
			flicker(win, 'flames', 0, 6, 0.9, 1.0);
			flicker(win, 'flames', 6, 48, 1.18, 1.42);
			win.bone('flames').scale(54, 1.04, 0.92, ease.in).scale(60, 1, 1, ease.out);
			win.bone('lid').rotate(0, 0).rotate(6, 9, ease.out).rotate(11, -4).rotate(16, 7).rotate(21, -3).rotate(26, 6).rotate(31, -2).rotate(36, 5).rotate(42, -2).rotate(50, 2).rotate(60, 0);
			win.bone('sign').s(0, 1).s(7, 1, ease.in).s(11, 1.1, ease.out).s(18, 0.97).s(25, 1.04).s(34, 1).s(60, 1);
			win.bone('sign').rotate(0, 0).rotate(8, 0).rotate(12, -3, ease.out).rotate(18, 2.5).rotate(24, -1.5).rotate(30, 0).rotate(60, 0);
			emberOut(win, 6, 48, 1);
			win.slot('glow').alpha(0, 0).alpha(6, 0.55, ease.out).alpha(30, 0.3).alpha(44, 0.5).alpha(58, 0, ease.inOut).alpha(60, 0);

			// Trigger (2.5 s): the scatter leaves its cell. Crouch, then it swells to 1.7x and lifts, the lid is thrown
			// back, the fire roars to twice its height, embers fly, the sign shakes; it drops back with a squash.
			const trig = new Clip('trigger', 75);
			trig.bone('main').scale(0, 1, 1).scale(4, 1.12, 0.84, ease.in).scale(10, 1.55, 1.8, ease.out).scale(16, 1.72, 1.66, ease.inOut).scale(54, 1.7, 1.7, ease.inOut).scale(62, 1.0, 1.0, ease.in).scale(65, 1.12, 0.88, ease.out).scale(70, 0.97, 1.03).scale(75, 1, 1);
			trig.bone('main').move(0, 0, 0).move(4, 0, -H * 0.02, ease.in).move(12, 0, H * 0.2, ease.out).move(54, 0, H * 0.17, ease.inOut).move(62, 0, 0, ease.in).move(75, 0, 0);
			trig.bone('main').rotate(0, 0).rotate(16, 0).rotate(20, -3).rotate(24, 3).rotate(28, -2.5).rotate(32, 2.5).rotate(36, -2).rotate(40, 2).rotate(44, -1.5).rotate(48, 1).rotate(54, 0).rotate(75, 0);
			trig.bone('lid').rotate(0, 0).rotate(4, -4, ease.in).rotate(10, 26, ease.out).rotate(15, 18).rotate(20, 24).rotate(26, 19).rotate(32, 23).rotate(40, 19).rotate(48, 22).rotate(56, 12, ease.in).rotate(63, -5, ease.in).rotate(68, 2, ease.out).rotate(75, 0);
			flicker(trig, 'flames', 0, 6, 0.8, 0.9);
			flicker(trig, 'flames', 6, 54, 1.75, 2.15);
			trig.bone('flames').scale(62, 1.1, 0.8, ease.in).scale(68, 0.98, 1.08, ease.out).scale(75, 1, 1);
			trig.bone('sign').s(0, 1).s(10, 1.12, ease.out).s(16, 1).s(75, 1);
			trig.bone('sign').rotate(0, 0).rotate(12, 0).rotate(15, -4).rotate(18, 4).rotate(21, -4).rotate(24, 4).rotate(27, -3).rotate(30, 3).rotate(33, -3).rotate(36, 3).rotate(39, -2).rotate(42, 2).rotate(46, -1).rotate(50, 0).rotate(75, 0);
			emberOut(trig, 9, 56, 2.2);
			trig.slot('glow').alpha(0, 0).alpha(10, 0.8, ease.out).alpha(30, 0.5).alpha(50, 0.75).alpha(64, 0, ease.in).alpha(75, 0);
			trig.event(10, 'roar');
			trig.event(63, 'landed');
			return [idle, win, trig];
		},
	};
});

// --------------------------------------------------------------------------------------------------
// Multiplier: flame (grows from the spout), can (base), two embers.
build('mult', (art) => {
	const L = Object.fromEntries(art.layers.map((l) => [l.name, box(l)]));
	const tree = { base: 'can', parents: { flame: 'can' }, pivots: { flame: [L.flame.x0 + (L.flame.x1 - L.flame.x0) * 0.42, L.flame.y1 - 8] }, kinds: { flame: 'feature' } };
	return {
		tree,
		drop: ['win', 'idle'],
		clips: (t, H) => {
			const sl = (n: string) => t.rig.slots.find((s) => s.name.endsWith(`_${n}`))!.name;
			const embers = ['ember_a', 'ember_b'];
			const emberOut = (c: Clip, f0: number, f1: number, far: number) =>
				embers.forEach((e, k) => {
					const dir = k ? 1 : -1;
					c.slot(sl(e)).alpha(0, 0).alpha(f0 + 3 * k, 0, ease.stepped).alpha(f0 + 3 + 3 * k, 1, ease.out).alpha(f1 - 6, 1).alpha(f1, 0, ease.in).alpha(c.frames, 0);
					c.bone(`pop_${e}`).s(0, 0.4).s(f0 + 3 * k, 0.4).s(f0 + 6 + 3 * k, 1.2, ease.out).s(f1, 0.6, ease.in).s(c.frames, 0.6);
					c.bone(`pop_${e}`).move(0, 0, 0).move(f0 + 3 * k, 0, 0).move(f1, dir * H * 0.08 * far, H * 0.14 * far, ease.out).move(f1 + 1, 0, 0, ease.stepped).move(c.frames, 0, 0);
				});

			const idle = new Clip('idle', 84);
			idle.bone('main').scale(0, 1, 1).scale(42, 1.006, 1.012).scale(84, 1, 1);
			flicker(idle, 'flame', 0, 84, 0.93, 1.1);
			idle.bone('flame').rotate(0, 0).rotate(21, 4).rotate(63, -4).rotate(84, 0);
			idle.slot('glow').alpha(0, 0).alpha(42, 0.12).alpha(84, 0);

			const win = new Clip('win', 60);
			win.bone('main').s(0, 1).s(2, 0.95, ease.in).s(6, 1.14, ease.out).s(44, 1.16, ease.inOut).s(50, 0.95, ease.in).s(56, 1.02, ease.out).s(60, 1, ease.inOut);
			win.bone('main').move(0, 0, 0).move(6, 0, H * 0.03, ease.out).move(44, 0, H * 0.035, ease.inOut).move(52, 0, 0, ease.in).move(60, 0, 0);
			win.bone('main').rotate(0, 0).rotate(8, -5).rotate(14, 5).rotate(20, -4).rotate(26, 4).rotate(32, -2).rotate(38, 2).rotate(46, 0).rotate(60, 0);
			flicker(win, 'flame', 0, 6, 0.9, 1.0);
			flicker(win, 'flame', 6, 48, 1.2, 1.5);
			win.bone('flame').scale(54, 1.04, 0.9, ease.in).scale(60, 1, 1, ease.out);
			emberOut(win, 8, 46, 1);
			win.slot('glow').alpha(0, 0).alpha(6, 0.5, ease.out).alpha(30, 0.3).alpha(44, 0.45).alpha(58, 0).alpha(60, 0);

			// Boost (2.0 s): the can leaves its cell. It shakes harder and harder, swells to 1.5x, and the flame jets to
			// 2.6x its height; on frame 34 the value leaves for the multiplier (event "fire"); it sinks back.
			const boost = new Clip('boost', 60);
			boost.bone('main').scale(0, 1, 1).scale(3, 1.1, 0.86, ease.in).scale(9, 1.3, 1.42, ease.out).scale(14, 1.5, 1.46).scale(40, 1.5, 1.5).scale(48, 1, 1, ease.in).scale(51, 1.1, 0.9, ease.out).scale(56, 0.98, 1.02).scale(60, 1, 1);
			boost.bone('main').move(0, 0, 0).move(10, 0, H * 0.14, ease.out).move(40, 0, H * 0.12).move(48, 0, 0, ease.in).move(60, 0, 0);
			boost.bone('main').rotate(0, 0).rotate(10, 0).rotate(13, -4).rotate(16, 5).rotate(19, -6).rotate(22, 7).rotate(25, -8).rotate(28, 9).rotate(31, -9).rotate(34, 0, ease.out).rotate(60, 0);
			flicker(boost, 'flame', 0, 9, 0.85, 0.95);
			flicker(boost, 'flame', 9, 30, 1.5, 1.9);
			boost.bone('flame').scale(34, 0.8, 2.6, ease.out).scale(38, 1.0, 2.2).scale(42, 0.85, 2.4).scale(48, 1.1, 0.8, ease.in).scale(54, 0.96, 1.1, ease.out).scale(60, 1, 1);
			emberOut(boost, 12, 44, 2.4);
			boost.slot('glow').alpha(0, 0).alpha(12, 0.6, ease.out).alpha(34, 0.9, ease.out).alpha(46, 0, ease.in).alpha(60, 0);
			boost.event(34, 'fire');
			boost.event(49, 'landed');
			return [idle, win, boost];
		},
	};
});
