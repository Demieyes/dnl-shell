// Full Service's big wins (game.washShow, WashShow.svelte): five shows, one for each tier, and the max win on top. Each has its own
// star and the next one never looks like the last with more of it:
//   nice     the rinse      two hoses cross over the title, spray and drops
//   amazing  the bubbles    a room full of soap bubbles that swell, drift and pop
//   epic     the foam party foam climbs from the floor and is thrown about, the board's own things tumbling out of it
//   mega     the drive-by   the place goes dark, neon tubes run out past the title and the hot rod tears through under it
//   insane   the full works a turning sunburst, a marquee of chasing bulbs, water fountains, fireworks and everything in the air
//   max      the same in gold
// One 2D canvas behind the title and one in front. Pictures are the game's own: decor/foam-1..3.png and symbols/*.png.
import { fileUrl } from '../game/assets';
import type { WinTier } from '../game/gameTypes';

const rand = (a: number, b: number) => a + Math.random() * (b - a);
const clamp = (v: number) => Math.min(1, Math.max(0, v));
const TAU = Math.PI * 2;
const NEON = ['#ff4fa3', '#45e6ff', '#ffd23f'];

type Bubble = { x: number; y: number; r: number; vy: number; sway: number; at: number; life: number; back: boolean };
type Drop = { x: number; y: number; vx: number; vy: number; g: number; r: number; at: number; life: number; colour: number; round: boolean };
type Thing = { pic: number; x: number; y: number; vx: number; vy: number; size: number; turn: number; spin: number; at: number; foam: boolean };
type Rocket = { x: number; y: number; at: number; colour: number; burst: boolean };
type Pop = { x: number; y: number; r: number; at: number };

export class WashShow {
	readonly back = document.createElement('canvas');
	readonly front = document.createElement('canvas');
	private pics: HTMLCanvasElement[] = [];
	private foam: HTMLCanvasElement[] = [];
	private car?: HTMLCanvasElement;
	private bubble = document.createElement('canvas');
	private dots: HTMLCanvasElement[] = [];
	private w = 1;
	private h = 1;
	private s = 1;
	private tier: WinTier = 'nice';
	private since = 0;
	private last = 0;
	private bubbles: Bubble[] = [];
	private drops: Drop[] = [];
	private things: Thing[] = [];
	private rockets: Rocket[] = [];
	private pops: Pop[] = [];
	private ring = -9;
	private dark = 0;
	private foamUp = 0;
	private rays = 0;
	private next: Record<string, number> = {};
	private lag = 16;
	private coarse = 1;

	constructor() {
		const load = (path: string, size: number, put: (canvas: HTMLCanvasElement) => void) => {
			const src = fileUrl(path);
			if (!src) return;
			const image = new Image();
			image.onload = () => {
				const c = document.createElement('canvas');
				const k = size / Math.max(image.width, image.height);
				c.width = Math.round(image.width * k);
				c.height = Math.round(image.height * k);
				const x = c.getContext('2d')!;
				x.imageSmoothingQuality = 'high';
				x.drawImage(image, 0, 0, c.width, c.height);
				put(c);
			};
			image.src = src;
		};
		for (const id of ['H2', 'H3', 'H4', 'L1', 'L2', 'L5', 'W']) load(`symbols/${id}.png`, 220, (c) => this.pics.push(c));
		for (const n of [1, 2, 3]) load(`decor/foam-${n}.png`, 420, (c) => this.foam.push(c));
		load('symbols/H1.png', 640, (c) => (this.car = c));
		this.drawBubble();
		for (const [hot, warm] of [['#ffffff', '#8fe9f7'], ['#ffd6ea', '#ff4fa3'], ['#fff6cf', '#ffc22e'], ['#dff9ff', '#35d3f0']]) {
			const c = document.createElement('canvas');
			c.width = c.height = 32;
			const x = c.getContext('2d')!;
			const g = x.createRadialGradient(16, 16, 0, 16, 16, 16);
			g.addColorStop(0, '#fff');
			g.addColorStop(0.3, hot);
			g.addColorStop(0.55, `${warm}bb`);
			g.addColorStop(1, `${warm}00`);
			x.fillStyle = g;
			x.fillRect(0, 0, 32, 32);
			this.dots.push(c);
		}
	}

	/** one soap bubble: a thin film of moving colours, a window of light and its small answer below */
	private drawBubble() {
		const c = this.bubble;
		c.width = c.height = 200;
		const x = c.getContext('2d')!;
		const film = x.createRadialGradient(100, 100, 40, 100, 100, 96);
		film.addColorStop(0, 'rgba(255,255,255,0.03)');
		film.addColorStop(0.72, 'rgba(190,240,255,0.12)');
		film.addColorStop(0.93, 'rgba(220,250,255,0.5)');
		film.addColorStop(1, 'rgba(255,255,255,0.85)');
		x.fillStyle = film;
		x.beginPath();
		x.arc(100, 100, 95, 0, TAU);
		x.fill();
		x.lineCap = 'round';
		for (const [colour, from, to, r, wide] of [['rgba(255,110,190,0.55)', 0.3, 1.5, 84, 10], ['rgba(90,220,255,0.6)', 1.7, 2.9, 85, 11], ['rgba(255,214,90,0.5)', 3.5, 4.4, 85, 8], ['rgba(150,120,255,0.45)', 5.1, 6, 83, 10]] as const) {
			x.strokeStyle = colour;
			x.lineWidth = wide;
			x.beginPath();
			x.arc(100, 100, r, from, to);
			x.stroke();
		}
		x.fillStyle = 'rgba(255,255,255,0.92)';
		x.beginPath();
		x.ellipse(66, 58, 21, 12, -0.7, 0, TAU);
		x.fill();
		x.fillStyle = 'rgba(255,255,255,0.6)';
		x.beginPath();
		x.ellipse(136, 146, 10, 5, -0.7, 0, TAU);
		x.fill();
	}

	resize(w: number, h: number) {
		this.w = w;
		this.h = h;
		this.s = Math.min(w, h);
		const k = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(1_500_000 / Math.max(1, w * h))) * this.coarse;
		for (const canvas of [this.back, this.front]) {
			canvas.width = Math.max(1, Math.round(w * k));
			canvas.height = Math.max(1, Math.round(h * k));
			canvas.getContext('2d')!.setTransform(k, 0, 0, k, 0, 0);
		}
	}

	begin() {
		this.bubbles = [];
		this.drops = [];
		this.things = [];
		this.rockets = [];
		this.pops = [];
		this.dark = this.foamUp = this.rays = this.last = 0;
		this.next = {};
		this.ring = -9;
	}

	/** the win has climbed to this tier: its show takes over and the change itself is a hit */
	climb(tier: WinTier, t: number) {
		this.tier = tier;
		this.since = t;
		this.next = {};
		this.ring = t;
		const burst = { nice: 26, amazing: 34, epic: 46, mega: 60, insane: 90, max: 110 }[tier];
		this.splash(this.w / 2, this.h * 0.44, burst, 1.1, tier === 'mega' ? 1 : tier === 'max' ? 2 : 0, t);
		if (tier === 'amazing') for (let i = 0; i < 26; i += 1) this.blow(t, rand(0, 1.1) * this.h);
		if (tier === 'epic') this.toss(t, 12, true);
		if (['insane', 'max'].includes(tier)) {
			this.toss(t, 12, false);
			this.salute(t, 5);
		}
	}

	/** the count has landed */
	finale(t: number) {
		this.ring = t;
		this.splash(this.w / 2, this.h * 0.5, 70, 1.3, this.tier === 'max' ? 2 : 0, t);
		if (this.tier === 'nice') for (let i = 0; i < 12; i += 1) this.blow(t);
		else if (this.tier === 'amazing') for (const b of this.bubbles.splice(0, 14)) this.burst(b, t);
		else if (this.tier === 'epic') this.toss(t, 14, true);
		else this.salute(t, this.tier === 'mega' ? 4 : 9);
	}

	private splash(x: number, y: number, count: number, force: number, colour: number, t: number) {
		for (let i = 0; i < count; i += 1) {
			const a = rand(0, TAU);
			const v = rand(0.25, 1.3) * this.s * force;
			this.drops.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.25 * this.s, g: 1.5 * this.s, r: rand(0.005, 0.014) * this.s, at: t, life: rand(0.6, 1.3), colour: i % 4 ? colour : 0, round: true });
		}
	}
	private blow(t: number, y = this.h * 1.1) {
		if (this.bubbles.length > 70) return;
		const big = Math.random() < 0.2;
		this.bubbles.push({ x: rand(0.02, 0.98) * this.w, y, r: (big ? rand(0.07, 0.13) : rand(0.015, 0.055)) * this.s, vy: rand(0.1, 0.24) * this.h, sway: rand(0, TAU), at: t, life: rand(2.2, 6), back: big || Math.random() < 0.5 });
	}
	private burst(b: Bubble, t: number) {
		this.pops.push({ x: b.x, y: b.y, r: b.r, at: t });
		for (let i = 0; i < 7; i += 1) {
			const a = rand(0, TAU);
			this.drops.push({ x: b.x + Math.cos(a) * b.r, y: b.y + Math.sin(a) * b.r, vx: Math.cos(a) * b.r * 3, vy: Math.sin(a) * b.r * 3, g: this.s * 0.8, r: Math.max(1.2, b.r * 0.08), at: t, life: 0.5, colour: 3, round: true });
		}
	}
	/** (a clump of foam has a flat underside: it floats upright. Tumbling, it read as a hard-edged triangle: harsh review, 31 Dec 2026) */
	private toss(t: number, count: number, foam: boolean) {
		for (let i = 0; i < count && this.things.length < 48; i += 1) {
			const isFoam = foam && i % 3 !== 0;
			const x = rand(0.05, 0.95) * this.w;
			this.things.push({ pic: Math.floor(rand(0, 99)), x, y: this.h * 1.08, vx: (this.w / 2 - x) * rand(-0.2, 0.5), vy: -Math.sqrt(2 * 1.5 * this.s * this.h * rand(0.4, 1)), size: rand(0.09, 0.16) * this.s * (isFoam ? 1.5 : 1), turn: isFoam ? rand(-0.15, 0.15) : rand(0, TAU), spin: isFoam ? rand(-0.18, 0.18) : rand(-3, 3), at: t + rand(0, 0.35), foam: isFoam });
		}
	}
	private salute(t: number, count: number) {
		for (let i = 0; i < count; i += 1) this.rockets.push({ x: rand(0.08, 0.92) * this.w, y: rand(0.08, 0.38) * this.h, at: t + i * 0.17, colour: this.tier === 'max' ? 2 : 1 + (i % 3), burst: false });
	}
	private every(name: string, gap: number, t: number) {
		if (t < (this.next[name] ?? 0)) return false;
		this.next[name] = t + gap;
		return true;
	}

	/** a hose: a stream along an arc, breaking into drops at its far end */
	private hose(c: CanvasRenderingContext2D, x0: number, y0: number, vx: number, vy: number, reach: number, t: number, wide = 1, seed = 0) {
		const g = 1.25 * this.h;
		const at = (u: number) => [x0 + vx * u, y0 + vy * u + 0.5 * g * u * u] as const;
		const end = reach * (1 + 0.02 * Math.sin(t * 9 + seed));
		c.lineJoin = c.lineCap = 'round';
		for (const [colour, k, alpha] of [['#0b6f8c', 1.5, 0.5], ['#59d6ee', 1.1, 0.9], ['#d9fbff', 0.55, 0.95], ['#ffffff', 0.2, 1]] as const) {
			// the stream widens as it goes, so it is drawn as a filled ribbon
			const sides: [number, number][][] = [[], []];
			for (let i = 0; i <= 22; i += 1) {
				const u = (i / 22) * end;
				const [x, y] = at(u);
				const [dx, dy] = [vx, vy + g * u];
				const n = Math.hypot(dx, dy) || 1;
				const half = this.s * 0.013 * wide * k * (0.55 + 1.35 * (i / 22)) * (1 + 0.16 * Math.sin(i * 1.7 - t * 26 + seed));
				sides[0].push([x - (dy / n) * half, y + (dx / n) * half]);
				sides[1].push([x + (dy / n) * half, y - (dx / n) * half]);
			}
			c.globalAlpha = alpha;
			c.fillStyle = colour;
			c.beginPath();
			sides[0].forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
			sides[1].reverse().forEach(([x, y]) => c.lineTo(x, y));
			c.fill();
		}
		c.globalAlpha = 1;
		const [x, y] = at(end);
		for (let i = 0; i < 3; i += 1) this.drops.push({ x, y, vx: vx * rand(0.4, 0.95) + rand(-0.12, 0.12) * this.s, vy: (vy + g * end) * rand(0.5, 1) - rand(0, 0.2) * this.s, g, r: rand(0.004, 0.012) * this.s, at: t, life: rand(0.35, 0.8), colour: 0, round: true });
	}

	private tube(c: CanvasRenderingContext2D, colour: string, wide: number, alpha: number) {
		for (const [k, a, tint] of [[5.5, 0.13, colour], [2.8, 0.26, colour], [1.15, 1, colour], [0.42, 0.95, '#ffffff']] as const) {
			c.globalAlpha = a * alpha;
			c.strokeStyle = tint;
			c.lineWidth = wide * k;
			c.stroke();
		}
		c.globalAlpha = 1;
	}

	draw(t: number) {
		const dt = Math.min(0.05, this.last ? t - this.last : 0.016);
		if (this.last) this.lag = this.lag * 0.94 + (t - this.last) * 60;
		// a device that falls behind draws it coarser, once
		if (this.lag > 40 && this.coarse === 1) {
			this.coarse = 0.62;
			this.resize(this.w, this.h);
		}
		this.last = t;
		const { w, h, s, tier } = this;
		const on = t - this.since;
		const full = tier === 'insane' || tier === 'max';
		const gold = tier === 'max';
		const b = this.back.getContext('2d')!;
		const f = this.front.getContext('2d')!;
		b.clearRect(0, 0, w, h);
		f.clearRect(0, 0, w, h);
		const [cx, cy] = [w / 2, h * 0.45];

		const ease = (now: number, to: number, speed: number) => now + (to - now) * Math.min(1, dt * speed);
		this.dark = ease(this.dark, tier === 'mega' ? 0.62 : full ? 0.5 : 0.12, 4);
		this.foamUp = ease(this.foamUp, tier === 'epic' ? 0.3 : full ? 0.13 : 0, 2.2);
		this.rays = ease(this.rays, full ? 1 : 0, 3);
		b.fillStyle = `rgba(6, 8, 30, ${this.dark})`;
		b.fillRect(0, 0, w, h);

		// insane, max: the sunburst of an old petrol station sign, turning
		if (this.rays > 0.02) {
			const R = Math.hypot(w, h) * 0.62;
			b.save();
			b.translate(cx, cy);
			b.rotate(t * 0.11);
			b.globalAlpha = 0.94 * this.rays;
			for (let i = 0; i < 24; i += 1) {
				b.fillStyle = gold ? (i % 2 ? '#ffc42e' : '#c4161f') : i % 2 ? '#12a3b4' : '#e23a55';
				b.beginPath();
				b.moveTo(0, 0);
				b.arc(0, 0, R * this.rays, (i / 24) * TAU, ((i + 1) / 24) * TAU);
				b.fill();
			}
			b.restore();
			const shade = b.createRadialGradient(cx, cy, s * 0.1, cx, cy, R);
			shade.addColorStop(0, gold ? 'rgba(255,240,180,0.5)' : 'rgba(255,246,222,0.35)');
			shade.addColorStop(0.3, 'rgba(255,220,150,0.05)');
			shade.addColorStop(1, 'rgba(8,6,28,0.8)');
			b.globalAlpha = this.rays;
			b.fillStyle = shade;
			b.fillRect(0, 0, w, h);
			b.globalAlpha = 1;
		}

		// every tier it reaches: a ring of water thrown out from the title
		const ring = (t - this.ring) / 0.7;
		if (ring >= 0 && ring < 1) {
			b.beginPath();
			b.ellipse(cx, cy, s * (0.2 + ring * 1.1), s * (0.12 + ring * 0.72), 0, 0, TAU);
			this.tube(b, gold ? '#ffcf4a' : tier === 'mega' ? '#ff4fa3' : '#7fe9fb', s * 0.03 * (1 - ring), 1 - ring);
		}

		if (tier === 'nice') {
			const go = clamp(on / 0.45);
			const lift = -h * 1.12;
			this.hose(b, w * -0.02, h * 0.92, w * 0.62, lift, 1.18 * go + 0.02, t, 1.15);
			this.hose(b, w * 1.02, h * 0.92, w * -0.62, lift, 1.18 * go + 0.02, t, 1.15, 3);
			if (this.every('b', 0.28, t)) this.blow(t);
		}
		if (tier === 'amazing') {
			if (this.every('b', 0.055, t)) this.blow(t);
			// two soft stage lamps sweep through them
			for (const [side, colour] of [[0, '#ff7fc0'], [1, '#6fe6ff']] as const) {
				const a = -Math.PI / 2 + (side ? -1 : 1) * (0.42 + 0.3 * Math.sin(t * 1.5 + side * 2));
				const [x, y] = [side ? w : 0, h * 1.02];
				const L = Math.hypot(w, h);
				const g = b.createRadialGradient(x, y, 0, x, y, L);
				g.addColorStop(0, `${colour}88`);
				g.addColorStop(1, `${colour}00`);
				b.fillStyle = g;
				b.beginPath();
				b.moveTo(x, y);
				b.lineTo(x + Math.cos(a - 0.13) * L, y + Math.sin(a - 0.13) * L);
				b.lineTo(x + Math.cos(a + 0.13) * L, y + Math.sin(a + 0.13) * L);
				b.fill();
			}
		}
		if (tier === 'epic') {
			if (this.every('t', 0.42, t)) this.toss(t, 3, true);
			if (this.every('b', 0.2, t)) this.blow(t);
		}
		if (tier === 'mega') {
			// neon tubes run out of the title and past us
			for (let k = 0; k < 7; k += 1) {
				const u = (t * 0.42 + k / 7) % 1;
				const e = u * u;
				const [rw, rh] = [w * (0.24 + e * 1.2), h * (0.13 + e * 1.15)];
				// a tube stutters as it is switched on
				const spark = on < 0.7 && Math.sin(on * 90 + k * 5) < 0 ? 0.15 : 1;
				b.beginPath();
				b.roundRect(cx - rw / 2, cy - rh / 2, rw, rh, Math.min(rw, rh) * 0.42);
				this.tube(b, NEON[k % 3], s * (0.004 + e * 0.022), clamp(u * 5) * clamp((1 - u) * 3) * spark);
			}
		}
		if (full) {
			for (let i = 0; i < 6; i += 1) {
				const side = i < 3 ? -1 : 1;
				const n = i % 3;
				const beat = 0.72 + 0.28 * Math.sin(t * 3.4 - n * 1.1);
				this.hose(b, cx + side * w * (0.2 + n * 0.13), h * 1.02, side * w * 0.05 * (n + 1), -h * (1.02 - n * 0.14) * beat, 1.35 * clamp(on / 0.5) + 0.02, t, 0.8, i);
			}
			if (this.every('t', 0.24, t)) this.toss(t, 1, false);
			if (this.every('r', gold ? 0.42 : 0.6, t)) this.salute(t, 1);
			if (this.every('b', 0.16, t)) this.blow(t);
		}

		// fireworks, behind the title
		this.rockets = this.rockets.filter((r) => {
			const u = (t - r.at) / 0.5;
			if (u < 0) return true;
			if (u < 1) {
				const y = h + (r.y - h) * (1 - (1 - u) ** 2);
				b.globalAlpha = 0.9;
				b.drawImage(this.dots[r.colour], r.x - s * 0.02, y - s * 0.02, s * 0.04, s * 0.04);
				b.globalAlpha = 1;
				return true;
			}
			const v0 = rand(0.5, 0.8) * s;
			for (let i = 0; i < 54 && this.drops.length < 620; i += 1) {
				const a = (i / 54) * TAU;
				const v = v0 * (i % 2 ? 1 : rand(0.3, 0.75));
				this.drops.push({ x: r.x, y: r.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 0.45 * s, r: rand(0.006, 0.011) * s, at: t, life: rand(0.8, 1.5), colour: i % 3 ? r.colour : 0, round: false });
			}
			return false;
		});

		// mega: the hot rod comes by behind the title, right to left the way it faces
		if (tier === 'mega' && this.car) {
			const u = ((on - 0.25) % 2.5) / 1.5;
			const size = Math.min(w * 0.7, h * 0.62);
			if (u > 0 && u < 1) {
				const x = w + size * 0.6 - (w + size * 1.2) * u;
				const y = h * 0.74 + Math.sin(t * 24) * s * 0.004;
				for (let i = 0; i < 9; i += 1) {
					const d = i / 9;
					b.globalAlpha = 0.5 * (1 - d);
					b.fillStyle = NEON[i % 3];
					b.beginPath();
					b.roundRect(x + size * 0.3 + d * size * 0.2, y - size * 0.3 + i * size * 0.07, size * rand(0.7, 1.6), s * 0.007, s * 0.004);
					b.fill();
				}
				b.globalAlpha = 1;
				b.save();
				b.translate(x, y);
				b.rotate(0.03 * Math.sin(t * 13) + 0.05);
				b.drawImage(this.car, -size / 2, -size / 2, size, (size * this.car.height) / this.car.width);
				b.restore();
				if (this.foam.length && this.every('puff', 0.05, t)) this.things.push({ pic: Math.floor(rand(0, 9)), x: x + size * 0.42, y: y + size * 0.28, vx: s * rand(0.15, 0.4), vy: -s * rand(0.1, 0.45), size: size * rand(0.14, 0.3), turn: rand(-0.2, 0.2), spin: rand(-0.3, 0.3), at: t, foam: true });
			}
		}

		// things in the air: in front only out at the sides, never over the title or the amount
		this.things = this.things.filter((thing) => {
			const a = t - thing.at;
			if (a < 0) return true;
			const y = thing.y + thing.vy * a + 0.75 * s * a * a;
			if (a > 0.5 && y > h + thing.size) return false;
			const pics = thing.foam ? this.foam : this.pics;
			const pic = pics[thing.pic % Math.max(1, pics.length)];
			if (!pic) return true;
			const x = thing.x + thing.vx * a;
			const c = Math.abs(x - cx) < w * 0.36 || (full && (h > w || x < w * 0.36)) ? b : f; // (nor over her face)
			c.save();
			c.translate(x, y);
			c.rotate(thing.turn + thing.spin * a);
			const k = thing.size / pic.width;
			c.drawImage(pic, -thing.size / 2, (-pic.height * k) / 2, thing.size, pic.height * k);
			c.restore();
			return true;
		});

		// the foam on the floor, two rows that heave
		if (this.foamUp > 0.01 && this.foam.length)
			for (const row of [0, 1]) {
				const c = row ? f : b;
				const count = Math.ceil(w / (s * 0.24)) + 2;
				// (foam all the way down under the clumps, lower than any of them so its own edge never shows)
				c.fillStyle = '#e3f5fa';
				const floor = this.foamUp * h * (row ? 0.72 : 1.12) * 0.6 - s * 0.16;
				if (floor > 0) c.fillRect(0, h - floor, w, floor);
				for (let i = 0; i < count && floor > -s * 0.1; i += 1) c.drawImage(this.foam[(i * 2 + row) % this.foam.length], i * s * 0.24 - s * 0.2, h - floor - s * 0.1, s * 0.42, s * 0.36);
				for (let i = 0; i < count; i += 1) {
					const pic = this.foam[(i + row) % this.foam.length];
					const size = s * (0.42 + 0.08 * Math.sin(i * 2.3 + row)) * (row ? 0.86 : 1);
					const rise = this.foamUp * h * (row ? 0.72 : 1.12) * (0.8 + 0.2 * Math.sin(i * 1.9 + t * 1.6 + row));
					c.drawImage(pic, i * s * 0.24 - size * 0.4 + Math.sin(t * 0.9 + i) * s * 0.01, h - rise, size, (size * pic.height) / pic.width);
				}
			}

		this.bubbles = this.bubbles.filter((p) => {
			const a = t - p.at;
			p.y -= p.vy * dt;
			if (p.y < -p.r * 2) return false;
			if (a > p.life) {
				this.burst(p, t);
				return false;
			}
			const grow = 0.4 + 0.6 * clamp(a / 0.5);
			const x = p.x + Math.sin(a * 1.6 + p.sway) * p.r * 0.7;
			const [rx, ry] = [p.r * grow * (1 + 0.05 * Math.sin(a * 5 + p.sway)), p.r * grow * (1 - 0.05 * Math.sin(a * 5 + p.sway))];
			p.x += Math.sin(a * 1.1 + p.sway) * dt * s * 0.02;
			(p.back ? b : f).drawImage(this.bubble, x - rx, p.y - ry, rx * 2, ry * 2);
			return true;
		});
		this.pops = this.pops.filter((p) => {
			const u = (t - p.at) / 0.22;
			if (u >= 1) return false;
			f.globalAlpha = 1 - u;
			f.strokeStyle = '#e8fdff';
			f.lineWidth = Math.max(1, p.r * 0.08 * (1 - u));
			f.setLineDash([p.r * 0.35, p.r * 0.3]);
			f.beginPath();
			f.arc(p.x, p.y, p.r * (1 + u * 0.5), 0, TAU);
			f.stroke();
			f.setLineDash([]);
			f.globalAlpha = 1;
			return true;
		});

		if (this.drops.length > 700) this.drops.splice(0, this.drops.length - 700);
		this.drops = this.drops.filter((d) => {
			const a = t - d.at;
			if (a > d.life) return false;
			const drag = d.round ? 1 : (1 - Math.exp(-2.1 * a)) / (2.1 * Math.max(a, 0.001));
			const x = d.x + d.vx * a * drag;
			const y = d.y + d.vy * a * drag + 0.5 * d.g * a * a;
			const left = 1 - a / d.life;
			const r = d.r * (d.round ? 1.5 : 2.2) * (0.4 + 0.6 * left);
			b.globalAlpha = Math.min(1, left * 2);
			b.drawImage(this.dots[d.colour], x - r, y - r, r * 2, r * 2);
			return true;
		});
		b.globalAlpha = 1;

		// insane, max: chasing bulbs all round the screen, like the sign over the car wash
		if (full) {
			const gap = s * 0.066;
			const m = s * 0.03;
			const across = Math.round((w - 2 * m) / gap);
			const down = Math.round((h - 2 * m) / gap);
			const total = 2 * (across + down);
			const lit = clamp(on / 0.6) * total;
			for (let i = 0; i < Math.min(total, lit); i += 1) {
				const [x, y] = i < across ? [m + (i / across) * (w - 2 * m), m] : i < across + down ? [w - m, m + ((i - across) / down) * (h - 2 * m)] : i < 2 * across + down ? [w - m - ((i - across - down) / across) * (w - 2 * m), h - m] : [m, h - m - ((i - 2 * across - down) / down) * (h - 2 * m)];
				const hot = (i + Math.floor(t * 9)) % 3 === 0;
				const r = s * (hot ? 0.022 : 0.013);
				f.globalAlpha = hot ? 1 : 0.65;
				f.drawImage(this.dots[hot ? 2 : gold ? 2 : 1 + (i % 2)], x - r, y - r, r * 2, r * 2);
			}
			f.globalAlpha = 1;
		}
	}
}

let shared: WashShow | undefined;
/** the one show of the game; the first call (behind the title screen) fetches its pictures */
export const washShow = () => (shared ??= new WashShow());
