<script lang="ts">
	// The slow-spin tease as a storm (game.tease.style 'storm'): two bonus symbols are down and one reel spins on
	// for the third. The reels already stopped sink into shadow, the waiting reel glows and lightning crawls down
	// both its edges, and thin arcs jump from each bonus symbol already down across to it, as if charging it.
	// Every bolt is drawn afresh many times a second, so the light never sits still.
	import { onMount, untrack } from 'svelte';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';

	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import { getSymbolX } from '../game/utils';
	import { getContext } from '../game/context';

	type Props = { from: number; height: number; color?: number };
	const props: Props = $props();
	const context = getContext();
	const color = $derived(props.color ?? 0x4f9dff);

	// the clock: a new bolt shape every ~70 ms, the glow breathing on a smooth sine
	let time = $state(0);
	let shape = $state(0);
	onMount(() => {
		let frame = 0;
		const start = performance.now();
		let last = 0;
		const tick = (now: number) => {
			time = (now - start) / 1000;
			if (now - last > 70) {
				last = now;
				shape += 1;
			}
			frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});

	const pulse = $derived(0.5 + 0.5 * Math.sin(time * 6.5));
	// it builds the longer it waits
	const build = $derived(Math.min(1, time / 1.6));
	const buildNow = $derived(build);

	// bonus symbols already down, on the stopped reels
	const bonusCells = $derived(
		context.stateGame.board.slice(0, props.from).flatMap((reel, reelIndex) =>
			Array.from({ length: BOARD_DIMENSIONS.y }, (_, index) => index + 1)
				.filter((row) => reel.reelState.symbols[row]?.rawSymbol?.scatter)
				.map((row) => ({ x: getSymbolX(reelIndex), y: (row - 0.5) * SYMBOL_SIZE })),
		),
	);

	const left = $derived(props.from * SYMBOL_SIZE);
	const right = $derived((props.from + 1) * SYMBOL_SIZE);

	// a jagged run from a to b, kicked sideways at random
	const jag = (ax: number, ay: number, bx: number, by: number, steps: number, kick: number) => {
		const dx = bx - ax;
		const dy = by - ay;
		const length = Math.hypot(dx, dy) || 1;
		const nx = -dy / length;
		const ny = dx / length;
		return Array.from({ length: steps + 1 }, (_, index) => {
			const t = index / steps;
			const k = index === 0 || index === steps ? 0 : (Math.random() - 0.5) * kick;
			return { x: ax + dx * t + nx * k, y: ay + dy * t + ny * k };
		});
	};
	const stroke = (graphics: PixiGraphics, path: { x: number; y: number }[], width: number, tint: number, alpha: number) => {
		graphics.moveTo(path[0].x, path[0].y);
		for (const point of path.slice(1)) graphics.lineTo(point.x, point.y);
		graphics.stroke({ width, color: tint, alpha, cap: 'round', join: 'round' });
	};
	const bolt = (graphics: PixiGraphics, path: { x: number; y: number }[], scale: number, strength: number) => {
		stroke(graphics, path, SYMBOL_SIZE * 0.26 * scale, color, 0.18 * strength);
		stroke(graphics, path, SYMBOL_SIZE * 0.12 * scale, 0x8cc8ff, 0.6 * strength);
		stroke(graphics, path, SYMBOL_SIZE * 0.045 * scale, 0xffffff, 1 * strength);
	};
</script>

<!-- the stopped reels sink into shadow so the eye goes to the waiting one -->
<Rectangle width={left} height={props.height} backgroundColor={0x020814} backgroundAlpha={0.42 * build} />
{#if right < BOARD_DIMENSIONS.x * SYMBOL_SIZE}
	<Rectangle x={right} width={BOARD_DIMENSIONS.x * SYMBOL_SIZE - right} height={props.height} backgroundColor={0x020814} backgroundAlpha={0.3 * build} />
{/if}

<!-- the waiting reel: a breathing blue glow, brighter edges -->
<Rectangle x={left} width={SYMBOL_SIZE} height={props.height} backgroundColor={color} backgroundAlpha={0.1 + 0.12 * pulse * (0.5 + 0.5 * build)} />
<Rectangle x={left} width={SYMBOL_SIZE * 0.08} height={props.height} backgroundColor={color} backgroundAlpha={0.35 + 0.3 * pulse} />
<Rectangle x={right - SYMBOL_SIZE * 0.08} width={SYMBOL_SIZE * 0.08} height={props.height} backgroundColor={color} backgroundAlpha={0.35 + 0.3 * pulse} />

<Container>
		<Graphics
			draw={(graphics) => {
				// a new shape only on the bolt clock, not on every frame
				void shape;
				const build = untrack(() => buildNow);
				const kick = SYMBOL_SIZE * (0.12 + 0.1 * build);
				const steps = Math.max(8, BOARD_DIMENSIONS.y * 4);
				// lightning crawls down both edges of the waiting reel
				bolt(graphics, jag(left + SYMBOL_SIZE * 0.04, -SYMBOL_SIZE * 0.05, left + SYMBOL_SIZE * 0.04, props.height + SYMBOL_SIZE * 0.05, steps, kick), 1, 0.8 + 0.2 * build);
				bolt(graphics, jag(right - SYMBOL_SIZE * 0.04, -SYMBOL_SIZE * 0.05, right - SYMBOL_SIZE * 0.04, props.height + SYMBOL_SIZE * 0.05, steps, kick), 1, 0.8 + 0.2 * build);
				// now and then a bolt forks across the reel itself
				if (Math.random() < 0.35 + 0.3 * build) {
					const y0 = Math.random() * props.height;
					bolt(graphics, jag(left, y0, right, y0 + (Math.random() - 0.5) * SYMBOL_SIZE, 6, SYMBOL_SIZE * 0.3), 0.7, 0.9);
				}
				// thin arcs from each bonus symbol already down across to the waiting reel
				for (const cell of bonusCells) {
					if (Math.random() < 0.3) continue;
					const toY = cell.y + (Math.random() - 0.5) * SYMBOL_SIZE * 0.8;
					const dist = Math.abs(left - cell.x);
					bolt(graphics, jag(cell.x + SYMBOL_SIZE * 0.3, cell.y, left + SYMBOL_SIZE * 0.1, toY, Math.max(5, Math.round(dist / (SYMBOL_SIZE * 0.25))), SYMBOL_SIZE * 0.35), 0.75, 0.75 * build + 0.25);
				}
			}}
		/>
</Container>

<!-- a charged ring round each bonus symbol already down -->
<Graphics
	draw={(graphics) => {
		for (const cell of bonusCells) {
			graphics.circle(cell.x, cell.y, SYMBOL_SIZE * 0.5);
			graphics.stroke({ width: SYMBOL_SIZE * 0.06, color, alpha: 0.35 + 0.4 * pulse });
			graphics.circle(cell.x, cell.y, SYMBOL_SIZE * 0.5);
			graphics.stroke({ width: SYMBOL_SIZE * 0.018, color: 0xffffff, alpha: 0.5 + 0.4 * pulse });
		}
	}}
/>
