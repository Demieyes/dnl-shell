// Dumpster Fire: the scatter (burning dumpster) and the multiplier (petrol can) with their own clips.
// The symbol template rigs the layers (roles given here, not guessed); its static, land and idle clips are kept,
// its win is replaced, and one large clip that leaves the cell is added (scatter: trigger; multiplier: boost).
//   npx tsx subjects/dumpster-fire/specials.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { composite, readLayers, type Layer } from '../../src/rigbuild/layers.ts';
import { symbolTemplate } from '../../templates/symbol.ts';
import { Clip, ease } from '../../src/author/clip.ts';
import { Image } from '../../src/raster/image.ts';

const SRC = `${import.meta.dirname}/layers`;
const HERE = import.meta.dirname;

const box = (l: Layer) => {
	// Opaque bounds of a layer, in document pixels.
	let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
	const { width: w, height: h, data } = l.image;
	for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
	return { x0: l.x + x0, y0: l.y + y0, x1: l.x + x1, y1: l.y + y1 };
};

function build(name: string, glow: [number, number, number], fire: { layer: string; frames: string; lean: number; grow: number; width: number; pivot: [number, number] }, make: (art: ReturnType<typeof readLayers>) => { tree: any; clips: (t: ReturnType<typeof symbolTemplate>, H: number) => Clip[]; drop: string[] }) {
	const art = readLayers(join(SRC, name));
	const m = make(art);
	const t = symbolTemplate(art, { name, tree: m.tree, glow });
	// The fire is drawn, not stretched: six drawn frames as a flipbook on the flame's bone, standing on its base;
	// the one-picture flame the layers came with is switched off.
	{
		const rig = t.rig as any;
		const old = rig.slots.find((x: any) => x.name.endsWith(`_${fire.layer}`));
		const lb = box(art.layers.find((l) => l.name === fire.layer)!);
		const imgs = [0, 1, 2, 3, 4, 5].map((i) => Image.read(join(HERE, 'flames', `${fire.frames}_0${i}.png`)));
		imgs.forEach((image, i) => rig.images.push({ name: `fire_0${i}`, image, noTrim: true }));
		const k = (fire.width / imgs[0].width) * fire.grow;
		const w = imgs[0].width * k, h = imgs[0].height * k;
		const r = (fire.lean * Math.PI) / 180;
		rig.addSlot('fire', fire.layer, 'fire', { type: 'region', path: 'fire_', x: Math.sin(r) * (h / 2 - 6 * k), y: Math.cos(r) * (h / 2 - 6 * k), rotation: -fire.lean, width: w, height: h, sequence: { count: 6, start: 0, digits: 2, setup: 0 } }, {});
		rig.drawBefore('fire', old.name);
		// The glow comes from the body alone: one made from the first flame frame too showed as a ghost flame beside the moving fire.
		const radius = Math.max(10, Math.round((Math.max(...art.layers.map((l) => box(l).x1)) - Math.min(...art.layers.map((l) => box(l).x0))) / 14));
		rig.glow('bodyglow', (l: Layer) => l.role === 'part' && l.name !== fire.layer, 'main', glow, radius);
		rig.drawBefore('bodyglow', rig.slots[0].name);
		const og = rig.images.find((x: any) => x.name === 'glow');
		if (og) og.image = og.image.crop(0, 0, 8, 8);
		old.color = [1, 1, 1, 0];
		// Its picture is no longer drawn: keep a corner of it only, so it costs no texture memory.
		const oi = rig.images.find((x: any) => x.name === old.attachment);
		if (oi) oi.image = oi.image.crop(0, 0, 8, 8);
	}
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

/** A flame's flicker: tall-thin and short-wide on an uneven beat (2 to 5 frames), never the same pair twice running. */
const STEP = [3, 4, 2, 5, 3, 2, 4, 3, 5, 2, 4];
const AMT = [1, 0.25, 0.8, 0.05, 0.6, 0.95, 0.15, 0.7, 0.4, 0.9, 0.3];
const flicker = (c: Clip, bone: string, from: number, to: number, lo: number, hi: number, endAt = 1) => {
	if (from === 0) c.bone(bone).scale(0, 1, 1);
	let k = from % STEP.length;
	for (let f = from + STEP[k]; f < to - 1; k++, f += STEP[k % STEP.length]) {
		const y = lo + (hi - lo) * AMT[k % AMT.length];
		c.bone(bone).scale(f, 1 + (y - 1) * 0.7 + (AMT[(k + 3) % AMT.length] - 0.5) * 0.05, y, ease.inOut);
	}
	c.bone(bone).scale(to, endAt === 1 ? 1 : 1 + (endAt - 1) * 0.7, endAt, ease.inOut);
};

// --------------------------------------------------------------------------------------------------
// Scatter: lid (hinged at its lower left), flames (grow from their base), body (base), sign, two embers.
build('scatter', [255, 120, 20], { layer: 'flames', frames: 'fire', lean: 0, grow: 1.0, width: 532, pivot: [389, 373] }, (art) => {
	const L = Object.fromEntries(art.layers.map((l) => [l.name, box(l)]));
	const tree = {
		base: 'body',
		parents: { lid: 'body', flames: 'body', sign: 'body' },
		pivots: { lid: [L.lid.x0 + 40, L.lid.y1 - 10], flames: [389, 373], sign: [(L.sign.x0 + L.sign.x1) / 2, (L.sign.y0 + L.sign.y1) / 2] },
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
					const a = c.slot(sl(e)).alpha(0, 0);
					const sc = c.bone(`pop_${e}`).s(0, 0.3);
					const mv = c.bone(`pop_${e}`).move(0, 0, 0);
					const ro = c.bone(`pop_${e}`).rotate(0, 0);
					// One spark every 14 frames: out in 2, up fast, slowing, shrinking to nothing by frame 12.
					for (let f = f0 + 5 * k, i = 0; f + 13 <= f1; f += 14, i++) {
						const side = dir * (1 + 0.5 * ((i + k) % 2));
						a.alpha(f, 0, ease.stepped).alpha(f + 1, 1, ease.stepped).alpha(f + 12, 1).alpha(f + 13, 0, ease.stepped);
						sc.s(f, 0.3, ease.stepped).s(f + 3, 1.1, ease.out).s(f + 12, 0.08, ease.in).s(f + 13, 0.3, ease.stepped);
						mv.move(f, 0, 0, ease.stepped).move(f + 12, side * H * 0.07 * far, H * 0.3 * far, ease.out).move(f + 13, 0, 0, ease.stepped);
						ro.rotate(f, 0, ease.stepped).rotate(f + 12, side * 25, ease.out).rotate(f + 13, 0, ease.stepped);
					}
					a.alpha(c.frames, 0); sc.s(c.frames, 0.3); mv.move(c.frames, 0, 0); ro.rotate(c.frames, 0);
				});

			// Idle (2.8 s): the fire never sits still; the lid ticks now and then.
			const idle = new Clip('idle', 84);
			idle.sequence('fire', 'fire', 0, 'loop', 0, 2);
			idle.bone('main').scale(0, 1, 1).scale(26, 1.014, 0.988, ease.inOut).scale(58, 0.996, 1.016, ease.inOut).scale(84, 1, 1, ease.inOut);
			flicker(idle, 'flames', 0, 84, 0.9, 1.14);
			idle.bone('flames').rotate(0, 0).rotate(17, 5, ease.inOut).rotate(39, -4, ease.inOut).rotate(58, 3, ease.inOut).rotate(84, 0, ease.inOut);
			idle.bone('sign').rotate(0, 0).rotate(34, 0).rotate(38, -2, ease.out).rotate(44, 1, ease.inOut).rotate(50, 0, ease.inOut).rotate(84, 0);
			idle.bone('lid').rotate(0, 0).rotate(30, 0).rotate(34, 3, ease.out).rotate(40, -1, ease.inOut).rotate(46, 0, ease.inOut).rotate(84, 0);
			idle.slot('bodyglow').alpha(0, 0).alpha(42, 0.14).alpha(84, 0);

			// Win (2.0 s): dip, pop up, the fire surges and the lid rattles, the sign bounces; back to rest.
			const win = new Clip('win', 60);
			win.sequence('fire', 'fire', 0, 'loop', 0, 2);
			win.bone('main').s(0, 1).s(3, 0.95, ease.in).s(8, 1.2, ease.out).s(13, 1.12, ease.inOut).s(21, 1.17, ease.inOut).s(29, 1.11, ease.inOut).s(37, 1.15, ease.inOut).s(45, 1.1, ease.inOut).s(54, 1, ease.inOut).s(60, 1);
			win.bone('main').move(0, 0, 0).move(8, 0, H * 0.035, ease.out).move(45, 0, H * 0.03, ease.inOut).move(54, 0, 0, ease.inOut).move(60, 0, 0);
			flicker(win, 'flames', 0, 6, 0.9, 1.0);
			flicker(win, 'flames', 6, 48, 1.15, 1.32);
			win.bone('flames').scale(54, 1.04, 0.92, ease.in).scale(60, 1, 1, ease.out);
			win.bone('lid').rotate(0, 0).rotate(6, 9, ease.out).rotate(11, -4).rotate(16, 7).rotate(21, -3).rotate(26, 6).rotate(31, -2).rotate(36, 5).rotate(42, -2).rotate(50, 2).rotate(60, 0);
			win.bone('sign').s(0, 1).s(7, 1, ease.in).s(11, 1.1, ease.out).s(18, 0.97).s(25, 1.04).s(34, 1).s(60, 1);
			win.bone('sign').rotate(0, 0).rotate(8, 0).rotate(12, -3, ease.out).rotate(18, 2.5).rotate(24, -1.5).rotate(30, 0).rotate(60, 0);
			win.slot('bodyglow').alpha(0, 0).alpha(6, 0.55, ease.out).alpha(30, 0.3).alpha(44, 0.5).alpha(58, 0, ease.inOut).alpha(60, 0);

			// Trigger (2.5 s): the scatter leaves its cell. Crouch, then it swells to 1.7x and lifts, the lid is thrown
			// back, the fire roars to twice its height, embers fly, the sign shakes; it drops back with a squash.
			const trig = new Clip('trigger', 75);
			trig.sequence('fire', 'fire', 0, 'loop', 0, 2);
			trig.sequence('fire', 'fire', 72, 'hold', 0, 2);
			trig.bone('main').scale(0, 1, 1).scale(4, 1.1, 0.88, ease.in).scale(10, 1.78, 1.78, ease.out).scale(16, 1.66, 1.66, ease.inOut).scale(54, 1.7, 1.7, ease.inOut).scale(62, 1.0, 1.0, ease.in).scale(65, 1.12, 0.88, ease.out).scale(70, 0.97, 1.03).scale(75, 1, 1);
			trig.bone('main').move(0, 0, 0).move(4, 0, -H * 0.02, ease.in).move(12, 0, H * 0.2, ease.out).move(54, 0, H * 0.17, ease.inOut).move(62, 0, 0, ease.in).move(75, 0, 0);
			trig.bone('main').rotate(0, 0).rotate(16, 0).rotate(20, -3).rotate(24, 3).rotate(28, -2.5).rotate(32, 2.5).rotate(36, -2).rotate(40, 2).rotate(44, -1.5).rotate(48, 1).rotate(54, 0).rotate(75, 0);
			trig.bone('lid').rotate(0, 0).rotate(4, -4, ease.in).rotate(10, 26, ease.out).rotate(15, 18).rotate(20, 24).rotate(26, 19).rotate(32, 23).rotate(40, 19).rotate(48, 22).rotate(56, 12, ease.in).rotate(63, -5, ease.in).rotate(68, 2, ease.out).rotate(75, 0);
			flicker(trig, 'flames', 0, 6, 0.8, 0.9);
			flicker(trig, 'flames', 6, 54, 1.3, 1.5);
			trig.bone('flames').scale(62, 1.1, 0.8, ease.in).scale(68, 0.98, 1.08, ease.out).scale(75, 1, 1);
			trig.bone('sign').s(0, 1).s(10, 1.12, ease.out).s(16, 1).s(75, 1);
			trig.bone('sign').rotate(0, 0).rotate(12, 0).rotate(15, -4).rotate(18, 4).rotate(21, -4).rotate(24, 4).rotate(27, -3).rotate(30, 3).rotate(33, -3).rotate(36, 3).rotate(39, -2).rotate(42, 2).rotate(46, -1).rotate(50, 0).rotate(75, 0);
			trig.slot('bodyglow').alpha(0, 0).alpha(10, 0.8, ease.out).alpha(30, 0.5).alpha(50, 0.75).alpha(64, 0, ease.in).alpha(75, 0);
			trig.event(10, 'roar');
			trig.event(63, 'landed');
			return [idle, win, trig];
		},
	};
});

// --------------------------------------------------------------------------------------------------
// Multiplier: flame (grows from the spout), can (base), two embers.
build('mult', [255, 70, 210], { layer: 'flame', frames: 'pink', lean: 28, grow: 1.0, width: 247, pivot: [427.7, 368] }, (art) => {
	const L = Object.fromEntries(art.layers.map((l) => [l.name, box(l)]));
	const tree = { base: 'can', parents: { flame: 'can' }, pivots: { flame: [427.7, 368] }, kinds: { flame: 'feature' } };
	return {
		tree,
		drop: ['win', 'idle'],
		clips: (t, H) => {
			const sl = (n: string) => t.rig.slots.find((s) => s.name.endsWith(`_${n}`))!.name;
			const embers = ['ember_a', 'ember_b'];
			const emberOut = (c: Clip, f0: number, f1: number, far: number) =>
				embers.forEach((e, k) => {
					const dir = k ? 1 : -1;
					const a = c.slot(sl(e)).alpha(0, 0);
					const sc = c.bone(`pop_${e}`).s(0, 0.3);
					const mv = c.bone(`pop_${e}`).move(0, 0, 0);
					const ro = c.bone(`pop_${e}`).rotate(0, 0);
					// One spark every 14 frames: out in 2, up fast, slowing, shrinking to nothing by frame 12.
					for (let f = f0 + 5 * k, i = 0; f + 13 <= f1; f += 14, i++) {
						const side = dir * (1 + 0.5 * ((i + k) % 2));
						a.alpha(f, 0, ease.stepped).alpha(f + 1, 1, ease.stepped).alpha(f + 12, 1).alpha(f + 13, 0, ease.stepped);
						sc.s(f, 0.3, ease.stepped).s(f + 3, 1.1, ease.out).s(f + 12, 0.08, ease.in).s(f + 13, 0.3, ease.stepped);
						mv.move(f, 0, 0, ease.stepped).move(f + 12, side * H * 0.07 * far, H * 0.3 * far, ease.out).move(f + 13, 0, 0, ease.stepped);
						ro.rotate(f, 0, ease.stepped).rotate(f + 12, side * 25, ease.out).rotate(f + 13, 0, ease.stepped);
					}
					a.alpha(c.frames, 0); sc.s(c.frames, 0.3); mv.move(c.frames, 0, 0); ro.rotate(c.frames, 0);
				});

			const idle = new Clip('idle', 84);
			idle.sequence('fire', 'fire', 0, 'loop', 0, 2);
			idle.bone('main').scale(0, 1, 1).scale(42, 1.006, 1.012).scale(84, 1, 1);
			flicker(idle, 'flame', 0, 84, 0.93, 1.1);
			idle.bone('flame').rotate(0, 0).rotate(21, 4).rotate(63, -4).rotate(84, 0);
			idle.slot('bodyglow').alpha(0, 0).alpha(42, 0.12).alpha(84, 0);

			const win = new Clip('win', 60);
			win.sequence('fire', 'fire', 0, 'loop', 0, 2);
			win.bone('main').s(0, 1).s(3, 0.95, ease.in).s(8, 1.2, ease.out).s(13, 1.12, ease.inOut).s(21, 1.17, ease.inOut).s(29, 1.11, ease.inOut).s(37, 1.15, ease.inOut).s(45, 1.1, ease.inOut).s(54, 1, ease.inOut).s(60, 1);
			win.bone('main').move(0, 0, 0).move(8, 0, H * 0.035, ease.out).move(45, 0, H * 0.03, ease.inOut).move(54, 0, 0, ease.inOut).move(60, 0, 0);
			win.bone('main').rotate(0, 0).rotate(8, -5).rotate(14, 5).rotate(20, -4).rotate(26, 4).rotate(32, -2).rotate(38, 2).rotate(46, 0).rotate(60, 0);
			flicker(win, 'flame', 0, 6, 0.9, 1.0);
			flicker(win, 'flame', 6, 48, 1.15, 1.35);
			win.bone('flame').scale(54, 1.04, 0.9, ease.in).scale(60, 1, 1, ease.out);
			win.slot('bodyglow').alpha(0, 0).alpha(6, 0.5, ease.out).alpha(30, 0.3).alpha(44, 0.45).alpha(58, 0).alpha(60, 0);

			// Boost (2.0 s): the can leaves its cell. It shakes harder and harder, swells to 1.5x, and the flame jets to
			// 2.6x its height; on frame 34 the value leaves for the multiplier (event "fire"); it sinks back.
			const boost = new Clip('boost', 60);
			boost.sequence('fire', 'fire', 0, 'loop', 0, 2);
			boost.bone('main').scale(0, 1, 1).scale(3, 1.1, 0.86, ease.in).scale(9, 1.3, 1.42, ease.out).scale(14, 1.5, 1.46).scale(40, 1.5, 1.5).scale(48, 1, 1, ease.in).scale(51, 1.1, 0.9, ease.out).scale(56, 0.98, 1.02).scale(60, 1, 1);
			boost.bone('main').move(0, 0, 0).move(10, 0, H * 0.14, ease.out).move(40, 0, H * 0.12).move(48, 0, 0, ease.in).move(60, 0, 0);
			boost.bone('main').rotate(0, 0).rotate(10, 0).rotate(13, -4).rotate(16, 5).rotate(19, -6).rotate(22, 7).rotate(25, -8).rotate(28, 9).rotate(31, -9).rotate(34, 0, ease.out).rotate(60, 0);
			flicker(boost, 'flame', 0, 9, 0.85, 0.95);
			flicker(boost, 'flame', 9, 30, 1.5, 1.9, 1.8);
			boost.bone('flame').scale(34, 1.7, 2.1, ease.out).scale(37, 1.6, 1.9, ease.inOut).scale(42, 1.1, 1.15, ease.inOut).scale(48, 1.1, 0.8, ease.in).scale(54, 0.96, 1.1, ease.out).scale(60, 1, 1);
			boost.slot('bodyglow').alpha(0, 0).alpha(12, 0.6, ease.out).alpha(34, 0.9, ease.out).alpha(46, 0, ease.in).alpha(60, 0);
			boost.event(34, 'fire');
			boost.event(49, 'landed');
			return [idle, win, boost];
		},
	};
});
