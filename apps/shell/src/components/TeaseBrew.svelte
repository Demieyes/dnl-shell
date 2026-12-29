<script lang="ts">
	// The slow-spin tease as a pot boiling over (game.tease.style 'brew', Cauldron Queen, 28 Dec 2026: "the tease reels have no
	// animation and look bad"): one bonus symbol short, the brew comes up from below in every reel still turning. It rolls,
	// bubbles, spits and climbs higher the longer the wait. Painted liquid and foam
	// (decor/brew*.webp) on a surface that is worked out frame by frame.
	//   part 'back': the deep brew behind the symbols, always mounted (a layer mounted later would lie over them)
	//   part 'front': the thin skin of it over their feet, the bubbles, the spit, and the lit bonus symbols
	import { onMount } from 'svelte';
	import { Assets, Matrix, Rectangle, Texture, type Graphics as PixiGraphics } from 'pixi.js';
	import { Graphics } from 'pixi-svelte';

	import { fileUrl } from '../game/assets';
	import { SYMBOL_SIZE as S } from '../game/constants';
	import { game, numReels } from '../game/gameConfig';

	type Props = { part: 'back' | 'front'; reels: number[]; height: number; rows: number; bonus?: { x: number; y: number }[] };
	const props: Props = $props();
	const light = game.tease?.tones?.[1] ?? 0xb8f04a;
	const on = $derived(props.reels.length > 0);

	// its paintings (source/tools/make_brew.py): the rolling liquid, and the foam, bubbles, drops and lights on one sheet
	let art = $state.raw<{ brew: Texture; foam: Texture[]; bubble: Texture; drop: Texture; glow: Texture; fade: Texture }>();
	onMount(() => {
		void Promise.all([Assets.load<Texture>(fileUrl('decor/brew.webp')!), Assets.load<Texture>(fileUrl('decor/brew-bits.webp')!)]).then(([brew, bits]) => {
			brew.source.addressMode = 'repeat';
			const cut = (x: number, y: number, w: number, h: number) => new Texture({ source: bits.source, frame: new Rectangle(x, y, w, h) });
			art = { brew, foam: [cut(0, 0, 256, 256), cut(256, 0, 256, 256), cut(512, 0, 256, 256)], bubble: cut(768, 0, 128, 128), drop: cut(896, 0, 128, 128), glow: cut(768, 256, 240, 240), fade: cut(1008, 257, 15, 254) };
		}).catch(() => undefined);
	});

	let time = $state(0);
	/** reels that have just landed: the brew runs out of them (reel, its time then, and how far gone: 0 to 1) */
	let draining = $state.raw<{ reel: number; since: number; t: number; gone: number }[]>([]);
	const DRAIN = 420;
	onMount(() => {
		let frame = 0;
		let start = 0;
		let before: number[] = [];
		const tick = (now: number) => {
			const left = before.filter((reel) => !props.reels.includes(reel));
			if (left.length || draining.length) draining = [...draining, ...left.map((reel) => ({ reel, since: now, t: time, gone: 0 }))].filter((d) => now - d.since < DRAIN && !props.reels.includes(d.reel)).map((d) => ({ ...d, gone: (now - d.since) / DRAIN }));
			before = [...props.reels];
			if (on) { if (!start) start = now; time = (now - start) / 1000; } else if (start) { start = 0; time = 0; }
			frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});

	/** reels side by side share one pool: [first reel, how many] */
	const pools = $derived(props.reels.reduce<[number, number][]>((all, reel) => { const last = all.at(-1); if (last && last[0] + last[1] === reel) last[1] += 1; else all.push([reel, 1]); return all; }, []));
	const ease = (x: number) => 1 - (1 - Math.min(1, Math.max(0, x))) ** 3;
	let sunk = 0; // how far the pool being drawn has run out
	/** its surface at u (in reels from the left of the board): up over 2.6 s, then surging, rolling all the time */
	const surface = (u: number, t: number, k = 0) =>
		props.height + sunk * S * 2.6 - (0.3 + 1.7 * ease(t / 2.6) + 0.2 * Math.sin(t * 2.1 + u * 0.8) + (Math.sin(u * 4.1 + t * 3.1 + k) * 0.085 + Math.sin(u * 7.3 - t * 4.3 + k * 2) * 0.04)) * S;
	const put = (g: PixiGraphics, image: Texture, x: number, y: number, w: number, h: number, alpha = 1, color = 0xffffff) => {
		g.setFillStyle({ color, alpha });
		g.texture(image, color, x - w / 2, y - h / 2, w, h);
	};
	const pool = (g: PixiGraphics, [first, count]: [number, number], t: number, lift: number, k: number, speed: number, size: number, alpha: number) => {
		g.moveTo(first * S, props.height);
		for (let i = 0; i <= count * 10; i += 1) g.lineTo((first + i / 10) * S, Math.min(props.height, surface(first + i / 10, t, k) + lift * S));
		g.lineTo((first + count) * S, props.height).closePath();
		const scale = (size * S) / 512;
		g.fill({ texture: art!.brew, color: 0xffffff, alpha, textureSpace: 'global', matrix: new Matrix(scale, 0, 0, scale, Math.sin(t * 0.9 + k) * 0.18 * S, -t * speed * S) });
	};
	// one round of a repeating random thing: its place in its life (0 to 1) and numbers that change with every round
	const life = (t: number, i: number, reel: number, dur: number) => {
		const p = t / dur + ((i * 0.618 + reel * 0.37) % 1);
		const round = Math.floor(p);
		const r = (n: number) => { const x = Math.sin((round * 127.1 + i * 311.7 + reel * 74.7 + n * 53.3) * 0.7) * 43758.5; return x - Math.floor(x); };
		return { p: p - round, r };
	};
	/** heaps of foam riding the surface, each rolling a little of its own */
	const froth = (g: PixiGraphics, [first, count]: [number, number], t: number, row: number) => {
		const n = count * 3 + 1;
		for (let i = 0; i < n; i += 1) {
			const u = first + Math.min(count - 0.13, Math.max(0.13, ((i + (row ? 0.5 : 0)) / (n - 1)) * count + Math.sin(t * 1.3 + i * 2.1 + row) * 0.06));
			const size = (row ? 0.62 : 0.74) * (1 + 0.12 * Math.sin(t * 3.7 + i * 1.7 + row * 2)) * S * ease(t / 0.7);
			const y = surface(u, t) + (row ? 0.05 : -0.03) * S;
			if (y < props.height + size * 0.3) put(g, art!.foam[(i + row) % 3], u * S, y, size, size, 1);
		}
	};

	const back = (g: PixiGraphics) => {
		if (!art) return;
		for (const d of draining) {
			sunk = d.gone * d.gone;
			const t = d.t + (d.gone * DRAIN) / 1000;
			pool(g, [d.reel, 1], t, 0, 0, 0.55, 1.9, 1 - d.gone * 0.4);
			froth(g, [d.reel, 1], t, 0);
			sunk = 0;
		}
		if (!on) return;
		const t = time;
		for (const p of pools) {
			// light rising up the reels from the brew
			const top = surface(p[0] + p[1] / 2, t);
			put(g, art.glow, (p[0] + p[1] / 2) * S, top, (p[1] + 1.2) * S, 4.4 * S, 0.5 * ease(t / 0.8), light);
			pool(g, p, t, 0, 0, 0.55, 1.9, 1);
			// darker towards the bottom, so it is deep
			for (let i = 0; i < 5; i += 1) g.rect(p[0] * S, top + (0.55 + i * 0.32) * S, p[1] * S, Math.max(0, props.height - top - (0.55 + i * 0.32) * S)).fill({ color: 0x04180c, alpha: 0.13 });
			froth(g, p, t, 0);
		}
		for (const cell of props.bonus ?? []) put(g, art.glow, cell.x, cell.y, S * (2.1 + 0.16 * Math.sin(t * 5)), S * (2.1 + 0.16 * Math.sin(t * 5)), 0.8, light);
	};

	const front = (g: PixiGraphics) => {
		const t = time;
		// the reels already down go quiet
		for (let reel = 0; reel < numReels; reel += 1)
			if (!props.reels.includes(reel))
				for (let row = 0; row < props.rows; row += 1)
					if (!props.bonus?.some((cell) => Math.floor(cell.x / S) === reel && Math.floor(cell.y / S) === row)) g.rect(reel * S, row * S, S, S).fill({ color: 0x04080a, alpha: 0.52 * ease(t / 0.7) });
		if (!art) return;
		for (const p of pools) {
			pool(g, p, t, 0.42, 4.4, 0.8, 1.5, 0.5);
			for (let reel = p[0]; reel < p[0] + p[1]; reel += 1) {
				// bubbles come up through it, swell at the top and pop
				for (let i = 0; i < 9; i += 1) {
					const { p: q, r } = life(t, i, reel, 1.0 + (i % 4) * 0.25);
					const u = reel + 0.12 + 0.76 * r(1);
					const size = (0.12 + 0.26 * r(2) ** 2) * S;
					const x = u * S + Math.sin(t * 5 + i) * 0.03 * S;
					const top = surface(u, t) - 0.04 * S;
					if (q < 0.84) {
						const k = q / 0.84;
						const wobble = Math.sin(t * 11 + i) * 0.07;
						const grow = 0.5 + 0.5 * k + Math.max(0, k - 0.88) * 3.4;
						put(g, art.bubble, x, props.height + size + (top - props.height - size) * k, size * grow * (1 + wobble), size * grow * (1 - wobble), 1);
					} else {
						const k = (q - 0.84) / 0.16;
						for (let n = 0; n < 5; n += 1) { const a = n * 1.257 + i; put(g, art.drop, x + Math.cos(a) * size * (0.5 + k * 0.7), top + Math.sin(a) * size * (0.5 + k * 0.6), size * 0.24 * (1 - k), size * 0.24 * (1 - k), 1); }
					}
				}
			}
			froth(g, p, t, 1);
			for (let reel = p[0]; reel < p[0] + p[1]; reel += 1) {
				// drops thrown up out of it, long while they fly, falling back
				for (let i = 0; i < 6; i += 1) {
					const { p: q, r } = life(t, i + 20, reel, 0.85 + (i % 3) * 0.2);
					const from = reel + 0.2 + 0.6 * r(1);
					const x = Math.min(p[0] + p[1] - 0.05, Math.max(p[0] + 0.05, from + (r(2) - 0.5) * 0.9 * q));
					const y = surface(from, t) - (3.6 + 2.6 * r(3)) * S * q * (1 - q) * ease(t / 1.2);
					const size = (0.08 + 0.1 * r(4)) * S * (1 - q * 0.35);
					const long = 1 + 0.55 * Math.abs(1 - 2 * q);
					put(g, art.drop, x * S, y, size / long, size * long, Math.min(1, (1 - q) * 6));
				}
			}
		}
		// the bonus symbols already down: a soft light that breathes, and bubbles that rise off them
		for (const cell of props.bonus ?? []) {
			for (let i = 0; i < 7; i += 1) {
				const { p: q, r } = life(t, i + 50, Math.floor(cell.x), 1.1 + (i % 3) * 0.3);
				const size = (0.07 + 0.11 * r(2)) * S * Math.min(1, q * 5) * (q > 0.9 ? 1.3 : 1);
				put(g, art.bubble, cell.x + ((r(1) - 0.5) * 0.95 + Math.sin(q * 7 + i) * 0.05) * S, cell.y + (0.42 - 0.95 * q) * S, size, size, q > 0.9 ? (1 - q) * 10 : 1);
			}
		}
	};
</script>

<Graphics draw={(graphics) => (props.part === 'back' ? back(graphics) : front(graphics))} />
