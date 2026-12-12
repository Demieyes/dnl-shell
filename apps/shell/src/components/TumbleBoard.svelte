<script lang="ts">
	// The tumbling board: every symbol is a cell with its own position, size and light.
	import { Container, Sprite, Text, Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, INITIAL_BOARD } from '../game/constants';
	import { stateTumble, tumbleBoard, cellX, MULT_AT, type Cell } from '../game/stateTumble.svelte';
	import { formatMoney, bookAmountToMoney } from '../shell/format';
	import { game } from '../game/gameConfig';
	import BoardContainer from './BoardContainer.svelte';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	if (!stateTumble.cells.length) tumbleBoard.settle(INITIAL_BOARD);

	// low symbols are drawn smaller so the high symbols carry the board
	const sizeOf = (cell: Cell) => SYMBOL_SIZE * (game.board?.symbolScale?.[cell.symbol.name] ?? 1);
	const flameSize = $derived(SYMBOL_SIZE * (0.34 + 0.1 * stateTumble.multPulse) * Math.min(1.5, 1 + Math.log10(Math.max(1, stateTumble.mult)) * 0.22));
</script>

{#snippet cellView(cell: Cell)}
	<Container x={cellX(cell.reel)} y={cell.y} scale={{ x: cell.scaleX, y: cell.scaleY }} rotation={cell.rotation} alpha={cell.alpha}>
		<Sprite key={`symbol.${cell.symbol.name}`} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell)} />
		{#if cell.symbol.multiplier}
			<Text
				anchor={0.5}
				y={SYMBOL_SIZE * 0.2}
				x={-SYMBOL_SIZE * 0.04}
				text={`+${cell.symbol.multiplier}`}
				style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.26, fill: 0xffffff, stroke: { color: 0x1a0a05, width: 7 } }}
			/>
		{/if}
	</Container>
{/snippet}

<BoardContainer>
	<Rectangle isMask width={layout.width} height={layout.height} />
	{#each stateTumble.cells as cell (cell.id)}
		{#if !cell.lit}{@render cellView(cell)}{/if}
	{/each}
</BoardContainer>

<BoardContainer>
	<!-- always mounted, so it sits under the lit symbols that are added after it -->
	<Rectangle width={layout.width} height={layout.height} backgroundColor={0x05030c} backgroundAlpha={0.66 * stateTumble.dim} />
	{#each stateTumble.cells as cell (cell.id)}
		{#if cell.lit}{@render cellView(cell)}{/if}
	{/each}
	{#if stateTumble.amount}
		<Text
			anchor={0.5}
			x={Math.min(layout.width - SYMBOL_SIZE, Math.max(SYMBOL_SIZE, stateTumble.amountAt.x))}
			y={stateTumble.amountAt.y}
			scale={0.6 + 0.4 * stateTumble.amountPop}
			alpha={stateTumble.amountPop}
			text={formatMoney(bookAmountToMoney(stateTumble.amount))}
			style={{
				fontFamily: 'Titan One',
				fontSize: SYMBOL_SIZE * 0.5,
				fill: 0xffd23c,
				stroke: { color: 0x3a1206, width: 11 },
				dropShadow: { color: 0x000000, alpha: 0.6, blur: 6, distance: 4, angle: Math.PI / 2 },
			}}
		/>
	{/if}
	{#each stateTumble.boosts as flying (flying.id)}
		<Text
			anchor={0.5}
			x={flying.x + (MULT_AT.x - flying.x) * flying.t}
			y={flying.y + (MULT_AT.y - flying.y) * flying.t - Math.sin(flying.t * Math.PI) * SYMBOL_SIZE * 0.5}
			scale={1 + 0.5 * Math.sin(flying.t * Math.PI)}
			text={`+${flying.value}`}
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.36, fill: 0xff5ad0, stroke: { color: 0x2a0626, width: 9 } }}
		/>
	{/each}
	<!-- the fire multiplier, above the top right of the board -->
	<Container x={MULT_AT.x} y={MULT_AT.y} alpha={stateTumble.mult > 1 ? 1 : 0.55}>
		<Text
			anchor={0.5}
			text={`x${stateTumble.mult}`}
			style={{
				fontFamily: 'Titan One',
				fontSize: flameSize,
				fill: stateTumble.mult > 1 ? 0xffb81f : 0xd8d2c4,
				stroke: { color: 0x5a1206, width: 10 },
				dropShadow: { color: 0x000000, alpha: 0.6, blur: 6, distance: 4, angle: Math.PI / 2 },
			}}
		/>
	</Container>
</BoardContainer>
