<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import Symbol from './Symbol.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import { stateGame, type ReelSymbol } from '../game/stateGame.svelte';

	type Props = { reelIndex: number; reelSymbol: ReelSymbol };

	const props: Props = $props();
	const boardContext = getContextBoard();

	const winning = $derived(props.reelSymbol.symbolState === 'win');
	const y = $derived(props.reelSymbol.symbolY());
	const inFrame = $derived(y >= 0 && y <= SYMBOL_SIZE * BOARD_DIMENSIONS.y);
	// The top (unmasked) board shows only winning symbols; the masked board shows the rest.
	const show = $derived(boardContext.animate === winning && inFrame && !props.reelSymbol.rawSymbol.hidden);
	// While a win plays, symbols that are not part of it step back.
	const dim = $derived(stateGame.showingWin && !winning && props.reelSymbol.symbolState !== 'postWinStatic');
</script>

{#if show}
	<Container x={getSymbolX(props.reelIndex)} {y} alpha={dim ? 0.45 : 1}>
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
