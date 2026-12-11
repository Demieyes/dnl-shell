<script lang="ts">
	// A symbol is one painting, optionally split into up to three layers
	// (base, mid, front). A win swells the layers by different amounts, which
	// gives the painting depth without frame-by-frame animation.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut, sineInOut } from 'svelte/easing';
	import { Container, Sprite, Text, Rectangle } from 'pixi-svelte';

	import { hasAsset } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { state: SymbolState; rawSymbol: RawSymbol; oncomplete?: () => void };

	const props: Props = $props();

	const key = $derived(`symbol.${props.rawSymbol.name}`);
	const pop = new Tween(0);
	const glowColor = Number.parseInt(game.palette.secondary.replace('#', ''), 16);

	const playWin = async () => {
		const pace = stateShellDerived.pace();
		await pop.set(1, { duration: 220 * pace, easing: cubicOut });
		await pop.set(0.35, { duration: 200 * pace, easing: sineInOut });
		await pop.set(1, { duration: 200 * pace, easing: sineInOut });
		await pop.set(0, { duration: 240 * pace, easing: sineInOut });
		props.oncomplete?.();
	};

	// Wilds and bonus symbols announce themselves with a short bump when they land.
	const bump = new Tween(0);
	const playLand = async () => {
		if (props.rawSymbol.wild || props.rawSymbol.scatter) {
			const pace = stateShellDerived.pace();
			await bump.set(1, { duration: 110 * pace, easing: cubicOut });
			await bump.set(0, { duration: 190 * pace, easing: sineInOut });
		}
		props.oncomplete?.();
	};

	let mounted = false;
	onMount(() => {
		mounted = true;
		if (props.state === 'win') playWin();
		else if (props.state === 'land') playLand();
	});

	$effect(() => {
		const state = props.state;
		if (!mounted) return;
		if (state === 'land') playLand();
	});
</script>

{#if pop.current > 0}
	<Rectangle
		anchor={0.5}
		width={SYMBOL_SIZE * 0.96}
		height={SYMBOL_SIZE * 0.96}
		borderRadius={14}
		backgroundColor={glowColor}
		backgroundAlpha={0.28 * pop.current}
		borderColor={glowColor}
		borderWidth={4}
		borderAlpha={pop.current}
	/>
{/if}

<Container scale={1 + 0.14 * pop.current + 0.16 * bump.current}>
	<Sprite {key} anchor={0.5} width={SYMBOL_SIZE} height={SYMBOL_SIZE} />
	{#if hasAsset(`${key}.mid`)}
		<Sprite
			key={`${key}.mid`}
			anchor={0.5}
			width={SYMBOL_SIZE * (1 + 0.05 * pop.current)}
			height={SYMBOL_SIZE * (1 + 0.05 * pop.current)}
		/>
	{/if}
	{#if hasAsset(`${key}.front`)}
		<Sprite
			key={`${key}.front`}
			anchor={0.5}
			width={SYMBOL_SIZE * (1 + 0.11 * pop.current)}
			height={SYMBOL_SIZE * (1 + 0.11 * pop.current)}
		/>
	{/if}
	{#if props.rawSymbol.multiplier && props.rawSymbol.multiplier > 1}
		<Text
			anchor={0.5}
			y={SYMBOL_SIZE * 0.26}
			text={`x${props.rawSymbol.multiplier}`}
			style={{
				fontFamily: 'Cinzel',
				fontWeight: '900',
				fontSize: SYMBOL_SIZE * 0.3,
				fill: 0xfff3c4,
				stroke: { color: 0x1a0a05, width: 6 },
			}}
		/>
	{/if}
</Container>
