// Seven Dead Husbands' symbols: one rig each, a painting whose parts move by hand-written weight maps (no cuts, so no seams), with a clip for landing,
// for winning and one for passing the time.    npx tsx subjects/widow_symbols/build.ts [only]
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Clip, ease } from '../../src/author/clip.ts';
import { clip, type Authored, type ClipScript } from '../../src/author/dsl.ts';
import { outlineMesh } from '../../src/mesh/mesh.ts';
import { RigBuilder } from '../../src/rigbuild/assemble.ts';
import { readLayers } from '../../src/rigbuild/layers.ts';
import { fromL2dJson } from '../../runtime/format/json.ts';

type P = [number, number]; type W = Record<string, number>;
const ss = (v: number, a: number, b: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const near = (x: number, y: number, c: P, rx: number, ry: number, hard = 0) => 1 - ss(Math.hypot((x - c[0]) / rx, (y - c[1]) / ry), hard, 1);
/** a part: its bone's place, whose child it is, and how much each point of the painting belongs to it */
interface Part { at: P; of?: string; map?: (x: number, y: number) => number; layer?: string }
interface Sym { about: string; base: P; parts: Record<string, Part>; stars?: P[]; dots?: [P, [number, number, number]][]; win: (c: ClipScript) => void; pass: (c: ClipScript) => void; land: (c: ClipScript) => void; points?: number }

// ---- small pieces of acting
type V = [number, number, any?];
const rot = (c: ClipScript, b: string, k: V[]) => { for (const [f, v, e] of k) c.bone(b).rotate(f, v, e ?? ease.inOut); };
const scl = (c: ClipScript, b: string, k: [number, number, number, any?][]) => { for (const [f, x, y, e] of k) c.bone(b).scale(f, x, y, e ?? ease.inOut); };
const mov = (c: ClipScript, b: string, k: [number, number, number, any?][]) => { for (const [f, x, y, e] of k) c.bone(b).move(f, x, y, e ?? ease.inOut); };
/** rings out from a knock: uneven, each swing smaller and a little quicker */
const ring = (c: ClipScript, b: string, at: number, amp: number, step: number, n: number, end: number) => { const k: V[] = at > 0 ? [[0, 0], [at, 0]] : [[0, 0]]; let f = at, a = amp; for (let i = 0; i < n; i++) { f += Math.max(3, step * (1 - 0.06 * i)); if (f > end - 3) break; k.push([Math.round(f), a]); a *= -0.66; } k.push([end, 0]); rot(c, b, k); };
/** the whole thing gathers itself, springs up, hangs a moment and comes down with weight */
const hop = (c: ClipScript, h = 22, s = 1) => { scl(c, 'body', [[0, 1, 1], [5, 1 + 0.1 * s, 1 - 0.11 * s], [11, 1 - 0.05 * s, 1 + 0.1 * s, ease.out], [20, 1.05, 1.05], [33, 1.06, 1.06], [39, 1 + 0.1 * s, 1 - 0.1 * s, ease.in], [45, 0.985, 1.025], [51, 1, 1]]); mov(c, 'body', [[0, 0, 0], [5, 0, -2], [12, 0, h, ease.out], [20, 0, h * 0.8], [33, 0, h * 0.72], [39, 0, 0, ease.in], [51, 0, 0]]); };
const twinkle = (c: ClipScript, i: number, at: number, s = 1) => { const b = `star${i}`, n = 11; c.slot(b).alpha(0, 0, ease.stepped).alpha(at, 1, ease.stepped).alpha(at + n, 0, ease.stepped); scl(c, b, [[0, 0.01, 0.01], [at, 0.01, 0.01], [at + 4, s, s, ease.out], [at + n, 0.01, 0.01, ease.in]]); rot(c, b, [[at, -20], [at + n, 35]]); };
const fly = (c: ClipScript, i: number, at: number, to: P, n = 16, s = 1) => { const b = `dot${i}`; c.slot(b).alpha(0, 0, ease.stepped).alpha(at, 1, ease.stepped).alpha(at + n, 0, ease.stepped); mov(c, b, [[0, 0, 0], [at, 0, 0], [at + n, to[0], to[1], ease.out]]); scl(c, b, [[0, s, s], [at, s, s], [at + n * 0.6, s * 0.8, s * 0.8], [at + n, 0.02, 0.02]]); };
const thump = (c: ClipScript) => { scl(c, 'body', [[0, 1, 1], [3, 1.05, 0.94], [7, 0.98, 1.03], [11, 1.01, 0.99], [15, 1, 1]]); };
const GREEN: [number, number, number] = [0.66, 0.95, 0.15], EMBER: [number, number, number] = [1, 0.6, 0.12];

const portrait = (about: string, face: P, act: 'gulp' | 'shiver' | 'dizzy' | 'shout', ry = 105): Sym => ({
	about, base: [220, 30], parts: { face: { at: face, map: (x, y) => 0.95 * near(x, y, face, 118, ry, 0.35) * (1 - ss(y, 285, 318)) }, jaw: { at: [face[0] + 12, face[1] + 40], of: 'face', map: (x, y) => 0.8 * near(x, y, [face[0] + 18, face[1] + 58], 48, 40) } },
	stars: [[330, 70], [100, 130]],
	win: (c) => {
		// the picture swings on its nail while he carries on inside it
		rot(c, 'body', [[0, 0], [5, 2], [12, -7, ease.out], [20, 5.5], [28, -4], [36, 2.6], [43, -1.4], [51, 0]]); scl(c, 'body', [[0, 1, 1], [5, 0.96, 0.96], [13, 1.1, 1.1, ease.out], [34, 1.08, 1.08], [51, 1, 1]]);
		if (act === 'gulp') { scl(c, 'face', [[0, 1, 1], [8, 0.95, 1.05], [16, 1.13, 1.1, ease.out], [23, 1.04, 1.02], [31, 1.12, 1.09], [42, 1, 1], [51, 1, 1]]); scl(c, 'jaw', [[0, 1, 1], [16, 1.2, 1.25], [24, 0.95, 0.9], [31, 1.18, 1.2], [42, 1, 1], [51, 1, 1]]); }
		if (act === 'shiver') { mov(c, 'face', [[0, 0, 0], [6, 0, -5], ...Array.from({ length: 9 }, (_, i) => [9 + i * 4, (i % 2 ? -1 : 1) * (6 - i * 0.5), 3 - i * 0.3, ease.linear] as [number, number, number, any]), [51, 0, 0]]); scl(c, 'jaw', [[0, 1, 1], [12, 1.08, 1.22], [40, 1.05, 1.1], [51, 1, 1]]); }
		if (act === 'dizzy') { rot(c, 'face', [[0, 0], [10, 9], [20, -8], [30, 7], [40, -4], [51, 0]]); mov(c, 'face', [[0, 0, 0], [10, -7, 2], [20, 8, 4], [30, -6, 1], [40, 4, 1], [51, 0, 0]]); }
		if (act === 'shout') { scl(c, 'face', [[0, 1, 1], [6, 1.03, 0.94], [13, 1.05, 1.13, ease.out], [32, 1.04, 1.1], [42, 1, 1], [51, 1, 1]]); scl(c, 'jaw', [[0, 1, 1], [6, 1, 0.85], [13, 1.12, 1.4, ease.out], [19, 1.08, 1.25], [26, 1.12, 1.38], [33, 1.05, 1.2], [42, 1, 1], [51, 1, 1]]); }
		twinkle(c, 0, 10, 0.8); twinkle(c, 1, 22, 0.6);
	},
	pass: (c) => { rot(c, 'body', [[0, 0], [20, 1.6], [44, -1.2], [72, 0]]); rot(c, 'face', [[0, 0], [16, -4], [34, -3], [50, 4.5], [72, 0]]); mov(c, 'face', [[0, 0, 0], [16, -5, 1], [34, -5, 0], [50, 5, 2], [72, 0, 0]]); scl(c, 'jaw', [[0, 1, 1], [36, 1, 1], [44, 1.06, 1.14], [54, 0.97, 0.95], [72, 1, 1]]); },
	land: (c) => { thump(c); rot(c, 'body', [[0, 0], [4, 4, ease.out], [8, -2.6], [12, 1.2], [15, 0]]); },
});

const SYMS: Record<string, Sym> = {
	H1: { about: 'gold ring, big emerald', base: [215, 385], parts: { gem: { at: [217, 140], map: (x, y) => near(x, y, [217, 138], 125, 100, 0.55) } }, stars: [[170, 90], [300, 130], [330, 300]],
		win: (c) => { hop(c, 20); rot(c, 'body', [[0, 0], [5, 4], [13, -11, ease.out], [21, 8], [29, -6], [37, 2], [51, 0]]); scl(c, 'gem', [[0, 1, 1], [8, 0.94, 0.94], [15, 1.16, 1.16, ease.out], [23, 1.05, 1.05], [30, 1.13, 1.13], [42, 1, 1], [51, 1, 1]]); twinkle(c, 0, 11, 1.25); twinkle(c, 1, 20, 0.85); twinkle(c, 2, 29, 0.7); },
		pass: (c) => { rot(c, 'body', [[0, 0], [16, -4.5], [36, 3.4], [54, -1.2], [72, 0]]); scl(c, 'gem', [[0, 1, 1], [22, 1.05, 1.05], [40, 1, 1], [72, 1, 1]]); twinkle(c, 0, 18, 1.1); twinkle(c, 1, 34, 0.6); },
		land: (c) => { thump(c); ring(c, 'gem', 1, 3, 4, 3, 15); } },
	H2: { about: 'teal poison bottle with a skull', base: [220, 400], parts: { top: { at: [220, 150], map: (_, y) => 1 - ss(y, 120, 200) }, cork: { at: [220, 100], of: 'top', map: (_, y) => 1 - ss(y, 84, 112) }, tag: { at: [285, 155], map: (x, y) => near(x, y, [318, 196], 62, 60, 0.3) * ss(x, 276, 300) }, skull: { at: [219, 250], map: (x, y) => near(x, y, [219, 250], 82, 82, 0.5) }, chin: { at: [219, 268], of: 'skull', map: (x, y) => near(x, y, [219, 287], 44, 22, 0.1) } }, dots: [[[200, 60], GREEN], [[236, 66], GREEN], [[218, 54], GREEN]],
		win: (c) => { hop(c, 14, 0.9); rot(c, 'body', [[0, 0], [12, -7, ease.out], [20, 6], [28, -5], [36, 2.5], [51, 0]]); rot(c, 'top', [[0, 0], [14, -5], [22, 5], [30, -4], [40, 1], [51, 0]]); mov(c, 'cork', [[0, 0, 0], [7, 0, -3], [12, 0, 15, ease.out], [17, 0, 3], [23, 0, 11], [29, 0, 1], [51, 0, 0]]);
			scl(c, 'skull', [[0, 1, 1], [8, 0.95, 0.95], [14, 1.22, 1.22, ease.out], [34, 1.18, 1.18], [44, 1, 1], [51, 1, 1]]); mov(c, 'chin', [[0, 0, 0], [13, 0, -8, ease.out], [17, 0, 0], [21, 0, -8], [25, 0, 0], [29, 0, -7], [34, 0, 0], [51, 0, 0]]); ring(c, 'tag', 6, 20, 7, 6, 51); fly(c, 0, 12, [-46, 62], 18, 0.9); fly(c, 1, 15, [40, 72], 17, 0.7); fly(c, 2, 20, [-6, 84], 20, 1); },
		pass: (c) => { rot(c, 'top', [[0, 0], [18, 2.4], [40, -2], [72, 0]]); scl(c, 'skull', [[0, 1, 1], [26, 1, 1], [32, 1.08, 1.08], [56, 1.07, 1.07], [66, 1, 1], [72, 1, 1]]); mov(c, 'chin', [[0, 0, 0], [32, 0, 0], [36, 0, -6], [40, 0, 0], [45, 0, -6], [49, 0, 0], [72, 0, 0]]); ring(c, 'tag', 0, 9, 9, 6, 72); },
		land: (c) => { thump(c); ring(c, 'tag', 0, 14, 4, 3, 15); mov(c, 'cork', [[0, 0, 0], [4, 0, 6], [8, 0, -1], [15, 0, 0]]); } },
	H3: { about: 'green martini with an olive', base: [215, 395], parts: { bowl: { at: [215, 260], map: (_, y) => 1 - ss(y, 235, 320) }, olive: { at: [285, 130], of: 'bowl', map: (x, y) => near(x, y, [290, 112], 78, 70, 0.45) * ss(x, 215, 262) }, pick: { at: [300, 100], of: 'olive', map: (x, y) => ss(x - y, 215, 275) }, wine: { at: [212, 165], of: 'bowl', map: (x, y) => near(x, y, [200, 168], 95, 42, 0.2) * (1 - ss(x, 226, 260)) } }, dots: [[[170, 130], GREEN], [[230, 124], GREEN], [[200, 120], GREEN]], stars: [[95, 90]],
		win: (c) => { hop(c, 18, 0.85); rot(c, 'body', [[0, 0], [6, 5], [14, -9, ease.out], [23, 8], [31, -5], [39, 2], [51, 0]]); rot(c, 'bowl', [[0, 0], [9, 3], [17, -4], [26, 4], [35, -2], [51, 0]]); rot(c, 'wine', [[0, 0], [9, -9], [17, 11], [26, -10], [35, 6], [44, -2], [51, 0]]); mov(c, 'wine', [[0, 0, 0], [13, 0, 6], [22, 0, -2], [30, 0, 4], [51, 0, 0]]); mov(c, 'olive', [[0, 0, 0], [7, 0, -5], [14, 2, 17, ease.out], [22, 0, -3], [30, 0, 7], [40, 0, 0], [51, 0, 0]]); rot(c, 'pick', [[0, 0], [15, 14], [24, -10], [33, 6], [51, 0]]); fly(c, 0, 13, [-40, 74], 18, 0.8); fly(c, 1, 16, [18, 88], 18, 0.65); fly(c, 2, 21, [-12, 70], 17, 0.9); twinkle(c, 0, 24, 0.8); },
		pass: (c) => { rot(c, 'body', [[0, 0], [18, -3], [42, 2.6], [72, 0]]); rot(c, 'wine', [[0, 0], [14, 4], [30, -5], [48, 4], [72, 0]]); mov(c, 'olive', [[0, 0, 0], [16, 0, 5], [32, 0, -1], [48, 0, 3.4], [72, 0, 0]]); rot(c, 'pick', [[0, 0], [20, 5], [42, -4], [72, 0]]); twinkle(c, 0, 30, 0.8); },
		land: (c) => { thump(c); rot(c, 'wine', [[0, 0], [4, 8], [8, -5], [15, 0]]); mov(c, 'olive', [[0, 0, 0], [4, 0, 8, ease.out], [9, 0, -2], [15, 0, 0]]); } },
	H4: { about: 'gold pocket watch', base: [245, 30], parts: { loop: { at: [250, 110], map: (x, y) => 1 - ss(y, 88, 126) }, chain: { at: [325, 125], map: (x, y) => ss(x, 296 + Math.max(0, y - 150) * 0.16, 338 + Math.max(0, y - 150) * 0.1) * ss(y, 118, 170) * (y < 345 ? 1 : ss(x, 296, 325)) }, hour: { at: [190, 258], layer: 'hour' }, minute: { at: [190, 258], layer: 'minute' }, hub: { at: [190, 258], layer: 'hub' } }, stars: [[90, 170], [300, 330]],
		win: (c) => { rot(c, 'body', [[0, 0], [6, 4], [14, -12, ease.out], [24, 10], [33, -6], [42, 2.4], [51, 0]]); scl(c, 'body', [[0, 1, 1], [5, 0.95, 0.95], [13, 1.1, 1.1, ease.out], [34, 1.08, 1.08], [51, 1, 1]]); rot(c, 'minute', [[0, 0], [5, 12], [46, -1080, ease.inOut], [51, -1080]]); rot(c, 'hour', [[0, 0], [5, 6], [46, -360, ease.inOut], [51, -360]]); ring(c, 'chain', 5, 9, 8, 5, 51); twinkle(c, 0, 12, 1); twinkle(c, 1, 27, 0.8); },
		pass: (c) => { rot(c, 'body', [[0, 0], [18, 5], [38, -4], [56, 1.6], [72, 0]]); rot(c, 'minute', [[0, 0], [10, 0], [16, -33, ease.out], [20, -30], [30, -30], [36, -63, ease.out], [40, -60], [50, -60], [66, -360, ease.inOut], [72, -360]]); ring(c, 'chain', 3, 5, 11, 5, 72); twinkle(c, 0, 24, 0.8); },
		land: (c) => { scl(c, 'body', [[0, 1, 1], [4, 1.03, 0.96], [9, 0.99, 1.02], [15, 1, 1]]); rot(c, 'body', [[0, 0], [4, 4], [9, -2], [15, 0]]); ring(c, 'chain', 0, 8, 4, 3, 15); } },
	L1: { about: 'pearl necklace', base: [220, 40], parts: { low: { at: [220, 60], map: (_, y) => ss(y, 60, 250) }, drop: { at: [223, 290], of: 'low', map: (x, y) => near(x, y, [222, 355], 62, 85, 0.5) * ss(y, 275, 305) } }, stars: [[120, 150], [320, 220]],
		win: (c) => { scl(c, 'body', [[0, 1, 1], [5, 0.96, 0.96], [13, 1.1, 1.1, ease.out], [34, 1.08, 1.08], [51, 1, 1]]); rot(c, 'low', [[0, 0], [6, 5], [14, -14, ease.out], [23, 11], [32, -8], [41, 3.5], [51, 0]]); rot(c, 'drop', [[0, 0], [9, 12], [18, -30], [27, 24], [36, -17], [44, 7], [51, 0]]); scl(c, 'low', [[0, 1, 1], [14, 0.97, 1.05], [23, 1.03, 0.98], [32, 1, 1.02], [51, 1, 1]]); twinkle(c, 0, 12, 0.9); twinkle(c, 1, 24, 0.8); },
		pass: (c) => { rot(c, 'low', [[0, 0], [17, 4], [38, -3.2], [57, 1.3], [72, 0]]); rot(c, 'drop', [[0, 0], [21, 10], [42, -8], [61, 3], [72, 0]]); twinkle(c, 0, 26, 0.7); },
		land: (c) => { scl(c, 'body', [[0, 1, 1], [4, 1.02, 0.96], [9, 0.99, 1.02], [15, 1, 1]]); ring(c, 'drop', 0, 16, 4, 3, 15); } },
	L2: { about: 'black rose', base: [220, 395], parts: { head: { at: [220, 290], map: (x, y) => 1 - ss(y, 285, 335) }, inner: { at: [235, 160], of: 'head', map: (x, y) => near(x, y, [232, 145], 118, 105, 0.25) }, petL: { at: [150, 285], of: 'head', map: (x, y) => ss(-x, -140, -70) * ss(y, 110, 160) * (1 - ss(y, 275, 325)) }, petR: { at: [310, 285], of: 'head', map: (x, y) => ss(x, 300, 365) * ss(y, 110, 160) * (1 - ss(y, 290, 330)) }, leafL: { at: [170, 325], map: (x, y) => ss(-x, -172, -110) * ss(y, 262, 300) }, leafR: { at: [250, 325], map: (x, y) => ss(x, 262, 320) * ss(y, 290, 325) } },
		win: (c) => { scl(c, 'body', [[0, 1, 1], [6, 1.05, 0.92], [14, 0.99, 1.07, ease.out], [34, 1.02, 1.05], [42, 1.02, 0.98], [51, 1, 1]]); scl(c, 'inner', [[0, 1, 1], [7, 0.93, 0.93], [17, 1.14, 1.14, ease.out], [26, 1.08, 1.08], [34, 1.14, 1.14], [44, 1, 1], [51, 1, 1]]); rot(c, 'inner', [[0, 0], [7, 8], [17, -10, ease.out], [34, -6], [46, 0], [51, 0]]); rot(c, 'head', [[0, 0], [12, -4], [22, 4], [32, -3], [51, 0]]); rot(c, 'petL', [[0, 0], [7, -5], [16, 9, ease.out], [26, 6], [35, 10], [46, 0], [51, 0]]); rot(c, 'petR', [[0, 0], [7, 5], [17, -9, ease.out], [27, -6], [36, -10], [46, 0], [51, 0]]); rot(c, 'leafL', [[0, 0], [9, 8], [19, -12], [29, 7], [39, -4], [51, 0]]); rot(c, 'leafR', [[0, 0], [10, -8], [20, 12], [30, -7], [40, 4], [51, 0]]); },
		pass: (c) => { scl(c, 'inner', [[0, 1, 1], [28, 1.06, 1.06], [50, 1.01, 1.01], [72, 1, 1]]); rot(c, 'head', [[0, 0], [20, -2.2], [46, 2], [72, 0]]); rot(c, 'petL', [[0, 0], [26, 5], [54, -1], [72, 0]]); rot(c, 'petR', [[0, 0], [30, -5], [56, 1], [72, 0]]); rot(c, 'leafL', [[0, 0], [18, -5], [44, 4], [72, 0]]); rot(c, 'leafR', [[0, 0], [24, 5], [50, -3], [72, 0]]); },
		land: (c) => { thump(c); rot(c, 'petL', [[0, 0], [5, 6], [10, -2], [15, 0]]); rot(c, 'petR', [[0, 0], [5, -6], [10, 2], [15, 0]]); } },
	L3: { about: 'lit cigar', base: [220, 225], parts: { ember: { at: [85, 290], map: (x, y) => near(x, y, [78, 296], 66, 60, 0.45) }, tail: { at: [290, 190], map: (x, y) => ss(x - y, 40, 190) } }, dots: [[[75, 285], EMBER], [[95, 300], EMBER], [[62, 300], EMBER]],
		win: (c) => { scl(c, 'body', [[0, 1, 1], [5, 0.95, 0.95], [13, 1.11, 1.11, ease.out], [34, 1.08, 1.08], [51, 1, 1]]); rot(c, 'body', [[0, 0], [6, 7], [14, -14, ease.out], [24, 10], [33, -6], [42, 2.4], [51, 0]]); scl(c, 'ember', [[0, 1, 1], [8, 0.9, 0.9], [15, 1.24, 1.24, ease.out], [21, 1.08, 1.08], [27, 1.2, 1.2], [36, 1.04, 1.04], [51, 1, 1]]); rot(c, 'tail', [[0, 0], [16, 5], [26, -4], [36, 2], [51, 0]]); fly(c, 0, 13, [-26, 66], 18, 0.55); fly(c, 1, 17, [30, 78], 18, 0.45); fly(c, 2, 24, [-44, 46], 16, 0.5); },
		pass: (c) => { rot(c, 'body', [[0, 0], [20, -4], [46, 3], [72, 0]]); scl(c, 'ember', [[0, 1, 1], [14, 1.1, 1.1], [24, 1.02, 1.02], [36, 1.13, 1.13], [50, 1, 1], [72, 1, 1]]); fly(c, 0, 16, [-12, 52], 20, 0.4); fly(c, 1, 36, [16, 58], 20, 0.36); },
		land: (c) => { scl(c, 'body', [[0, 1, 1], [4, 1.03, 0.95], [9, 0.99, 1.02], [15, 1, 1]]); rot(c, 'body', [[0, 0], [4, 5], [9, -2.5], [15, 0]]); } },
	L4: { about: 'love letter with a heart seal', base: [220, 360], parts: { seal: { at: [222, 222], map: (x, y) => near(x, y, [222, 222], 108, 104, 0.6) }, top: { at: [220, 220], map: (_, y) => 1 - ss(y, 90, 210) } }, stars: [[255, 170]],
		win: (c) => { hop(c, 18); rot(c, 'body', [[0, 0], [5, 4], [13, -9, ease.out], [22, 7], [31, -4.5], [40, 1.6], [51, 0]]); scl(c, 'seal', [[0, 1, 1], [9, 0.9, 0.9], [14, 1.26, 1.26, ease.out], [19, 1.06, 1.06], [23, 1.24, 1.24, ease.out], [30, 1.04, 1.04], [34, 1.16, 1.16, ease.out], [43, 1, 1], [51, 1, 1]]); mov(c, 'top', [[0, 0, 0], [6, 0, -5], [13, 4, 7], [22, -4, 1], [31, 3, 2], [51, 0, 0]]); twinkle(c, 0, 15, 0.8); },
		pass: (c) => { rot(c, 'body', [[0, 0], [22, -2.6], [48, 2.2], [72, 0]]); scl(c, 'seal', [[0, 1, 1], [20, 1, 1], [25, 1.12, 1.12, ease.out], [31, 1.01, 1.01], [36, 1.1, 1.1, ease.out], [46, 1, 1], [72, 1, 1]]); },
		land: (c) => { thump(c); mov(c, 'top', [[0, 0, 0], [4, 0, -5], [9, 0, 2], [15, 0, 0]]); } },
	S: { about: 'bonus coffin, lid ajar on green light', base: [220, 405], points: 130, parts: { lid: { at: [52, 220], map: () => 1 }, word: { at: [185, 220], of: 'lid', map: (x, y) => near(x, y, [185, 222], 118, 62, 0.72) } }, stars: [[130, 40], [300, 190], [80, 330]], dots: [[[315, 120], GREEN], [[325, 210], GREEN], [[305, 300], GREEN]],
		win: (c) => { hop(c, 16, 0.8); rot(c, 'body', [[0, 0], [10, 4], [16, -5], [22, 5], [28, -4], [34, 3], [41, -1], [51, 0]]); scl(c, 'lid', [[0, 1, 1], [7, 1.06, 1], [15, 0.84, 0.99, ease.out], [21, 0.9, 0.995], [27, 0.83, 0.99], [34, 0.88, 0.995], [43, 1.04, 1, ease.in], [47, 0.98, 1], [51, 1, 1]]); scl(c, 'word', [[0, 1, 1], [14, 1.16, 1.12], [34, 1.13, 1.1], [44, 1, 1], [51, 1, 1]]); twinkle(c, 0, 12, 1); twinkle(c, 1, 20, 0.9); twinkle(c, 2, 28, 0.7); fly(c, 0, 15, [60, 54], 18, 0.8); fly(c, 1, 18, [66, 24], 18, 0.65); fly(c, 2, 23, [58, 66], 18, 0.75); },
		pass: (c) => { scl(c, 'lid', [[0, 1, 1], [12, 1, 1], [26, 0.9, 0.995], [34, 0.92, 0.995], [40, 0.885, 0.994], [52, 0.91, 0.995], [57, 1.03, 1, ease.in], [62, 0.99, 1], [72, 1, 1]]); rot(c, 'body', [[0, 0], [55, 0], [58, -1.6], [63, 1], [72, 0]]); twinkle(c, 0, 24, 0.8); },
		land: (c) => { thump(c); scl(c, 'lid', [[0, 1, 1], [4, 0.9, 1, ease.out], [9, 1.03, 1], [15, 1, 1]]); } },
	W1: portrait('the banker, poisoned', [215, 175], 'gulp'), W2: portrait('the hunter, clawed', [205, 180], 'shiver'), W3: portrait('the dancer, seeing stars', [205, 180], 'dizzy'), W4: portrait('the racing driver, blown up', [215, 175], 'shout'),
	W5: portrait('the magician, sawn', [225, 180], 'shout'), W6: portrait('the strongman, bursting', [225, 170], 'shout'), W7: portrait('the captain, drowned', [215, 185], 'gulp'),
};

const only = process.argv[2];
for (const [id, s] of Object.entries(SYMS)) {
	if (only && id !== only) continue;
	const art = readLayers(join(import.meta.dirname, 'layers', id)), L = (n: string) => art.layers.find((l) => l.name === n)!;
	const rig = new RigBuilder(id.toLowerCase(), art, [220, 220]); rig.frame = [0, 0, 440, 440];
	rig.bone({ name: 'root', parent: null, at: [220, 220] }); rig.bone({ name: 'body', parent: 'root', at: s.base });
	for (const [n, p] of Object.entries(s.parts)) rig.bone({ name: n, parent: p.of ?? 'body', at: p.at });
	const body = L('body'), m = outlineMesh(body.image, { budget: s.points ?? 110 }), vb: number[] = [], vv: number[] = [];
	for (const [px, py] of m.points) {
		const x = px + body.x, y = py + body.y, w: W = { body: 1 };
		// (a part takes its share from the one it belongs to, and from the rest)
		for (const [n, p] of Object.entries(s.parts)) { const k = p.map?.(x, y) ?? 0; if (k > 0.004) { for (const b in w) w[b] *= 1 - k; w[n] = (w[n] ?? 0) + k; } }
		const e = Object.entries(w).filter(([, k]) => k > 0.004).sort((a, b) => b[1] - a[1]).slice(0, 5), sum = e.reduce((t, [, k]) => t + k, 0);
		vb.push(e.length); for (const [b, k] of e) { const at = rig.boneAt(b).at; vb.push(rig.bones.findIndex((o) => o.name === b)); vv.push(x - at[0], -(y - at[1]), k / sum); }
	}
	if (L('box')) rig.region('box', L('box'), 'body');
	rig.images.push({ name: 'body', image: body.image, noTrim: true });
	(rig as any).addSlot('body', 'root', 'body', { type: 'mesh', vertexCount: m.points.length, bones: vb, vertices: vv, uvs: m.uvs, triangles: m.triangles, hull: m.hull, width: body.image.width, height: body.image.height, path: 'body' });
	for (const [n, p] of Object.entries(s.parts)) if (p.layer) rig.region(n, L(p.layer), n);
	(s.dots ?? []).forEach(([at, col], i) => { rig.bone({ name: `dot${i}`, parent: 'body', at, inherit: 'noScale' }); rig.sprite(`dot${i}`, L('dot').image, 'dot', `dot${i}`, { alpha: 0, shareImage: i > 0 } as any); (rig.slots.at(-1) as any).color = [...col, 0]; });
	(s.stars ?? []).forEach((at, i) => { rig.bone({ name: `star${i}`, parent: 'body', at, inherit: 'noScale' }); rig.sprite(`star${i}`, L('star').image, 'star', `star${i}`, { alpha: 0, shareImage: i > 0 } as any); });
	const data = fromL2dJson(rig.doc([])), o = (f: number, category: string) => ({ frames: f, category, kind: 'symbol', rig: data }) as any;
	const A: Authored[] = [clip('land', o(15, 'land'), (c) => { c.intent(`${s.about}: settles as it lands`); s.land(c); }), clip('win', o(51, 'win'), (c) => { c.intent(`${s.about}: celebrates a win`); s.win(c); }), clip('pass', o(72, 'other'), (c) => { c.intent(`${s.about}: passes the time`); s.pass(c); })];
	const out = join(import.meta.dirname, 'out', id); mkdirSync(out, { recursive: true });
	console.log(rig.write(out, [new Clip('static', 0), ...A.map((a) => a.clip)]).summary, m.points.length, 'points');
}
