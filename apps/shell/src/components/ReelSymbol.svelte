<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import Symbol from './Symbol.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = { reelIndex: number; reelSymbol: ReelSymbol };

	const props: Props = $props();
	const boardContext = getContextBoard();

	const winning = $derived(props.reelSymbol.symbolState === 'win');
	const y = $derived(props.reelSymbol.symbolY());
	const inFrame = $derived(y >= 0 && y <= SYMBOL_SIZE * BOARD_DIMENSIONS.y);
	// The top (unmasked) board shows only winning symbols; the masked board shows the rest.
	const show = $derived(boardContext.animate === winning && inFrame && !props.reelSymbol.rawSymbol.hidden);

</script>

{#if show}
	<Container x={getSymbolX(props.reelIndex)} {y}>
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
