// Ribbit Ronin's Cut (game.slash, the maths' `slash` event): a straight line runs across the board from his side, every symbol it
// passes through splits along that line, the halves slide apart and go, and the cell's new symbol pops in. Flat shapes only: no
// glow, no particles (Dylan, 1 Jan 2027: "no fire needed. Just clean effects"). Drawn on the board's canvas, over the symbols.
import { Assets, Container, Graphics, MeshSimple, Texture, type Ticker } from 'pixi.js';

import { assetUrl } from './assets';
import { SYMBOL_SIZE as S } from './constants';
import { game, symbolIds } from './gameConfig';

type Point = [number, number];
type Line = { a: Point; b: Point };
type Half = { root: Container; nx: number; ny: number };
type Piece = { halves: Half[]; t: number; ms: number };
type Streak = { line: Line; g: Graphics; t: number; ms: number; gold?: boolean };

const INK = 0x14202a;
const clamp = (t: number) => Math.min(1, Math.max(0, t));
const out = (t: number) => 1 - (1 - clamp(t)) ** 3;
const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

let layer: Container | null = null;
let under: Container;
let over: Container;
let pieces: Piece[] = [];
let streaks: Streak[] = [];
const textures = new Map<string, Texture>();

/** the part of a shape on one side of a line (side 1: above it, -1: below it) */
const keep = (shape: Point[], { a, b }: Line, side: number): Point[] => {
	const far = ([x, y]: Point) => side * ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]));
	const kept: Point[] = [];
	shape.forEach((p, i) => {
		const q = shape[(i + 1) % shape.length];
		const [dp, dq] = [far(p), far(q)];
		if (dp >= 0) kept.push(p);
		if (dp >= 0 !== dq >= 0) kept.push([p[0] + ((q[0] - p[0]) * dp) / (dp - dq), p[1] + ((q[1] - p[1]) * dp) / (dp - dq)]);
	});
	return kept;
};
/** a rounded square about 0,0 */
const plate = (size: number, r: number): Point[] => {
	const h = size / 2;
	return [[h - r, -h + r, -90], [h - r, h - r, 0], [-h + r, h - r, 90], [-h + r, -h + r, 180]].flatMap(([x, y, from]) =>
		[0, 22.5, 45, 67.5, 90].map((d): Point => [x + r * Math.cos(((from + d) * Math.PI) / 180), y + r * Math.sin(((from + d) * Math.PI) / 180)]),
	);
};

/** one half of a symbol, its plate with it, about the cell's middle */
const halfOf = (name: string, line: Line, side: number) => {
	const root = new Container();
	const scale = game.symbolScale ?? 1;
	const look = game.plates?.symbols.includes(name) ? game.plates : game.plates?.sets?.find((set) => set.symbols.includes(name));
	if (look) {
		const size = S * (game.plates?.size ?? 0.95) * scale;
		const g = new Graphics();
		for (const [share, color] of [[1, look.rim], [0.91, look.fill]] as const) {
			const shape = keep(plate(size * share, size * 0.17 * share), line, side);
			if (shape.length > 2) g.poly(shape.flat()).fill(color);
		}
		root.addChild(g);
	}
	const texture = textures.get(name);
	if (texture) {
		const size = S * (game.symbolSize?.[name] ?? 1) * scale;
		const h = size / 2;
		const shape = keep([[-h, -h], [h, -h], [h, h], [-h, h]], line, side);
		if (shape.length > 2) {
			const indices: number[] = [];
			for (let i = 1; i < shape.length - 1; i += 1) indices.push(0, i, i + 1);
			root.addChild(new MeshSimple({ texture, vertices: new Float32Array(shape.flat()), uvs: new Float32Array(shape.flatMap(([x, y]) => [(x + h) / size, (y + h) / size])), indices: new Uint32Array(indices) }));
		}
	}
	return root;
};

/** a blade of light: thin at both ends, fattest in the middle */
const blade = (g: Graphics, a: Point, b: Point, wide: number, color: number) => {
	const long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
	const [nx, ny] = [(-(b[1] - a[1]) / long) * wide, ((b[0] - a[0]) / long) * wide];
	const [mx, my] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
	g.moveTo(...a).quadraticCurveTo(mx + nx, my + ny, ...b).quadraticCurveTo(mx - nx, my - ny, ...a).fill(color);
};

const tick = (ticker: Ticker) => {
	const dt = ticker.elapsedMS;
	for (const s of streaks) {
		s.t += dt;
		const k = s.t / s.ms;
		const { a, b } = s.line;
		// it crosses in the first third, stands for a moment and closes to nothing along its whole length
		const head = clamp(k / 0.3);
		const wide = S * (s.gold ? 0.3 : 0.19) * (1 - out((k - 0.38) / 0.62));
		s.g.clear();
		if (wide > 0.6) {
			const to: Point = [a[0] + (b[0] - a[0]) * head, a[1] + (b[1] - a[1]) * head];
			blade(s.g, a, to, wide + S * 0.045, INK);
			blade(s.g, a, to, wide, s.gold ? 0xf6b021 : 0xffffff);
			if (s.gold) blade(s.g, a, to, wide * 0.42, 0xfff6cf);
		}
	}
	for (const p of pieces) {
		p.t += dt;
		const k = p.t / p.ms;
		const apart = S * (0.1 * out(k / 0.35) + 0.16 * clamp((k - 0.55) / 0.45) ** 2);
		for (const half of p.halves) {
			half.root.position.set(half.nx * apart, half.ny * apart);
			half.root.alpha = 1 - clamp((k - 0.62) / 0.38);
		}
	}
	for (const s of streaks.filter((one) => one.t >= one.ms)) s.g.destroy();
	streaks = streaks.filter((one) => one.t < one.ms);
	for (const p of pieces.filter((one) => one.t >= one.ms)) for (const half of p.halves) half.root.parent?.destroy({ children: true });
	pieces = pieces.filter((one) => one.t < one.ms);
};

/** Called once by components/SlashFx.svelte. */
export const mountSlash = (into: Container, ticker: Ticker) => {
	layer = into;
	under = new Container();
	over = new Container();
	into.addChild(under, over);
	for (const name of symbolIds) {
		const src = assetUrl(`symbol.${name}`);
		if (src) Assets.load<Texture>(src).then((texture) => textures.set(name, texture)).catch(() => undefined);
	}
	ticker.add(tick);
	return () => {
		ticker.remove(tick);
		layer = null;
		pieces = [];
		streaks = [];
	};
};

/** where a cut runs, in board units: from the board's right edge (his side) to its left */
export const slashLine = (left: number, right: number, reels: number): Line => ({ a: [reels * S, right * S], b: [0, left * S] });

export const slashFx = {
	ready: () => Boolean(layer) && !calm,
	/** the line itself */
	cut: (line: Line, ms: number, gold = false) => {
		if (!layer || calm) return;
		const g = new Graphics();
		over.addChild(g);
		// (a little past the symbols at both ends, onto the frame's inner edge)
		const [dx, dy] = [line.b[0] - line.a[0], line.b[1] - line.a[1]];
		streaks.push({ line: { a: [line.a[0] - dx * 0.018, line.a[1] - dy * 0.018], b: [line.b[0] + dx * 0.018, line.b[1] + dy * 0.018] }, g, t: 0, ms, gold });
	},
	/** a symbol in a cell (its middle at x, y) falls in two along the line */
	split: (name: string, x: number, y: number, line: Line, ms: number) => {
		if (!layer || calm) return;
		const local: Line = { a: [line.a[0] - x, line.a[1] - y], b: [line.b[0] - x, line.b[1] - y] };
		const [dx, dy] = [local.b[0] - local.a[0], local.b[1] - local.a[1]];
		const long = Math.hypot(dx, dy) || 1;
		const cell = new Container();
		cell.position.set(x, y);
		under.addChild(cell);
		const halves = [1, -1].map((side): Half => {
			const root = halfOf(name, local, side);
			cell.addChild(root);
			return { root, nx: (side * -dy) / long, ny: (side * dx) / long };
		});
		pieces.push({ halves, t: 0, ms });
	},
	clear: () => {
		for (const s of streaks) s.g.destroy();
		for (const p of pieces) for (const half of p.halves) half.root.parent?.destroy({ children: true });
		streaks = [];
		pieces = [];
	},
};
