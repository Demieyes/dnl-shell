// How each symbol reacts when it wins, drawn in code (game.react, DNL Dec 2026): the burger squashes and hops, the cooler
// pops, the bottle cap flips. One movement and a few flying bits per kind; a symbol with its own clip (game.liveSymbols)
// plays that instead. Every game names one for each symbol that pays: tools/check-weight.mjs fails a game that does not.
export type ReactKind = 'nod' | 'sizzle' | 'pop' | 'unfold' | 'roll' | 'hop' | 'slap' | 'swing' | 'flip' | 'flare' | 'jump';
export type ReactPose = { rotation: number; scaleX: number; scaleY: number; x: number; y: number };
export type ReactBit = { x: number; y: number; size: number; color: number; alpha: number };

const REST: ReactPose = { rotation: 0, scaleX: 1, scaleY: 1, x: 0, y: 0 };
const PI = Math.PI;
const part = (k: number, from: number, to: number) => Math.max(0, Math.min(1, (k - from) / (to - from)));
const hump = (t: number) => (t <= 0 || t >= 1 ? 0 : Math.sin(t * PI));
const ease = (t: number) => t * t * (3 - 2 * t);
/** a spring that has been let go: starts at 1, swings and dies away by the end */
const ring = (t: number, swings: number) => (t <= 0 ? 0 : Math.cos(t * swings * PI * 2) * (1 - t) ** 2);

/** The symbol's pose `k` of the way through its win (0 to 1). Distances are shares of a cell. */
export const reactPose = (kind: ReactKind | undefined, k: number): ReactPose => {
	if (!kind || k <= 0 || k >= 1) return REST;
	switch (kind) {
		case 'nod': { // leans in and nods twice
			const lean = hump(k);
			return { ...REST, scaleX: 1 + 0.17 * lean, scaleY: 1 + 0.17 * lean, rotation: Math.sin(k * PI * 4) * 0.1 * (1 - k * 0.4), y: Math.abs(Math.sin(k * PI * 4)) * 0.045 - 0.03 * lean };
		}
		case 'sizzle': { // rattles over the coals
			const heat = hump(k);
			return { ...REST, x: Math.sin(k * 95) * 0.017 * heat, rotation: Math.sin(k * 71) * 0.05 * heat, scaleX: 1 + 0.13 * heat, scaleY: 1 + 0.13 * heat, y: -0.03 * heat };
		}
		case 'pop': { // presses down, then bursts up
			const down = hump(part(k, 0, 0.3));
			const up = hump(part(k, 0.22, 0.68));
			const settle = ring(part(k, 0.68, 1), 1.5) * -0.07;
			return { ...REST, scaleX: 1 + 0.17 * down - 0.05 * up - settle, scaleY: 1 - 0.23 * down + 0.2 * up + settle, y: 0.1 * down - 0.13 * up };
		}
		case 'unfold': { // snaps shut and springs open
			const shut = hump(part(k, 0, 0.42));
			const open = ring(part(k, 0.36, 1), 2) * 0.13;
			return { ...REST, scaleX: 1 - 0.68 * shut + open, scaleY: 1 + 0.09 * shut - open * 0.6, rotation: open * 0.25 };
		}
		case 'roll': { // rolls right over with a hop
			const turn = ease(part(k, 0.06, 0.78));
			const up = hump(part(k, 0.04, 0.8));
			return { ...REST, rotation: turn * PI * 2 + ring(part(k, 0.78, 1), 1.5) * 0.05, y: -0.11 * up, scaleX: 1 + 0.1 * up, scaleY: 1 + 0.1 * up };
		}
		case 'hop': { // squashes and hops twice, the second one lower
			const one = part(k, 0.1, 0.52);
			const two = part(k, 0.58, 0.88);
			const land = hump(part(k, 0, 0.14)) + hump(part(k, 0.48, 0.63)) * 0.9 + hump(part(k, 0.85, 1)) * 0.45;
			const air = hump(one) + hump(two) * 0.5;
			return { ...REST, y: -0.19 * air + 0.07 * land, scaleX: 1 + 0.18 * land - 0.05 * air, scaleY: 1 - 0.21 * land + 0.1 * air, rotation: Math.sin(one * PI * 2) * 0.05 };
		}
		case 'slap': { // lifts at the heel and slaps down twice
			const lift = hump(part(k, 0.02, 0.4)) + hump(part(k, 0.5, 0.82)) * 0.75;
			const hit = hump(part(k, 0.36, 0.5)) + hump(part(k, 0.78, 0.92)) * 0.7;
			return { ...REST, rotation: -0.42 * lift + 0.07 * hit, y: -0.09 * lift + 0.05 * hit, scaleX: 1 + 0.06 * lift + 0.12 * hit, scaleY: 1 + 0.06 * lift - 0.1 * hit };
		}
		case 'swing': { // swings like it hangs on its nail
			const swing = Math.sin(k * PI * 5) * (1 - k) * 0.42;
			return { ...REST, rotation: swing, x: -swing * 0.13, scaleX: 1 + 0.1 * hump(k), scaleY: 1 + 0.1 * hump(k) };
		}
		case 'flip': { // tossed like a coin
			const up = hump(part(k, 0.03, 0.82));
			const face = Math.cos(ease(part(k, 0.03, 0.82)) * PI * 4);
			const settle = ring(part(k, 0.82, 1), 1) * 0.07;
			return { ...REST, y: -0.17 * up, scaleX: Math.max(0.06, Math.abs(face)) * (1 + 0.12 * up) + settle, scaleY: 1 + 0.12 * up - settle };
		}
		case 'flare': { // swells and blazes
			const glow = hump(k);
			return { ...REST, scaleX: 1 + (0.17 + 0.03 * Math.sin(k * 40)) * glow, scaleY: 1 + (0.17 + 0.03 * Math.sin(k * 40 + 1)) * glow, rotation: Math.sin(k * PI * 4) * 0.045 * glow };
		}
		case 'jump': { // thrown up in celebration, comes down turning
			const up = hump(part(k, 0.12, 0.7));
			const land = hump(part(k, 0, 0.18)) + hump(part(k, 0.66, 0.84));
			return { ...REST, y: -0.2 * up + 0.05 * land, rotation: Math.sin(part(k, 0.12, 0.7) * PI * 2) * 0.17, scaleX: 1 + 0.08 * up + 0.13 * land, scaleY: 1 + 0.08 * up - 0.14 * land };
		}
	}
};

// what flies off: how many, their colours, when they leave, how far they go, and whether they rise or fall
const BITS: Partial<Record<ReactKind, { n: number; colors: number[]; at: number; reach: number; fall: number; size: number; up?: boolean }>> = {
	sizzle: { n: 11, colors: [0xffe27a, 0xff9a2e, 0xff5a1e], at: 0.05, reach: 0.42, fall: -0.5, size: 0.05, up: true },
	pop: { n: 13, colors: [0xffffff, 0xbfeaff, 0x7fd0ff], at: 0.24, reach: 0.6, fall: 0.75, size: 0.065, up: true },
	roll: { n: 7, colors: [0xffd23a, 0xffe88a], at: 0.3, reach: 0.5, fall: 0.35, size: 0.05 },
	hop: { n: 9, colors: [0xffefc0, 0x8fd84a, 0xffb84a], at: 0.48, reach: 0.52, fall: 0.3, size: 0.045 },
	slap: { n: 8, colors: [0xf2e2b8, 0xffffff], at: 0.42, reach: 0.55, fall: 0.05, size: 0.055 },
	swing: { n: 8, colors: [0xffffff, 0xd8f0ff], at: 0.12, reach: 0.55, fall: 0, size: 0.045 },
	flip: { n: 8, colors: [0xffffff, 0xd9a8ff, 0xffe27a], at: 0.3, reach: 0.55, fall: 0.25, size: 0.045 },
	flare: { n: 12, colors: [0xffe27a, 0xff9a2e, 0xff5a1e], at: 0.05, reach: 0.6, fall: -0.45, size: 0.05 },
	jump: { n: 12, colors: [0xffe27a, 0xffffff, 0xffb52e], at: 0.2, reach: 0.65, fall: 0.35, size: 0.05 },
	nod: { n: 6, colors: [0xffe27a, 0xffffff], at: 0.2, reach: 0.58, fall: 0, size: 0.045 },
	unfold: { n: 6, colors: [0xffffff, 0xbdf2a8], at: 0.36, reach: 0.55, fall: 0.2, size: 0.04 },
};
const luck = (n: number) => {
	const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
	return v - Math.floor(v);
};

/** The bits in the air `k` of the way through; `seed` makes neighbours differ. */
export const reactBits = (kind: ReactKind | undefined, k: number, seed: number): ReactBit[] => {
	const spec = kind && BITS[kind];
	if (!spec || k <= spec.at || k >= 1) return [];
	const t = (k - spec.at) / (1 - spec.at);
	return Array.from({ length: spec.n }, (_, i) => {
		const angle = spec.up ? -PI / 2 + ((i + luck(seed + i)) / spec.n - 0.5) * PI * 0.95 : ((i + luck(seed + i) * 0.7) / spec.n) * PI * 2;
		const far = spec.reach * (0.65 + 0.5 * luck(seed + i * 3.3)) * (1 - (1 - t) ** 2.2);
		return {
			x: Math.cos(angle) * far,
			y: Math.sin(angle) * far + spec.fall * t * t * 0.6,
			size: spec.size * 1.5 * (0.7 + 0.7 * luck(seed + i * 5.1)) * (1 - 0.45 * t),
			color: spec.colors[i % spec.colors.length],
			alpha: Math.min(1, t * 8) * (1 - t * t),
		};
	});
};
