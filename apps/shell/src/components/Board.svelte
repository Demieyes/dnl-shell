<script lang="ts">
	// Two copies of the board are drawn: a masked one for symbols at rest and
	// spinning, and an unmasked one on top for symbols playing a win, so a
	// winning symbol can grow past the reel window.
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';
	import { Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import ReelSymbol from './ReelSymbol.svelte';
	import FlyingBat from './FlyingBat.svelte';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());

	context.eventEmitter.subscribeOnMount({
		boardStop: () => context.stateGameDerived.enhancedBoard.stop(),
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
		boardWithAnimateSymbols: async ({ symbolPositions }) => {
			context.stateGame.showingWin = true;
			await Promise.all(
				symbolPositions.map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = 'win';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
					reelSymbol.symbolState = 'postWinStatic';
				}),
			);
			context.stateGame.showingWin = false;
		},
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();
</script>

{#snippet symbols()}
	{#each context.stateGame.board as reel, reelIndex (reelIndex)}
		{#each reel.reelState.symbols as reelSymbol}
			<ReelSymbol {reelIndex} {reelSymbol} />
		{/each}
	{/each}
{/snippet}

<BoardContext animate={false}>
	<BoardContainer>
		<Rectangle isMask x={-SYMBOL_SIZE} width={layout.width + SYMBOL_SIZE * 2} height={layout.height} />
		{@render symbols()}
	</BoardContainer>
</BoardContext>

<BoardContext animate={true}>
	<BoardContainer>
		{@render symbols()}
		{#each context.stateGame.flyingBats as bat (bat.id)}
			<FlyingBat {bat} />
		{/each}
	</BoardContainer>
</BoardContext>
