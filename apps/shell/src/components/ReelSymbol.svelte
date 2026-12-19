<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import Symbol from './Symbol.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import type { ReelSymbol } from '../game/stateGame.svelte';
	import { game } from '../game/gameConfig';
	import { stateGame } from '../game/stateGame.svelte';

	type Props = { reelIndex: number; reelSymbol: ReelSymbol };

	const props: Props = $props();
	const boardContext = getContextBoard();

	const winning = $derived(props.reelSymbol.symbolState === 'win');
	const y = $derived(props.reelSymbol.symbolY());
	const inFrame = $derived(y >= 0 && y <= SYMBOL_SIZE * BOARD_DIMENSIONS.y);
	// The top (unmasked) board shows only winning symbols; the masked board shows the rest.
	// A cell is hidden only while a flying bat (or zombie, hammer) stands in for it. Once none is up, it shows again:
	// skipping a bonus mid-flight left those cells empty on the board after it (Dylan, Vampire Husband, Dec 2026).
	const hidden = $derived(Boolean(props.reelSymbol.rawSymbol.hidden) && (stateGame.flyingBats?.length ?? 0) > 0);
	const show = $derived(boardContext.animate === winning && inFrame && !hidden);

</script>

{#if show}
	<!-- game.symbolScale: every symbol a little smaller than its cell, so the frame's corners never cover one -->
	<Container x={getSymbolX(props.reelIndex)} {y} scale={game.symbolScale ?? 1}>
		<Symbol
			state={props.reelSymbol.symbolState}
			rawSymbol={props.reelSymbol.rawSymbol}
			oncomplete={() => {
				if (props.reelSymbol.symbolState === 'win') props.reelSymbol.oncomplete();
				if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
			}}
		/>
	</Container>
{/if}
