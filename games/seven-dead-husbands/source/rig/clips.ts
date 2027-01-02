// The Widow's moves. Every joint turn passes `turn`, which stops the build past what a person could do from the drawn pose.
// Signs are the picture's: + is counter-clockwise. Her head and chest lean toward the reels (her right of the picture) with -.
import { type Authored, clip, type ClipScript } from '../../src/author/dsl.ts';
import type { SkeletonData } from '../../runtime/core/data.ts';
import { ease } from '../../src/author/clip.ts';

export const LIMIT: Record<string, [number, number]> = {
	hip: [-2.5, 2.5], chest: [-4.5, 4.5], head: [-7, 7], face: [-2, 2],
	shoulder_l: [-16, 5], elbow_l: [-20, 12], hand_l: [-18, 18],      // the free arm: out and up is -
	shoulder_r: [-10, 15], elbow_r: [-14, 26], hand_r: [-34, 16],     // the glass arm: up is +; the wrist keeps the glass level
};
export const used: Record<string, [number, number]> = {};
type Key = [f: number, v: number, e?: any];
function turn(c: ClipScript, bone: string, keys: Key[]) {
	const [lo, hi] = LIMIT[bone], u = (used[bone] ??= [0, 0]);
	for (const [f, v, e] of keys) { if (v < lo - 1e-6 || v > hi + 1e-6) throw new Error(`${bone} ${v}: past ${lo}..${hi}`); u[0] = Math.min(u[0], v); u[1] = Math.max(u[1], v); c.bone(bone).rotate(f, v, e ?? ease.inOut); }
}
const go = (c: ClipScript, bone: string, keys: [f: number, x: number, y: number, e?: any][]) => { for (const [f, x, y, e] of keys) c.bone(bone).move(f, x, y, e ?? ease.inOut); };
const size = (c: ClipScript, bone: string, keys: [f: number, sx: number, sy: number, e?: any][]) => { for (const [f, a, b, e] of keys) c.bone(bone).scale(f, a, b, e ?? ease.inOut); };
/** a face shown from one frame to another (a drawing swapped in, never faded) */
const show = (c: ClipScript, face: string, spans: [number, number][]) => { c.slot(face).alpha(0, 0, ease.stepped); for (const [a, b] of spans) c.slot(face).alpha(a, 1, ease.stepped).alpha(b, 0, ease.stepped); };
const blink = (at: number): { half: [number, number][]; blink: [number, number][] } => ({ half: [[at, at + 1], [at + 4, at + 6]], blink: [[at + 1, at + 4]] });
/** the soft parts answer whatever the body does */
const soft = (c: ClipScript) => {
	c.physics('hair_l', { preset: 'hair.soft', limit: { rotate: 7 } }); c.physics('hair_r', { preset: 'hair.soft', freq: 1.9, limit: { rotate: 4.5 } });
	c.physics('ear', { preset: 'prop.loose', limit: { rotate: 16 } }); c.physics('hat', { preset: 'prop.stiff', limit: { rotate: 3 } });
	c.physics('pearls', { preset: 'prop.loose', freq: 1.7, limit: { rotate: 5 } });
};
/** The gown's two sides: a slow spring pulled along by the hips, moving sideways only, so the hem stays on the floor. */
function gown(c: ClipScript, hips: [f: number, x: number, y: number, e?: any][], frames: number, loop: boolean) {
	const at = (f: number) => { let i = 0; while (i < hips.length - 2 && hips[i + 1][0] <= f) i++; const [a, x0] = hips[i], [b, x1] = hips[i + 1], t = Math.min(1, Math.max(0, (f - a) / (b - a))); return x0 + (x1 - x0) * t * t * (3 - 2 * t); };
	for (const [bone, hz, z, gain] of [['sk_l', 0.95, 0.32, 0.9], ['sk_l2', 0.8, 0.28, 1.9], ['sk_r', 1.05, 0.34, 0.8], ['sk_r2', 0.9, 0.3, 1.5]] as const) {
		const w = 2 * Math.PI * hz, dt = 1 / 120, n = frames * 4, pos: number[] = []; let x = 0, v = 0;
		for (let k = loop ? -3 * n : 0; k <= n; k++) { const h = at((((k / 4) % frames) + frames) % frames); v += (w * w * (h - x) - 2 * z * w * v) * dt; x += v * dt; if (k >= 0) pos[k] = x - h; }
		const end = loop ? 0 : 20, t = c.bone(bone);
		for (let f = 0; f <= frames; f += 6) { const g = end ? Math.min(1, (frames - f) / end) : 1; t.move(f, (loop && f === frames ? pos[0] : pos[f * 4]) * gain * g * (2 - g), 0, ease.inOut); }
	}
}

export function widowClips(rig: SkeletonData): Authored[] {
	const idle = clip('idle', { frames: 210, category: 'idle', kind: 'character', rig, loop: true }, (c) => {
		c.intent('A glamorous widow stands by the reels, breathing, shifting her weight slowly from hip to hip, tilting her head and swirling her green martini; she blinks now and then.');
		const hips: [number, number, number, any?][] = [[0, 0, 0], [52, 9, -3], [104, 1, 0], [150, -7, -2], [210, 0, 0]]; go(c, 'hip', hips);
		turn(c, 'hip', [[0, 0], [54, -1.3], [106, 0.1], [152, 1.1], [210, 0]]);
		turn(c, 'chest', [[0, 0], [60, 1.9], [112, -0.3], [158, -1.7], [210, 0]]);
		size(c, 'chest', [[0, 1, 1], [34, 1.008, 1.02], [70, 1, 1.001], [108, 1.007, 1.017], [143, 1, 1], [178, 1.005, 1.013], [210, 1, 1]]);
		go(c, 'bust', [[0, 0, 0], [37, 1, 3.5], [74, 0, 0], [111, 1, 3], [147, 0, 0], [181, 0.6, 2.2], [210, 0, 0]]);
		turn(c, 'head', [[0, 0], [44, 3], [88, 1.6], [128, -3.6], [176, -2.2], [210, 0]]);
		go(c, 'face', [[0, 0, 0], [48, -3, 0.5], [90, -2, 0], [130, 4, -1.5], [178, 3, -1], [210, 0, 0]]);
		turn(c, 'shoulder_r', [[0, 0], [40, 2.4], [84, -0.8], [124, 2], [170, -1], [210, 0]]);
		turn(c, 'elbow_r', [[0, 0], [44, 3.6], [90, -2], [130, 4], [174, -1.4], [210, 0]]);
		turn(c, 'hand_r', [[0, 0], [30, -5], [50, 3], [72, -4.5], [96, 2.5], [128, -6], [150, 1], [176, 2.4], [210, 0]]);
		turn(c, 'shoulder_l', [[0, 0], [46, -2.6], [100, 0.4], [150, -3], [210, 0]]);
		turn(c, 'elbow_l', [[0, 0], [54, -3.5], [108, 1], [158, -3.8], [210, 0]]);
		turn(c, 'hand_l', [[0, 0], [64, 5], [116, -2], [168, 5.5], [210, 0]]);
		const a = blink(58), b = blink(146);
		show(c, 'half', [...a.half, ...b.half, [152, 176]]); show(c, 'blink', [...a.blink, ...b.blink]);
		gown(c, hips, 210, true);
		soft(c);
	});

	const toast = clip('win_small', { frames: 72, category: 'win', kind: 'character', rig }, (c) => {
		c.intent('A small win: she dips, lifts her martini in a toast toward the reels, gives a slow wink, and settles back.');
		const hips: [number, number, number, any?][] = [[0, 0, 0], [7, -5, -7, ease.inOut], [18, 9, 2, ease.out], [42, 11, 1], [60, -1, -1], [72, 0, 0]]; go(c, 'hip', hips);
		turn(c, 'hip', [[0, 0], [7, 0.8], [18, -1.8, ease.out], [42, -2], [60, 0.2], [72, 0]]);
		turn(c, 'chest', [[0, 0], [7, 1.6], [19, -2, ease.out], [42, -2.6], [60, 0.4], [72, 0]]);
		size(c, 'chest', [[0, 1, 1], [7, 1.006, 0.985], [18, 1.004, 1.024, ease.out], [42, 1.003, 1.016], [60, 1, 0.998], [72, 1, 1]]);
		go(c, 'bust', [[0, 0, 0], [8, 0, -3], [20, 1, 5, ease.out], [27, 0, -2], [34, 0, 1.2], [44, 0, 0], [72, 0, 0]]);
		turn(c, 'head', [[0, 0], [8, 2.4], [21, -4.5, ease.out], [42, -5.6], [62, 0.6], [72, 0]]);
		go(c, 'face', [[0, 0, 0], [8, -2, -1], [21, 5, 1, ease.out], [42, 6, 0], [62, -0.5, 0], [72, 0, 0]]);
		turn(c, 'shoulder_r', [[0, 0], [7, -4], [19, 11, ease.out], [26, 9], [42, 10], [60, -1], [72, 0]]);
		turn(c, 'elbow_r', [[0, 0], [9, -6], [21, 19, ease.out], [28, 15.5], [42, 17], [62, -1.6], [72, 0]]);
		turn(c, 'hand_r', [[0, 0], [9, 8], [22, -24, ease.out], [30, -18], [42, -21], [63, 2], [72, 0]]);
		turn(c, 'shoulder_l', [[0, 0], [9, 2], [22, -6, ease.out], [42, -5], [62, 0.5], [72, 0]]);
		turn(c, 'elbow_l', [[0, 0], [11, 3], [25, -7, ease.out], [42, -6], [63, 0.8], [72, 0]]);
		turn(c, 'hand_l', [[0, 0], [13, 6], [28, -9, ease.out], [44, -5], [64, 2], [72, 0]]);
		show(c, 'half', [[6, 9], [25, 27], [39, 50]]); show(c, 'wink', [[27, 39]]);
		gown(c, hips, 72, false);
		soft(c);
	});

	const big = clip('win_big', { frames: 108, category: 'win', kind: 'character', rig }, (c) => {
		c.intent('A big win: she throws her head back laughing with delight, glass high and free arm swept out, shoulders shaking with laughter, swaying her hips, then settles with a smirk.');
		const hips: [number, number, number, any?][] = [[0, 0, 0], [8, -7, -10], [20, 13, 4, ease.out], [36, 4, -3], [50, -11, 2], [66, 6, -2], [84, -2, 0], [108, 0, 0]]; go(c, 'hip', hips);
		turn(c, 'hip', [[0, 0], [8, 1.2], [20, -2.4, ease.out], [50, 2.2], [66, -1], [84, 0.3], [108, 0]]);
		turn(c, 'chest', [[0, 0], [8, -3], [21, 4, ease.out], [27, 2.4], [33, 4], [39, 2.2], [45, 3.5], [54, 0.6], [70, 1.6], [88, -0.3], [108, 0]]);
		size(c, 'chest', [[0, 1, 1], [8, 1.012, 0.975], [20, 1, 1.035, ease.out], [26, 1.008, 1.006], [32, 1, 1.03], [38, 1.007, 1.004], [44, 1, 1.024], [52, 1.004, 1.002], [60, 1, 1.014], [84, 1, 1], [108, 1, 1]]);
		go(c, 'bust', [[0, 0, 0], [9, 0, -5], [22, 1, 7, ease.out], [28, 0, -4], [34, 0, 5], [40, 0, -3], [46, 0, 3.4], [54, 0, -1.6], [64, 0, 1], [80, 0, 0], [108, 0, 0]]);
		turn(c, 'head', [[0, 0], [9, -4], [22, 6.5, ease.out], [28, 4.6], [34, 6.8], [40, 4.4], [47, 6], [60, 1.5], [76, -3.4], [92, -2.4], [108, 0]]);
		go(c, 'face', [[0, 0, 0], [9, 3, -4], [22, -2, 6, ease.out], [47, -1, 5], [62, 1, 1], [76, 4, -1], [92, 3, -1], [108, 0, 0]]);
		turn(c, 'shoulder_r', [[0, 0], [9, -7], [21, 15, ease.out], [30, 12], [38, 14], [50, 11], [70, 4], [88, -1], [108, 0]]);
		turn(c, 'elbow_r', [[0, 0], [11, -9], [23, 25, ease.out], [32, 20], [40, 24], [52, 18], [72, 6], [90, -1.6], [108, 0]]);
		turn(c, 'hand_r', [[0, 0], [11, 11], [24, -32, ease.out], [33, -24], [41, -31], [54, -22], [74, -9], [91, 2.4], [108, 0]]);
		turn(c, 'shoulder_l', [[0, 0], [10, 4], [24, -15, ease.out], [34, -12], [48, -14], [64, -7], [84, 0.8], [108, 0]]);
		turn(c, 'elbow_l', [[0, 0], [12, 8], [27, -19, ease.out], [37, -14], [51, -17], [68, -7], [88, 1.4], [108, 0]]);
		turn(c, 'hand_l', [[0, 0], [14, 12], [30, -17, ease.out], [40, -9], [54, -15], [72, -3], [92, 3], [108, 0]]);
		show(c, 'half', [[7, 10], [66, 86]]); show(c, 'blink', [[10, 13], [62, 66]]); show(c, 'laugh', [[13, 62]]);
		gown(c, hips, 108, false);
		soft(c);
	});

	const down = clip('letdown', { frames: 84, category: 'near_miss', kind: 'character', rig }, (c) => {
		c.intent('Nothing this time: unimpressed, she sags onto one hip, turns her face away with a pout and an eye roll, flicks her free hand, then gathers herself.');
		const hips: [number, number, number, any?][] = [[0, 0, 0], [14, -10, -7], [46, -11, -6], [66, 2, 0], [84, 0, 0]]; go(c, 'hip', hips);
		turn(c, 'hip', [[0, 0], [14, 2.1], [46, 2.3], [66, -0.4], [84, 0]]);
		turn(c, 'chest', [[0, 0], [16, -1.2], [46, -1.6], [67, 0.5], [84, 0]]);
		size(c, 'chest', [[0, 1, 1], [7, 1.004, 1.02], [20, 1.006, 0.976], [46, 1.005, 0.982], [66, 1, 1.006], [84, 1, 1]]);
		turn(c, 'head', [[0, 0], [7, -1], [18, 5.6], [32, 4.4], [46, 5.4], [66, -0.8], [84, 0]]);
		go(c, 'face', [[0, 0, 0], [18, -6, 2], [46, -6, 2.5], [66, 1, 0], [84, 0, 0]]);
		turn(c, 'shoulder_r', [[0, 0], [18, -7], [46, -6], [68, 0.8], [84, 0]]);
		turn(c, 'elbow_r', [[0, 0], [20, -10], [46, -9], [69, 1.2], [84, 0]]);
		turn(c, 'hand_r', [[0, 0], [20, 14], [46, 12], [70, -2], [84, 0]]);
		turn(c, 'shoulder_l', [[0, 0], [14, 2], [25, -8, ease.out], [46, -4], [68, 0.5], [84, 0]]);
		turn(c, 'elbow_l', [[0, 0], [16, 8], [27, -14, ease.out], [46, -6], [69, 1], [84, 0]]);
		turn(c, 'hand_l', [[0, 0], [18, 16], [29, -16, ease.out], [40, 2], [52, -3], [70, 1], [84, 0]]);
		show(c, 'blink', [[9, 12], [56, 59]]); show(c, 'half', [[8, 9], [55, 56], [59, 61]]); show(c, 'pout', [[12, 55]]);
		gown(c, hips, 84, false);
		soft(c);
	});
	return [idle, toast, big, down];
}
