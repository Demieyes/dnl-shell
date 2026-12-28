<script lang="ts">
	// Captain Squawk: what a parrot just grabbed, rising over him (under him on the top row), never across his face ("x2" under it when the grab multiplies).
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Container, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { game, numReels } from '../game/gameConfig';
	import PaintedAmount, { canPaint } from './PaintedAmount.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import { bookAmountToMoney, formatMoney } from '../shell/format';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { pop: { reel: number; row: number; amount: number; multiplier: number } };
	const props: Props = $props();
	const text = $derived(formatMoney(bookAmountToMoney(props.pop.amount)));
	// in the game's win lettering, big, and always whole inside the reels (a long amount over an end reel hung off the board)
	const font = game.winFont ?? 'Titan One';
	const size = $derived(SYMBOL_SIZE * Math.min(0.46, 3.6 / text.length));
	const half = $derived((text.length * size * 0.62) / 2);
	const x = $derived(Math.max(half, Math.min(SYMBOL_SIZE * numReels - half, getSymbolX(props.pop.reel))));
	const s = new Tween(0);
	onMount(() => s.set(1, { duration: 360 * stateShellDerived.pace(), easing: backOut }));
</script>

<Container {x} y={(props.pop.row - 0.5) * SYMBOL_SIZE + SYMBOL_SIZE * (props.pop.row > 1 ? -0.98 : 1.0) * s.current} scale={s.current}>
	{#if canPaint(text)}
	<PaintedAmount {text} x={0} y={0} height={size * 1.45} />
	{:else}
	<Text
		anchor={0.5}
		{text}
		style={{
			fontFamily: font,
			fontSize: size,
			fill: 0xffe27a,
			stroke: { color: 0x4a1a00, width: 14 },
			dropShadow: { color: 0x000000, alpha: 0.6, blur: 6, distance: 3, angle: Math.PI / 2 },
		}}
	/>
	{/if}
	{#if props.pop.multiplier > 1}
		<Text
			anchor={0.5}
			y={size * 0.95}
			text={`x${props.pop.multiplier}`}
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.3, fill: 0x7ff0ff, stroke: { color: 0x053a44, width: 7 } }}
		/>
	{/if}
</Container>
