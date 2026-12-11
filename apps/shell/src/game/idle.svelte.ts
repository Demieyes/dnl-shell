// Each symbol's own small movement while it rests on the reels. One shared clock drives
// every symbol, so twenty of them cost one timer; a game names the movement per symbol
// in game.js (`idle`). Each returns a small offset from rest.
export type IdleKind = 'tick' | 'tip' | 'bob' | 'beat' | 'flap' | 'rock' | 'breathe';
export type IdlePose = { rotation: number; scaleX: number; scaleY: number; y: number };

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

/** `t` is the shared clock plus the symbol's own offset, so neighbours are out of step. */
export const idlePose = (kind: IdleKind | undefined, t: number): IdlePose => {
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
		default:
			return REST;
	}
};
