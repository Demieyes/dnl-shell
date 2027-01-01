<script lang="ts">
	// Ribbit Ronin's slow-spin tease (game.tease.style 'blade'): the reel still turning stands between two drawn blades, a glint runs down
	// each edge, quicker the longer it lasts, and every bonus symbol already down wears a turning ring of three short strokes. The reels that
	// have stopped step back. Flat shapes only, no glow (Dylan, 1 Jan 2027: clean effects).
	import { onMount } from 'svelte';
	import { Graphics, Rectangle } from 'pixi-svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';
	import { SYMBOL_SIZE as S, BOARD_DIMENSIONS } from '../game/constants';

	type Props = { from: number; height: number; color?: number; bonus: { x: number; y: number }[] };
	const props: Props = $props();
	const color = $derived(props.color ?? 0xf6b83a);
	const INK = 0x14202a;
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
	const build = $derived(Math.min(1, time / 1.8));
	const shade = $derived(Math.min(1, time / 0.25));
	const left = $derived(props.from * S);

	/** one blade, its edge towards the reel: an ink outline, steel in two flat tones, a gold collar at the top */
	const blade = (g: PixiGraphics, x: number, side: number, draw: number, run: number) => {
		const [w, h] = [S * 0.13, props.height * draw];
		const shape = (k: number, top: number, end: number) => g.poly([x - side * w * k, top, x + side * w * 0.12 * k, top, x + side * w * 0.12 * k, end - w * 1.6, x - side * w * k, end]);
		shape(1.35, 0, h + S * 0.03).fill(INK);
		shape(1, 0, h).fill(0xaab4c4);
		g.poly([x - side * w * 0.42, 0, x + side * w * 0.12, 0, x + side * w * 0.12, h - w * 1.6, x - side * w * 0.42, h - w * 0.9]).fill(0xf2f5fa);
		const y = run * (h + S) - S * 0.5;
		const [a, b] = [Math.max(0, y - S * 0.34), Math.min(h - w * 1.7, y + S * 0.34)];
		if (b > a) g.poly([x - side * w, a + w, x + side * w * 0.12, a, x + side * w * 0.12, b, x - side * w, b + w]).fill(0xffffff);
		g.rect(x - w * 1.3, -S * 0.02, w * 2.6, S * 0.1).fill(INK).rect(x - w * 1.05, 0, w * 2.1, S * 0.06).fill(color);
	};
</script>

<Rectangle width={left} height={props.height} backgroundColor={0x08121a} backgroundAlpha={0.5 * shade} />
{#if (props.from + 1) * S < BOARD_DIMENSIONS.x * S}
	<Rectangle x={left + S} width={BOARD_DIMENSIONS.x * S - left - S} height={props.height} backgroundColor={0x08121a} backgroundAlpha={0.38 * shade} />
{/if}
<Graphics
	draw={(g) => {
		const drawn = 1 - (1 - Math.min(1, time / 0.3)) ** 3;
		const run = (time * (0.7 + 0.5 * build)) % 1;
		blade(g, left, 1, drawn, run);
		blade(g, left + S, -1, drawn, (run + 0.5) % 1);
		for (const { x, y } of props.bonus) {
			const r = S * (0.52 + 0.025 * Math.sin(time * 7));
			for (let i = 0; i < 3; i += 1) {
				const a = time * (2 + build * 1.5) + (i * Math.PI * 2) / 3;
				for (const [wide, tint] of [[S * 0.085, INK], [S * 0.045, color]] as const) {
					g.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r).arc(x, y, r, a, a + 1.35);
					g.stroke({ width: wide, color: tint, cap: 'round' });
				}
			}
		}
	}}
/>
