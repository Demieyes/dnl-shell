// Bad Ink: the tattoo artist's own moves. Simple actions only, and only what a person can do.
// (Dylan, 30 Dec 2026, on the tool's stock big win: "his arms flair back in the video and that looks awful and
// impossible. Simple actions will be enough." and "review the rigging as if a human can make that motion".)
//
// Every turn of a joint goes through `turn`, which refuses anything past LIMIT: how far that joint may go from the
// drawn pose and still look like a body. He is drawn with the coffee arm bent down at his side and the machine arm
// bent up beside his head, so the limits are small and one-sided: an elbow drawn bent must not open out flat, and
// the fist by his head must not fold in behind it. His legs are crossed and planted: nothing moves the hips sideways.
//
//   idle       4 s loop  breathing, a slow sway of the chest, the head tipping, the machine hand buzzing a moment,
//                        the coffee bobbing with his breath
//   win_small  1.5 s     a pleased little pump of the machine fist and a small "cheers" with the mug
//   win_big    2.4 s     the same, twice and bigger, straightening up with his head back: two fist pumps, nothing flung
//   near_miss  2.2 s     he sags toward the reels: chest and head drop, the head bobs twice like a heavy sigh, the fist
//                        sinks, then he gathers himself (a flat rig cannot shake a head from side to side)
//   tease      1.6 s loop leaning in to watch, the fist trembling
import { type Authored, clip, type ClipScript } from '../../src/author/dsl.ts';
import { ease } from '../../src/author/clip.ts';
import { type BipedRig, up } from '../../templates/character_biped.ts';

/** Degrees from the drawn pose, [furthest "down / closing", furthest "up / opening"], in each side's own "up" sense. */
export const LIMIT: Record<string, [number, number]> = {
	// He leans by bending at the chest (the body's mesh blends hips to chest, so the belly bends softly); the hips stay
	// over the planted legs.
	head: [-9, 9], chest: [-4, 4], hip: [-2, 2],
	shoulder_l: [-6, 12], shoulder_r: [-8, 14],
	elbow_l: [-16, 6],   // closing lifts the mug toward him; opening swings it out behind him: almost none
	elbow_r: [-22, 10],  // opening lowers the fist away from his head; closing folds it in toward the head: little
	hand_l: [-8, 8], hand_r: [-10, 10],
};
export const used: Record<string, [number, number]> = {};
/**
 * He faces the reels on his right. For the chest and the head, a turn with IN is toward the reels (leaning in, the
 * head dropping forward) and a negative number is away from them (straightening up, the head tipping back).
 * Checked on the pictures, 30 Dec 2026: the first set had this backwards, so "leans in to watch" leaned away and
 * "head thrown back" ducked his nose into the machine. Check the sign of every joint on a new rig, not only the arms.
 */
const IN = -1;

type Key = [frame: number, degrees: number, e?: (t: number) => number];
function turn(c: ClipScript, bone: string, sign: number, keys: Key[]) {
	const lim = LIMIT[bone];
	if (!lim) throw new Error(`no human limit for ${bone}`);
	const t = c.bone(bone);
	for (const [f, d, e] of keys) {
		if (d < lim[0] - 1e-6 || d > lim[1] + 1e-6) throw new Error(`${bone}: ${d} degrees is past what a person can do here (${lim[0]} to ${lim[1]})`);
		const u = (used[bone] ??= [0, 0]);
		u[0] = Math.min(u[0], d); u[1] = Math.max(u[1], d);
		t.rotate(f, sign * d, e ?? ease.inOut);
	}
}

export function artistClips(b: BipedRig): Authored[] {
	const H = b.height;
	const uL = up('l'), uR = up('r');
	/** A breath: the chest fills (a little taller and wider) and lifts a touch. */
	const breathe = (c: ClipScript, keys: [number, number][]) => {
		const t = c.bone('chest');
		for (const [f, a] of keys) t.scale(f, 1 + 0.018 * a, 1 + 0.04 * a, ease.inOut).move(f, 0, -H * 0.006 * a, ease.inOut);
	};
	/** The machine buzzing in his fist: a few quick, tiny turns of the hand, dying away. */
	const buzz = (c: ClipScript, from: number, n: number, amp = 2.2) => {
		const keys: Key[] = [[from, 0]];
		for (let i = 0; i < n; i++) keys.push([from + 2 + i * 3, (i % 2 ? -1 : 1) * amp * (1 - i / (n + 1)), ease.linear]);
		keys.push([from + 2 + n * 3 + 2, 0]);
		turn(c, 'hand_r', uR, keys);
	};

	const idle = clip('idle', { frames: 120, category: 'idle', kind: 'character', loop: true }, (c) => {
		c.intent('He stands on his crossed legs, breathing, swaying a little, his head tipping; the tattoo machine buzzes in his fist for a moment and the coffee bobs with his breath.');
		breathe(c, [[0, 0], [38, 1], [72, 0], [98, 0.4], [120, 0]]); // one full breath, then a shallow one: never a metronome
		turn(c, 'chest', 1, [[0, 0], [40, 1.6], [84, -1.4], [120, 0]]);
		turn(c, 'head', 1, [[0, 0], [30, 3], [72, -2.6], [102, 0.7], [120, 0]]); // one slow tip each way, then nearly still
		// arms answer the breath a few frames late: the fist lifts a little, the mug bobs
		turn(c, 'shoulder_r', uR, [[0, 0], [40, 2.5], [68, 0], [100, 2], [120, 0]]);
		turn(c, 'elbow_r', uR, [[0, 0], [44, -3], [72, 0], [104, -2.5], [120, 0]]);
		turn(c, 'shoulder_l', uL, [[0, 0], [38, 2], [66, 0], [98, 1.6], [120, 0]]);
		turn(c, 'elbow_l', uL, [[0, 0], [42, -3.5], [70, 0], [102, -3], [120, 0]]);
		turn(c, 'hand_l', uL, [[0, 0], [46, 3], [58, -2], [72, 0], [106, 2.5], [116, -1], [120, 0]]);
		buzz(c, 70, 5);
	});

	const pump = (c: ClipScript, f0: number, size: number) => {
		// down a touch first (the wind-up), then the fist goes up from the shoulder, the forearm opening a little
		turn(c, 'shoulder_r', uR, [[f0, 0], [f0 + 4, -3 * size, ease.in], [f0 + 10, 12 * size, ease.out], [f0 + 15, 8 * size], [f0 + 22, 0]]);
		turn(c, 'elbow_r', uR, [[f0, 0], [f0 + 4, 4 * size, ease.in], [f0 + 11, -9 * size, ease.out], [f0 + 16, -5 * size], [f0 + 23, 0]]);
		turn(c, 'hand_r', uR, [[f0, 0], [f0 + 11, 6 * size, ease.out], [f0 + 17, -3 * size], [f0 + 24, 0]]);
	};
	const cheers = (c: ClipScript, f0: number, size: number) => {
		// the mug comes up toward him by closing the elbow; the upper arm lifts a little
		turn(c, 'shoulder_l', uL, [[f0, 0], [f0 + 5, -2 * size, ease.in], [f0 + 13, 8 * size, ease.out], [f0 + 19, 5 * size], [f0 + 27, 0]]);
		turn(c, 'elbow_l', uL, [[f0, 0], [f0 + 14, -12 * size, ease.out], [f0 + 20, -8 * size], [f0 + 28, 0]]);
		turn(c, 'hand_l', uL, [[f0, 0], [f0 + 15, 5 * size, ease.out], [f0 + 21, -3 * size], [f0 + 29, 0]]);
	};

	const winSmall = clip('win_small', { frames: 45, category: 'win', kind: 'character' }, (c) => {
		c.intent('A small win: he dips, pumps the fist holding the tattoo machine once, lifts his coffee a little like a toast, head tipping back, and settles.');
		breathe(c, [[0, 0], [5, -0.5], [13, 1.2], [22, 0.5], [34, 0], [45, 0]]);
		turn(c, 'chest', IN, [[0, 0], [5, 1.2, ease.in], [13, -2.2, ease.out], [24, -0.8], [38, 0.3], [45, 0]]); // dips in, then straightens up with the pump
		turn(c, 'head', IN, [[0, 0], [5, 3, ease.in], [14, -6, ease.out], [22, -3], [32, 1], [40, 0], [45, 0]]);
		pump(c, 2, 1);
		cheers(c, 4, 0.8);
	});

	const winBig = clip('win_big', { frames: 72, category: 'win', kind: 'character' }, (c) => {
		c.intent('A big win: he pumps the fist with the tattoo machine twice, bigger the second time, toasts with his coffee, head thrown back a little, chest bouncing, then settles.');
		breathe(c, [[0, 0], [5, -0.6], [13, 1.3], [24, 0.3], [30, -0.4], [38, 1.5], [50, 0.6], [62, 0], [72, 0]]);
		turn(c, 'chest', IN, [[0, 0], [5, 1.5, ease.in], [13, -2.6, ease.out], [26, 0.8], [30, 1.6, ease.in], [38, -3.4, ease.out], [50, -1.2], [62, 0], [72, 0]]);
		turn(c, 'head', IN, [[0, 0], [5, 1.5, ease.in], [14, -3, ease.out], [27, -1.5], [39, -8, ease.out], [52, -3], [66, 0], [72, 0]]); // back a little, then further on the second pump
		pump(c, 2, 0.85);
		pump(c, 27, 1.1);
		cheers(c, 28, 1.25);
		buzz(c, 54, 4, 2);
	});

	const nearMiss = clip('near_miss', { frames: 66, category: 'near_miss', kind: 'character' }, (c) => {
		c.intent('So close: he sags toward the reels, chest and head dropping, the fist sinking; his head bobs twice like a heavy sigh, then he gathers himself.');
		breathe(c, [[0, 0], [10, -0.9], [44, -0.7], [58, 0.3], [66, 0]]);
		turn(c, 'chest', IN, [[0, 0], [12, 2.6, ease.out], [44, 2.2], [58, -0.5], [66, 0]]);
		turn(c, 'head', IN, [[0, 0], [12, 7, ease.out], [20, 4], [28, 8.5], [36, 4.5], [44, 8], [56, -1.5], [66, 0]]);
		turn(c, 'shoulder_r', uR, [[0, 0], [14, -7, ease.out], [44, -6], [58, 1], [66, 0]]);
		turn(c, 'elbow_r', uR, [[0, 0], [16, -14, ease.out], [44, -12], [59, 1.5], [66, 0]]);
		turn(c, 'hand_r', uR, [[0, 0], [18, -7, ease.out], [44, -6], [60, 1], [66, 0]]);
		turn(c, 'shoulder_l', uL, [[0, 0], [14, -4, ease.out], [44, -3.5], [58, 0.5], [66, 0]]);
		turn(c, 'elbow_l', uL, [[0, 0], [16, 4, ease.out], [44, 3.5], [59, -1], [66, 0]]);
	});

	const tease = clip('tease', { frames: 48, category: 'anticipation', kind: 'character', loop: true }, (c) => {
		c.intent('He leans in toward the reels to watch, holding his breath, the fist with the tattoo machine trembling.');
		breathe(c, [[0, 0], [12, 0.8], [36, 0.9], [48, 0]]);
		turn(c, 'chest', IN, [[0, 0], [12, 2.4, ease.out], [36, 2.8], [48, 0]]);
		turn(c, 'head', IN, [[0, 0], [12, 2, ease.out], [24, 3], [36, 2.5], [48, 0]]); // peering in a little: more would put his nose in the machine
		turn(c, 'shoulder_r', uR, [[0, 0], [12, 4, ease.out], [36, 5], [48, 0]]);
		turn(c, 'elbow_l', uL, [[0, 0], [12, -5, ease.out], [36, -6], [48, 0]]);
		buzz(c, 10, 9, 2.6);
	});
	return [idle, winSmall, winBig, nearMiss, tease];
}
