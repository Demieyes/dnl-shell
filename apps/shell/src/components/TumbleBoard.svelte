<script lang="ts">
	// The tumbling board: every symbol is a cell with its own position, size and light.
	import { Container, Sprite, BaseSprite, Text, Rectangle, AnimatedSprite, Circle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, INITIAL_BOARD } from '../game/constants';
	import { stateTumble, tumbleBoard, cellX, MULT_AT, type Cell } from '../game/stateTumble.svelte';
	// the canvas only letters in a face the page has already loaded, so fetch the game's win face up front
	// (otherwise the first totals come out in a plain fallback serif)
	let winFaceReady = $state(!game.winFont);
	if (game.winFont && typeof document !== 'undefined') document.fonts.load(`700 64px "${game.winFont}"`).finally(() => (winFaceReady = true));
	import { formatMoney, bookAmountToMoney } from '../shell/format';
	import { game, numRows } from '../game/gameConfig';
	import BoardContainer from './BoardContainer.svelte';
	import TeaseFrost from './TeaseFrost.svelte';
	import TeaseFire from './TeaseFire.svelte';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
	import * as l2d from '../l2d';
	import type { SkeletonData, ExportedSet } from '../l2d';
	import { L2DProvider, L2DTrack, L2DEvents, L2DBone, loadSet, pickTier } from '../l2d';
	import { Assets, Texture, Rectangle as PixiRect } from 'pixi.js';
	import { hasAsset, fileUrl } from '../game/assets';
	import { liveFrames, liveMs, liveScale, preloadLiveSymbols } from '../game/liveSymbols';
	import { idleClock, idlePose } from '../game/idle.svelte';
	import { reactPose } from '../game/react';
	import SnowFx from './SnowFx.svelte';
	import { boardMarks } from '../game/stateTumble.svelte';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	if (!stateTumble.cells.length) tumbleBoard.settle(INITIAL_BOARD);

	// low symbols are drawn smaller so the high symbols carry the board
	const sizeOf = (cell: Cell) => SYMBOL_SIZE * (game.board?.symbolScale?.[cell.symbol.name] ?? 1);
	// Animated symbols (LLM2D): loaded once; until then, and if they fail, the still pictures are drawn.
	let skeletons = $state<Record<string, SkeletonData> | null>(null);
	const setName = typeof location !== 'undefined' && location.search.includes('nol2d') ? undefined : game.board?.l2d;
	const set = setName ? ((l2d as unknown as Record<string, ExportedSet>)[setName] ?? null) : null;
	if (set)
		loadSet(set, { tier: pickTier(set, SYMBOL_SIZE) })
			.then((data) => {
				skeletons = data as Record<string, SkeletonData>;
				stateTumble.animated = true;
			})
			.catch((error) => console.error('animated symbols failed, using pictures', error));
	// game.board.l2dSkip: symbols whose rig is retired (new art without a rig yet) draw as pictures / live clips
	const skipRig = new Set(game.board?.l2dSkip ?? []);
	const skeletonOf = (cell: Cell) => (skipRig.has(cell.symbol.name) ? undefined : skeletons?.[cell.symbol.name.toLowerCase()]);
	// symbol clips keep their own speed in every turbo; only a press (hurry) fast-forwards them
	const speed = $derived(stateShell.hurry ? 1 / stateShellDerived.pace() : 1);
	// upright screens have the logo over the frame's top bar, so there the plaque sits on the bottom bar
	const upright = $derived(['portrait', 'tablet'].includes(context.stateLayoutDerived.layoutType()));
	const multAt = $derived(upright ? { x: MULT_AT.x, y: SYMBOL_SIZE * (numRows + 0.62) } : MULT_AT);
	// where the sign is drawn now, for the snow a flying multiplier trails on its way there
	$effect(() => {
		boardMarks.multAt = multAt;
	});
	// on an upright phone the whole board is drawn small: the multiplier sign and the can numbers are drawn bigger to stay readable
	const phoneUp = $derived(upright ? 1.3 : 1);
	// board.tiles: a plate drawn behind each symbol (symbol name -> image), so the board reads as a grid of tiles and
	// the high symbols can sit on a richer plate than the low ones (Goat's symbols carry their tiles in the art)
	const tileSpec = game.board?.tiles;
	let tileTex = $state<Record<string, Texture>>({});
	if (tileSpec)
		for (const src of new Set(Object.values(tileSpec))) {
			const url = fileUrl(src);
			if (url) Assets.load<Texture>(url).then((t) => (tileTex = { ...tileTex, [src]: t })).catch(() => {});
		}
	const tileLit = game.board?.tileLit;
	if (tileLit) {
		const url = fileUrl(tileLit);
		if (url) Assets.load<Texture>(url).then((t) => (tileTex = { ...tileTex, [tileLit]: t })).catch(() => {});
	}
	const tileOf = (cell: Cell) => {
		const src = tileSpec?.[cell.symbol.name] ? (cell.lit && tileLit && tileTex[tileLit] ? tileLit : tileSpec[cell.symbol.name]) : undefined;
		return src ? tileTex[src] : undefined;
	};
	// the bonus symbol's fire, played smoothly over its own (board.scatterFire: a strip from tools/fx/flames.py)
	const scatterFire = game.board?.scatterFire;
	let fireFrames = $state<Texture[] | null>(null);
	const fireSrc = scatterFire ? fileUrl(scatterFire.src) : undefined;
	if (scatterFire && fireSrc)
		Assets.load<Texture>(fireSrc)
			.then((sheet) => {
				const [fw, fh] = scatterFire.size;
				const cols = scatterFire.cols ?? scatterFire.frames;
				fireFrames = Array.from({ length: scatterFire.frames }, (_, i) => new Texture({ source: sheet.source, frame: new PixiRect((i % cols) * fw, Math.floor(i / cols) * fh, fw, fh) }));
			})
			.catch(() => (fireFrames = null));

	// the sign's art (frame.plaque) when the game has one: the number sits in its window, in the win amounts'
	// lettering (gold on a red edge and a dark outer edge), drawn as two layers of text
	const plaqueArt = hasAsset('frame.plaque');

	// Living symbols (game.liveSymbols, made by tools/make-live-symbols.py) on a board without animated skeletons:
	// a symbol plays its own clip as it wins, as a bonus symbol triggers, and as a bomb or can goes off.
	let liveReady = $state(false);
	if (game.liveSymbols) preloadLiveSymbols().then(() => (liveReady = true));
	const LIVE_CLIPS = ['win', 'trigger', 'boost', 'glance'];

	// game.polish.livingBoard: between spins the board never sits still. Every couple of seconds one or two symbols
	// play their own clip (a 'glance'), never two neighbours at once, never the same one twice running, and only while
	// nothing else is happening (Engine reviewer, Dec 2026: "games feel dead except the mascot").
	$effect(() => {
		// symbols with a rig (game.board.l2d) play their own win move; the rest need a live clip (game.liveSymbols)
		if (!game.polish?.livingBoard || (!game.liveSymbols && !set)) return;
		// never the bonus symbol: its move would read as a bonus about to start
		const canGlance = (cell: Cell) => cell.symbol.name !== game.bonus.triggerSymbol && (Boolean(skeletonOf(cell)) || Boolean(liveFrames(cell.symbol.name)));
		const glanceMs = (cell: Cell) => (skeletonOf(cell) ? 2000 : liveMs(cell.symbol.name) || 1800);
		let last = -1;
		let timer: ReturnType<typeof setTimeout>;
		const quiet = () =>
			(liveReady || Boolean(skeletons)) && stateShell.screen === 'game' && !stateShell.canStop && !stateShell.overlay && !stateShell.skipping && !document.hidden;
		const tick = () => {
			timer = setTimeout(tick, 1700 + Math.random() * 1500);
			if (!quiet() || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
			const resting = stateTumble.cells.filter((cell) => (cell.clip === 'idle' || cell.clip === 'land' || cell.clip === 'static') && !cell.lit && cell.id !== last && canGlance(cell));
			const picks: Cell[] = [];
			for (const cell of resting.sort(() => Math.random() - 0.5)) {
				if (picks.length >= (Math.random() < 0.35 ? 2 : 1)) break;
				if (picks.some((other) => Math.abs(other.reel - cell.reel) <= 1 && Math.abs(other.row - cell.row) <= 1)) continue;
				picks.push(cell);
			}
			for (const cell of picks) {
				last = cell.id;
				const before = cell.clip;
				cell.clip = 'glance';
				setTimeout(() => {
					if (cell.clip === 'glance') cell.clip = before;
				}, glanceMs(cell) + 60);
			}
		};
		timer = setTimeout(tick, 2500);
		return () => clearTimeout(timer);
	});
	/** a win is over in well under a second on a tumbling board, so its clip plays faster to finish before the burst */
	const liveSpeed = (cell: Cell, frames: number) => {
		const ms = cell.clip === 'win' ? 900 : liveMs(cell.symbol.name) || 1800;
		return frames / ((ms / 1000) * 60) / (stateShell.hurry ? stateShellDerived.pace() : 1);
	};

</script>

{#snippet tileView(cell: Cell)}
	<!-- board.tiles: the cell's plate, in its own layer under the symbols (it moves, scales and fades with its symbol) -->
	{@const tile = tileOf(cell)}
	{#if tile}
		<Container x={cellX(cell.reel)} y={cell.y} scale={{ x: cell.scaleX, y: cell.scaleY }} rotation={cell.rotation} alpha={cell.alpha}>
			<BaseSprite texture={tile} anchor={0.5} width={SYMBOL_SIZE * (game.board?.tileSize ?? 0.96)} height={SYMBOL_SIZE * (game.board?.tileSize ?? 0.96)} />
		</Container>
	{/if}
{/snippet}

{#snippet cellView(cell: Cell)}
	<!-- at rest each symbol makes its own small movement (game.idle), out of step with its neighbours, as on Goat's reels -->
	<!-- a winner without a clip or a rig of its own makes its own move (game.react) -->
	{@const move = reactPose(cell.wonAt && cell.clip === 'win' && !skeletonOf(cell) && !liveFrames(cell.symbol.name) ? game.react?.[cell.symbol.name] : undefined, (idleClock.now - (cell.wonAt ?? 0)) / 0.6)}
	{@const pose = idlePose(!cell.lit && (cell.clip === 'idle' || cell.clip === 'land') ? game.idle?.[cell.symbol.name] : undefined, idleClock.now + cell.id * 1.37)}
	<Container
		x={cellX(cell.reel) + move.x * SYMBOL_SIZE}
		y={cell.y + (pose.y + move.y) * SYMBOL_SIZE}
		scale={{ x: cell.scaleX * pose.scaleX * move.scaleX, y: cell.scaleY * pose.scaleY * move.scaleY }}
		rotation={cell.rotation + pose.rotation + move.rotation}
		alpha={cell.alpha}
	>
		{@const data = skeletonOf(cell)}
		{#if data}
			{@const fit = game.board?.l2dFit?.[cell.symbol.name] ?? [1, 0.5, 0.5]}
			<L2DProvider {data} width={sizeOf(cell) * fit[0]} anchor={{ x: fit[1], y: fit[2] }} timeScale={speed}>
				<!-- a 'glance' on a rigged symbol is its win move, played between spins (polish.livingBoard) -->
				<L2DTrack animationName={cell.clip === 'glance' ? 'win' : cell.clip} loop={cell.clip === 'idle'} />
				<L2DEvents
					oncomplete={() => {
						if (cell.clip === 'land') cell.clip = 'idle';
					}}
				/>
				{#if fireFrames && scatterFire?.bone && cell.symbol.name === game.bonus.triggerSymbol}
					{@const b = scatterFire.bone}
					<!-- on the skeleton's flames bone: it swells, lifts and flickers with the symbol's own fire -->
					<L2DBone boneName={b.name}>
						<AnimatedSprite
							textures={fireFrames}
							animationSpeed={(scatterFire.fps ?? 15) / 60}
							loop
							play
							anchor={{ x: 0.5, y: 1 }}
							x={b.at[0]}
							y={-b.at[1]}
							width={b.w}
							height={(b.w * scatterFire.size[1]) / scatterFire.size[0]}
						/>
					</L2DBone>
				{/if}
			</L2DProvider>
		{:else}
			{@const frames = liveReady && LIVE_CLIPS.includes(cell.clip) ? liveFrames(cell.symbol.name) : undefined}
			{#if frames}
				{#key cell.clip}
					<AnimatedSprite textures={frames} anchor={0.5} width={sizeOf(cell) * liveScale()} height={sizeOf(cell) * liveScale()} animationSpeed={liveSpeed(cell, frames.length)} loop={false} play />
				{/key}
			{:else}
				<Sprite key={`symbol.${cell.symbol.name}`} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell)} />
			{/if}
		{/if}
		{#if fireFrames && scatterFire && !(scatterFire.bone && data) && cell.symbol.name === game.bonus.triggerSymbol}
			{@const size = sizeOf(cell)}
			<AnimatedSprite
				textures={fireFrames}
				animationSpeed={(scatterFire.fps ?? 15) / 60}
				loop
				play
				anchor={{ x: 0.5, y: 1 }}
				x={(scatterFire.at[0] - 0.5) * size}
				y={(scatterFire.at[1] - 0.5) * size}
				width={scatterFire.w * size}
				height={(scatterFire.w * size * scatterFire.size[1]) / scatterFire.size[0]}
			/>
		{/if}
		{#if cell.symbol.multiplier}
			<Text
				anchor={0.5}
				y={SYMBOL_SIZE * 0.2}
				x={-SYMBOL_SIZE * 0.04}
				text={game.board?.bombs ? `x${cell.symbol.multiplier}` : `+${cell.symbol.multiplier}`}
				style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.26 * phoneUp, fill: 0xffffff, stroke: { color: 0x1a0a05, width: 7 } }}
			/>
		{/if}
	</Container>
{/snippet}

<BoardContainer>
	<Rectangle isMask width={layout.width} height={layout.height} />
	{#if tileSpec}
		<Container>
			{#each stateTumble.cells as cell (cell.id)}
				{#if !cell.lit}{@render tileView(cell)}{/if}
			{/each}
		</Container>
	{/if}
	{#each stateTumble.cells as cell (cell.id)}
		{#if !cell.lit}{@render cellView(cell)}{/if}
	{/each}
</BoardContainer>

<BoardContainer>
<Container x={stateTumble.shake * Math.sin(performance.now() / 18)} y={stateTumble.shake * 0.5 * Math.cos(performance.now() / 23)}>
	<!-- always mounted, so it sits under the lit symbols that are added after it -->
	<Rectangle width={layout.width} height={layout.height} backgroundColor={0x05030c} backgroundAlpha={0.66 * stateTumble.dim} />
	<!-- game.tease.style 'frost' / 'blaze': the slow tease freezes (TeaseFrost) or sets fire to (TeaseFire) the waiting columns -->
	{#if stateTumble.frost?.length}
		{@const Tease = game.tease?.style === 'blaze' ? TeaseFire : TeaseFrost}
		<Tease
			reels={stateTumble.frost}
			height={layout.height}
			color={game.tease?.color}
			bonus={stateTumble.cells
				.filter((cell) => cell.clip !== 'static' && (cell.symbol.name === game.bonus.triggerSymbol || cell.symbol.name === game.board?.bombs?.superSymbol))
				.map((cell) => ({ x: cellX(cell.reel), y: cell.y }))}
		/>
	{/if}
	<!-- in their own layer, so the snow below always draws over the lit symbols whenever they light up -->
	<Container>
		{#if tileSpec}
			<Container>
				{#each stateTumble.cells as cell (cell.id)}
					{#if cell.lit}{@render tileView(cell)}{/if}
				{/each}
			</Container>
		{/if}
		{#each stateTumble.cells as cell (cell.id)}
			{#if cell.lit}{@render cellView(cell)}{/if}
		{/each}
	</Container>
	<!-- board.winFx: frost, cracks, lumps of snow, glitter, splats and ribbons, from one pool of sprites -->
	{#if game.board?.winFx === 'snow'}<SnowFx />{/if}
	{#if stateTumble.amount}
		<Text
			anchor={0.5}
			x={Math.min(layout.width - SYMBOL_SIZE * 1.4, Math.max(SYMBOL_SIZE * 1.4, stateTumble.amountAt.x))}
			y={stateTumble.amountAt.y}
			scale={0.6 + 0.4 * stateTumble.amountPop}
			alpha={stateTumble.amountPop}
			text={formatMoney(bookAmountToMoney(stateTumble.amount))}
			style={game.winFont && winFaceReady ? {
				// the game's own win face, lettered like the Total Win card (PaintedNumber), so the total after a multiplier matches it
				fontFamily: game.winFont,
				fontSize: SYMBOL_SIZE * 1.0 * phoneUp,
				fontWeight: '700',
				fill: 0xffcf3a,
				stroke: { color: 0x7a1206, width: 16, join: 'round' },
				letterSpacing: 2,
				dropShadow: { color: 0x000000, alpha: 0.65, blur: 8, distance: 5, angle: Math.PI / 2 },
			} : {
				fontFamily: 'Titan One',
				fontSize: SYMBOL_SIZE * 0.78 * phoneUp,
				fill: 0xffd23c,
				stroke: { color: 0x3a1206, width: 15 },
				dropShadow: { color: 0x000000, alpha: 0.6, blur: 6, distance: 4, angle: Math.PI / 2 },
			}}
		/>
	{/if}
	{#each stateTumble.boosts as flying (flying.id)}
		{@const from = flying.fromSign ? multAt : flying}
		{@const to = flying.to ?? multAt}
		<Text
			anchor={0.5}
			x={from.x + (to.x - from.x) * flying.t}
			y={from.y + (to.y - from.y) * flying.t - Math.sin(flying.t * Math.PI) * SYMBOL_SIZE * 0.5}
			scale={1 + 0.5 * Math.sin(flying.t * Math.PI)}
			text={flying.text ?? `+${flying.value}`}
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.46 * phoneUp, fill: 0xff5ad0, stroke: { color: 0x2a0626, width: 9 } }}
		/>
	{/each}
	<!-- the fire multiplier: a sign on the frame's top bar (on the bottom bar when upright); it jumps on every rise -->
	{@const hot = stateTumble.mult > 1}
	{@const multText = game.board?.bombs && stateTumble.mult < 1 ? '—' : `x${stateTumble.mult}`}
	{#if !stateTumble.plaque}
	{:else if plaqueArt}
		{@const signW = SYMBOL_SIZE * 2.25}
		{@const signH = signW / 2}
		{@const numberY = signH * 0.12}
		<Container x={multAt.x} y={multAt.y} scale={phoneUp * (1 + 0.22 * stateTumble.multPulse)}>
			<Sprite key="frame.plaque" anchor={0.5} width={signW} height={signH} />
			<Text
				anchor={0.5}
				y={numberY}
				text={multText}
				style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.5, fill: 0x3a0a04, stroke: { color: 0x3a0a04, width: 16, join: 'round' } }}
			/>
			<Text
				anchor={0.5}
				y={numberY}
				text={multText}
				style={{
					fontFamily: 'Titan One',
					fontSize: SYMBOL_SIZE * 0.5,
					fill: 0xffc21f,
					stroke: { color: 0xc4200a, width: 7, join: 'round' },
					dropShadow: hot ? { color: 0xff5a00, alpha: 0.8, blur: 12, distance: 0, angle: 0 } : undefined,
				}}
			/>
		</Container>
	{:else}
	{@const plaqueW = SYMBOL_SIZE * 2.3}
	{@const plaqueH = SYMBOL_SIZE * 0.86}
	<Container x={multAt.x} y={multAt.y} scale={phoneUp * (1 + 0.22 * stateTumble.multPulse)}>
		<Rectangle
			x={-plaqueW / 2}
			y={-plaqueH / 2}
			width={plaqueW}
			height={plaqueH}
			borderRadius={plaqueH * 0.32}
			backgroundColor={0x1c0c08}
			backgroundAlpha={0.92}
			borderColor={hot ? 0xff8a1e : 0x6b5a4a}
			borderWidth={8}
		/>
		<Text
			anchor={0.5}
			y={-plaqueH * 0.27}
			text={game.board?.bombs?.label ?? (game.board?.bombs ? 'TOTAL MULTI' : 'FIRE MULTI')}
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.15, fill: hot ? 0xffd27a : 0xb8ab9c, letterSpacing: 3 }}
		/>
		<Text
			anchor={0.5}
			y={plaqueH * 0.12}
			text={multText}
			style={{
				fontFamily: 'Titan One',
				fontSize: SYMBOL_SIZE * 0.46,
				fill: hot ? 0xffb81f : 0xe8e0d4,
				stroke: { color: 0x5a1206, width: 10 },
				dropShadow: hot ? { color: 0xff5a00, alpha: 0.85, blur: 14, distance: 0, angle: 0 } : { color: 0x000000, alpha: 0.5, blur: 4, distance: 3, angle: Math.PI / 2 },
			}}
		/>
	</Container>
	{/if}
</Container>
</BoardContainer>
