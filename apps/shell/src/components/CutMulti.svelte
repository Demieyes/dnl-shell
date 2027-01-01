<script lang="ts">
	// Ribbit Ronin's Golden Cut: what its multipliers come to, in the painted numbers in the middle of the board. It jumps as each one
	// multiplies it, and stands a moment at the full total before the spin pays.
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Text } from 'pixi-svelte';

	import { game } from '../game/gameConfig';
	import { SYMBOL_SIZE } from '../game/constants';
	import { stateShellDerived } from '../shell/stateShell.svelte';
	import PaintedAmount, { canPaint } from './PaintedAmount.svelte';

	const { total, last, x, y }: { total: number; last: boolean; x: number; y: number } = $props();
	const pop = new Tween(0);
	const text = $derived(`x${total.toLocaleString('en-US')}`);
	$effect(() => {
		void total;
		pop.set(0.55, { duration: 0 });
		pop.set(1, { duration: 300 * stateShellDerived.pace(), easing: backOut });
	});
	// the bigger the total, the bigger it stands
	const tall = $derived(SYMBOL_SIZE * ((last ? 1.15 : 0.95) + Math.min(0.55, Math.log10(total) * 0.22)));
</script>

{#if canPaint(text)}
	<PaintedAmount {text} {x} {y} height={tall} scale={pop.current} />
{:else}
	<Text anchor={0.5} {x} {y} {text} scale={pop.current} style={{ fontFamily: game.winFont ?? 'Titan One', fontSize: tall * 0.75, fill: 0xffc43c, stroke: { color: 0x4a1604, width: 14, join: 'round' } }} />
{/if}
