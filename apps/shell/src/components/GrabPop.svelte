<script lang="ts">
	// Captain Squawk: what a parrot just grabbed, rising over him ("x2" under it when the grab multiplies).
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Container, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { bookAmountToMoney, formatMoney } from '../shell/format';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { pop: { reel: number; row: number; amount: number; multiplier: number } };
	const props: Props = $props();
	const s = new Tween(0);
	onMount(() => s.set(1, { duration: 360 * stateShellDerived.pace(), easing: backOut }));
</script>

<Container x={getSymbolX(props.pop.reel)} y={(props.pop.row - 0.5) * SYMBOL_SIZE - SYMBOL_SIZE * 0.2 * s.current} scale={s.current}>
	<Text
		anchor={0.5}
		text={formatMoney(bookAmountToMoney(props.pop.amount))}
		style={{
			fontFamily: 'Titan One',
			fontSize: SYMBOL_SIZE * 0.3,
			fill: 0xffe27a,
			stroke: { color: 0x4a1a00, width: 10 },
			dropShadow: { color: 0x000000, alpha: 0.6, blur: 6, distance: 3, angle: Math.PI / 2 },
		}}
	/>
	{#if props.pop.multiplier > 1}
		<Text
			anchor={0.5}
			y={SYMBOL_SIZE * 0.3}
			text={`x${props.pop.multiplier}`}
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.2, fill: 0x7ff0ff, stroke: { color: 0x053a44, width: 7 } }}
		/>
	{/if}
</Container>
