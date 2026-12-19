<script lang="ts">
	// One walking wild on its way from one cell to the next (or off the board).
	// It stays on its new cell, over the spinning reel, until the board takes over.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicInOut } from 'svelte/easing';
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { game } from '../game/gameConfig';
	import { stateGame, type FlyingBat } from '../game/stateGame.svelte';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { bat: FlyingBat };
	const props: Props = $props();

	const cellY = (row: number) => (row - 0.5) * SYMBOL_SIZE;
	const progress = new Tween(0);
	onMount(() => {
		progress.set(1, { duration: 480 * stateShellDerived.pace(), easing: cubicInOut });
	});
	// a tap finishes the flight at once
	$effect(() => {
		if (stateShell.hurry && progress.current < 1) progress.set(1, { duration: 60 });
	});

	const p = $derived(progress.current);
	const leaving = $derived(!props.bat.to);
	const fromX = $derived(getSymbolX(props.bat.from.reel));
	const toX = $derived(props.bat.to ? getSymbolX(props.bat.to.reel) : fromX - SYMBOL_SIZE * 1.6);
	const fromY = $derived(cellY(props.bat.from.row));
	const toY = $derived(props.bat.to ? cellY(props.bat.to.row) : fromY - SYMBOL_SIZE * 1.2);
	const lift = $derived(props.bat.still ? 0 : Math.sin(Math.PI * p));
</script>

<!-- A sticky thunder hammer stands on its own plate, so the reel spinning under it does not show through -->
{#if stateGame.thunderMult && props.bat.to}
	<Rectangle
		x={toX}
		y={toY}
		anchor={0.5}
		width={SYMBOL_SIZE * 0.94}
		height={SYMBOL_SIZE * 0.94}
		borderRadius={SYMBOL_SIZE * 0.16}
		backgroundColor={0x0e1830}
		backgroundAlpha={props.bat.still ? 1 : Math.min(1, p * 2)}
		borderColor={0x6fc4ff}
		borderWidth={4}
		borderAlpha={0.55 * (props.bat.still ? 1 : Math.min(1, p * 2))}
	/>
{/if}

<Container
	x={fromX + (toX - fromX) * p}
	y={fromY + (toY - fromY) * p - lift * SYMBOL_SIZE * 0.22}
	scale={1 + 0.2 * lift}
	rotation={props.bat.still ? 0 : Math.sin(p * Math.PI * 4) * 0.1 * (1 - p)}
	alpha={leaving ? 1 - p * p : 1}
>
	<!-- the same size as the wilds on the board (game.symbolScale) -->
	<Sprite key="symbol.W" anchor={0.5} width={SYMBOL_SIZE * (game.symbolScale ?? 1)} height={SYMBOL_SIZE * (game.symbolScale ?? 1)} />
	{#if props.bat.multiplier > 1}
		<Text
			anchor={0.5}
			y={SYMBOL_SIZE * 0.26}
			text={`x${p > 0.5 || props.bat.steady ? props.bat.multiplier : props.bat.multiplier - (leaving ? 0 : 1)}`}
			style={{
				fontFamily: 'Cinzel',
				fontWeight: '900',
				// a charging hammer (the Thunder games) carries its number big enough to read on a phone
				fontSize: SYMBOL_SIZE * (stateGame.thunderMult ? 0.42 : 0.3),
				fill: 0xfff3c4,
				stroke: { color: 0x1a0a05, width: stateGame.thunderMult ? 9 : 6 },
			}}
		/>
	{/if}
</Container>
