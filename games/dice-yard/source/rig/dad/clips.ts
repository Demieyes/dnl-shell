// Dice Dad's acting. + turns counter-clockwise on the screen; y is up. 30 pictures a second here, drawn at the screen's own rate.
import { type Authored, clip, type ClipScript } from '../../src/author/dsl.ts'; import type { SkeletonData } from '../../runtime/core/data.ts'; import { ease } from '../../src/author/clip.ts';
type K1 = [number, number, any?]; type K2 = [number, number, number, any?];
const rot = (c: ClipScript, b: string, k: K1[]) => { for (const [f, v, e] of k) c.bone(b).rotate(f, v, e ?? ease.inOut); };
const mov = (c: ClipScript, b: string, k: K2[]) => { for (const [f, x, y, e] of k) c.bone(b).move(f, x, y, e ?? ease.inOut); };
const scl = (c: ClipScript, b: string, k: K2[]) => { for (const [f, x, y, e] of k) c.bone(b).scale(f, x, y, e ?? ease.inOut); };
const FACES = ['happy', 'open', 'look', 'up', 'shut', 'sad', 'wow'];
/** which pair of eyes is drawn from which picture on */
const eyes = (c: ClipScript, k: [number, string][]) => { for (const n of FACES) { const s = c.slot(`eyes_${n}`); let on = -1; k.forEach(([f, v], i) => { const a = v === n ? 1 : 0; if (a !== on) { s.alpha(f, a, ease.stepped); on = a; } }); } };
const show = (c: ClipScript, slot: string, k: [number, number][]) => { for (const [f, a] of k) c.slot(slot).alpha(f, a, ease.stepped); };
const loose = (c: ClipScript, flap = true) => {
	c.physics('belly', { freq: 2.1, damping: 0.16, move: 0.8, rotate: 0.5, limit: { move: 16, rotate: 5 } } as any);
	c.physics('tail_r', { preset: 'cloth.light', limit: { rotate: 16, shear: 5 } }); c.physics('tail_l', { preset: 'cloth.heavy', limit: { rotate: 6, shear: 3 } });
	c.physics('comb', { preset: 'hair.soft', freq: 3, limit: { rotate: 16 } }); c.physics('hen_tail', { preset: 'prop.loose', limit: { rotate: 12 } });
};
/** flaps: how many, from when, how wide */
const flap = (c: ClipScript, from: number, n: number, wide: number, end: number) => { const k: K1[] = [[0, 0], [from, 0]]; for (let i = 0; i < n; i++) k.push([from + 3 + i * 6, -wide * (1 - i * 0.06), ease.out], [from + 6 + i * 6, wide * 0.25]); k.push([Math.min(end, from + n * 6 + 6), 0]); if (k.at(-1)![0] < end) k.push([end, 0]); rot(c, 'hen_wing', k); };

export function dadClips(rig: SkeletonData): Authored[] {
	const o = (frames: number, category: string, loop = false) => ({ frames, category, kind: 'character', rig, loop }) as any;
	const idle = clip('idle', o(150, 'idle', true), (c) => {
		c.intent('A laid-back farm dad with a die for a head rocks gently from foot to foot, belly breathing, weighing a golden egg in his hand, while the grumpy hen under his arm looks about in little jerks.');
		mov(c, 'hip', [[0, 0, 0], [38, 9, -7], [75, 0, 0], [112, -9, -7], [150, 0, 0]]); rot(c, 'hip', [[0, 0], [38, -1.2], [75, 0], [112, 1.2], [150, 0]]);
		rot(c, 'chest', [[0, 0], [42, 2.2], [78, 0.2], [116, -2], [150, 0]]); scl(c, 'chest', [[0, 1, 1], [26, 1.012, 1.018], [52, 1, 1], [78, 1.012, 1.018], [104, 1, 1], [128, 1.01, 1.016], [150, 1, 1]]);
		rot(c, 'head', [[0, 0], [30, 3.2], [68, 1.4], [104, -3.6], [138, -1], [150, 0]]); mov(c, 'head', [[0, 0, 0], [28, 0, 4], [54, 0, -1], [80, 0, 4], [106, 0, -1], [130, 0, 3], [150, 0, 0]]); mov(c, 'face', [[0, 0, 0], [34, -7, 0], [70, -4, 1], [108, 7, -1], [150, 0, 0]]);
		rot(c, 'shoulder_r', [[0, 0], [40, 2.5], [82, -1.5], [120, 2], [150, 0]]); rot(c, 'elbow_r', [[0, 0], [34, -5], [62, 3], [96, -4], [126, 2.5], [150, 0]]); rot(c, 'hand_r', [[0, 0], [36, 7], [66, -5], [98, 6], [130, -3], [150, 0]]);
		mov(c, 'egg', [[0, 0, 0], [60, 0, 0], [64, 0, -4], [72, 0, 46, ease.out], [80, 0, -4, ease.in], [86, 0, 0], [150, 0, 0]]); rot(c, 'egg', [[0, 0], [64, 0], [72, 7], [80, 0], [150, 0]]); show(c, 'sparks', [[0, 1], [66, 0], [81, 1]]); scl(c, 'sparks', [[0, 1, 1], [30, 1.08, 1.12], [58, 1, 1], [80, 0.7, 0.5], [86, 1.15, 1.25, ease.out], [94, 1, 1], [122, 1.08, 1.1], [150, 1, 1]]);
		rot(c, 'shoulder_l', [[0, 0], [44, 1.6], [90, -0.6], [128, 1.2], [150, 0]]); rot(c, 'elbow_l', [[0, 0], [48, 1.4], [94, -1.2], [150, 0]]);
		// she looks about the way hens do: still, then a quick turn
		rot(c, 'hen_head', [[0, 0], [22, 0], [26, 9, ease.out], [52, 8], [56, -6, ease.out], [88, -6], [91, 5, ease.out], [95, -3], [99, 3], [124, 2], [128, 0], [150, 0]]); mov(c, 'hen_head', [[0, 0, 0], [22, 0, 0], [26, -5, 3, ease.out], [52, -5, 2], [56, 7, 5, ease.out], [88, 7, 4], [92, 0, 0], [150, 0, 0]]);
		flap(c, 86, 2, 16, 150); loose(c);
	});
	const win = clip('win', o(84, 'win'), (c) => {
		c.intent('A win: he dips, tosses the golden egg high, watches it spin with wide eyes while the hen panics, catches it, and bounces with delight.');
		mov(c, 'hip', [[0, 0, 0], [8, 0, -44], [14, 0, 22, ease.out], [22, 0, 4], [34, 4, -4], [38, 6, -46, ease.out], [45, 2, 30, ease.out], [53, -4, -30, ease.in], [60, 0, 14, ease.out], [68, 0, -8], [76, 0, 2], [84, 0, 0]]); rot(c, 'hip', [[0, 0], [8, 1], [14, -2], [34, -2], [39, 2], [47, -2], [60, 1], [84, 0]]);
		rot(c, 'chest', [[0, 0], [8, 5], [15, -5, ease.out], [34, -4], [39, 4, ease.out], [47, -4], [56, 2], [66, -1], [84, 0]]); scl(c, 'chest', [[0, 1, 1], [8, 1.05, 0.94], [14, 0.97, 1.06, ease.out], [22, 1, 1.01], [34, 1, 1], [38, 1.06, 0.93, ease.out], [45, 0.97, 1.05], [53, 1.05, 0.95], [60, 0.99, 1.02], [68, 1.01, 0.99], [84, 1, 1]]);
		rot(c, 'head', [[0, 0], [8, 6], [16, -13, ease.out], [33, -12], [39, 6, ease.out], [47, -5], [56, 4], [68, -2], [84, 0]]); mov(c, 'head', [[0, 0, 0], [8, 0, -14], [15, 2, 16, ease.out], [24, 0, 4], [38, 0, -16, ease.out], [46, 0, 18], [54, 0, -12], [62, 0, 6], [84, 0, 0]]); mov(c, 'face', [[0, 0, 0], [8, -6, -8], [17, 16, 14, ease.out], [34, 15, 12], [40, 0, -4], [84, 0, 0]]);
		rot(c, 'shoulder_r', [[0, 0], [8, -20], [14, 8, ease.out], [24, 0], [34, -2], [38, -18, ease.out], [46, 5], [55, -4], [66, 4], [84, 0]]); rot(c, 'elbow_r', [[0, 0], [8, -16], [14, 8, ease.out], [24, 2], [34, 0], [39, -14, ease.out], [47, 6], [56, -5], [84, 0]]); rot(c, 'hand_r', [[0, 0], [8, 20], [14, -14, ease.out], [24, -2], [34, 0], [39, 18, ease.out], [47, -8], [57, 6], [84, 0]]);
		mov(c, 'egg', [[0, 0, 0], [8, 0, -3], [13, 0, 0], [25, 34, 300, ease.out], [37, 0, 0, ease.in], [40, 0, -6], [46, 0, 3], [52, 0, 0], [84, 0, 0]]); rot(c, 'egg', [[0, 0], [13, 0], [37, 360, ease.linear], [84, 360]]); scl(c, 'egg', [[0, 1, 1], [13, 1, 1], [17, 0.9, 1.12], [25, 1, 1], [35, 0.92, 1.1], [39, 1.14, 0.86, ease.out], [45, 0.96, 1.04], [52, 1, 1], [84, 1, 1]]);
		show(c, 'sparks', [[0, 1], [9, 0], [39, 1]]); scl(c, 'sparks', [[0, 1, 1], [39, 0.5, 0.4], [45, 1.5, 1.6, ease.out], [56, 1.1, 1.1], [64, 1.3, 1.35], [74, 1, 1], [84, 1, 1]]);
		rot(c, 'shoulder_l', [[0, 0], [8, -5], [15, 7, ease.out], [34, 4], [39, -6, ease.out], [47, 7], [56, -3], [84, 0]]); rot(c, 'elbow_l', [[0, 0], [8, -4], [16, 6, ease.out], [40, -4], [48, 6], [58, -2], [84, 0]]);
		rot(c, 'hen_head', [[0, 0], [8, 6], [15, -10, ease.out], [34, -12], [40, 8], [48, -8], [56, 4], [66, 0], [84, 0]]); mov(c, 'hen_head', [[0, 0, 0], [8, 0, -8], [15, 4, 22, ease.out], [34, 6, 18], [40, 0, -8], [48, 0, 16], [58, 0, -4], [70, 0, 0], [84, 0, 0]]); scl(c, 'hen', [[0, 1, 1], [8, 1.05, 0.94], [15, 0.97, 1.06, ease.out], [24, 1, 1], [39, 1.06, 0.93, ease.out], [47, 0.97, 1.05], [55, 1.03, 0.97], [64, 1, 1], [84, 1, 1]]);
		show(c, 'hen_wow', [[0, 0], [14, 1], [62, 0]]); flap(c, 13, 8, 42, 84);
		eyes(c, [[0, 'happy'], [6, 'shut'], [12, 'up'], [38, 'happy']]); show(c, 'mouth_wow', [[0, 0], [13, 1], [37, 0]]); loose(c);
	});
	const big = clip('bigwin', o(102, 'win'), (c) => {
		c.intent('A big win: he crouches, leaps off the ground with the egg flying over him and the hen flapping for her life, lands with a wobble, leaps again the other way, and lands proud.');
		const up = (f: number, s: number): K2[] => [[f, 0, 0], [f + 7, s, 150, ease.out], [f + 10, s, 158], [f + 16, 0, 0, ease.in]];
		const feet: K2[] = [[0, 0, 0], [10, 0, 0], ...up(11, 10), ...up(40, -10), [102, 0, 0]]; mov(c, 'foot_l', feet); mov(c, 'foot_r', feet.map(([f, x, y, e]) => [f, x, y * 0.92, e] as K2));
		rot(c, 'foot_l', [[0, 0], [11, 0], [17, 16, ease.out], [26, 0], [40, 0], [46, 20, ease.out], [55, 0], [102, 0]]); rot(c, 'foot_r', [[0, 0], [11, 0], [17, -18, ease.out], [26, 0], [40, 0], [46, -14, ease.out], [55, 0], [102, 0]]);
		mov(c, 'hip', [[0, 0, 0], [9, 0, -64], [18, 10, 190, ease.out], [21, 10, 194], [28, 0, -58, ease.in], [34, 0, -10, ease.out], [39, 0, -52], [47, -10, 190, ease.out], [50, -10, 194], [57, 0, -60, ease.in], [64, 0, 16, ease.out], [72, 0, -10], [80, 0, 3], [102, 0, 0]]);
		rot(c, 'hip', [[0, 0], [9, 2], [18, -6, ease.out], [28, 1], [39, -2], [47, 6, ease.out], [57, 0], [102, 0]]); rot(c, 'chest', [[0, 0], [9, 4], [18, -6, ease.out], [28, 3], [39, -3], [47, 6, ease.out], [57, -2], [66, 2], [102, 0]]);
		scl(c, 'chest', [[0, 1, 1], [9, 1.07, 0.91], [16, 0.95, 1.08, ease.out], [22, 1, 1.02], [28, 1.09, 0.9, ease.out], [34, 0.99, 1.02], [39, 1.05, 0.94], [46, 0.95, 1.08, ease.out], [57, 1.09, 0.9, ease.out], [64, 0.97, 1.04], [72, 1.02, 0.985], [82, 1, 1], [102, 1, 1]]);
		rot(c, 'head', [[0, 0], [9, 5], [18, -9, ease.out], [28, 6], [39, -5], [47, 9, ease.out], [57, -5], [66, 3], [78, -1], [102, 0]]); mov(c, 'head', [[0, 0, 0], [9, 0, -20], [17, 0, 22, ease.out], [28, 0, -24, ease.out], [34, 0, 10], [39, 0, -14], [46, 0, 22, ease.out], [57, 0, -24, ease.out], [64, 0, 14], [72, 0, -5], [82, 0, 0], [102, 0, 0]]); mov(c, 'face', [[0, 0, 0], [10, 0, -10], [18, 12, 12, ease.out], [28, 0, -6], [47, 10, 12, ease.out], [57, 0, -6], [66, 0, 0], [102, 0, 0]]);
		rot(c, 'shoulder_r', [[0, 0], [9, -26], [17, 8, ease.out], [28, -18], [34, 0], [39, -20], [47, 6, ease.out], [57, -18], [66, 6], [76, 2], [102, 0]]); rot(c, 'elbow_r', [[0, 0], [9, -18], [17, 8, ease.out], [28, -12], [39, -10], [47, 6, ease.out], [57, -12], [66, 6], [102, 0]]); rot(c, 'hand_r', [[0, 0], [9, 24], [17, -14, ease.out], [28, 14], [39, 14], [47, -12, ease.out], [57, 14], [67, -6], [80, 0], [102, 0]]);
		mov(c, 'egg', [[0, 0, 0], [13, 0, 0], [21, 30, 170, ease.out], [29, 0, 0, ease.in], [33, 0, -5], [42, 0, 0], [50, 46, 190, ease.out], [58, 0, 0, ease.in], [62, 0, -6], [68, 0, 0], [102, 0, 0]]); rot(c, 'egg', [[0, 0], [13, 0], [29, 360, ease.linear], [42, 360], [58, 720, ease.linear], [102, 720]]);
		show(c, 'sparks', [[0, 1], [9, 0], [60, 1]]); scl(c, 'sparks', [[0, 1, 1], [60, 0.5, 0.4], [67, 1.7, 1.8, ease.out], [78, 1.15, 1.2], [86, 1.35, 1.4], [96, 1, 1], [102, 1, 1]]);
		rot(c, 'shoulder_l', [[0, 0], [9, -6], [18, 10, ease.out], [28, -7], [39, -4], [47, 10, ease.out], [57, -7], [66, 5], [102, 0]]); rot(c, 'elbow_l', [[0, 0], [18, 8, ease.out], [28, -6], [47, 8, ease.out], [57, -6], [68, 3], [102, 0]]);
		rot(c, 'hen_head', [[0, 0], [9, 6], [18, -14, ease.out], [28, 10], [39, 4], [47, -14, ease.out], [57, 10], [68, -4], [80, 0], [102, 0]]); mov(c, 'hen_head', [[0, 0, 0], [9, 0, -10], [18, 0, 30, ease.out], [28, 0, -12], [39, 0, -4], [47, 0, 30, ease.out], [57, 0, -12], [66, 0, 8], [80, 0, 0], [102, 0, 0]]); scl(c, 'hen', [[0, 1, 1], [9, 1.06, 0.93], [18, 0.95, 1.08, ease.out], [28, 1.07, 0.92, ease.out], [39, 1.02, 0.98], [47, 0.95, 1.08, ease.out], [57, 1.07, 0.92, ease.out], [66, 0.99, 1.02], [76, 1, 1], [102, 1, 1]]);
		show(c, 'hen_wow', [[0, 0], [10, 1], [78, 0]]); flap(c, 10, 11, 48, 102); eyes(c, [[0, 'happy'], [6, 'shut'], [12, 'wow'], [28, 'happy'], [41, 'wow'], [57, 'happy']]); show(c, 'mouth_wow', [[0, 0], [12, 1], [28, 0], [41, 1], [57, 0]]); loose(c);
	});
	// (seconds 1 to 3, pictures 30 to 90, go round for as long as the reels keep him waiting: every bone is in the same place at both)
	const tease = clip('tease', o(120, 'near_miss'), (c) => {
		c.intent('The bonus is one symbol away: he and the hen both lean toward the reels and stare, trembling with hope, holding the egg close, then straighten up.');
		mov(c, 'hip', [[0, 0, 0], [7, 14, -6], [20, -16, -30, ease.out], [30, -17, -32], [60, -20, -36], [90, -17, -32], [98, -18, -34], [110, 4, 2], [120, 0, 0]]); rot(c, 'hip', [[0, 0], [7, -2], [20, 2.4, ease.out], [30, 2.7], [60, 3.3], [90, 2.7], [98, 3], [110, -0.6], [120, 0]]);
		const shake = (base: number, amp: number): K1[] => { const k: K1[] = []; for (let f = 27; f <= 93; f += 3) k.push([f, base + ((f / 3) % 2 ? 1 : -1) * amp, ease.inOut]); return k; };
		rot(c, 'chest', [[0, 0], [7, -3], [21, 5, ease.out], ...shake(5.2, 0.5), [98, 5.5], [111, -1], [120, 0]]); scl(c, 'chest', [[0, 1, 1], [7, 1.01, 1.02], [20, 1.02, 0.97, ease.out], [96, 1.02, 0.97], [110, 1, 1.01], [120, 1, 1]]);
		rot(c, 'head', [[0, 0], [8, -5], [23, 7, ease.out], [30, 7.6], [52, 9.5], [74, 5], [90, 7.6], [98, 8], [111, -2], [120, 0]]); mov(c, 'head', [[0, 0, 0], [8, 6, 4], [23, -14, 0, ease.out], [30, -15, 1], [60, -18, 5], [90, -15, 1], [98, -16, 0], [111, 2, 2], [120, 0, 0]]); mov(c, 'face', [[0, 0, 0], [8, 8, 0], [23, -18, -2, ease.out], [98, -18, -2], [111, 0, 0], [120, 0, 0]]);
		rot(c, 'shoulder_r', [[0, 0], [8, 6], [22, -18, ease.out], [30, -17], [60, -13], [90, -17], [98, -18], [111, 3], [120, 0]]); rot(c, 'elbow_r', [[0, 0], [8, -4], [23, 16, ease.out], ...shake(16, 1.3), [98, 16], [112, -2], [120, 0]]); rot(c, 'hand_r', [[0, 0], [24, 4, ease.out], [98, 4], [120, 0]]);
		rot(c, 'shoulder_l', [[0, 0], [22, 4, ease.out], [98, 4], [111, -1], [120, 0]]); rot(c, 'hen_head', [[0, 0], [9, -6], [18, 16, ease.out], [30, 14], [43, 18, ease.out], [66, 15], [69, 11, ease.out], [72, 17], [90, 14], [98, 15], [108, -3], [120, 0]]); mov(c, 'hen_head', [[0, 0, 0], [9, 4, -4], [18, -24, 20, ease.out], [30, -26, 21], [60, -29, 25], [90, -26, 21], [98, -26, 20], [108, 2, 0], [120, 0, 0]]);
		show(c, 'sparks', [[0, 1], [10, 0], [108, 1]]); scl(c, 'sparks', [[0, 1, 1], [108, 0.6, 0.5], [114, 1.15, 1.2, ease.out], [120, 1, 1]]); show(c, 'hen_wow', [[0, 0], [16, 1], [102, 0]]);
		eyes(c, [[0, 'happy'], [8, 'shut'], [12, 'look'], [52, 'shut'], [55, 'look'], [102, 'shut'], [106, 'happy']]); flap(c, 60, 2, 14, 120); loose(c);
	});
	const nag = clip('idle2', o(126, 'idle'), (c) => {
		c.intent('Passing the time: the hen pecks at his jacket, he bends his head to look at her, she freezes and stares back, and he looks up at the sky as if nothing happened.');
		mov(c, 'hip', [[0, 0, 0], [34, -8, -8], [70, -4, -2], [96, 5, -5], [126, 0, 0]]); rot(c, 'chest', [[0, 0], [34, 3.5], [66, 3], [84, -1.5], [126, 0]]); scl(c, 'chest', [[0, 1, 1], [30, 1.01, 1.016], [60, 1, 1], [92, 1.012, 1.018], [126, 1, 1]]);
		rot(c, 'head', [[0, 0], [24, 0], [36, 11, ease.out], [64, 11], [76, -6, ease.out], [100, -5], [126, 0]]); mov(c, 'head', [[0, 0, 0], [24, 0, 2], [36, -10, -8, ease.out], [64, -10, -8], [76, 2, 8, ease.out], [102, 2, 4], [126, 0, 0]]); mov(c, 'face', [[0, 0, 0], [24, 0, 0], [36, -18, -12, ease.out], [64, -18, -12], [76, 12, 12, ease.out], [102, 10, 10], [126, 0, 0]]);
		rot(c, 'hen_head', [[0, 0], [8, 0], [11, -22, ease.out], [14, 4], [17, -22, ease.out], [20, 4], [23, -20, ease.out], [27, 0], [38, 0], [41, 14, ease.out], [66, 14], [70, -4, ease.out], [88, -4], [92, 0], [126, 0]]); mov(c, 'hen_head', [[0, 0, 0], [8, 0, 0], [11, 10, -14, ease.out], [14, 0, 2], [17, 10, -14, ease.out], [20, 0, 2], [23, 9, -12, ease.out], [27, 0, 0], [41, -4, 14, ease.out], [66, -4, 14], [72, 0, 0], [126, 0, 0]]); show(c, 'hen_wow', [[0, 0], [39, 1], [72, 0]]); flap(c, 74, 2, 18, 126);
		rot(c, 'shoulder_r', [[0, 0], [36, -4], [76, 4], [126, 0]]); rot(c, 'elbow_r', [[0, 0], [38, -6], [78, 5], [126, 0]]); rot(c, 'hand_r', [[0, 0], [40, 6], [80, -6], [126, 0]]); scl(c, 'sparks', [[0, 1, 1], [40, 1.1, 1.14], [80, 1, 1], [104, 1.1, 1.12], [126, 1, 1]]); rot(c, 'shoulder_l', [[0, 0], [36, 3], [76, -1], [126, 0]]);
		eyes(c, [[0, 'happy'], [26, 'shut'], [30, 'look'], [50, 'shut'], [53, 'look'], [68, 'shut'], [72, 'up'], [104, 'shut'], [108, 'happy']]); loose(c);
	});
	const proud = clip('idle3', o(132, 'idle'), (c) => {
		c.intent('Passing the time: he brings the egg up before his eyes, turns it this way and that, adores it, and gives it a little toss before he lowers it again; the hen looks away in disgust.');
		mov(c, 'hip', [[0, 0, 0], [26, 8, -8], [60, 10, -3], [92, 4, -10], [100, 2, 4, ease.out], [132, 0, 0]]); rot(c, 'chest', [[0, 0], [26, -3], [80, -3.5], [104, 1], [132, 0]]); scl(c, 'chest', [[0, 1, 1], [34, 1.014, 1.02], [66, 1, 1], [92, 1.02, 0.98], [100, 0.99, 1.02, ease.out], [132, 1, 1]]);
		rot(c, 'shoulder_r', [[0, 0], [10, 4], [28, -13, ease.out], [84, -12], [93, -18], [100, 2, ease.out], [116, -2], [132, 0]]); rot(c, 'elbow_r', [[0, 0], [10, -4], [30, 9, ease.out], [56, 6], [84, 9], [93, 0], [100, 6, ease.out], [118, -3], [132, 0]]); rot(c, 'hand_r', [[0, 0], [30, 8], [46, -12], [62, 12], [78, -6], [100, 2], [132, 0]]);
		mov(c, 'egg', [[0, 0, 0], [96, 0, -3], [107, 0, 120, ease.out], [118, 0, -4, ease.in], [124, 0, 0], [132, 0, 0]]); rot(c, 'egg', [[0, 0], [30, 0], [46, -14], [62, 14], [78, -8], [96, 0], [118, 360, ease.linear], [132, 360]]); show(c, 'sparks', [[0, 1], [97, 0], [119, 1]]); scl(c, 'sparks', [[0, 1, 1], [30, 1.2, 1.25], [46, 1.05, 1.05], [62, 1.22, 1.28], [84, 1.05, 1.05], [119, 0.7, 0.6], [125, 1.2, 1.3, ease.out], [132, 1, 1]]);
		rot(c, 'head', [[0, 0], [28, -7, ease.out], [46, -10], [62, -5], [80, -8], [107, -11, ease.out], [119, 3], [132, 0]]); mov(c, 'head', [[0, 0, 0], [28, 6, 4, ease.out], [80, 8, 4], [107, 4, 10], [119, 0, -6], [132, 0, 0]]); mov(c, 'face', [[0, 0, 0], [28, 15, 3, ease.out], [84, 15, 3], [107, 14, 13], [119, 0, -3], [132, 0, 0]]);
		rot(c, 'hen_head', [[0, 0], [34, 0], [38, -9, ease.out], [58, -9], [61, 8, ease.out], [64, -2], [67, 9, ease.out], [96, 9], [100, 0, ease.out], [132, 0]]); mov(c, 'hen_head', [[0, 0, 0], [34, 0, 0], [38, 9, 6, ease.out], [58, 9, 6], [62, -4, 0, ease.out], [96, -4, 0], [102, 0, 0], [132, 0, 0]]); flap(c, 110, 2, 14, 132);
		eyes(c, [[0, 'happy'], [14, 'shut'], [18, 'open'], [52, 'shut'], [55, 'open'], [82, 'happy'], [98, 'up'], [117, 'happy']]); loose(c);
	});
	const down = clip('letdown', o(108, 'near_miss'), (c) => {
		c.intent('Nothing: his face falls, he sags with the egg hanging low and his head drooping, the hen slowly looks up at him, unimpressed, and he shrugs it off.');
		mov(c, 'hip', [[0, 0, 0], [6, 0, 8], [20, -6, -34], [70, -6, -38], [84, 0, 8, ease.out], [94, 0, -3], [108, 0, 0]]); rot(c, 'hip', [[0, 0], [20, 1.5], [70, 1.5], [84, 0], [108, 0]]);
		rot(c, 'chest', [[0, 0], [6, -3], [22, 5], [70, 6], [84, -3, ease.out], [95, 1], [108, 0]]); scl(c, 'chest', [[0, 1, 1], [6, 0.99, 1.03], [22, 1.045, 0.93], [46, 1.035, 0.945], [70, 1.045, 0.93], [84, 0.98, 1.04, ease.out], [95, 1.01, 0.99], [108, 1, 1]]);
		rot(c, 'head', [[0, 0], [6, -5], [24, 13], [36, 10], [46, 13], [56, 10], [70, 13], [85, -4, ease.out], [96, 1], [108, 0]]); mov(c, 'head', [[0, 0, 0], [6, 0, 12], [24, -12, -28], [70, -12, -30], [85, 0, 12, ease.out], [96, 0, -3], [108, 0, 0]]); mov(c, 'face', [[0, 0, 0], [6, 0, 6], [24, -6, -16], [70, -6, -18], [85, 0, 4], [108, 0, 0]]);
		rot(c, 'shoulder_r', [[0, 0], [6, 7], [26, -40], [34, -36], [70, -41], [85, 8, ease.out], [96, -2], [108, 0]]); rot(c, 'elbow_r', [[0, 0], [7, 5], [28, -38], [36, -33], [70, -38], [86, 8, ease.out], [98, -2], [108, 0]]); rot(c, 'hand_r', [[0, 0], [30, 30], [40, 24], [70, 28], [87, -8, ease.out], [98, 2], [108, 0]]);
		rot(c, 'shoulder_l', [[0, 0], [22, -4], [70, -4], [85, 3, ease.out], [96, 0], [108, 0]]); rot(c, 'elbow_l', [[0, 0], [24, -5], [70, -5], [86, 3, ease.out], [108, 0]]);
		rot(c, 'hen_head', [[0, 0], [34, 0], [38, -20, ease.out], [60, -20], [63, 6, ease.out], [67, -4], [70, 5], [74, 0], [108, 0]]); mov(c, 'hen_head', [[0, 0, 0], [34, 0, 0], [38, 10, 10, ease.out], [60, 10, 10], [64, 0, 0], [108, 0, 0]]);
		show(c, 'sparks', [[0, 1], [7, 0], [87, 1]]); scl(c, 'sparks', [[0, 1, 1], [87, 0.5, 0.5], [94, 1.15, 1.2, ease.out], [102, 1, 1], [108, 1, 1]]);
		eyes(c, [[0, 'happy'], [3, 'wow'], [14, 'shut'], [17, 'sad'], [46, 'shut'], [50, 'sad'], [78, 'shut'], [83, 'happy']]); show(c, 'mouth_wow', [[0, 0], [3, 1], [14, 0]]); show(c, 'mouth_sad', [[0, 0], [16, 1], [78, 0]]); loose(c);
	});
	return [idle, win, big, tease, down, nag, proud];
}
