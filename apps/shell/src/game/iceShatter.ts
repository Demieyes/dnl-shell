// Ice shatter (board.winFx 'snow'): a frozen winning symbol breaks into its own pieces of ice.
// Each symbol picture is cut once into pieces by nearest-point regions (a Voronoi split): points are scattered over
// the square on a shaken grid, and each piece is the part of the square closer to its point than to any other.
// A piece is the symbol's own picture inside that outline, on a pale chunk of ice with a thin icy edge, made once into a small texture, so
// a burst only hands ready pictures to the snow pool. Cutting happens in spare moments after load, a symbol at a time.
import { Container, Graphics, Rectangle, Sprite, type Renderer, type Texture } from 'pixi.js';

/** the square a symbol is cut at, in pixels */
export const CUT = 128;
export type Piece = { texture: Texture; dx: number; dy: number };
type Point = [number, number];

const cache = new Map<string, Piece[]>();
let renderer: Renderer | null = null;
let lookup: (name: string) => Texture | undefined = () => undefined;

/** a small repeatable random, so a symbol always breaks the same way */
const seeded = (seed: number) => () => {
	seed = (seed * 1664525 + 1013904223) >>> 0;
	return seed / 4294967296;
};
const hash = (text: string) => [...text].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);

/** points on a cols x rows grid, each shaken inside its own box, so the pieces come out even in size */
const scatter = (cols: number, rows: number, rnd: () => number): Point[] => {
	const out: Point[] = [];
	for (let r = 0; r < rows; r += 1)
		for (let c = 0; c < cols; c += 1)
			out.push([((c + 0.15 + 0.7 * rnd()) / cols) * CUT, ((r + 0.15 + 0.7 * rnd()) / rows) * CUT]);
	return out;
};

/** keeps the part of the outline closer to `a` than to `b` (one cut along the line halfway between them) */
const keepNear = (poly: Point[], a: Point, b: Point): Point[] => {
	const [nx, ny] = [b[0] - a[0], b[1] - a[1]];
	const mid = ((a[0] + b[0]) / 2) * nx + ((a[1] + b[1]) / 2) * ny;
	const side = (p: Point) => p[0] * nx + p[1] * ny - mid;
	const out: Point[] = [];
	for (let i = 0; i < poly.length; i += 1) {
		const p = poly[i];
		const q = poly[(i + 1) % poly.length];
		const [sp, sq] = [side(p), side(q)];
		if (sp <= 0) out.push(p);
		if (sp < 0 !== sq < 0) {
			const t = sp / (sp - sq);
			out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
		}
	}
	return out;
};

const regions = (points: Point[]) =>
	points.map((a) => {
		let poly: Point[] = [[0, 0], [CUT, 0], [CUT, CUT], [0, CUT]];
		for (const b of points) if (b !== a && poly.length) poly = keepNear(poly, a, b);
		return poly;
	});

const cut = (name: string, count: 12 | 24) => {
	const key = `${name}:${count}`;
	const done = cache.get(key);
	if (done) return done;
	const picture = lookup(name);
	if (!renderer || !picture || picture.width <= 1) return undefined;
	const [cols, rows] = count === 24 ? [6, 4] : [4, 3];
	const pieces: Piece[] = [];
	for (const poly of regions(scatter(cols, rows, seeded(hash(key))))) {
		if (poly.length < 3) continue;
		const flat = poly.flat();
		const xs = poly.map((p) => p[0]);
		const ys = poly.map((p) => p[1]);
		const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
		const box = new Container();
		const art = new Sprite(picture);
		art.width = art.height = CUT;
		const mask = new Graphics().poly(flat).fill(0xffffff);
		art.mask = mask;
		// the frost that glazed the symbol breaks with it: each piece is a pale chunk of ice with the picture inside
		const ice = new Graphics().poly(flat).fill({ color: 0xdff2ff, alpha: 0.3 });
		const edge = new Graphics().poly(flat).stroke({ color: 0xe8f6ff, width: 2, alpha: 0.8 });
		box.addChild(ice, art, mask, edge);
		const texture = renderer.generateTexture({ target: box, resolution: 2, frame: new Rectangle(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4) });
		box.destroy({ children: true });
		pieces.push({ texture, dx: (x0 + x1) / 2 - CUT / 2, dy: (y0 + y1) / 2 - CUT / 2 });
	}
	cache.set(key, pieces);
	return pieces;
};

/** The pieces a symbol breaks into (cut now if the spare-time cutting has not reached it yet). */
export const piecesOf = (name: string, count: 12 | 24) => cut(name, count);

/** Called by the snow layer: remembers how to find symbol pictures and cuts them in spare moments. */
export const mountIceShatter = (r: Renderer, find: (name: string) => Texture | undefined, names: () => string[]) => {
	renderer = r;
	lookup = find;
	let stopped = false;
	const idle = (fn: () => void) =>
		typeof requestIdleCallback === 'function' ? requestIdleCallback(fn, { timeout: 1500 }) : setTimeout(fn, 60);
	const queue: [string, 12 | 24][] = [];
	const fill = () => {
		for (const name of names()) for (const n of [24, 12] as const) if (!cache.has(`${name}:${n}`)) queue.push([name, n]);
	};
	const step = () => {
		if (stopped) return;
		if (!queue.length) fill();
		const next = queue.shift();
		if (next) cut(...next);
		// nothing loaded yet: look again in a moment; done: stop
		if (queue.length || (next && !cache.has(`${next[0]}:${next[1]}`))) idle(step);
		else if (!next) setTimeout(() => idle(step), 2000);
	};
	idle(step);
	return () => {
		stopped = true;
		for (const pieces of cache.values()) for (const p of pieces) p.texture.destroy(true);
		cache.clear();
		renderer = null;
	};
};
