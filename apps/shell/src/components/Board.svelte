<script lang="ts">
	// Two copies of the board are drawn: a masked one for symbols at rest and
	// spinning, and an unmasked one on top for symbols playing a win, so a
	// winning symbol can grow past the reel window.
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';
	import { Rectangle, Text } from 'pixi-svelte';
	import { formatMoney, bookAmountToMoney } from '../shell/format';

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
		boardWithAnimateSymbols: async ({ symbolPositions, amount }) => {
			context.stateGame.winAmount = amount ?? null;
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
			context.stateGame.winAmount = null;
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
		<!-- A win darkens the whole board; the winning symbols are drawn above the dark, lit. -->
		{#if context.stateGame.showingWin}
			<Rectangle width={layout.width} height={layout.height} backgroundColor={0x05030c} backgroundAlpha={0.72} />
		{/if}
		{@render symbols()}
		{#if context.stateGame.showingWin && context.stateGame.winAmount}
			<Text
				anchor={0.5}
				x={layout.width / 2}
				y={layout.height / 2}
				text={formatMoney(bookAmountToMoney(context.stateGame.winAmount))}
				style={{
					fontFamily: 'Titan One',
					fontSize: SYMBOL_SIZE * 0.62,
					fill: 0xffb81f,
					stroke: { color: 0x7a1206, width: 12 },
					dropShadow: { color: 0x000000, alpha: 0.6, blur: 8, distance: 5, angle: Math.PI / 2 },
				}}
			/>
		{/if}
		{#if context.stateGame.teaseFrom !== null}
			{@const from = context.stateGame.teaseFrom}
			<!-- as in Vampire Bride: a rose glow over the one reel that is about to stop -->
			<Rectangle
				x={from * SYMBOL_SIZE}
				width={SYMBOL_SIZE}
				height={layout.height}
				backgroundColor={0xff4f9a}
				backgroundAlpha={0.24}
			/>
			<Rectangle x={from * SYMBOL_SIZE + 4} width={6} height={layout.height} backgroundColor={0xffb3d4} backgroundAlpha={0.9} />
			<Rectangle x={(from + 1) * SYMBOL_SIZE - 10} width={6} height={layout.height} backgroundColor={0xffb3d4} backgroundAlpha={0.9} />
		{/if}
		{#if context.stateGame.thunderMult}
			<!-- Goat of Valhalla: the Thunder multiplier, all hammer charges added, over the top of the board -->
			<Text
				anchor={0.5}
				x={layout.width * 0.2}
				y={-SYMBOL_SIZE * 0.3}
				text={`x${context.stateGame.thunderMult}`}
				style={{
					fontFamily: 'Titan One',
					fontSize: SYMBOL_SIZE * 0.5,
					fill: 0x9fdcff,
					stroke: { color: 0x0b2a66, width: 10 },
					dropShadow: { color: 0x2f8cff, alpha: 0.9, blur: 14, distance: 0, angle: 0 },
				}}
			/>
		{/if}
		{#each context.stateGame.flyingBats as bat (bat.id)}
			<FlyingBat {bat} />
		{/each}
	</BoardContainer>
</BoardContext>
