// Full Service's Pressure Wash (game.wash, the maths' `pressureWash` event): she hoses a whole reel, foam covers it, and when the
// foam slides off the reel is one tall wild with its multiplier. Drawn on the board's canvas over the symbols and under the win
// amount; the tall wild stays until the next spin and answers the wins it is part of.
// Pictures, all of them the game's own: symbols/wash.png (the washed reel, one symbol wide and as tall as the board) and
// decor/foam-1.png, foam-2.png, foam-3.png (clumps of foam). Until they are there, plain drawn stand-ins are used.
import { Assets, Container, Graphics, Sprite, Text, Texture, type Renderer, type Ticker } from 'pixi.js';

import { fileUrl } from './assets';
import { SYMBOL_SIZE as S } from './constants';
import { numRows } from './gameConfig';

const H = S * numRows;
const LEAVE = 200;
const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const back = (t: number) => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2;
const clamp = (t: number) => Math.min(1, Math.max(0, t));
/** the hotter the multiplier, the hotter its number */
const heat = (mult: number) => (mult >= 50 ? 0xff4fa3 : mult >= 20 ? 0xff5a36 : mult >= 10 ? 0xffa51f : 0xffd94a);

type Clump = { sprite: Sprite; x: number; y: number; size: number; at: number; fall: number; drift: number; spin: number };
/** where the water leaves the washer, in board units, and the way it points */
export type Jet = { x: number; y: number; dx: number; dy: number };
type Column = { reel: number; root: Container; panel: Container; label: Container; art: Sprite; foam: Clump[]; jet: Graphics; t: number; ms: number; /** undefined: no hose, the foam comes by itself */ from?: () => Jet; pulse: number; done: () => void; landed: boolean; /** ms left of its way off the board as the next spin starts, or null */ leaving: number | null };

let layer: Container | null = null;
let columns: Column[] = [];
let foamTextures: Texture[] = [];
let panelTexture: Texture | null = null;
let clock = 0;

/** a repeatable scatter, so a wash looks the same each time it is tested */
const noise = (n: number) => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };

const drawFoam = (renderer: Renderer, seed: number) => {
	const g = new Graphics();
	const balls = Array.from({ length: 9 }, (_, i) => ({ x: 70 + Math.cos(i * 0.7 + seed) * 34 * noise(i + seed), y: 70 + Math.sin(i * 0.7 + seed) * 30 * noise(i * 3 + seed), r: 18 + 18 * noise(i * 7 + seed) }));
	for (const b of balls) g.circle(b.x, b.y, b.r + 5).fill(0x2a8ea6);
	for (const b of balls) g.circle(b.x, b.y, b.r).fill(0xd9f6fb);
	for (const b of balls) g.circle(b.x - b.r * 0.18, b.y - b.r * 0.22, b.r * 0.74).fill(0xffffff);
	const texture = renderer.generateTexture({ target: g, resolution: 2 });
	g.destroy();
	return texture;
};
const drawPanel = (renderer: Renderer) => {
	const g = new Graphics();
	g.roundRect(4, 4, S - 8, H - 8, S * 0.14).fill(0x0c7f92).stroke({ color: 0xffc83c, width: 9 });
	for (let i = 0; i < 6; i += 1) g.poly([S * 0.1, H * (0.08 + i * 0.16), S * 0.9, H * (0.02 + i * 0.16), S * 0.9, H * (0.07 + i * 0.16), S * 0.1, H * (0.13 + i * 0.16)]).fill({ color: 0xffffff, alpha: 0.1 });
	const texture = renderer.generateTexture({ target: g, resolution: 1 });
	g.destroy();
	return texture;
};

const drawNumber = (mult: number) => {
	const words = `x${mult}`;
	const text = new Text({ text: words, style: { fontFamily: 'Titan One', fontSize: S * (words.length > 3 ? 0.4 : words.length > 2 ? 0.5 : 0.6), fill: heat(mult), stroke: { color: 0x3a0d14, width: 16, join: 'round' }, dropShadow: { color: 0x000000, alpha: 0.6, blur: 8, distance: 6, angle: Math.PI / 2 } } });
	text.anchor.set(0.5);
	return text;
};
/** the numbers a wash can give, drawn once behind the title screen: drawing three as three washers landed held the game up for a fifth of a second */
const numbers = new Map<number, () => Sprite>();
const readyNumbers = (renderer: Renderer) => {
	for (const mult of [2, 3, 5, 10, 20, 50, 100]) {
		const text = drawNumber(mult);
		text.anchor.set(0);
		const texture = renderer.generateTexture({ target: text, resolution: 1.5 });
		text.destroy();
		numbers.set(mult, () => { const sprite = new Sprite(texture); sprite.anchor.set(0.5); return sprite; });
	}
};

/** Called once by components/WashFx.svelte. */
export const mountWash = (into: Container, renderer: Renderer, ticker: Ticker) => {
	layer = into;
	foamTextures = [1, 2, 3].map((seed) => drawFoam(renderer, seed));
	panelTexture = drawPanel(renderer);
	const swap = (path: string, put: (texture: Texture) => void) => {
		const src = fileUrl(path);
		if (src) Assets.load(src).then(put).catch(() => undefined);
	};
	// (and each picture is on the graphics chip before it is needed)
	const upload = (texture: Texture) => (renderer as { texture?: { initSource?: (source: unknown) => void } }).texture?.initSource?.(texture.source);
	void document.fonts?.load('64px "Titan One"').catch(() => undefined).then(() => layer && readyNumbers(renderer));
	swap('symbols/wash.png', (texture) => { panelTexture = texture; upload(texture); });
	[0, 1, 2].forEach((i) => swap(`decor/foam-${i + 1}.png`, (texture) => { foamTextures[i] = texture; upload(texture); }));
	ticker.add(update);
	return () => {
		ticker.remove(update);
		washFx.clear();
		layer = null;
	};
};

const update = (ticker: Ticker) => {
	const dt = Math.min(250, ticker.elapsedMS);
	clock += dt;
	for (const c of columns) {
		if (c.root.destroyed) continue;
		c.t += dt;
		if (c.leaving !== null) {
			// it drops away with the reel under it
			c.leaving -= dt;
			const gone = clamp(1 - c.leaving / LEAVE);
			c.panel.y = H / 2 + S * 0.7 * gone * gone;
			c.root.alpha = 1 - gone;
			continue;
		}
		const k = c.t / c.ms;
		// 0 to 0.46: the jet runs down the reel and foam piles up behind it; to 0.62: the reel is all foam;
		// to 1: the foam slides off the wild and the number lands
		const sweep = clamp(k / 0.46);
		c.jet.clear();
		if (k < 0.5 && !calm && c.from) {
			// The water leaves the way the washer points and gravity bends it over, so it always comes out of the tip and falls onto the
			// reel from above, as a real hose does. The tip is read off her picture on every frame.
			const y = H * (0.04 + 0.92 * sweep);
			const nozzle = c.from();
			const [x0, y0] = [nozzle.x - c.reel * S, nozzle.y];
			const x1 = S * 0.5 + Math.sin(clock / 210) * S * 0.05;
			const fade = 1 - clamp((k - 0.45) / 0.05);
			const far = Math.hypot(x1 - x0, y - y0);
			// how far it flies straight before it bends: enough to clear the way, never off the top of the board
			const straight = Math.min(far * 0.55, nozzle.dy < -0.05 ? Math.max(S * 0.3, (y0 + S * 0.75) / -nozzle.dy) : far);
			const [cx, cy] = [x0 + nozzle.dx * straight, y0 + nozzle.dy * straight];
			const point = (t: number): [number, number] => [(1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y];
			// it shoots out over the first moments, and its tail runs dry from the washer at the end
			const reach = clamp(k / 0.07);
			const tail = clamp((k - 0.44) / 0.06);
			const strand = (w0: number, w1: number, color: number, alpha: number) => {
				const [up, down]: [number, number][][] = [[], []];
				for (let i = 0; i <= 18; i += 1) {
					const t = tail + (reach - tail) * (i / 18);
					const [px, py] = point(t);
					const [qx, qy] = point(Math.min(1, t + 0.02));
					const [rx, ry] = point(Math.max(0, t - 0.02));
					const long = Math.hypot(qx - rx, qy - ry) || 1;
					const wide = (w0 + (w1 - w0) * t ** 1.4) * (1 + 0.1 * Math.sin(clock / 46 - t * 17));
					const [nx, ny] = [(-(qy - ry) / long) * wide, ((qx - rx) / long) * wide];
					up.push([px + nx, py + ny]);
					down.push([px - nx, py - ny]);
				}
				c.jet.poly([...up, ...down.reverse()].flat()).fill({ color, alpha: alpha * fade });
			};
			strand(S * 0.035, S * 0.17, 0x1fb3cf, 0.5);
			strand(S * 0.026, S * 0.11, 0xa8f0fb, 0.8);
			strand(S * 0.012, S * 0.045, 0xffffff, 0.95);
			// drops shaken off along the way, and the splash where it hits
			for (let i = 0; i < 7; i += 1) {
				const t = (clock / 620 + noise(i)) % 1;
				if (t > reach) continue;
				const [px, py] = point(t);
				c.jet.circle(px + (noise(i * 3) - 0.5) * S * 0.12, py + S * (0.05 + 0.24 * t * noise(i * 5)), S * (0.012 + 0.02 * noise(i * 7))).fill({ color: 0xd9f8ff, alpha: 0.85 * fade });
			}
			const [tx, ty] = point(reach);
			for (let i = 0; i < 9; i += 1) {
				const a = (noise(i) + clock / 900) * Math.PI * 2;
				const r = S * (0.14 + 0.3 * ((noise(i * 5) + clock / 380) % 1));
				c.jet.circle(tx + Math.cos(a) * r, ty + Math.sin(a) * r * 0.7, S * 0.022 + S * 0.03 * noise(i * 9)).fill({ color: 0xe8fdff, alpha: 0.9 * fade });
			}
		}
		const off = clamp((k - 0.62) / 0.38);
		for (const f of c.foam) {
			const grown = clamp((k - f.at) / 0.07);
			const gone = clamp((off - f.fall) / 0.5);
			f.sprite.visible = grown > 0 && gone < 1;
			if (!f.sprite.visible) continue;
			const breathe = 1 + 0.035 * Math.sin(clock / 170 + f.x);
			f.sprite.scale.set((f.size / f.sprite.texture.width) * back(grown) * breathe * (1 - gone * 0.35));
			f.sprite.position.set(f.x + f.drift * gone * gone, f.y + H * 0.42 * gone * gone + S * 0.03 * Math.sin(k * 9 + f.y));
			f.sprite.rotation = f.spin * gone;
			f.sprite.alpha = 1 - clamp((gone - 0.6) / 0.4);
		}
		c.panel.visible = k > 0.46;
		const slam = clamp((k - 0.74) / 0.18);
		c.label.visible = slam > 0;
		c.pulse = Math.max(0, c.pulse - dt / 620);
		const beat = Math.sin(c.pulse * Math.PI);
		c.panel.scale.set(1 + beat * 0.045);
		// it lands big and settles; afterwards it breathes, so a washed reel is never a still picture
		c.label.scale.set((slam < 1 ? 1 + (1 - back(slam)) * 1.1 : 1 + 0.03 * Math.sin(clock / 330)) + beat * 0.2);
		if (k >= 0.9 && !c.landed) {
			c.landed = true;
			c.done();
		}
	}
	if (columns.some((c) => c.leaving !== null && c.leaving <= 0)) {
		for (const c of columns) if (c.leaving !== null && c.leaving <= 0) c.root.destroy({ children: true });
		columns = columns.filter((c) => !c.root.destroyed);
	}
};

export const washFx = {
	/** Hoses one reel. Resolves as its number has landed. `from`: where the water comes from, asked on every frame. */
	wash: (reel: number, mult: number, ms: number, from?: () => Jet) =>
		new Promise<void>((resolve) => {
			if (!layer || !panelTexture) return resolve();
			const root = new Container();
			root.x = reel * S;
			const panel = new Container();
			panel.position.set(S / 2, H / 2);
			const art = new Sprite(panelTexture);
			art.anchor.set(0.5);
			art.width = S;
			art.height = H;
			const label = new Container();
			label.addChild(numbers.get(mult)?.() ?? drawNumber(mult));
			label.y = -H * 0.2; // over the plain upper half of the painted panel
			panel.addChild(art, label);
			const jet = new Graphics();
			root.addChild(panel);
			// (the clumps keep to their own reel and inside the frame: they hung over the reels beside it, harsh review, 31 Dec 2026)
			const foam: Clump[] = [];
			for (let i = 0; i < numRows * 7; i += 1) {
				const row = Math.floor(i / 2) / (numRows * 3.5);
				const sprite = new Sprite(foamTextures[i % foamTextures.length]);
				sprite.anchor.set(0.5);
				sprite.visible = false;
				root.addChild(sprite);
				foam.push({ sprite, x: S * (i % 2 ? 0.66 : 0.34) + S * 0.08 * (noise(i) - 0.5), y: H * (0.06 + row * 0.95) + S * 0.1 * (noise(i * 3) - 0.5), size: S * (0.64 + 0.14 * noise(i * 5)), at: 0.03 + row * 0.43, fall: 0.42 * (1 - row) * noise(i * 11) + 0.1 * row, drift: S * 0.5 * (noise(i * 13) - 0.5), spin: noise(i * 17) - 0.5 });
			}
			root.addChild(jet);
			layer.addChild(root);
			columns.push({ reel, root, panel, label, art, foam, jet, t: calm ? ms * 0.5 : 0, ms, from, pulse: 0, done: resolve, landed: false, leaving: null });
		}),
	/** a win runs through these reels: the washed ones swell with it */
	win: (reels: number[]) => {
		for (const c of columns) if (reels.includes(c.reel) && c.leaving === null) c.pulse = 1;
	},
	/** true when this reel is being washed on the board (not when the effect could not be drawn) */
	up: (reel: number) => columns.some((c) => c.reel === reel && c.leaving === null),
	/** `soft`: they drop away as the reels start; otherwise they are gone at once */
	clear: (soft = false) => {
		for (const c of columns) {
			if (!c.landed) c.done();
			c.landed = true;
			if (soft && !calm) {
				c.leaving ??= LEAVE;
				c.jet.clear();
				for (const f of c.foam) f.sprite.visible = false;
			} else c.root.destroy({ children: true });
		}
		if (!soft || calm) columns = [];
	},
};
