// board.winFx 'snow': the snow on the tumbling board, drawn by one pool of sprites made once and reused.
// Nothing is made or thrown away while it plays: each effect takes free sprites from the pool, one loop on the
// app's ticker moves them, and a finished sprite goes back to the pool. (The old way rebuilt a list of puffs
// every frame, which the snowball throw stuttered on.)
// Effects are planned in phases (games/snowball-brawl/source/vfx/*.json): one strong beat on the gameplay moment,
// lighter layers around it. With "reduce motion" on, only the frost, rings, flashes and splats are kept.
import { Container, Graphics, Sprite, type Renderer, type Texture, type Ticker } from 'pixi.js';
import { CUT, mountIceShatter, piecesOf } from './iceShatter';

export type FxKind = 'lump' | 'glitter' | 'ring' | 'flash' | 'glaze' | 'crack' | 'splat' | 'ribbon' | 'halo' | 'shard';
const KINDS: Exclude<FxKind, 'shard'>[] = ['lump', 'glitter', 'ring', 'flash', 'glaze', 'crack', 'splat', 'ribbon', 'halo'];
/** the moving bits a player can switch off; the rest is a still flash or frost */
const MOTION: FxKind[] = ['lump', 'glitter', 'ribbon', 'shard'];
// room for a whole board of winners breaking into pieces at once, with the snow around them
const MAX = 640;
const BASE = 64;

type Particle = {
	on: boolean;
	kind: FxKind;
	sprite: Sprite;
	x: number; y: number; vx: number; vy: number;
	/** pixels per second per second, and the share of speed kept each second */
	g: number; drag: number;
	t: number; life: number; delay: number;
	s0: number; s1: number;
	alpha: number;
	/** 0: fades out over its life; 1: holds, then fades over the last quarter */
	hold: boolean;
	fadeIn: number;
	rot: number; vr: number;
};

const pool: Particle[] = [];
let layer: Container | null = null;
let live = 0;
const textures = {} as Record<Exclude<FxKind, 'shard'>, Texture>;
const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
/** the board's state says when a spin is being skipped (nothing is drawn then) */
let skipping = () => false;

const draw = (kind: Exclude<FxKind, 'shard'>) => {
	const g = new Graphics();
	const c = BASE / 2;
	switch (kind) {
		case 'lump':
			g.circle(c, c, 28).fill(0xffffff).stroke({ color: 0xb9d6f0, width: 4 });
			g.circle(c - 8, c - 9, 9).fill({ color: 0xffffff, alpha: 0.9 });
			break;
		case 'glitter':
			g.poly([c, 2, c + 6, c - 6, BASE - 2, c, c + 6, c + 6, c, BASE - 2, c - 6, c + 6, 2, c, c - 6, c - 6]).fill(0xffffff);
			break;
		case 'ring':
			g.circle(c, c, 28).fill({ color: 0xe6f4ff, alpha: 0.12 }).stroke({ color: 0xffffff, width: 5 });
			break;
		case 'flash':
		case 'halo':
			for (let i = 10; i >= 1; i -= 1) g.circle(c, c, (i / 10) * 31).fill({ color: 0xffffff, alpha: 0.11 });
			break;
		case 'glaze':
			g.roundRect(3, 3, BASE - 6, BASE - 6, 14).fill({ color: 0xdff2ff, alpha: 0.5 }).stroke({ color: 0xffffff, width: 3 });
			g.moveTo(10, 18).lineTo(24, 10).stroke({ color: 0xffffff, width: 3, alpha: 0.9 });
			break;
		case 'crack': {
			// a star of jagged cracks, the same every time
			const arms = [0.2, 1.3, 2.3, 3.5, 4.6, 5.6];
			for (const a of arms) {
				let x = c;
				let y = c;
				g.moveTo(x, y);
				for (let s = 1; s <= 3; s += 1) {
					const r = s * 9;
					const wob = (s % 2 ? 0.28 : -0.22) * (a % 1 > 0.5 ? 1 : -1);
					x = c + Math.cos(a + wob) * r;
					y = c + Math.sin(a + wob) * r;
					g.lineTo(x, y);
				}
				g.stroke({ color: 0xffffff, width: 3, alpha: 0.95 });
			}
			break;
		}
		case 'splat': {
			const blobs: [number, number, number][] = [[0, 0, 17], [16, -6, 9], [-15, 8, 8], [6, 17, 7], [-9, -16, 7], [22, 12, 5], [-24, -6, 5], [12, -20, 4]];
			for (const [x, y, r] of blobs) g.circle(c + x, c + y, r + 2).fill(0xb9d6f0);
			for (const [x, y, r] of blobs) g.circle(c + x, c + y, r).fill(0xffffff);
			break;
		}
		case 'ribbon':
			g.roundRect(c - 5, c - 12, 10, 24, 3).fill(0xffffff);
			break;
	}
	return g;
};

/** Called once by the board's SnowFx layer: makes the pictures and the pool and starts the loop. */
export const mountSnowFx = (
	renderer: Renderer,
	ticker: Ticker,
	isSkipping: () => boolean,
	symbols?: { find: (name: string) => Texture | undefined; names: () => string[] },
) => {
	skipping = isSkipping;
	const stopShatter = symbols ? mountIceShatter(renderer, symbols.find, symbols.names) : () => {};
	for (const kind of KINDS) {
		const g = draw(kind);
		textures[kind] = renderer.generateTexture({ target: g, resolution: 2 });
		g.destroy();
	}
	layer = new Container();
	pool.length = 0;
	live = 0;
	for (let i = 0; i < MAX; i += 1) {
		const sprite = new Sprite(textures.lump);
		sprite.anchor.set(0.5);
		sprite.visible = false;
		layer.addChild(sprite);
		pool.push({ on: false, kind: 'lump', sprite, x: 0, y: 0, vx: 0, vy: 0, g: 0, drag: 1, t: 0, life: 1, delay: 0, s0: 1, s1: 1, alpha: 1, hold: false, fadeIn: 0, rot: 0, vr: 0 });
	}
	ticker.add(update);
	return {
		layer,
		destroy: () => {
			ticker.remove(update);
			stopShatter();
			pool.length = 0;
			live = 0;
			layer = null;
			for (const kind of KINDS) textures[kind]?.destroy(true);
		},
	};
};

const update = (ticker: Ticker) => {
	if (!live) return;
	// a slow frame moves them on by the real time (up to a quarter second), so they never outlive the moment
	// (elapsedMS: deltaMS stops at 100 ms, the ticker's slowest frame, which would leave them behind the game)
	const dt = Math.min(250, ticker.elapsedMS);
	const sec = dt / 1000;
	for (const p of pool) {
		if (!p.on) continue;
		p.t += dt;
		if (p.t < p.delay) continue;
		const age = p.t - p.delay;
		if (age >= p.life) {
			p.on = false;
			p.sprite.visible = false;
			live -= 1;
			continue;
		}
		const k = age / p.life;
		const keep = p.drag === 1 ? 1 : Math.pow(p.drag, sec);
		p.vx *= keep;
		p.vy = p.vy * keep + p.g * sec;
		p.x += p.vx * sec;
		p.y += p.vy * sec;
		p.rot += p.vr * sec;
		const fadeIn = p.fadeIn ? Math.min(1, k / p.fadeIn) : 1;
		const fade = p.hold ? (k < 0.75 ? 1 : (1 - k) / 0.25) : 1 - k * k;
		const grow = 1 - (1 - k) ** 3;
		const s = p.s0 + (p.s1 - p.s0) * grow;
		const sp = p.sprite;
		sp.visible = true;
		sp.position.set(p.x, p.y);
		sp.scale.set(s);
		sp.rotation = p.rot;
		sp.alpha = p.alpha * fadeIn * fade;
	}
};

type Spawn = Partial<Omit<Particle, 'on' | 'kind' | 'sprite' | 't'>> & { size: number; tint?: number; add?: boolean; texture?: Texture };

const spawn = (kind: FxKind, o: Spawn) => {
	if (!layer || skipping() || (calm && MOTION.includes(kind))) return false;
	const p = pool.find((each) => !each.on);
	if (!p) return false;
	// a piece of ice is drawn at the size it was cut, scaled to the symbol on screen
	const scale = o.size / (kind === 'shard' ? CUT : BASE);
	Object.assign(p, {
		on: true, kind, t: 0,
		x: o.x ?? 0, y: o.y ?? 0, vx: o.vx ?? 0, vy: o.vy ?? 0, g: o.g ?? 0, drag: o.drag ?? 1,
		life: o.life ?? 600, delay: o.delay ?? 0,
		s0: (o.s0 ?? 1) * scale, s1: (o.s1 ?? o.s0 ?? 1) * scale,
		alpha: o.alpha ?? 1, hold: o.hold ?? false, fadeIn: o.fadeIn ?? 0,
		rot: o.rot ?? 0, vr: o.vr ?? 0,
	});
	const sp = p.sprite;
	sp.texture = kind === 'shard' ? o.texture! : textures[kind];
	sp.tint = o.tint ?? 0xffffff;
	sp.blendMode = o.add ? 'add' : 'normal';
	sp.visible = false;
	// newest on top
	layer.setChildIndex(sp, layer.children.length - 1);
	live += 1;
	return true;
};

const rand = (a: number, b: number) => a + Math.random() * (b - a);
const RIBBONS = [0xd8262c, 0x1f9a4a, 0xf3c64a, 0xffffff];

export const snowFx = {
	/** a frost ring that spreads off a spot */
	ring: (x: number, y: number, size: number, delay = 0, life = 650) =>
		spawn('ring', { x, y, size, delay, life, s0: 0.45, s1: 1.2, alpha: 0.95 }),
	/** a short white burst of light: the strongest beat of an effect */
	flash: (x: number, y: number, size: number, life = 240, delay = 0) =>
		spawn('flash', { x, y, size, delay, life, s0: 0.5, s1: 1.3, alpha: 0.8, add: true }),
	/** frost glazing over a winning symbol, held until it bursts */
	glaze: (x: number, y: number, size: number, delay = 0, life = 1500) =>
		spawn('glaze', { x, y, size, delay, life, s0: 0.92, s1: 1, alpha: 0.55, hold: true, fadeIn: 160 / life }),
	/** the ice cracking just before it shatters */
	crack: (x: number, y: number, size: number, delay = 0, life = 1400) =>
		spawn('crack', { x, y, size, delay, life, s0: 0.85, s1: 1, alpha: 0.95, hold: true, fadeIn: 60 / life, rot: Math.random() * Math.PI }),
	/** lumps of snow thrown up and out, falling as they fade */
	lumps: (x: number, y: number, n: number, size: number, speed = 1, delay = 0) => {
		for (let i = 0; i < n; i += 1) {
			const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.7;
			const v = rand(260, 640) * speed;
			spawn('lump', { x, y, size: size * rand(0.08, 0.2), vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 1400, drag: 0.6, life: rand(600, 900), delay, s0: 1, s1: 0.6, rot: rand(0, 6), vr: rand(-6, 6) });
		}
	},
	/** glitter that twinkles and drifts down slowly after the burst */
	glitter: (x: number, y: number, n: number, size: number, delay = 0) => {
		for (let i = 0; i < n; i += 1) {
			const a = Math.random() * Math.PI * 2;
			const v = rand(60, 220);
			spawn('glitter', { x, y, size: size * rand(0.12, 0.22), vx: Math.cos(a) * v, vy: Math.sin(a) * v - 80, g: 140, drag: 0.15, life: rand(700, 1100), delay: delay + rand(0, 160), s0: 0.3, s1: 1, rot: rand(0, 1), vr: rand(-3, 3), add: true, tint: Math.random() < 0.35 ? 0xbfe4ff : 0xffffff });
		}
	},
	/** a flat splat of snow where a snowball hits; it clears quickly so the multiplier it leaves is seen */
	splat: (x: number, y: number, size: number, life = 420) =>
		spawn('splat', { x, y, size, life, s0: 0.7, s1: 1.05, alpha: 0.9, rot: Math.random() * Math.PI * 2 }),
	/** ribbons and bits of wrapping thrown out of a present */
	ribbons: (x: number, y: number, n: number, size: number, delay = 0) => {
		for (let i = 0; i < n; i += 1) {
			const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.5;
			const v = rand(320, 760);
			spawn('ribbon', { x, y, size: size * rand(0.5, 0.8), vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 900, drag: 0.35, life: rand(900, 1300), delay, rot: rand(0, 6), vr: rand(-10, 10), tint: RIBBONS[i % RIBBONS.length] });
		}
	},
	/** a warm glow behind a present that is about to open */
	halo: (x: number, y: number, size: number, life = 1300) =>
		spawn('halo', { x, y, size, life, s0: 0.8, s1: 1.25, alpha: 0.75, hold: true, fadeIn: 0.25, tint: 0xffd56a, add: true }),
	/** a puff left behind by a flying multiplier */
	trail: (x: number, y: number, size: number) =>
		spawn('lump', { x: x + rand(-6, 6), y: y + rand(-6, 6), size: size * rand(0.08, 0.14), vy: rand(-30, 30), vx: rand(-30, 30), drag: 0.2, life: rand(300, 450), s0: 1, s1: 0.2 }),
	/**
	 * A frozen symbol breaks into its own pieces of ice: each piece flies out from the middle, spinning, then falls and
	 * fades. Returns false when there is nothing to break (picture not loaded, "reduce motion", a skip), so the caller
	 * can fade the symbol out the old way.
	 */
	shatter: (name: string, x: number, y: number, size: number, count: 12 | 24 = 24) => {
		if (!layer || skipping() || calm) return false;
		const pieces = piecesOf(name, count);
		if (!pieces?.length) return false;
		const k = size / CUT;
		for (const piece of pieces) {
			const [ox, oy] = [piece.dx * k, piece.dy * k];
			const away = Math.hypot(ox, oy) || 1;
			const v = rand(240, 520);
			spawn('shard', {
				texture: piece.texture, size, x: x + ox, y: y + oy,
				vx: (ox / away) * v + rand(-40, 40), vy: (oy / away) * v - rand(160, 340),
				g: 1500, drag: 0.5, life: rand(620, 860), s0: 1, s1: 0.82,
				rot: 0, vr: rand(-7, 7),
			});
		}
		return true;
	},
	/** fades out every effect of these kinds within `ms` (the frost as its symbol bursts) */
	fadeOut: (kinds: FxKind[], ms = 140) => {
		for (const p of pool) if (p.on && kinds.includes(p.kind)) p.life = Math.min(p.life, Math.max(0, p.t - p.delay) + ms);
	},
	calm,
};

// board.winFx 'potion' (Cauldron Queen): the same pool, tinted for a witch's shop
let BREW = 0x7cf0a4;
let VIOLET = 0xc49bff;
/** a game's own two effect colours (Wicker Husband: straw and burnt orange) in place of the brew green and violet */
export const fxPalette = (main: number, accent: number) => {
	BREW = main;
	VIOLET = accent;
};
const GOLD = 0xffd56a;
export const potionFx = {
	/** a winning symbol (straw games): a warm flare, a ring, and sparks and straw thrown off it */
	win: (x: number, y: number, size: number, delay = 0) => {
		spawn('halo', { x, y, size: size * 1.3, life: 900, delay, s0: 0.6, s1: 1.2, alpha: 0.7, hold: true, fadeIn: 0.12, tint: GOLD, add: true });
		spawn('ring', { x, y, size, life: 520, delay, s0: 0.45, s1: 1.4, alpha: 0.85, tint: 0xffb040, add: true });
		for (let i = 0; i < 5; i += 1) {
			const a = Math.random() * Math.PI * 2;
			const v = rand(160, 420);
			spawn('glitter', { x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 120, g: 500, drag: 0.4, size: size * rand(0.12, 0.22), life: rand(600, 1000), delay: delay + rand(0, 120), s0: 1, s1: 0.3, rot: rand(0, 6), vr: rand(-6, 6), tint: i % 2 ? 0xffd66a : 0xff8a2a, add: true });
		}
	},
	/** a potion lands: a flash, a green ring, droplets thrown up and a few sparkles */
	splash: (x: number, y: number, size: number, delay = 0) => {
		spawn('flash', { x, y, size: size * 1.1, life: 260, delay, s0: 0.6, s1: 1.2, alpha: 0.8, tint: BREW, add: true });
		spawn('ring', { x, y, size, life: 560, delay, s0: 0.4, s1: 1.35, alpha: 0.9, tint: BREW, add: true });
		for (let i = 0; i < 10; i += 1) {
			const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.4;
			const v = rand(260, 620);
			spawn('lump', { x, y, size: size * rand(0.07, 0.13), vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 1300, drag: 0.4, life: rand(520, 800), delay, tint: i % 3 ? BREW : VIOLET, s0: 1, s1: 0.5 });
		}
		for (let i = 0; i < 4; i += 1) spawn('glitter', { x: x + rand(-size * 0.3, size * 0.3), y: y + rand(-size * 0.3, size * 0.3), size: size * rand(0.12, 0.2), life: rand(500, 800), delay: delay + rand(60, 220), s0: 0.3, s1: 1, rot: rand(0, 1), vr: rand(-3, 3), tint: 0xffffff, add: true });
	},
	/** an ingredient boosts a potion: sparkles stream from one to the other, then the potion flares gold */
	boost: (from: [number, number], to: [number, number], size: number, delay = 0) => {
		const travel = 380;
		const [dx, dy] = [to[0] - from[0], to[1] - from[1]];
		for (let i = 0; i < 9; i += 1) {
			const lag = i * 26;
			spawn('glitter', { x: from[0], y: from[1], vx: (dx / travel) * 1000, vy: (dy / travel) * 1000, size: size * rand(0.12, 0.2), life: travel, delay: delay + lag, s0: 1, s1: 0.5, rot: rand(0, 1), vr: rand(-6, 6), tint: i % 2 ? GOLD : BREW, add: true });
		}
		spawn('halo', { x: to[0], y: to[1], size: size * 1.2, life: 520, delay: delay + travel, s0: 0.7, s1: 1.2, alpha: 0.85, hold: true, fadeIn: 0.15, tint: GOLD, add: true });
		spawn('ring', { x: to[0], y: to[1], size, life: 480, delay: delay + travel, s0: 0.5, s1: 1.3, alpha: 0.9, tint: GOLD, add: true });
	},
	/** the Cauldron boils over: green waves roll out from it and every potion it reaches flares */
	sync: (from: [number, number], targets: [number, number][], size: number) => {
		for (let i = 0; i < 3; i += 1) spawn('ring', { x: from[0], y: from[1], size, life: 900, delay: i * 140, s0: 0.5, s1: 6, alpha: 0.7, tint: i % 2 ? VIOLET : BREW, add: true });
		spawn('flash', { x: from[0], y: from[1], size: size * 1.4, life: 420, s0: 0.6, s1: 1.4, alpha: 0.9, tint: BREW, add: true });
		for (const [x, y] of targets) {
			const reach = (Math.hypot(x - from[0], y - from[1]) / (size * 5.5)) * 900;
			spawn('halo', { x, y, size: size * 1.15, life: 560, delay: reach, s0: 0.7, s1: 1.25, alpha: 0.85, hold: true, fadeIn: 0.2, tint: BREW, add: true });
			for (let i = 0; i < 3; i += 1) spawn('glitter', { x: x + rand(-size * 0.3, size * 0.3), y: y + rand(-size * 0.3, size * 0.3), size: size * rand(0.12, 0.18), life: rand(400, 650), delay: reach + rand(0, 160), s0: 0.3, s1: 1, tint: 0xffffff, add: true });
		}
	},
	/** bubbles rising off a potion while it waits on the shelf */
	bubbles: (x: number, y: number, size: number, count = 4) => {
		for (let i = 0; i < count; i += 1) spawn('ring', { x: x + rand(-size * 0.25, size * 0.25), y: y - size * 0.2, size: size * rand(0.08, 0.14), vy: rand(-140, -80), vx: rand(-15, 15), life: rand(700, 1100), delay: rand(0, 400), s0: 0.6, s1: 1, alpha: 0.8, tint: i % 2 ? BREW : VIOLET });
	},
};


// board.winFx 'fire' (Gear Jammer): the same pool, tinted: winners burn, metal throws sparks
export const roadFx = {
	flash: (x: number, y: number, size: number) => {
		spawn('flash', { x, y, size, life: 260, s0: 0.5, s1: 1.3, alpha: 0.85, add: true, tint: 0xffd890 });
		spawn('ring', { x, y, size, life: 520, s0: 0.4, s1: 1.25, alpha: 0.9, tint: 0xffb040, add: true });
	},
	/** one wave of a horn blast */
	wave: (x: number, y: number, size: number, delay: number) => spawn('ring', { x, y, size, delay, life: 620, s0: 0.06, s1: 1, alpha: 0.34, tint: 0xffe2a0, add: true }),
	/** sparks off steel: thrown up and out, bright, gone quickly */
	sparks: (x: number, y: number, n: number, size: number) => {
		for (let i = 0; i < n; i += 1) {
			const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.5;
			const v = rand(260, 760);
			spawn('glitter', { x, y, size: size * rand(0.08, 0.17), vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 1500, drag: 0.5, life: rand(320, 620), s0: 1, s1: 0.3, rot: rand(0, 3), vr: rand(-9, 9), add: true, tint: Math.random() < 0.4 ? 0xfff2c0 : 0xffa030 });
		}
	},
	/** a winning symbol on fire: flames lick up round it until it bursts */
	fire: (x: number, y: number, size: number, delay = 0) => {
		for (let i = 0; i < 9; i += 1) {
			const across = (i / 8 - 0.5) * size * 0.86;
			spawn('halo', { x: x + across, y: y + size * rand(0.22, 0.42), size: size * rand(0.36, 0.56), vx: -across * 0.5, vy: -rand(150, 330), delay: delay + i * 52 + rand(0, 60), life: rand(420, 640), s0: 1, s1: 0.25, alpha: 0.75, add: true, tint: i % 3 ? 0xff7a1e : 0xffc84a });
		}
	},
	burst: (x: number, y: number, size: number) => {
		spawn('flash', { x, y, size: size * 1.15, life: 220, s0: 0.5, s1: 1.25, alpha: 0.75, add: true, tint: 0xffc070 });
		roadFx.sparks(x, y, 5, size);
	},
};
