<script lang="ts">
	// Cauldron Queen: a potion kept on its cell. While the reels spin (a Brewing or Pouring spin) it is drawn
	// here, standing still over its spinning reel; once the reels land, the reel's own potion takes over.
	import { Container } from 'pixi-svelte';

	import Symbol from './Symbol.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { game } from '../game/gameConfig';

	type Props = { potion: { reel: number; row: number; multiplier: number } };
	const props: Props = $props();
	const x = $derived(getSymbolX(props.potion.reel));
	// rows count the padding row above the board, as the reels' symbols do
	const y = $derived((props.potion.row - 0.5) * SYMBOL_SIZE);
</script>

<Container {x} {y} scale={game.symbolScale ?? 1}>
	<Symbol state="static" rawSymbol={{ name: 'W', wild: true, multiplier: props.potion.multiplier }} />
</Container>
