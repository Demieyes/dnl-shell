// A god's lightning (game.lightning 'gold'; God of Dice, 1 Jan 2027, Dylan: "He's a god, It should be epic looking and match the Yellow").
// A bolt is a forked, tapering shape, not a line of one width: it races down, hits with a shockwave, sparks and cracks along the ground,
// strikes twice more down the same channel, then thins out and breaks up. Drawn on a 2D canvas; `t` is ms since the strike began.
export type Point = { x: number; y: number };
type Limb = { points: Point[]; width: number; from: number; span: number };
export type Bolt = { limbs: Limb[]; again: Limb[][]; end: Point; size: number; sparks: { a: number; v: number; s: number; life: number }[]; cracks: Point[][]; hit: boolean; power: number };
export const STRIKE_MS = 760;

/** A jagged way from a to b. */
export const run = (a: Point, b: Point, kick: number, depth: number): Point[] => {
	let line = [a, b];
	let k = kick * Math.hypot(b.x - a.x, b.y - a.y);
	for (let d = 0; d < depth; d += 1, k *= 0.53) {
		const next: Point[] = [line[0]];
		for (let i = 1; i < line.length; i += 1) {
			const [p, q] = [line[i - 1], line[i]];
			const long = Math.hypot(q.x - p.x, q.y - p.y) || 1;
			const off = (Math.random() - 0.5) * 2 * k;
			const at = 0.38 + Math.random() * 0.24;
			next.push({ x: p.x + (q.x - p.x) * at - ((q.y - p.y) / long) * off, y: p.y + (q.y - p.y) * at + ((q.x - p.x) / long) * off }, q);
		}
		line = next;
	}
	return line;
};
const fork = (limb: Limb, size: number, level: number, out: Limb[]) => {
	const p = limb.points;
	const count = level ? 1 + Math.floor(Math.random() * 2) : 5 + Math.floor(Math.random() * 3);
	const long = Math.hypot(p[p.length - 1].x - p[0].x, p[p.length - 1].y - p[0].y);
	for (let n = 0; n < count; n += 1) {
		const at = Math.min(0.9, 0.12 + ((n + Math.random() * 0.8) / count) * 0.78);
		const i = Math.max(1, Math.floor(at * (p.length - 1)));
		const way = Math.atan2(p[p.length - 1].y - p[0].y, p[p.length - 1].x - p[0].x) + ((n + level) % 2 ? 1 : -1) * (0.42 + Math.random() * 0.55);
		const reach = long * (level ? 0.42 : 0.2 + Math.random() * 0.24) * (1.1 - at * 0.5);
		const to = { x: p[i].x + Math.cos(way) * reach, y: p[i].y + Math.sin(way) * reach };
		const child: Limb = { points: run(p[i], to, 0.15, level ? 3 : 4), width: limb.width * (level ? 0.5 : 0.44), from: limb.from + limb.span * at, span: 0.3 * limb.span };
		out.push(child);
		if (level < 1) fork(child, size, level + 1, out);
	}
};
const tree = (a: Point, b: Point, size: number): Limb[] => {
	const trunk: Limb = { points: run(a, b, 0.11, 6), width: size, from: 0, span: 1 };
	const out = [trunk];
	fork(trunk, size, 0, out);
	return out;
};
/** `size`: how wide the trunk is at its root, px. `hit`: it strikes something there (shockwave, sparks, cracks). */
export const makeBolt = (a: Point, b: Point, size: number, { hit = true, power = 1 } = {}): Bolt => {
	const limbs = tree(a, b, size);
	return {
		limbs,
		// the strikes after the first keep the trunk and throw new forks
		again: [0, 1].map(() => { const own = [{ ...limbs[0], points: limbs[0].points.map((p, i, all) => (i && i < all.length - 1 ? { x: p.x + (Math.random() - 0.5) * size * 0.9, y: p.y } : p)) }]; fork(own[0], size, 0, own); return own; }),
		end: b, size, hit, power,
		sparks: Array.from({ length: hit ? Math.round(26 * power) : 0 }, () => ({ a: -Math.PI * (0.06 + Math.random() * 0.88), v: size * (26 + Math.random() * 60), s: size * (0.1 + Math.random() * 0.2), life: 0.35 + Math.random() * 0.4 })),
		cracks: hit ? [-1, 1].flatMap((side) => [0, 1, 2].map((n) => run(b, { x: b.x + side * size * (7 + n * 4 + Math.random() * 4), y: b.y + size * (n - 0.6) * 1.1 }, 0.13, 4))) : [],
	};
};
/** The outline of a tapering bolt along `points`, `wide` at its root, as far as `upTo` of its length. */
export const outline = (points: Point[], wide: number, upTo = 1, root = 1, tip = 0.1): Point[] => {
	const n = Math.max(1, Math.ceil((points.length - 1) * upTo));
	const left: Point[] = [];
	const right: Point[] = [];
	for (let i = 0; i <= n; i += 1) {
		const [p, q] = [points[Math.max(0, i - 1)], points[Math.min(n, i + 1)]];
		const long = Math.hypot(q.x - p.x, q.y - p.y) || 1;
		const half = (wide / 2) * (root + (tip - root) * (i / (points.length - 1))) * (i === n && upTo < 1 ? 0.2 : 1);
		const [nx, ny] = [(-(q.y - p.y) / long) * half, ((q.x - p.x) / long) * half];
		left.push({ x: points[i].x + nx, y: points[i].y + ny });
		right.push({ x: points[i].x - nx, y: points[i].y - ny });
	}
	return [...left, ...right.reverse()];
};
const body = (ctx: CanvasRenderingContext2D, points: Point[], wide: number, upTo: number, root = 1, tip = 0.1) => {
	outline(points, wide, upTo, root, tip).forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
	ctx.closePath();
};
const LAYERS: [number, string, number][] = [[7.5, '255,110,8', 0.13], [4.2, '255,140,14', 0.24], [2.1, '255,172,24', 0.95], [1.25, '255,222,88', 1], [0.62, '255,253,236', 1]];
/** Draws the bolt as it is `t` ms into its strike; false once it is over. */
export const drawBolt = (ctx: CanvasRenderingContext2D, bolt: Bolt, t: number): boolean => {
	if (t < 0) return true;
	if (t > STRIKE_MS) return false;
	const GROUND = 75;
	const down = Math.min(1, t / GROUND);
	// bright as it connects, two more strokes, then it starves
	const beat = t < GROUND ? 0.6 : t < 155 ? 1 : t < 190 ? 0.42 : t < 265 ? 0.95 : t < 300 ? 0.4 : t < 365 ? 0.85 : 0.85 * Math.max(0, 1 - (t - 365) / 270) ** 1.5;
	const limbs = t < 190 ? bolt.limbs : t < 300 ? bolt.again[0] : bolt.again[1];
	const thin = t < GROUND ? 0.62 : t < 120 ? 1.3 : t < 365 ? 1 : Math.max(0.12, 1 - (t - 365) / 300);
	ctx.save();
	ctx.globalCompositeOperation = 'lighter';
	if (bolt.hit && t > GROUND) {
		const k = (t - GROUND) / (STRIKE_MS - GROUND);
		const { x, y } = bolt.end;
		const glow = bolt.size * (17 + 9 * k) * bolt.power;
		const light = ctx.createRadialGradient(x, y, 0, x, y, glow);
		const on = (1 - k) ** 1.6;
		light.addColorStop(0, `rgba(255,246,205,${0.95 * on})`);
		light.addColorStop(0.16, `rgba(255,205,70,${0.7 * on})`);
		light.addColorStop(0.5, `rgba(255,130,16,${0.24 * on})`);
		light.addColorStop(1, 'rgba(255,90,0,0)');
		ctx.fillStyle = light;
		ctx.fillRect(x - glow, y - glow, glow * 2, glow * 2);
	}
	if (beat > 0.01)
		for (const [wide, color, alpha] of LAYERS) {
			ctx.fillStyle = `rgba(${color},${alpha * beat})`;
			ctx.beginPath();
			for (const limb of limbs) {
				const grown = Math.min(1, (down - limb.from) / limb.span);
				if (grown > 0) body(ctx, limb.points, limb.width * wide * thin, grown, 1, limb === limbs[0] ? 0.62 : 0.06);
			}
			ctx.fill('nonzero');
		}
	if (bolt.hit && t > GROUND) {
		const s = (t - GROUND) / 1000;
		const { x, y } = bolt.end;
		// the ring runs out along the ground
		for (const [late, far] of [[0, 1], [0.07, 0.62]]) {
			const r = (s - late) / 0.42;
			if (r <= 0 || r >= 1) continue;
			const out = bolt.size * 21 * far * bolt.power * (1 - (1 - r) ** 3);
			for (const [w, c, a] of [[1.7, '255,150,20', 0.5], [0.6, '255,240,180', 0.9]] as const) {
				ctx.lineWidth = bolt.size * w * (1 - r) + 0.5;
				ctx.strokeStyle = `rgba(${c},${a * (1 - r)})`;
				ctx.beginPath();
				ctx.ellipse(x, y, out, out * 0.24, 0, 0, 7);
				ctx.stroke();
			}
		}
		const c = Math.max(0, 1 - s / 0.4);
		if (c)
			for (const [wide, color, alpha] of LAYERS.slice(1)) {
				ctx.fillStyle = `rgba(${color},${alpha * c})`;
				ctx.beginPath();
				for (const crack of bolt.cracks) body(ctx, crack, bolt.size * 0.34 * wide, Math.min(1, s / 0.07), 1, 0.05);
				ctx.fill('nonzero');
			}
		for (const spark of bolt.sparks) {
			const f = s / spark.life;
			if (f >= 1) continue;
			const [vx, vy] = [Math.cos(spark.a) * spark.v, Math.sin(spark.a) * spark.v + bolt.size * 150 * s];
			const [px, py] = [x + Math.cos(spark.a) * spark.v * s, y + Math.sin(spark.a) * spark.v * s + bolt.size * 75 * s * s];
			ctx.strokeStyle = `rgba(255,${Math.round(235 - 110 * f)},${Math.round(150 - 130 * f)},${1 - f * f})`;
			ctx.lineWidth = Math.max(1, spark.s * 1.6 * (1 - f * 0.6));
			ctx.beginPath();
			ctx.moveTo(px, py);
			ctx.lineTo(px - vx * 0.022, py - vy * 0.022);
			ctx.stroke();
		}
	}
	ctx.restore();
	return true;
};
