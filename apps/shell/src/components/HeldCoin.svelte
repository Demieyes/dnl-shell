<script lang="ts">
	// Captain Squawk: a gold coin held on its cell through the free spins. It stands on its own plate
	// over the spinning reel; a new one drops in with a bounce.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { coinLabel, COIN_TEXT } from '../game/coins';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { coin: { reel: number; row: number; prize: number; isNew: boolean } };
	const props: Props = $props();

	const appear = new Tween(props.coin.isNew ? 0 : 1);
	onMount(() => {
		if (props.coin.isNew) appear.set(1, { duration: 420 * stateShellDerived.pace(), easing: backOut });
	});
	const x = $derived(getSymbolX(props.coin.reel));
	const y = $derived((props.coin.row - 0.5) * SYMBOL_SIZE);
</script>

<Rectangle
	{x}
	{y}
	anchor={0.5}
	width={SYMBOL_SIZE * 0.94}
	height={SYMBOL_SIZE * 0.94}
	borderRadius={SYMBOL_SIZE * 0.16}
	backgroundColor={0x2a1606}
	backgroundAlpha={Math.min(1, appear.current * 2) * 0.92}
	borderColor={0xf2b53a}
	borderWidth={4}
	borderAlpha={0.6 * Math.min(1, appear.current)}
/>
<Container {x} y={y - (1 - Math.min(1, appear.current)) * SYMBOL_SIZE * 0.5} scale={appear.current}>
	<Sprite key="symbol.C" anchor={0.5} width={SYMBOL_SIZE} height={SYMBOL_SIZE} />
	<Text anchor={0.5} y={SYMBOL_SIZE * 0.3} text={coinLabel(props.coin.prize)} style={COIN_TEXT(SYMBOL_SIZE)} />
</Container>
