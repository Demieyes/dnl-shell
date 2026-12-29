// How a symbol arrives as its reel stops (game.landing, one kind per symbol): weight first, then something only it would do.
// (Dylan, 29 Dec 2026: "all of the spin landing animations are dull or non existent": only the wild and the bonus symbol moved at all.)
// `t` runs 0 to 1. The squash is about the symbol's foot, so it presses into its cell and never slides out of it.
export type LandKind = 'strut' | 'clank' | 'flop' | 'rattle' | 'stomp' | 'blub' | 'reel' | 'swagger' | 'gasp' | 'party' | 'wobble';
export type LandPose = { x: number; y: number; rotation: number; scaleX: number; scaleY: number };
export const LAND_MS = 620;
const REST: LandPose = { x: 0, y: 0, rotation: 0, scaleX: 1, scaleY: 1 };
/** a push that dies away: `n` swings by the end */
const ring = (t: number, n: number, decay = 4.5) => Math.exp(-decay * t) * Math.cos(t * n * Math.PI * 2) * (1 - t);
const swing = (t: number, n: number, decay = 4) => Math.exp(-decay * t) * Math.sin(t * n * Math.PI * 2) * (1 - t);
const hump = (t: number, from: number, to: number) => (t <= from || t >= to ? 0 : Math.sin(((t - from) / (to - from)) * Math.PI));
/** squash k: wide and low when positive, tall and thin when negative; the foot stays where it is */
const press = (soft: number, more: Partial<LandPose> = {}): LandPose => {
	const k = soft * 1.4;
	return { x: 0, scaleX: 1 + k * 0.72, scaleY: 1 - k, ...more, rotation: (more.rotation ?? 0) * 1.25, y: k * 0.42 + (more.y ?? 0) * 1.3 };
};

export const landPose = (kind: LandKind | undefined, t: number): LandPose => {
	if (!kind || t <= 0 || t >= 1) return REST;
	switch (kind) {
		case 'strut': // the rooster: a stamp, then a proud hop
			return press(0.24 * ring(t, 2, 6) - 0.12 * hump(t, 0.28, 0.66), { y: -0.1 * hump(t, 0.28, 0.66), rotation: 0.12 * hump(t, 0.28, 0.5) - 0.09 * hump(t, 0.5, 0.8) });
		case 'clank': // the milk can: heavy, hardly gives, rings from side to side
			return press(0.15 * ring(t, 2.5, 7), { rotation: 0.13 * swing(t, 4, 3.2), x: 0.02 * swing(t, 5, 4) });
		case 'flop': // the hay bale: soft, squashes deep and springs back slowly
			return press(0.32 * ring(t, 2.2, 3.2));
		case 'rattle': // the crate: lands on a corner, rocks over to the other
			return press(0.16 * ring(t, 2, 6), { rotation: 0.17 * swing(t, 2.4, 2.8), y: -0.05 * Math.abs(swing(t, 2.4, 2.8)) });
		case 'stomp': // the furious one: slams down and shakes with it
			return press(0.3 * ring(t, 1.5, 6), { x: 0.05 * swing(t, 9, 2.6) });
		case 'blub': // the weeping one: a wet jelly
			return press(0.27 * ring(t, 3.4, 2.9), { rotation: 0.03 * swing(t, 2, 3) });
		case 'reel': // the queasy one: staggers one way and the other
			return press(0.2 * ring(t, 2, 4.5), { rotation: -0.19 * swing(t, 1.7, 1.9), x: 0.05 * swing(t, 1.7, 2.2) });
		case 'swagger': // the winking one: leans into it, one little bounce
			return press(0.21 * ring(t, 2, 6) - 0.08 * hump(t, 0.3, 0.6), { rotation: -0.14 * hump(t, 0.12, 0.85), y: -0.06 * hump(t, 0.3, 0.6) });
		case 'gasp': // the shocked one: flat, then bolt upright
			return press(0.26 * ring(t, 1, 9) - 0.2 * hump(t, 0.2, 0.72), { x: 0.018 * swing(Math.max(0, t - 0.2), 12, 2) });
		case 'party': // the wild: leaps out of his nest
			return press(0.24 * ring(t, 2, 6) - 0.14 * hump(t, 0.2, 0.66), { y: -0.15 * hump(t, 0.2, 0.66), rotation: 0.1 * swing(t, 2, 2) });
		case 'wobble': // the bonus egg: rocks as an egg does, something inside knocks
			return press(0.2 * ring(t, 2, 5), { rotation: 0.22 * swing(t, 2.6, 2), y: -0.06 * hump(t, 0.25, 0.55) });
	}
};
/** Bits kicked up at its foot: straw and dust, to both sides (only the symbols that matter: highs, wild, bonus). */
export const landBits = (t: number, seed: number) =>
	t <= 0 || t >= 0.75
		? []
		: Array.from({ length: 6 }, (_, i) => {
				const k = t / 0.75;
				const side = i % 2 ? 1 : -1;
				const far = 0.3 + 0.3 * k * (1 + ((seed * 13 + i * 7) % 5) / 6);
				return { x: side * far, y: 0.42 - Math.sin(k * Math.PI) * (0.1 + ((seed * 7 + i * 3) % 4) * 0.045), size: (0.14 - i * 0.012) * (1 - k * 0.55), color: i < 2 ? 0xfff0d0 : i < 4 ? 0xffc83a : 0xd98a2b, alpha: 1 - k * k };
			});
