<script lang="ts" module>
	export const ZAP_REACH_MS = 240;
</script>

<script lang="ts">
	// The goat's lightning: a jagged bolt from above the board down to one cell, a white flash where it
	// lands, gone again in a moment. Drawn fresh for every strike, so no two bolts look the same.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';
	import { Container, Graphics, Circle } from 'pixi-svelte';

	import { SYMBOL_SIZE } from '../game/constants';
	import { getSymbolX } from '../game/utils';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { reel: number; row: number };
	/** how long the bolt takes to reach its cell; exported so the thunder handler lands the hammer on it */
	const props: Props = $props();

	const x = getSymbolX(props.reel);
	const y = (props.row - 0.5) * SYMBOL_SIZE;
	const top = -SYMBOL_SIZE * 1.4;
	// the bolt's path: steps down with a random sideways kick, narrowing to the cell
	const steps = 9;
	const points = Array.from({ length: steps + 1 }, (_, index) => {
		const t = index / steps;
		const kick = index === 0 || index === steps ? 0 : (Math.random() - 0.5) * SYMBOL_SIZE * 0.55 * (1 - t * 0.6);
		return { x: (Math.random() - 0.5) * SYMBOL_SIZE * 0.4 * (1 - t) + kick, y: top + (y - top) * t };
	});
	const fork = points.slice(3, 6).map((point, index) => ({ x: point.x + (index + 1) * SYMBOL_SIZE * 0.18, y: point.y + index * SYMBOL_SIZE * 0.2 }));

	// the bolt grows down from the sky first (ZAP_REACH_MS), and only then flashes where it lands:
	// the hammer and its number appear on that flash (the thunder handler waits for it)
	const reach = new Tween(0);
	const life = new Tween(0);
	onMount(() => {
		reach.set(1, { duration: ZAP_REACH_MS * stateShellDerived.pace() });
		setTimeout(() => life.set(1, { duration: 560 * stateShellDerived.pace(), easing: cubicOut }), ZAP_REACH_MS * stateShellDerived.pace());
	});
	const fade = $derived(life.current === 0 ? 1 : life.current < 0.15 ? 1 : 1 - (life.current - 0.15) / 0.85);
	// the part of the path drawn so far
	const shown = $derived.by(() => {
		const end = reach.current * steps;
		const whole = Math.floor(end);
		const path = points.slice(0, whole + 1);
		if (whole < steps) {
			const a = points[whole];
			const b = points[whole + 1];
			const f = end - whole;
			path.push({ x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f });
		}
		return path;
	});

	const stroke = (graphics: import('pixi.js').Graphics, path: { x: number; y: number }[], width: number, color: number, alpha: number) => {
		graphics.moveTo(path[0].x, path[0].y);
		for (const point of path.slice(1)) graphics.lineTo(point.x, point.y);
		graphics.stroke({ width, color, alpha, cap: 'round', join: 'round' });
	};
</script>

<Container {x} alpha={Math.max(0, fade)}>
	<Graphics
		draw={(graphics) => {
			if (shown.length < 2) return;
			stroke(graphics, shown, SYMBOL_SIZE * 0.42, 0x2f7dff, 0.18);
			stroke(graphics, shown, SYMBOL_SIZE * 0.24, 0x4f9dff, 0.45);
			stroke(graphics, shown, SYMBOL_SIZE * 0.12, 0xa8ddff, 0.95);
			stroke(graphics, shown, SYMBOL_SIZE * 0.05, 0xffffff, 1);
			if (reach.current >= 1) {
				stroke(graphics, [points[3], ...fork], SYMBOL_SIZE * 0.09, 0x6fb6ff, 0.6);
				stroke(graphics, [points[3], ...fork], SYMBOL_SIZE * 0.035, 0xffffff, 0.95);
			}
		}}
	/>
	{#if life.current > 0}
		<Circle {y} anchor={0.5} diameter={SYMBOL_SIZE * (0.6 + 1.3 * life.current)} backgroundColor={0x5aa8ff} backgroundAlpha={0.35 * Math.max(0, fade)} />
		<Circle {y} anchor={0.5} diameter={SYMBOL_SIZE * (0.35 + 0.8 * life.current)} backgroundColor={0xffffff} backgroundAlpha={0.75 * Math.max(0, fade)} />
	{/if}
</Container>
