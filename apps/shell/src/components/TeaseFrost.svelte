<script lang="ts">
	// The slow-spin tease as a deep freeze (game.tease.style 'frost', tumbling boards): one bonus symbol short of the
	// trigger, the columns still to drop. The columns already down sink into a cold shadow; each waiting column
	// glows ice blue, and frost creeps in from both its edges, branching further the longer the wait. A cold ring
	// with six frost points breathes round each bonus symbol already on the board, and sparkles drift down the
	// waiting columns. The frost shapes are fixed per tease and only grow, so nothing flickers; the sparkles move.
	import { onMount, untrack } from 'svelte';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';

	import { SYMBOL_SIZE } from '../game/constants';
	import { numReels } from '../game/gameConfig';

	type Props = { reels: number[]; height: number; bonus: { x: number; y: number }[]; color?: number };
	const props: Props = $props();
	const color = $derived(props.color ?? 0x9fdcff);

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
	const pulse = $derived(0.5 + 0.5 * Math.sin(time * 4.2));
	// the frost grows over the first 2.4 s of the wait
	const build = $derived(Math.min(1, time / 2.4));

	// a repeatable random, so a column's frost keeps its shape while it grows
	const seeded = (seed: number) => () => {
		seed = (seed * 1664525 + 1013904223) >>> 0;
		return seed / 4294967296;
	};
	type Branch = { x: number; y: number; dx: number; dy: number; length: number; at: number };
	// frost ferns from one edge of a column: a few stems reaching inward, each with short side shoots
	const fern = (reel: number, side: 1 | -1) => {
		const rnd = seeded(reel * 97 + (side > 0 ? 13 : 71));
		const edge = side > 0 ? reel * SYMBOL_SIZE : (reel + 1) * SYMBOL_SIZE;
		const out: Branch[] = [];
		const stems = 4 + Math.floor(props.height / SYMBOL_SIZE);
		for (let s = 0; s < stems; s += 1) {
			const y = (s + 0.2 + rnd() * 0.6) * (props.height / stems);
			const angle = (rnd() - 0.5) * 0.9;
			const length = SYMBOL_SIZE * (0.22 + rnd() * 0.18);
			const at = rnd() * 0.5;
			const dx = Math.cos(angle) * side;
			const dy = Math.sin(angle);
			out.push({ x: edge, y, dx, dy, length, at });
			for (let k = 1; k <= 3; k += 1) {
				const along = (k / 4) * length;
				for (const turn of [-1, 1]) {
					const a = angle + turn * (0.75 + rnd() * 0.3);
					out.push({ x: edge + dx * along, y: y + dy * along, dx: Math.cos(a) * side, dy: Math.sin(a), length: length * (0.35 - k * 0.06), at: at + 0.15 + k * 0.08 });
				}
			}
		}
		return out;
	};
	const ferns = $derived(props.reels.flatMap((reel) => [...fern(reel, 1), ...fern(reel, -1)]));

	const draw = (graphics: PixiGraphics, grown: number) => {
		for (const branch of ferns) {
			const g = Math.max(0, Math.min(1, (grown - branch.at) / 0.45));
			if (!g) continue;
			const l = branch.length * g;
			graphics.moveTo(branch.x, branch.y).lineTo(branch.x + branch.dx * l, branch.y + branch.dy * l);
		}
	};
</script>

<!-- the columns already down sink into a cold shadow, so the eye goes to the waiting ones -->
{#each Array.from({ length: numReels }, (_, reel) => reel).filter((reel) => !props.reels.includes(reel)) as reel (reel)}
	<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE} height={props.height} backgroundColor={0x03101f} backgroundAlpha={0.38 * build} />
{/each}

<!-- each waiting column: a breathing ice-blue glow with brighter edges -->
{#each props.reels as reel (reel)}
	<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE} height={props.height} backgroundColor={color} backgroundAlpha={0.08 + 0.1 * pulse * (0.4 + 0.6 * build)} />
	<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE * 0.05} height={props.height} backgroundColor={0xe8f8ff} backgroundAlpha={0.3 + 0.3 * pulse} />
	<Rectangle x={(reel + 1) * SYMBOL_SIZE - SYMBOL_SIZE * 0.05} width={SYMBOL_SIZE * 0.05} height={props.height} backgroundColor={0xe8f8ff} backgroundAlpha={0.3 + 0.3 * pulse} />
{/each}

<Container>
	<!-- frost creeping in from the edges: a soft blue under-stroke and a white line on top -->
	<Graphics
		draw={(graphics) => {
			const grown = build;
			draw(graphics, grown);
			graphics.stroke({ width: SYMBOL_SIZE * 0.05, color, alpha: 0.35, cap: 'round' });
			draw(graphics, grown);
			graphics.stroke({ width: SYMBOL_SIZE * 0.016, color: 0xffffff, alpha: 0.9, cap: 'round' });
		}}
	/>
	<!-- sparkles drifting down the waiting columns -->
	<Graphics
		draw={(graphics) => {
			const t = time;
			const glow = untrack(() => build);
			for (const reel of props.reels) {
				for (let i = 0; i < 7; i += 1) {
					const phase = (t * 0.35 + i / 7 + reel * 0.13) % 1;
					const x = (reel + 0.15 + ((i * 0.37 + reel * 0.21) % 0.7)) * SYMBOL_SIZE + Math.sin(t * 2 + i) * SYMBOL_SIZE * 0.05;
					const y = phase * props.height;
					const r = SYMBOL_SIZE * (0.018 + 0.012 * Math.sin(t * 6 + i * 2));
					graphics.circle(x, y, Math.max(1, r));
				}
			}
			graphics.fill({ color: 0xffffff, alpha: 0.55 + 0.35 * glow });
		}}
	/>
</Container>

<!-- a cold ring with six frost points round each bonus symbol already on the board -->
<Graphics
	draw={(graphics) => {
		const r = SYMBOL_SIZE * 0.5;
		for (const cell of props.bonus) {
			graphics.circle(cell.x, cell.y, r);
			graphics.stroke({ width: SYMBOL_SIZE * 0.06, color, alpha: 0.35 + 0.4 * pulse });
			graphics.circle(cell.x, cell.y, r);
			graphics.stroke({ width: SYMBOL_SIZE * 0.016, color: 0xffffff, alpha: 0.55 + 0.4 * pulse });
			for (let k = 0; k < 6; k += 1) {
				const a = (k / 6) * Math.PI * 2 + time * 0.4;
				const inner = r * 0.96;
				const outer = r * (1.14 + 0.06 * pulse);
				graphics.moveTo(cell.x + Math.cos(a) * inner, cell.y + Math.sin(a) * inner).lineTo(cell.x + Math.cos(a) * outer, cell.y + Math.sin(a) * outer);
			}
			graphics.stroke({ width: SYMBOL_SIZE * 0.022, color: 0xffffff, alpha: 0.8, cap: 'round' });
		}
	}}
/>
