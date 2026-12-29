<script lang="ts">
	// Cauldron Queen's bonus: a spot a wild has stood on keeps its multiplier, and the next wild that lands there adds to it.
	// A glowing rim marks the spot and a round badge in its corner says what it holds; both jump as it grows. The mark stands
	// still while the reels run under it, and steps back while a wild stands on it (the wild shows the number itself).
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Circle, Container, Rectangle, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE, WILD_BADGE } from '../game/constants';
	import { stateGame } from '../game/stateGame.svelte';

	const { spot }: { spot: { reel: number; row: number; multiplier: number } } = $props();
	const S = SYMBOL_SIZE;
	const under = $derived(stateGame.board[spot.reel]?.reelState);
	const covered = $derived(under?.motion === 'stopped' && under.symbols[spot.row]?.rawSymbol.name === 'W');
	const pop = new Tween(0);
	let shown = 0;
	$effect(() => {
		if (spot.multiplier === shown) return;
		shown = spot.multiplier;
		pop.set(0, { duration: 0 });
		pop.set(1, { duration: 420, easing: backOut });
	});
	// the more it holds, the hotter it looks
	const color = $derived(spot.multiplier >= 6 ? 0xff5fb8 : spot.multiplier >= 4 ? 0xffc83c : 0x8bf04a);
	const size = S * 0.93;
</script>

{#if !covered}
	<Container x={getSymbolX(spot.reel)} y={(spot.row - 0.5) * S}>
		<Rectangle x={-size / 2} y={-size / 2} width={size} height={size} borderRadius={S * 0.16} backgroundColor={color} backgroundAlpha={spot.multiplier > 1 ? 0.12 : 0.05} />
		<Rectangle x={-size / 2} y={-size / 2} width={size} height={size} borderRadius={S * 0.16} backgroundAlpha={0} borderColor={color} borderWidth={spot.multiplier > 1 ? 7 : 4} alpha={spot.multiplier > 1 ? 1 : 0.4} />
		{#if spot.multiplier > 1}
			<Container x={S * 0.3} y={-S * 0.3} scale={0.4 + 0.6 * pop.current}>
				<Circle anchor={0.5} diameter={S * WILD_BADGE} backgroundColor={0x250a33} borderColor={color} borderWidth={4.5} />
				<Text anchor={0.5} text={`x${spot.multiplier}`} style={{ fontFamily: 'Titan One', fontSize: S * WILD_BADGE * (spot.multiplier > 9 ? 0.45 : 0.56), fill: color }} />
			</Container>
		{/if}
	</Container>
{/if}
