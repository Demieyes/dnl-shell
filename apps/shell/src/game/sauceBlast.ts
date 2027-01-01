// board.calmWin.blast (Hot Mess; Dylan, Dec 27 2026: "the symbols should have an exploding animation or something that makes
// sense for the game"): a winner swells and blows up. A jagged flash, a splat in its own colour, its own picture broken
// into six chunks that spin off and fall, and the bits it is made of: popcorn from the corn, ice from the ice pepper, bolts,
// stars, little ghosts, flames, or drops of sauce. Everything is drawn here once, on one sheet, and moved by the app's ticker.
import { Container, Rectangle, Sprite, Texture, type Ticker } from 'pixi.js';
import { assetUrl } from './assets';

export type Bit = 'drop' | 'flame' | 'ice' | 'bolt' | 'ghost' | 'star' | 'corn' | 'crumb' | 'coin' | 'splinter' | 'gem' | 'skull' | 'bubble' | 'bat' | 'straw' | 'nut' | 'die';
const CELL = 128;
const INK = '#2b0906';
const BITS: Bit[] = ['drop', 'flame', 'ice', 'bolt', 'ghost', 'star', 'corn', 'crumb', 'coin', 'splinter', 'gem', 'skull', 'bubble', 'bat', 'straw', 'nut', 'die'];
/** bits drawn white, so they take the symbol's colour */
const TINTED: Bit[] = ['drop', 'gem', 'bubble'];
/** bits that hang in the air and keep upright */
const FLOATS: Bit[] = ['ghost', 'bat', 'bubble'];
const PARTS = 6;
type Sheet = { bits: Record<Bit, Texture>; splats: Texture[]; flash: Texture; puff: Texture; smoke: Texture; shock: Texture };
let sheet: Sheet | undefined;
const chunks = new Map<string, Texture[]>();

const blob = (c: CanvasRenderingContext2D, points: [number, number][]) => {
	// a closed smooth line through the middles of the edges
	c.beginPath();
	points.forEach(([x, y], i) => {
		const [nx, ny] = points[(i + 1) % points.length];
		const [mx, my] = [(x + nx) / 2, (y + ny) / 2];
		if (i) c.quadraticCurveTo(x, y, mx, my);
		else c.moveTo(mx, my);
	});
	const [[x, y], [nx, ny]] = points;
	c.quadraticCurveTo(x, y, (x + nx) / 2, (y + ny) / 2);
	c.closePath();
};
const inked = (c: CanvasRenderingContext2D, fill: string, width = 13) => {
	c.lineJoin = c.lineCap = 'round';
	c.lineWidth = width;
	c.strokeStyle = INK;
	c.stroke();
	c.fillStyle = fill;
	c.fill();
};
const poly = (c: CanvasRenderingContext2D, at: [number, number][]) => {
	c.beginPath();
	at.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
	c.closePath();
};
const spikes = (n: number, far: number, near: number, uneven = 0): [number, number][] =>
	Array.from({ length: n * 2 }, (_, i) => {
		const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2;
		const r = i % 2 ? near : far * (1 - uneven * ((i * 7) % 3) * 0.5);
		return [Math.cos(a) * r, Math.sin(a) * r];
	});

const drawBit: Record<Bit, (c: CanvasRenderingContext2D) => void> = {
	drop: (c) => { blob(c, [[0, -46], [20, -10], [32, 18], [16, 42], [-16, 42], [-32, 18], [-20, -10]]); inked(c, '#fff'); c.beginPath(); c.ellipse(-9, 12, 6, 11, 0.4, 0, 7); c.fillStyle = '#ffffffb0'; c.fill(); },
	flame: (c) => { blob(c, [[4, -52], [14, -22], [34, -26], [32, 14], [20, 42], [-18, 42], [-34, 14], [-24, -12], [-10, -16]]); inked(c, '#ff5a12'); blob(c, [[2, -14], [16, 14], [10, 34], [-10, 34], [-16, 12]]); c.fillStyle = '#ffd43a'; c.fill(); },
	ice: (c) => { poly(c, [[0, -48], [26, -14], [18, 34], [-6, 46], [-26, 12], [-20, -24]]); inked(c, '#8fd8ff'); poly(c, [[0, -40], [18, -12], [-2, 0], [-16, -20]]); c.fillStyle = '#e9faff'; c.fill(); },
	bolt: (c) => { poly(c, [[10, -50], [-26, 6], [-4, 6], [-14, 48], [28, -10], [6, -10], [24, -50]]); inked(c, '#ffe23a'); },
	ghost: (c) => { blob(c, [[0, -46], [30, -34], [34, 6], [36, 44], [18, 26], [2, 44], [-14, 26], [-34, 44], [-34, 6], [-30, -34]]); inked(c, '#f4e6ff'); c.fillStyle = INK; for (const x of [-11, 11]) { c.beginPath(); c.ellipse(x, -10, 5.5, 9, 0, 0, 7); c.fill(); } },
	star: (c) => { poly(c, spikes(5, 48, 22)); inked(c, '#ffd52e'); },
	corn: (c) => { c.beginPath(); for (const [x, y, r] of [[-18, -12, 22], [16, -18, 24], [24, 14, 20], [-4, 22, 24], [-26, 14, 17]]) { c.moveTo(x + r, y); c.arc(x, y, r, 0, 7); } inked(c, '#fff8df', 15); c.beginPath(); c.arc(0, 2, 11, 0, 7); c.fillStyle = '#ffc62e'; c.fill(); c.strokeStyle = '#e8cf9a'; c.lineWidth = 4; c.beginPath(); c.arc(16, -18, 15, 3.4, 5.4); c.stroke(); c.beginPath(); c.arc(-18, -12, 14, 3.4, 5.4); c.stroke(); },
	coin: (c) => { c.beginPath(); c.arc(0, 0, 40, 0, 7); inked(c, '#f0a81c'); c.beginPath(); c.arc(-2, -3, 32, 0, 7); c.fillStyle = '#ffd84a'; c.fill(); c.beginPath(); c.arc(0, 0, 20, 0, 7); c.lineWidth = 6; c.strokeStyle = '#d98a10'; c.stroke(); c.beginPath(); c.arc(-4, -5, 30, 3.5, 4.8); c.lineWidth = 7; c.strokeStyle = '#fff6cf'; c.stroke(); },
	splinter: (c) => { poly(c, [[-6, -52], [12, -34], [8, -8], [18, 14], [4, 50], [-10, 26], [-16, -4], [-10, -26]]); inked(c, '#b8702c'); poly(c, [[-4, -40], [4, -28], [0, 8], [4, 34], [-6, 18], [-9, -8]]); c.fillStyle = '#e6a95a'; c.fill(); },
	gem: (c) => { poly(c, [[-28, -30], [28, -30], [44, -4], [0, 44], [-44, -4]]); inked(c, '#d6d6d6'); poly(c, [[-28, -30], [28, -30], [16, -4], [-16, -4]]); c.fillStyle = '#ffffff'; c.fill(); poly(c, [[-16, -4], [16, -4], [0, 44]]); c.fillStyle = '#f0f0f0'; c.fill(); poly(c, [[16, -4], [44, -4], [0, 44]]); c.fillStyle = '#a9a9a9'; c.fill(); },
	skull: (c) => { c.beginPath(); c.arc(0, -10, 34, 0, 7); c.roundRect(-19, 14, 38, 26, 8); inked(c, '#fff4dc'); c.fillStyle = INK; for (const x of [-13, 13]) { c.beginPath(); c.ellipse(x, -8, 9, 11, 0, 0, 7); c.fill(); } poly(c, [[0, 4], [6, 14], [-6, 14]]); c.fill(); for (const x of [-8, 0, 8]) c.fillRect(x - 1.5, 26, 3, 13); },
	bubble: (c) => { c.beginPath(); c.arc(0, 0, 38, 0, 7); inked(c, '#dcdcdc', 11); c.beginPath(); c.arc(-3, -4, 29, 0, 7); c.fillStyle = '#ffffff'; c.fill(); c.beginPath(); c.arc(4, 5, 27, 0, 7); c.fillStyle = '#cfcfcf'; c.fill(); c.beginPath(); c.ellipse(-14, -15, 9, 6, -0.7, 0, 7); c.fillStyle = '#ffffff'; c.fill(); },
	bat: (c) => { poly(c, [[0, -12], [8, -26], [13, -12], [34, -26], [58, -4], [42, -2], [36, 14], [22, 6], [10, 20], [0, 30], [-10, 20], [-22, 6], [-36, 14], [-42, -2], [-58, -4], [-34, -26], [-13, -12], [-8, -26]]); inked(c, '#7a3fc0', 9); c.fillStyle = '#ffe14a'; for (const x of [-6, 6]) { c.beginPath(); c.arc(x, -2, 4, 0, 7); c.fill(); } },
	straw: (c) => { poly(c, [[-14, -50], [-2, -52], [14, 46], [4, 50]]); inked(c, '#f2c65a', 10); poly(c, [[-9, -44], [-4, -45], [8, 40], [5, 42]]); c.fillStyle = '#fff0b0'; c.fill(); },
	die: (c) => { poly(c, [[0, -46], [40, -24], [40, 22], [0, 46], [-40, 22], [-40, -24]]); inked(c, '#f08a1c', 11); poly(c, [[0, -44], [38, -23], [0, -2], [-38, -23]]); c.fillStyle = '#fff3dc'; c.fill(); poly(c, [[38, -21], [38, 21], [0, 43], [0, 0]]); c.fillStyle = '#d8621a'; c.fill(); c.fillStyle = INK; for (const [x, y, rx, ry] of [[0, -23, 9, 5], [-20, 4, 5, 7], [-20, 22, 5, 7], [-10, 12, 0, 0], [14, 24, 4, 6], [26, 2, 4, 6]]) { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 7); c.fill(); } },
	nut: (c) => { poly(c, Array.from({ length: 6 }, (_, i) => [Math.cos((i * Math.PI) / 3) * 42, Math.sin((i * Math.PI) / 3) * 42] as [number, number])); inked(c, '#9aa6b8'); poly(c, Array.from({ length: 6 }, (_, i) => [Math.cos((i * Math.PI) / 3) * 31 - 2, Math.sin((i * Math.PI) / 3) * 31 - 4] as [number, number])); c.fillStyle = '#dde5ef'; c.fill(); c.beginPath(); c.arc(0, 0, 16, 0, 7); c.fillStyle = INK; c.fill(); },
	crumb: (c) => { blob(c, [[-6, -34], [26, -24], [34, 8], [12, 34], [-22, 28], [-34, -2]]); inked(c, '#f0922c'); c.beginPath(); c.arc(-8, -8, 8, 0, 7); c.fillStyle = '#ffc873'; c.fill(); },
};

/** The sheet: eight kinds of bits, three splats (white, tinted later), the flash and a puff of smoke. */
const makeSheet = (): Sheet => {
	const canvas = document.createElement('canvas');
	canvas.width = CELL * 8;
	canvas.height = CELL * 6;
	const c = canvas.getContext('2d')!;
	const at = (x: number, y: number, paint: () => void) => { c.save(); c.translate(x, y); paint(); c.restore(); };
	BITS.forEach((bit, i) => at(CELL * ((i % 8) + (i > 15 ? 2.5 : 0.5)), CELL * (i < 8 ? 0.5 : i < 16 ? 3.5 : 4.5), () => drawBit[bit](c)));
	// an anime impact (ground 'shock'), white: uneven streaks flying out of a broken ring, thick to thin, nothing in the middle
	at(CELL * 5, CELL * 5, () => {
		for (let i = 0; i < 22; i += 1) {
			const a = ((i + 0.3 * ((i * 7) % 3)) / 22) * Math.PI * 2;
			const [from, to, w] = [52 + ((i * 5) % 4) * 7, 86 + ((i * 11) % 5) * 9, 0.035 + 0.02 * ((i * 3) % 3)];
			poly(c, [[Math.cos(a - w) * from, Math.sin(a - w) * from], [Math.cos(a) * to, Math.sin(a) * to], [Math.cos(a + w) * from, Math.sin(a + w) * from], [Math.cos(a) * (from - 14), Math.sin(a) * (from - 14)]]);
			c.fillStyle = i % 3 ? '#ffffff' : '#d9d9d9';
			c.fill();
		}
		c.strokeStyle = '#ffffff';
		for (const [a, b, w] of [[0.2, 1.5, 9], [2.1, 3.9, 7], [4.4, 5.8, 10]]) { c.lineWidth = w; c.beginPath(); c.arc(0, 0, 46, a, b); c.stroke(); }
	});
	// powder smoke with a dark line (game.board.winBurst.ground 'smoke'), white: it takes the symbol's colour
	at(CELL, CELL * 5, () => {
		const lumps: [number, number, number][] = Array.from({ length: 11 }, (_, i) => { const a = (i / 11) * Math.PI * 2; const r = 62 + (i % 3) * 9; return [Math.cos(a) * r, Math.sin(a) * r, 26 + ((i * 5) % 4) * 4]; });
		for (const [grow, color, dy] of [[8, INK, 0], [0, '#b5a9a4', 0], [-5, '#ffffff', -7]] as [number, string, number][]) {
			c.fillStyle = color;
			c.beginPath(); c.arc(0, dy, 62 + grow, 0, 7); c.fill();
			for (const [x, y, r] of lumps) { c.beginPath(); c.arc(x, y + dy, r + grow, 0, 7); c.fill(); }
		}
	});
	for (let n = 0; n < 2; n += 1)
		at(CELL * (n * 2 + 1), CELL * 2, () => {
			// a lump of sauce with round-ended arms of very different lengths, a dark line round all of it, a darker foot and a
			// wet shine (white: it takes the symbol's colour, the dark line stays dark)
			const arms = [[0.1, 98, 13], [0.75, 70, 17], [1.35, 104, 11], [2.0, 82, 16], [2.75, 100, 14], [3.4, 66, 15], [3.95, 106, 12], [4.7, 84, 17], [5.5, 102, 12]].map(([a, r, w], k) => [a + n * 0.45, r - ((k * 5 + n * 3) % 4) * 6, w]);
			const shape = (grow: number, color: string, dy = 0) => {
				c.fillStyle = c.strokeStyle = color;
				c.lineCap = 'round';
				c.beginPath(); c.ellipse(0, dy, 56 + grow, 52 + grow, 0, 0, 7); c.fill();
				for (const [a, r, w] of arms) {
					const [x, y] = [Math.cos(a) * r, Math.sin(a) * r + dy];
					// the arm narrows, then ends in a drop
					poly(c, [[Math.cos(a - 0.42) * 50, Math.sin(a - 0.42) * 48 + dy], [x + Math.sin(a) * w * 0.4, y - Math.cos(a) * w * 0.4], [x - Math.sin(a) * w * 0.4, y + Math.cos(a) * w * 0.4], [Math.cos(a + 0.42) * 50, Math.sin(a + 0.42) * 48 + dy]]);
					c.fill();
					if (grow) { c.lineWidth = grow * 2; c.lineJoin = 'round'; c.stroke(); }
					c.beginPath(); c.arc(x, y, w + grow, 0, 7); c.fill();
				}
				for (const [a, r, w] of [[0.45, 116, 6], [2.4, 114, 8], [4.35, 115, 7]]) { c.beginPath(); c.arc(Math.cos(a + n) * r, Math.sin(a + n) * r + dy * 0.5, w + grow * 0.6, 0, 7); c.fill(); }
			};
			shape(8, INK);
			shape(0, '#b9a7a2');
			c.save(); c.globalCompositeOperation = 'source-atop'; shape(-3, '#ffffff', -6); c.restore();
			c.fillStyle = '#ffffff';
			c.strokeStyle = 'rgba(255,255,255,0.95)';
		});
	at(CELL * 5, CELL * 2, () => {
		poly(c, spikes(11, 122, 66, 0.3)); inked(c, '#ff9a1c', 12);
		poly(c, spikes(11, 88, 50, 0.3)); c.fillStyle = '#ffe14a'; c.fill();
		poly(c, spikes(11, 56, 32, 0.2)); c.fillStyle = '#fff'; c.fill();
	});
	at(CELL * 7, CELL * 2, () => { c.beginPath(); for (const [x, y, r] of [[-40, -14, 44], [18, -40, 50], [54, 10, 40], [8, 42, 48], [-46, 36, 36]]) { c.moveTo(x + r, y); c.arc(x, y, r, 0, 7); } c.fillStyle = '#fff'; c.fill(); });
	const base = Texture.from(canvas);
	const cut = (x: number, y: number, size: number) => new Texture({ source: base.source, frame: new Rectangle(x, y, size, size) });
	return {
		bits: Object.fromEntries(BITS.map((bit, i) => [bit, cut(((i % 8) + (i > 15 ? 2 : 0)) * CELL, i < 8 ? 0 : i < 16 ? CELL * 3 : CELL * 4, CELL)])) as Record<Bit, Texture>,
		splats: [cut(0, CELL, CELL * 2), cut(CELL * 2, CELL, CELL * 2)],
		flash: cut(CELL * 4, CELL, CELL * 2),
		puff: cut(CELL * 6, CELL, CELL * 2),
		smoke: cut(0, CELL * 4, CELL * 2),
		shock: cut(CELL * 4, CELL * 4, CELL * 2),
	};
};

/** Each symbol's picture broken into six chunks, with a dark edge along the breaks. */
const makeChunks = async (id: string) => {
	const url = assetUrl(`symbol.${id}`);
	if (!url || chunks.has(id)) return;
	const img = new Image();
	img.src = url;
	await img.decode();
	const S = 176;
	const canvas = document.createElement('canvas');
	canvas.width = S * 3;
	canvas.height = S * 2;
	const c = canvas.getContext('2d')!;
	const seed = [...id].reduce((sum, ch) => sum + ch.charCodeAt(0), 0);
	const turn = Array.from({ length: PARTS }, (_, i) => ((i + 0.28 * (((seed + i * 5) % 3) - 1)) / PARTS) * Math.PI * 2 + seed);
	for (let i = 0; i < PARTS; i += 1) {
		const [a, b] = [turn[i], i + 1 < PARTS ? turn[i + 1] : turn[0] + Math.PI * 2];
		const mid = (a + b) / 2;
		const m = S / 2;
		const jag = (angle: number, r: number, off: number): [number, number] => [m + Math.cos(angle + off) * r, m + Math.sin(angle + off) * r];
		const shape: [number, number][] = [[m, m], jag(a, m * 0.35, 0.16), jag(a, m * 0.6, -0.1), jag(a, m * 1.5, 0), jag(mid, m * 1.7, 0), jag(b, m * 1.5, 0), jag(b, m * 0.6, -0.1), jag(b, m * 0.35, 0.16)];
		c.save();
		c.translate((i % 3) * S, Math.floor(i / 3) * S);
		c.beginPath(); c.rect(0, 0, S, S); c.clip();
		c.save();
		poly(c, shape); c.clip();
		c.drawImage(img, 0, 0, S, S);
		c.globalCompositeOperation = 'source-atop';
		poly(c, shape); c.strokeStyle = INK; c.lineWidth = 10; c.lineJoin = 'round'; c.stroke();
		c.restore();
		c.restore();
	}
	const base = Texture.from(canvas);
	chunks.set(id, Array.from({ length: PARTS }, (_, i) => new Texture({ source: base.source, frame: new Rectangle((i % 3) * S, Math.floor(i / 3) * S, S, S) })));
	angles.set(id, turn.map((a, i) => (a + (i + 1 < PARTS ? turn[i + 1] : turn[0] + Math.PI * 2)) / 2));
};
const angles = new Map<string, number[]>();

export const preloadBlasts = async (ids: string[]) => {
	sheet ??= makeSheet();
	for (const id of ids) {
		await makeChunks(id).catch(() => {}); // without its chunks it still goes in a flash and a splat
		await new Promise((next) => setTimeout(next, 0));
	}
};

type Piece = { s: Sprite; age: number; life: number; vx: number; vy: number; g: number; spin: number; from: number; to: number; kind: 'fly' | 'flash' | 'splat' | 'puff' };
let under: Container | undefined;
let over: Container | undefined;
const live: Piece[] = [];
const spare: Sprite[] = [];
const rand = (from: number, to: number) => from + Math.random() * (to - from);

const add = (texture: Texture, x: number, y: number, piece: Partial<Piece> & Pick<Piece, 'life' | 'from' | 'to' | 'kind'>, into = over!, tint = 0xffffff, turn = Math.random() * 6.3) => {
	const s = spare.pop() ?? new Sprite();
	s.texture = texture;
	s.anchor.set(0.5);
	s.position.set(x, y);
	s.rotation = turn;
	s.tint = tint;
	s.alpha = 1;
	s.visible = !piece.age || piece.age >= 0;
	s.scale.set(piece.from / texture.frame.width);
	into.addChild(s);
	live.push({ s, age: 0, vx: 0, vy: 0, g: 0, spin: 0, ...piece });
};

/** A winner that stays on its reel (board.winBurst): the flash, the splat or powder smoke under it, and its bits. */
export const burstBits = (bit: Bit, color: number, x: number, y: number, cell: number, pace: number, ground: 'sauce' | 'smoke' | 'none' = 'sauce', n = 7, loud = 0) => {
	if (!sheet || !over || !under) return;
	const ms = Math.max(0.45, pace);
	if (ground !== 'none') add(ground === 'smoke' ? sheet.smoke : sheet.splats[Math.random() < 0.5 ? 0 : 1], x, y, { kind: 'splat', life: (ground === 'smoke' ? 620 : 900) * ms, from: cell * 0.7, to: cell * (ground === 'smoke' ? 1.6 : 1.72) }, under, color);
	add(sheet.flash, x, y, { kind: 'flash', life: 260 * ms, from: cell * 0.8, to: cell * (1.75 + 0.7 * loud) }, under);
	throwBits(bit, color, x, y, cell, ms, n, 1.25 + 0.35 * loud);
};
const throwBits = (bit: Bit, color: number, x: number, y: number, cell: number, ms: number, n: number, big = 1) => {
	const floats = FLOATS.includes(bit);
	const twist = Math.random() * 6.3;
	for (let i = 0; i < n; i += 1) {
		const a = twist + (i / n) * Math.PI * 2 + rand(-0.25, 0.25);
		const v = (cell * rand(0.0036, 0.0062) * (floats ? 0.6 : 1)) / ms;
		const w = cell * big * rand(0.24, 0.38) * (bit === 'corn' || bit === 'ghost' || bit === 'bat' ? 1.3 : 1);
		add(sheet!.bits[bit], x, y, { kind: 'fly', life: rand(560, 780) * (floats ? 1.3 : 1) * ms, from: w, to: w * 0.8, vx: Math.cos(a) * v, vy: Math.sin(a) * v - (cell * 0.0026) / ms, g: (floats ? 0 : cell * 0.0000125) / ms / ms, spin: (floats ? 0 : rand(-0.012, 0.012)) / ms }, over, TINTED.includes(bit) ? color : 0xffffff, floats ? 0 : undefined);
	}
};

export const canBlast = () => Boolean(sheet && over && under);
/** One symbol goes off at (x, y). `cell` is the cell's size, `size` how big the symbol is drawn, `pace` the turbo's speed (1 = normal). */
export const blast = (id: string, bit: Bit, color: number, x: number, y: number, cell: number, size: number, busy: boolean, pace: number, ground: 'sauce' | 'smoke' | 'shock' = 'sauce') => {
	if (!sheet || !over || !under) return;
	const ms = Math.max(0.45, pace);
	if (ground === 'shock') {
		// two goes of it, the second wider and in the symbol's own colour: light and gone, never a stain on the board
		add(sheet.shock, x, y, { kind: 'flash', life: 400 * ms, from: cell * 0.5, to: cell * 1.55 }, over, 0xfff4d8);
		add(sheet.shock, x, y, { kind: 'flash', life: 560 * ms, from: cell * 0.7, to: cell * 2.1, age: -40 }, under, color);
	} else add(ground === 'smoke' ? sheet.smoke : sheet.splats[Math.random() < 0.5 ? 0 : 1], x, y, { kind: 'splat', life: 760 * ms, from: cell * 0.6, to: cell * 1.5 }, under, color);
	add(sheet.puff, x, y, { kind: 'puff', life: 430 * ms, from: cell * 0.6, to: cell * 1.25, vy: -cell * 0.0004 }, under, 0xfff0dc);
	add(sheet.flash, x, y, { kind: 'flash', life: 190 * ms, from: cell * 0.55, to: cell * 1.5 });
	const parts = chunks.get(id);
	const around = angles.get(id);
	parts?.forEach((texture, i) => {
		if (busy && i % 2) return;
		const a = around![i] + rand(-0.15, 0.15);
		const v = (cell * rand(0.0029, 0.0043)) / ms;
		add(texture, x, y, { kind: 'fly', life: rand(560, 720) * ms, from: size, to: size * 0.72, vx: Math.cos(a) * v, vy: Math.sin(a) * v - (cell * 0.0021) / ms, g: (cell * 0.0000125) / ms / ms, spin: rand(-0.011, 0.011) / ms }, over, 0xffffff, 0);
	});
	throwBits(bit, color, x, y, cell, ms, busy ? 3 : 6);
};

/** The splats' layer, on the board under every symbol. */
export const mountSplats = (layer: Container) => {
	under = layer;
	return () => {
		if (under === layer) under = undefined;
	};
};
/** The layer everything flies in, over the winners; it also moves the splats. */
export const mountBlasts = (above: Container, ticker: Ticker) => {
	over = above;
	const step = () => {
		const dt = Math.min(50, ticker.deltaMS);
		for (let i = live.length - 1; i >= 0; i -= 1) {
			const p = live[i];
			p.age += dt;
			const k = p.age / p.life;
			if (k >= 1) {
				p.s.parent?.removeChild(p.s);
				spare.push(p.s);
				live.splice(i, 1);
				continue;
			}
			const w = p.s.texture.frame.width;
			if (p.kind === 'fly') {
				p.vy += p.g * dt;
				p.vx *= 1 - 0.0012 * dt;
				p.s.x += p.vx * dt;
				p.s.y += p.vy * dt;
				p.s.rotation += p.spin * dt;
				p.s.scale.set((p.from + (p.to - p.from) * k) / w);
				p.s.alpha = k < 0.72 ? 1 : 1 - (k - 0.72) / 0.28;
			} else {
				const open = 1 - (1 - Math.min(1, k * (p.kind === 'splat' ? 4.2 : 1.6))) ** 3;
				p.s.scale.set((p.from + (p.to - p.from) * open) / w);
				p.s.y += p.vy * dt;
				// (the sauce slides down a little before it goes)
				if (p.kind === 'splat' && k > 0.35) p.s.y += 0.018 * dt;
				p.s.alpha = p.kind === 'flash' ? (k < 0.55 ? 1 : 1 - (k - 0.55) / 0.45) : p.kind === 'splat' ? (k < 0.5 ? 0.95 : 0.95 * (1 - (k - 0.5) / 0.5)) : 0.26 * (1 - k);
			}
		}
	};
	ticker.add(step);
	return () => {
		ticker.remove(step);
		live.splice(0);
		over = undefined;
	};
};
