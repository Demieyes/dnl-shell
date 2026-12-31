<script lang="ts">
	// Two copies of the board are drawn: a masked one for symbols at rest and
	// spinning, and an unmasked one on top for symbols playing a win, so a
	// winning symbol can grow past the reel window.
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';
	import { Circle, Container, Rectangle, Text } from 'pixi-svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Assets, FillGradient } from 'pixi.js';
	import { fileUrl } from '../game/assets';
	import { game, numReels, numRows } from '../game/gameConfig';
	import { formatMoney, bookAmountToMoney } from '../shell/format';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import { getSymbolX } from '../game/utils';
	import { potionFx } from '../game/snowFx';
	import { washFx } from '../game/washFx';
	import BoardContainer from './BoardContainer.svelte';
	import ReelSymbol from './ReelSymbol.svelte';
	import FlyingBat from './FlyingBat.svelte';
	import ZapBolt from './ZapBolt.svelte';
	import HeldCoin from './HeldCoin.svelte';
	import HeldPotion from './HeldPotion.svelte';
	import SpotMark from './SpotMark.svelte';
	import SnowFx from './SnowFx.svelte';
	import WashFx from './WashFx.svelte';
	import PaintedAmount, { canPaint, paintedWidth } from './PaintedAmount.svelte';
	import SauceBlast from './SauceBlast.svelte';
	import { burstBits, preloadBlasts } from '../game/sauceBlast';
	import CoinFlight from './CoinFlight.svelte';
	import GrabPop from './GrabPop.svelte';
	import TeaseStorm from './TeaseStorm.svelte';
	import TeaseFire from './TeaseFire.svelte';
	import TeaseBrew from './TeaseBrew.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
	import { afterTitle } from '../shell/preload';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	// the win numbers: the game's own face in polished gold, a dark bronze edge and a soft drop
	/** the amount punches in */
	const pop = new Tween(1);
	/** game.polish.bigWins: the amount runs up to its total, and is written bigger the more it is */
	const tally = new Tween(1);
	const loud = $derived(game.polish?.bigWins && context.stateGame.winAmount ? stateShellDerived.loudness(context.stateGame.winAmount / 100) : 0);
	const WIN_FONT = game.winFont ?? 'Titan One';
	const winGold = new FillGradient({
		type: 'linear',
		start: { x: 0, y: 0 },
		end: { x: 0, y: 1 },
		textureSpace: 'local',
		colorStops: [
			{ offset: 0, color: 0xfffac8 },
			{ offset: 0.38, color: 0xffd640 },
			{ offset: 0.55, color: 0xec9614 },
			{ offset: 0.75, color: 0xffc43c },
			{ offset: 1, color: 0xaa500a },
		],
	});
	// a canvas text is drawn once its face has loaded, so the first win never shows in a stand-in face
	if (typeof document !== 'undefined') document.fonts?.load(`64px "${WIN_FONT}"`).catch(() => {});

	// board.winBurst: every winner goes off, one reel after the other (Dec 27 2026, from Hot Mess's explosions)
	const burst = game.board?.winBurst;
	if (burst) afterTitle.then(() => preloadBlasts([]));
	const burstAll = (at: { reel: number; row: number }[]) => {
		if (!burst || stateShell.skipping || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		const pace = stateShellDerived.pace();
		for (const { reel, row } of at) {
			const name = context.stateGame.board[reel]?.reelState.symbols[row]?.rawSymbol.name;
			const [bit, color] = burst.symbols[name] ?? [];
			if (bit) setTimeout(() => !stateShell.skipping && burstBits(bit, color!, getSymbolX(reel), (row - 0.5) * SYMBOL_SIZE, SYMBOL_SIZE, pace, burst.ground, at.length > 10 ? 4 : Math.round(7 + 5 * loud), loud), (90 + reel * 85) * pace);
		}
	};

	context.eventEmitter.subscribeOnMount({
		boardStop: () => context.stateGameDerived.enhancedBoard.stop(),
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
		boardWithAnimateSymbols: async ({ symbolPositions, amount }) => {
			context.stateGame.winAmount = amount ?? null;
			context.stateGame.showingWin = true;
			pop.set(0, { duration: 0 });
			pop.set(1, { duration: 520, easing: backOut });
			if (amount && game.polish?.bigWins) {
				stateShellDerived.cheer(stateShellDerived.loudness(amount / 100));
				tally.set(amount >= 200 ? 0.15 : 1, { duration: 0 });
				tally.set(1, { duration: 620 * stateShellDerived.pace() });
			}
			if (game.wash) washFx.win(symbolPositions.map((position) => position.reel));
			burstAll(symbolPositions);
			if (game.board?.winFx === 'straw') for (const { reel, row } of symbolPositions) potionFx.win(getSymbolX(reel), (row - 0.5) * SYMBOL_SIZE, SYMBOL_SIZE, reel * 70);
			await Promise.all(
				symbolPositions.map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = 'win';
					// a symbol whose clip never reports back (skipped, or its cell redrawn) must not hold the board dark for
					// good: it ends with the skip, or after a few seconds whatever happens
					await waitForResolve((resolve) => {
						reelSymbol.oncomplete = resolve;
						setTimeout(resolve, 6000);
					});
					reelSymbol.symbolState = 'postWinStatic';
				}),
			);
			context.stateGame.showingWin = false;
			context.stateGame.winAmount = null;
		},
	});

	// Skipping ends every win on show at once: a bonus skipped mid-win left the board dark with only the winners
	// lit, so it looked half empty after the bonus (Dylan, Vampire Husband, Dec 2026).
	$effect(() => {
		if (!stateShell.skipping) return;
		for (const reel of context.stateGame.board)
			for (const reelSymbol of reel.reelState.symbols) if (reelSymbol.symbolState === 'win') reelSymbol.oncomplete?.();
	});

	// the fire strip of the tease is loaded with the game, not as the tease begins
	const strip = game.tease?.style === 'blaze' && game.tease.fire && fileUrl(game.tease.fire.src);
	if (strip) Assets.load(strip).catch(() => undefined);

	// the reels still turning while the board waits for its last bonus symbol
	const waiting = $derived.by(() => {
		const from = context.stateGame.teaseFrom;
		return from === null ? [] : Array.from({ length: numReels - from }, (_, i) => from + i);
	});

	/** where the bonus symbols already down lie, for the brew tease */
	const landed = $derived(
		context.stateGame.teaseFrom === null || game.tease?.style !== 'brew' ? [] : context.stateGame.board.slice(0, context.stateGame.teaseFrom).flatMap((reel, reelIndex) =>
			reel.reelState.symbols.flatMap((symbol, row) => (row > 0 && row <= numRows && symbol.rawSymbol.scatter ? [{ x: (reelIndex + 0.5) * SYMBOL_SIZE, y: (row - 0.5) * SYMBOL_SIZE }] : [])),
		),
	);


	context.stateGameDerived.enhancedBoard.readyToSpinEffect();
</script>

{#snippet symbols()}
	{#each context.stateGame.board as reel, reelIndex (reelIndex)}
		{#each reel.reelState.symbols as reelSymbol}
			<ReelSymbol {reelIndex} {reelSymbol} />
		{/each}
	{/each}
{/snippet}

{#snippet amount()}
		{#if context.stateGame.showingWin && context.stateGame.winAmount}
			{@const whole = formatMoney(bookAmountToMoney(context.stateGame.winAmount))}
			{@const money = tally.current < 1 ? formatMoney(bookAmountToMoney(Math.round(context.stateGame.winAmount * tally.current))) : whole}
			{#if canPaint(money)}
				{@const tall = SYMBOL_SIZE * (0.92 + 0.75 * loud)}
				<PaintedAmount
					text={money}
					x={layout.width / 2}
					y={layout.height / 2}
					height={tall}
					scale={(game.board?.winFx === 'straw' || game.polish?.bigWins ? 0.35 + 0.65 * pop.current : 1) * Math.min(1, (layout.width * 0.96) / (paintedWidth(whole) * tall))}
				/>
			{:else}
			<Text
				anchor={0.5}
				x={layout.width / 2}
				y={layout.height / 2}
				scale={game.board?.winFx === 'straw' ? 0.35 + 0.65 * pop.current : 1}
				text={money}
				style={{
					fontFamily: WIN_FONT,
					fontSize: SYMBOL_SIZE * 0.68,
					fill: winGold,
					stroke: { color: 0x4a1604, width: 14, join: 'round' },
					dropShadow: { color: 0x000000, alpha: 0.7, blur: 10, distance: 6, angle: Math.PI / 2 },
					letterSpacing: 2,
				}}
			/>
			{/if}
		{/if}
{/snippet}

<BoardContext animate={false}>
	<BoardContainer>
		<Rectangle isMask x={-SYMBOL_SIZE} width={layout.width + SYMBOL_SIZE * 2} height={layout.height} />
		{#if game.tease?.style === 'brew'}<TeaseBrew part="back" reels={waiting} height={layout.height} rows={numRows} bonus={landed} />{/if}
		{@render symbols()}
	</BoardContainer>
</BoardContext>

<!-- Cauldron Queen's bonus: what each spot remembers. A layer of its own, or every new symbol would be drawn over it -->
<Container visible={context.stateGame.spots.length > 0}>
	<BoardContainer>
		{#each context.stateGame.spots as spot (`${spot.reel}:${spot.row}`)}<SpotMark {spot} />{/each}
	</BoardContainer>
</Container>

<!-- game.frameOnTop: the carved frame over the resting and spinning symbols (its bars hide them as they
     pass the edge, like a real reel window), under the winning ones and the effects -->
{#if game.frameOnTop}<BoardFrame part="art" />{/if}

<BoardContext animate={true}>
	<BoardContainer>
		<!-- A win darkens the whole board; the winning symbols are drawn above the dark, lit. -->
		<!-- (always mounted, or it would be added over the splats' layer) -->
		<Rectangle alpha={context.stateGame.showingWin ? 1 : 0} width={layout.width} height={layout.height} backgroundColor={0x05030c} backgroundAlpha={0.72} />
		{#if burst}<SauceBlast splats />{/if}
		{@render symbols()}
		{#if game.wash}<WashFx />{/if}
		{#if !game.polish?.bigWins}{@render amount()}{/if}
		{#if context.stateGame.teaseFrom !== null}
			{@const from = context.stateGame.teaseFrom}
			{#if game.tease?.style === 'storm'}
				<TeaseStorm {from} height={layout.height} color={game.tease.color} />
			{:else if game.tease?.style === 'brew'}
				<TeaseBrew
					part="front"
					reels={waiting}
					height={layout.height}
					rows={numRows}
					bonus={landed}
				/>
			{:else if game.tease?.style === 'blaze'}
				<TeaseFire
					reels={Array.from({ length: numReels - from }, (_, i) => from + i)}
					height={layout.height}
					rows={numRows}
					color={game.tease.color}
					bonus={landed}
				/>
			{:else if game.tease?.style !== 'hay'}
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
		{/if}
		{#if context.stateGame.thunderMult}
			<!-- Goat of Valhalla: the Thunder multiplier, all hammer charges added, on a sign over the frame's bottom bar,
			     where it reads clearly on a phone and covers no symbol -->
			{@const signW = SYMBOL_SIZE * 1.9}
			{@const signH = SYMBOL_SIZE * 0.78}
			<Container x={layout.width / 2} y={layout.height + SYMBOL_SIZE * 0.4}>
				<Rectangle
					x={-signW / 2}
					y={-signH / 2}
					width={signW}
					height={signH}
					borderRadius={signH * 0.3}
					backgroundColor={0x0a1630}
					backgroundAlpha={0.94}
					borderColor={0x6fc4ff}
					borderWidth={7}
				/>
				<Text
					anchor={0.5}
					y={-signH * 0.27}
					text="THUNDER"
					style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.14, fill: 0xbfe6ff, letterSpacing: 3 }}
				/>
				<Text
					anchor={0.5}
					y={signH * 0.1}
					text={`x${context.stateGame.thunderMult}`}
					style={{
						fontFamily: 'Titan One',
						fontSize: SYMBOL_SIZE * 0.46,
						fill: 0x9fdcff,
						stroke: { color: 0x0b2a66, width: 10 },
						dropShadow: { color: 0x2f8cff, alpha: 0.9, blur: 14, distance: 0, angle: 0 },
					}}
				/>
			</Container>
		{/if}
		{#if game.grab && context.stateGame.grab}
			<!-- Captain Squawk: the grab level in the free spins, one slim sign lying on the frame's top beam (on an upright
			     phone, where the logo hangs over that one, on the bottom beam), with a pip for each parrot towards the next level -->
			{@const grab = context.stateGame.grab}
			{@const top = grab.level >= game.grab.levels.length - 1}
			{@const beam = (game.frameArt ? game.frameArt.window[1] / game.frameArt.window[3] : 0.1) * SYMBOL_SIZE * numRows * 0.5}
			{@const low = context.stateLayoutDerived.layoutType() === 'portrait'}
			{@const signW = SYMBOL_SIZE * 3.1}
			{@const signH = SYMBOL_SIZE * 0.5}
			<Container x={layout.width / 2} y={low ? SYMBOL_SIZE * numRows + beam : -beam - SYMBOL_SIZE * 0.03}>
				<Rectangle
					x={-signW / 2}
					y={-signH / 2}
					width={signW}
					height={signH}
					borderRadius={signH * 0.5}
					backgroundColor={0x062a33}
					backgroundAlpha={0.97}
					borderColor={0xf2b53a}
					borderWidth={5}
				/>
				<Text anchor={{ x: 0, y: 0.5 }} x={-signW * 0.445} text="SQUAWK'S GRAB" style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.158, fill: 0xffe7a3, letterSpacing: 1 }} />
				<Text
					anchor={0.5}
					x={signW * 0.115}
					text={`x${game.grab.levels[grab.level]}`}
					style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.39, fill: 0x7ff0ff, stroke: { color: 0x053a44, width: 9 } }}
				/>
				{#each Array(game.grab.perLevel) as _, i}
					<Circle
						x={signW * 0.265 + i * SYMBOL_SIZE * 0.2}
						anchor={0.5}
						diameter={SYMBOL_SIZE * 0.15}
						backgroundColor={top || i < grab.seen ? 0xffc94a : 0x123c46}
						borderColor={0xf2b53a}
						borderWidth={3}
					/>
				{/each}
			</Container>
		{/if}
		{#if game.board?.winFx === 'potion' || game.board?.winFx === 'ink'}<SnowFx />{/if}
		{#each context.stateGame.heldPotions as potion (potion.id)}
			<HeldPotion {potion} />
		{/each}
		{#each context.stateGame.heldCoins.filter((coin) => !coin.hidden) as coin (coin.id)}
			<HeldCoin {coin} />
		{/each}
		{#each context.stateGame.coinFlights as flight (flight.id)}
			<CoinFlight {flight} />
		{/each}
		{#if context.stateGame.grabPop}
			{#key context.stateGame.grabPop.id}
				<GrabPop pop={context.stateGame.grabPop} />
			{/key}
		{/if}
		{#each context.stateGame.flyingBats as bat (bat.id)}
			<FlyingBat {bat} />
		{/each}
		{#each context.stateGame.zapBolts as bolt (bolt.id)}
			<ZapBolt reel={bolt.reel} row={bolt.row} />
		{/each}
	</BoardContainer>
</BoardContext>
{#if burst}<BoardContainer><SauceBlast /></BoardContainer>{/if}
<!-- (its own layer, last: nothing that flies about covers the amount) -->
{#if game.polish?.bigWins}<BoardContainer>{@render amount()}</BoardContainer>{/if}
