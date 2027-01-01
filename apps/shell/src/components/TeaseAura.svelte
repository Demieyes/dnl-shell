<script lang="ts">
	// The slow-spin tease as an anime power-up (game.tease.style 'aura', tumbling boards; God of Dice, 1 Jan 2027, Dylan: "a more epic looking
	// Tease on the reels? The fire looks awful and very non anime"). One bonus symbol short: every column still to drop charges up. Flat, inked
	// flames in three tones lick up from its foot and off both its sides, speed lines tear up it, gold bolts crawl along its edges and jump to it
	// from the bonus symbols already down, which burst out in spikes. All drawn here, no filmed fire. A column that has landed snaps out.
	import { onMount } from 'svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';
	import { Graphics } from 'pixi-svelte';

	import { SYMBOL_SIZE as S } from '../game/constants';
	import { numReels } from '../game/gameConfig';
	import { outline, run, type Point } from '../game/lightning';

	type Props = { reels: number[]; height: number; bonus: { x: number; y: number }[]; color?: number };
	const props: Props = $props();
	const INK = 0x1c0719;
	const [RED, GOLD, PALE] = [0xf4480c, 0xffb51f, 0xfff2b0];

	let time = $state(0);
	onMount(() => {
		let frame = 0;
		const start = performance.now();
		const tick = (now: number) => {
			time = (now - start) / 1000;
			frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});
	// it bursts up at once, then keeps climbing for two seconds
	const build = $derived(0.55 * Math.min(1, time / 0.16) + 0.45 * Math.min(1, time / 2));
	// over (no column waits any more): the dark, the bursts and the flames sink away in a third of a second
	let over = 0;
	const on = $derived.by(() => {
		if (props.reels.length) over = 0;
		else if (!over) over = time || 0.001;
		return over ? Math.max(0, 1 - (time - over) / 0.34) : 1;
	});
	const seen = new Map<number, number>();
	const charged = $derived.by(() => {
		for (const reel of props.reels) seen.set(reel, time);
		return [...seen].map(([reel, last]) => ({ reel, left: Math.max(0, 1 - Math.max(0, time - last - 0.03) / 0.2) })).filter((each) => each.left > 0);
	});

	// one tongue of flame: hooked and pointed, its foot at (x, y), its tip thrown `lean` sideways; `k` shrinks it, `fat` is its ink line.
	// `free`: it has left the ground, so its foot comes to a point as well
	type Lick = { x: number; y: number; w: number; h: number; lean: number; free?: boolean };
	const lick = (g: PixiGraphics, { x, y, w, h, lean, free }: Lick, k: number, fat = 0) => {
		const [hw, hh] = [(w * k) / 2 + fat, h * k + fat * 2.6];
		const up = free ? (h * (1 - k)) * 0.3 : 0; // (a free one shrinks towards its belly, one on the ground towards its foot)
		const N = 8;
		const spot = (t: number, sign: number): [number, number] => {
			const belly = free ? Math.sin(Math.PI * t ** 0.62) ** 0.9 * (1 - t * 0.25) : (1 - t) ** 0.75 * (1 + 0.55 * Math.sin(t * Math.PI));
			return [x + lean * (t ** 2 - 0.55 * Math.sin(t * Math.PI)) * (0.55 + 0.45 * k) + sign * hw * belly, y - up - hh * t + fat * (free ? 1.3 : 1)];
		};
		const poly: number[] = [];
		for (let i = 0; i <= N; i += 1) poly.push(...spot(i / N, -1));
		for (let i = N - 1; i >= 0; i -= 1) poly.push(...spot(i / N, 1));
		g.poly(poly);
	};
	// the waiting columns charge up as one blaze: big flames off its two outer sides and up from its foot, torn-off tongues flying up inside it
	const licks = (t: number): Lick[] => {
		const H = props.height;
		const out: Lick[] = [];
		const on = new Map(charged.map(({ reel, left }) => [reel, left]));
		for (const { reel, left } of charged) {
			const x0 = reel * S;
			const grow = left * build;
			for (const sign of [0, 1]) {
				if (on.has(reel + (sign ? 1 : -1))) continue;
				for (let i = 0; i < 6; i += 1) {
					const p = (t * 0.95 + i / 6 + sign * 0.08) % 1;
					const size = Math.sin(Math.PI * Math.min(1, p * 1.05)) ** 0.5 * grow;
					out.push({ x: x0 + sign * S + (sign ? -1 : 1) * S * 0.08, y: H * (1.08 - p * 0.98), w: S * 0.42 * size, h: S * 1.55 * size, lean: (sign ? 1 : -1) * S * (0.16 + 0.1 * Math.sin(t * 8 + i * 2)), free: true });
				}
			}
			for (let i = 0; i < 3; i += 1) {
				const p = (t * (0.85 + 0.13 * i) + i * 0.37 + reel * 0.53) % 1;
				const size = Math.sin(Math.PI * p) ** 0.7 * grow;
				out.push({ x: x0 + S * (0.2 + ((i * 0.38 + reel * 0.23) % 0.62)) + S * 0.08 * Math.sin(t * 6 + i * 3), y: H * (0.86 - p * 0.72), w: S * 0.24 * size, h: S * 0.72 * size, lean: S * 0.16 * Math.sin(t * 7 + i * 2 + reel), free: true });
			}
			for (let i = 0; i < 4; i += 1) {
				const n = reel * 4 + i;
				const beat = 0.74 + 0.26 * Math.sin(t * (9 + (n % 3) * 2.1) + n * 2.3);
				const tall = [1, 0.55, 0.82, 0.42, 0.7, 0.95, 0.5][n % 7];
				out.push({ x: x0 + S * (0.12 + i * 0.25), y: H + S * 0.06, w: S * (0.4 + 0.2 * tall), h: H * 0.56 * grow * beat * tall, lean: S * 0.3 * Math.sin(t * 5.5 + n * 1.3) });
			}
		}
		return out.filter((each) => each.h > 3);
	};

	// the bolts get a new shape 14 times a second
	const shape = $derived(Math.floor(time * 14));
	const bolt = (g: PixiGraphics, points: Point[], wide: number) => {
		for (const [w, color, alpha] of [[3.4, 0xff8a14, 0.3], [1.5, GOLD, 1], [0.7, 0xfffbe6, 1]] as const) {
			g.poly(outline(points, wide * w, 1, 1, 0.08));
			g.fill({ color, alpha });
		}
	};
</script>

<!-- the columns already down go dark, so the eye goes to the ones that charge up -->
<Graphics
	draw={(g) => {
		const waits = new Set(props.reels);
		for (let reel = 0; reel < numReels; reel += 1)
			for (let row = 0; row < Math.round(props.height / S); row += 1)
				if (!waits.has(reel) && !props.bonus.some((cell) => Math.floor(cell.x / S) === reel && Math.floor(cell.y / S) === row)) g.rect(reel * S, row * S, S, S);
		g.fill({ color: INK, alpha: 0.56 * Math.min(1, time / 0.3) * on });
	}}
/>

<Graphics
	draw={(g) => {
		const t = time;
		const H = props.height;
		for (const { reel, left } of charged) {
			g.rect(reel * S, 0, S, H);
			g.fill({ color: 0x4a0f22, alpha: 0.5 * left });
			for (let i = 1; i <= 5; i += 1) {
				const tall = H * (0.18 * i) * build;
				g.rect(reel * S, H - tall, S, tall);
				g.fill({ color: i < 3 ? 0xff9a1e : 0xff5a10, alpha: 0.13 * left });
			}
		}
		// speed lines tearing up each column
		for (const [color, n, wide, speed, alpha] of [[0xff7a14, 7, 0.05, 1.5, 0.75], [GOLD, 6, 0.032, 2.1, 0.9], [0xffffff, 4, 0.018, 2.7, 0.95]] as const) {
			for (const { reel, left } of charged)
				for (let i = 0; i < n; i += 1) {
					const p = (t * speed * (0.8 + 0.07 * i) + i * 0.618 + reel * 0.37) % 1;
					const x = (reel + 0.08 + ((i * 0.618 + reel * 0.29 + n * 0.11) % 0.84)) * S;
					const y = H * (1.25 - 1.5 * p);
					const long = H * (0.2 + 0.05 * i) * left;
					const top = Math.max(0, y - long);
					const foot = Math.min(H, y);
					if (foot - top < 4) continue;
					g.poly([x, top, x + (S * wide) / 2, top + (foot - top) * 0.35, x, foot, x - (S * wide) / 2, top + (foot - top) * 0.35]);
				}
			g.fill({ color, alpha });
		}
	}}
/>

<!-- the aura: ink first, then three flat tones, each smaller than the last -->
<Graphics
	draw={(g) => {
		const t = time;
		const all = licks(t);
		for (const [k, color, fat] of [[1, INK, S * 0.028], [1, RED, 0], [0.7, GOLD, 0], [0.4, PALE, 0]] as const) {
			for (const each of all) lick(g, each, k, fat);
			g.fill({ color });
		}
	}}
/>

<Graphics
	draw={(g) => {
		void shape;
		const H = props.height;
		for (const reel of props.reels) {
			// down the whole column, out of the top of the board into the flames; the next one somewhere else
			if ((shape + reel * 2) % 5 === 4) continue;
			const x = (reel + 0.12 + 0.76 * ((Math.floor(shape / 3) * 0.618 + reel * 0.37) % 1)) * S;
			const way = run({ x, y: 0 }, { x: x + (Math.random() - 0.5) * S * 0.3, y: H * (0.84 + Math.random() * 0.12) }, 0.07, 5);
			bolt(g, way, S * 0.055 * (0.6 + 0.6 * build));
			for (const at of [7, 14, 21]) bolt(g, run(way[at], { x: way[at].x + (at % 2 ? 1 : -1) * S * (0.2 + Math.random() * 0.25), y: way[at].y + S * (0.3 + Math.random() * 0.4) }, 0.14, 3), S * 0.026);
		}
		// and from each bonus symbol already down to the nearest column that waits
		props.bonus.forEach((cell, i) => {
			const to = [...props.reels].sort((a, b) => Math.abs((a + 0.5) * S - cell.x) - Math.abs((b + 0.5) * S - cell.x))[0];
			if (to === undefined || (shape + i) % 3 === 0) return;
			const side = (to + 0.5) * S > cell.x ? 1 : -1;
			bolt(g, run({ x: cell.x + side * S * 0.42, y: cell.y }, { x: (to + (side > 0 ? 0 : 1)) * S, y: cell.y + (Math.random() - 0.5) * S }, 0.16, 4), S * 0.06);
		});
	}}
/>

<!-- each bonus symbol already down: a ring of spikes bursting out round it, and a shock ring that runs out again and again -->
<Graphics
	alpha={on * Math.min(1, time / 0.14)}
	draw={(g) => {
		const t = time;
		for (const cell of props.bonus) {
			const spikes = 16;
			for (const [far, color, fat] of [[1, INK, S * 0.025], [1, RED, 0], [0.62, GOLD, 0]] as const) {
				for (let i = 0; i < spikes; i += 1) {
					const a = (i / spikes) * Math.PI * 2 + t * 0.9;
					const r0 = S * 0.47;
					const out = r0 + S * (i % 2 ? 0.16 : 0.34) * (0.75 + 0.25 * Math.sin(t * 13 + i * 2.1)) * far + fat * 2;
					const half = (0.13 * far + fat / S) * 1;
					g.poly([cell.x + Math.cos(a - half) * r0, cell.y + Math.sin(a - half) * r0, cell.x + Math.cos(a) * out, cell.y + Math.sin(a) * out, cell.x + Math.cos(a + half) * r0, cell.y + Math.sin(a + half) * r0]);
				}
				g.fill({ color });
			}
			const p = (t * 1.5) % 1;
			g.circle(cell.x, cell.y, S * (0.48 + 0.42 * (1 - (1 - p) ** 2)));
			g.stroke({ width: S * 0.05 * (1 - p), color: PALE, alpha: 1 - p });
			g.circle(cell.x, cell.y, S * 0.47);
			g.stroke({ width: S * 0.035, color: PALE, alpha: 0.95 });
		}
	}}
/>
