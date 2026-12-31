// Each symbol's own small movement while it rests on the reels. One shared clock drives
// every symbol, so twenty of them cost one timer; a game names the movement per symbol
// in game.js (`idle`). Each returns a small offset from rest.
export type IdleKind = 'tick' | 'tip' | 'bob' | 'beat' | 'flap' | 'rock' | 'breathe' | 'jiggle' | BigIdle;
/** movements anybody sees at a glance (Dylan, 29 Dec 2026, Dice Yard: "the dice still have little to no idle animation") */
export type BigIdle = 'strut' | 'boil' | 'munch' | 'sprout' | 'laugh' | 'hatch' | 'rage' | 'sob' | 'woozy' | 'swagger' | 'startle';
export type IdlePose = { rotation: number; scaleX: number; scaleY: number; y: number; x?: number };

export const idleClock = $state({ now: 0 });

if (typeof window !== 'undefined') {
	let last = 0;
	const step = (time: number) => {
		// about 30 updates a second is smooth for movements this slow
		if (time - last > 32 && !document.hidden) {
			last = time;
			idleClock.now = time / 1000;
		}
		requestAnimationFrame(step);
	};
	requestAnimationFrame(step);
}

const REST: IdlePose = { rotation: 0, scaleX: 1, scaleY: 1, y: 0 };
const wave = (t: number, period: number) => Math.sin((t / period) * Math.PI * 2);
/** 0 most of the time, one smooth 0..1..0 hump of `length` seconds every `every` seconds. */
const burst = (t: number, every: number, length: number) => {
	const at = ((t % every) + every) % every;
	return at < length ? Math.sin((at / length) * Math.PI) : 0;
};

/** standing on its base: a squash or stretch keeps the foot where it is (the picture is about 0.8 of its cell tall) */
const foot = (sy: number) => (1 - sy) * 0.4;
/** a hop: down, up, down, with the squash before and after. `p` 0..1 */
const hop = (p: number, height: number): IdlePose => {
	if (p <= 0 || p >= 1) return REST;
	const air = p > 0.2 && p < 0.75 ? Math.sin(((p - 0.2) / 0.55) * Math.PI) : 0;
	const down = p <= 0.2 ? Math.sin((p / 0.2) * Math.PI) : p >= 0.75 ? Math.sin(((p - 0.75) / 0.25) * Math.PI) : 0;
	const sy = 1 - 0.13 * down + 0.07 * air;
	return { rotation: 0, scaleX: 1 + 0.1 * down - 0.05 * air, scaleY: sy, y: foot(sy) - height * air };
};
const phase = (t: number, every: number, length: number) => {
	const at = ((t % every) + every) % every;
	return at < length ? at / length : 0;
};
/** the hop that runs over the whole board (game.idleWave), `place` columns and rows along */
export const WAVE_EVERY = 6.5;
export const waveHop = (now: number, place: number) => hop(phase(now - place * 0.085, WAVE_EVERY, 0.55), 0.15);

/** game.idleGain: how much of the code's own idle a game keeps when its symbols already move on film, so two hops never add up and leave the frame */
export const softer = (pose: IdlePose, gain = 1): IdlePose => (gain === 1 ? pose : { rotation: pose.rotation * gain, scaleX: 1 + (pose.scaleX - 1) * gain, scaleY: 1 + (pose.scaleY - 1) * gain, y: pose.y * gain, x: (pose.x ?? 0) * gain });

const poseOf = (kind: IdleKind | undefined, t: number): IdlePose => {
	switch (kind) {
		case 'tick': // a pocket watch swinging on its chain
			return { ...REST, rotation: wave(t, 2.4) * 0.045 };
		case 'tip': // a hat tipped now and then
			return { ...REST, rotation: -burst(t, 5.5, 0.9) * 0.11, y: -burst(t, 5.5, 0.9) * 0.02 };
		case 'bob': // a full cup, gently rising with a slight slosh
			return { ...REST, y: wave(t, 3.2) * 0.018, rotation: wave(t, 1.6) * 0.012 };
		case 'beat': { // a heart: two quick beats, then rest
			const beat = burst(t, 2.6, 0.22) + burst(t - 0.3, 2.6, 0.22) * 0.7;
			return { ...REST, scaleX: 1 + beat * 0.05, scaleY: 1 + beat * 0.05 };
		}
		case 'flap': { // wings: a hover with a few quick flaps
			const flap = burst(t, 3.4, 1.1) * Math.abs(wave(t, 0.28));
			return { ...REST, scaleX: 1 - flap * 0.06, y: wave(t, 2.2) * 0.02 - flap * 0.015 };
		}
		case 'rock': // something upright rocking on its base
			return { ...REST, rotation: wave(t, 3.6) * 0.035 };
		case 'breathe': // a slow swell
			return { ...REST, scaleX: 1 + wave(t, 4) * 0.012, scaleY: 1 + wave(t, 4) * 0.012 };
		case 'strut': { // chest out, from one foot to the other
			const s = wave(t, 1.5);
			return { rotation: s * 0.17, x: s * 0.045, scaleX: 1, scaleY: 1, y: -Math.abs(s) * 0.06 };
		}
		case 'boil': { // rattles, then the pressure lifts it
			const b = burst(t, 2.4, 1.1);
			const sy = 1 + wave(t, 1.2) * 0.05 + b * 0.09;
			return { rotation: wave(t, 0.13) * 0.075 * b, scaleX: 2 - sy, scaleY: sy, y: foot(sy) - b * 0.05 };
		}
		case 'munch': { // a slow heavy chew
			const sy = 1 + wave(t, 0.95) * 0.1;
			return { rotation: wave(t, 1.9) * 0.085, scaleX: 2 - sy, scaleY: sy, y: foot(sy) };
		}
		case 'sprout': // sways like something growing
			return { rotation: wave(t, 2.1) * 0.18, x: wave(t, 2.1) * 0.04, scaleX: 1, scaleY: 1 + Math.abs(wave(t, 2.1)) * 0.05, y: 0 };
		case 'laugh': { // two or three belly laughs, a breath
			const on = burst(t, 2.8, 1.8) > 0.2 ? 1 : 0;
			const a = Math.abs(wave(t, 0.6)) * on;
			const sy = 1 + a * 0.12;
			return { rotation: wave(t, 1.2) * 0.1, scaleX: 2 - sy, scaleY: sy, y: foot(sy) - a * 0.055 };
		}
		case 'hatch': { // the egg rocks, harder and harder, then jumps
			const p = phase(t, 2.8, 2.8);
			const jump = hop(phase(t - 2.1, 2.8, 0.6), 0.1);
			return { ...jump, rotation: Math.sin(p * Math.PI * 12) * 0.2 * Math.min(1, p * 1.6) * (p < 0.75 ? 1 : 0) };
		}
		case 'rage': { // swells and shakes, blows, sinks back
			const p = phase(t, 2.3, 2.3);
			const swell = p < 0.6 ? p / 0.6 : Math.max(0, 1 - (p - 0.6) / 0.15);
			return { rotation: wave(t, 0.11) * 0.06 * swell, x: wave(t, 0.083) * 0.032 * swell, scaleX: 1 + 0.17 * swell, scaleY: 1 + 0.15 * swell - (p > 0.72 && p < 0.9 ? 0.13 : 0) * Math.sin(((p - 0.72) / 0.18) * Math.PI), y: 0 };
		}
		case 'sob': { // sinks with every sob, two and a sniff
			const s = burst(t, 2.4, 0.6) + burst(t - 0.7, 2.4, 0.6) * 0.8 - burst(t - 1.6, 2.4, 0.5) * 0.5;
			const sy = 1 - s * 0.18;
			return { rotation: wave(t, 2.4) * 0.1, scaleX: 1 + s * 0.1, scaleY: sy, y: foot(sy) };
		}
		case 'woozy': // round and round, not feeling well
			return { rotation: wave(t, 2.6) * 0.19, x: wave(t - 0.65, 2.6) * 0.05, scaleX: 1 + wave(t, 1.3) * 0.045, scaleY: 1 - wave(t, 1.3) * 0.045, y: wave(t, 1.3) * 0.015 };
		case 'swagger': { // leans back, holds it, leans the other way
			const s = Math.max(-1, Math.min(1, wave(t, 2.8) * 1.7));
			return { rotation: s * 0.16, x: s * 0.045, scaleX: 1, scaleY: 1, y: -burst(t, 1.4, 0.35) * 0.06 };
		}
		case 'startle': { // shivers, jumps out of its skin, shivers
			const j = hop(phase(t, 2.5, 0.6), 0.16);
			return { ...j, rotation: phase(t, 2.5, 0.6) ? 0 : wave(t, 0.12) * 0.045, x: phase(t, 2.5, 0.6) ? 0 : wave(t, 0.16) * 0.02 };
		}
		case 'jiggle': { // something full on its feet: it leans from side to side, and now and then gives a little hop
			const hop = burst(t, 4.6, 0.42);
			const land = burst(t - 0.42, 4.6, 0.26);
			return { rotation: wave(t, 2.6) * 0.035, scaleX: 1 - hop * 0.03 + land * 0.05 + wave(t, 1.3) * 0.008, scaleY: 1 + hop * 0.04 - land * 0.06 - wave(t, 1.3) * 0.008, y: -hop * 0.05 + land * 0.02 };
		}
		default:
			return REST;
	}
};

/** `t` is the shared clock plus the symbol's own offset, so neighbours are out of step. `level` (game.idleLevel) makes every
 *  movement larger: at 1 a slow swell is about a pixel, which nobody sees (30 Dec 2026: 14 of Bad Ink's 20 symbols read as still). */
export const idlePose = (kind: IdleKind | undefined, t: number, level = 1): IdlePose => {
	const pose = poseOf(kind, t);
	if (level === 1 || pose === REST) return pose;
	return { rotation: pose.rotation * level, scaleX: 1 + (pose.scaleX - 1) * level, scaleY: 1 + (pose.scaleY - 1) * level, y: pose.y * level };
};
