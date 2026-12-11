<script lang="ts">
	// A symbol is one painting, optionally split into up to three layers
	// (base, mid, front). A win swells the layers by different amounts, which
	// gives the painting depth without frame-by-frame animation.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut, sineInOut } from 'svelte/easing';
	import { Container, Sprite, Text, Rectangle } from 'pixi-svelte';

	import { hasAsset } from '../game/assets';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { stateShellDerived } from '../shell/stateShell.svelte';
	import { game } from '../game/gameConfig';
	import { idleClock, idlePose } from '../game/idle.svelte';

	type Props = { state: SymbolState; rawSymbol: RawSymbol; oncomplete?: () => void };

	const props: Props = $props();

	const key = $derived(`symbol.${props.rawSymbol.name}`);
	const pop = new Tween(0);

	// At rest the symbol makes its own small movement, out of step with its neighbours.
	const offset = Math.random() * 20;
	const resting = $derived(props.state === 'static' || props.state === 'postWinStatic');
	const pose = $derived(idlePose(resting ? game.idle?.[props.rawSymbol.name] : undefined, idleClock.now + offset));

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
	const swell = $derived(1 + 0.14 * pop.current + 0.16 * bump.current);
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

<!-- A soft halo behind a winning symbol, in place of a box around it. -->
{#if pop.current > 0}
	{#each [1.3, 1.2, 1.1, 1.0, 0.9, 0.8, 0.7] as size}
		<Rectangle
			anchor={0.5}
			width={SYMBOL_SIZE * size}
			height={SYMBOL_SIZE * size}
			borderRadius={SYMBOL_SIZE}
			backgroundColor={0xfff0c8}
			backgroundAlpha={0.045 * Math.min(1, pop.current * 2)}
		/>
	{/each}
{/if}

<Container
	scale={{ x: swell * pose.scaleX, y: swell * pose.scaleY }}
	rotation={pose.rotation}
	y={pose.y * SYMBOL_SIZE}
>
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
