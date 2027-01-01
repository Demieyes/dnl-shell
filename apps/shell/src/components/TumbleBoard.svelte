<script lang="ts">
	// The tumbling board: every symbol is a cell with its own position, size and light.
	import { Container, Sprite, BaseSprite, Text, Rectangle, AnimatedSprite, Circle, Graphics } from 'pixi-svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, INITIAL_BOARD } from '../game/constants';
	import { stateTumble, tumbleBoard, cellX, MULT_AT, type Cell } from '../game/stateTumble.svelte';
	// the canvas only letters in a face the page has already loaded, so fetch the game's win face up front
	// (otherwise the first totals come out in a plain fallback serif)
	let winFaceReady = $state(!game.winFont);
	if (game.winFont && typeof document !== 'undefined') document.fonts.load(`700 64px "${game.winFont}"`).finally(() => (winFaceReady = true));
	import { formatMoney, bookAmountToMoney } from '../shell/format';
	import { game, numRows, symbols } from '../game/gameConfig';
	import BoardContainer from './BoardContainer.svelte';
	import TeaseFrost from './TeaseFrost.svelte';
	import TeaseFire from './TeaseFire.svelte';
	import TeaseAura from './TeaseAura.svelte';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
	import * as l2d from '../l2d';
	import type { SkeletonData, ExportedSet } from '../l2d';
	import { L2DProvider, L2DTrack, L2DEvents, L2DBone, loadSet, pickTier } from '../l2d';
	import { Assets, Texture, Rectangle as PixiRect } from 'pixi.js';
	import { hasAsset, fileUrl } from '../game/assets';
	import { liveAnchor, liveFrames, liveMs, liveScale, preloadLiveSymbols } from '../game/liveSymbols';
	import { idleClock, idlePose, softer } from '../game/idle.svelte';
	import { landPose, LAND_MS } from '../game/land';
	import { reactPose } from '../game/react';
	import { preloadLights, lightsOf, snapPose, flashAt, shineAt, drawBehind, lightRays, lightAt } from '../game/popFx';
	import { afterTitle } from '../shell/preload';
	import SnowFx from './SnowFx.svelte';
	import SauceBlast from './SauceBlast.svelte';
	import PaintedAmount, { canPaint, paintedWidth } from './PaintedAmount.svelte';
	import { preloadBlasts } from '../game/sauceBlast';
	import { boardMarks } from '../game/stateTumble.svelte';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	if (!stateTumble.cells.length) tumbleBoard.settle(INITIAL_BOARD);

	// low symbols are drawn smaller so the high symbols carry the board
	const sizeOf = (cell: Cell) => SYMBOL_SIZE * (cell.span ?? 1) * (game.board?.symbolScale?.[cell.symbol.name] ?? 1);
	// Animated symbols (LLM2D): loaded once; until then, and if they fail, the still pictures are drawn.
	let skeletons = $state<Record<string, SkeletonData> | null>(null);
	const setName = typeof location !== 'undefined' && location.search.includes('nol2d') ? undefined : game.board?.l2d;
	const set = setName ? ((l2d as unknown as Record<string, ExportedSet>)[setName] ?? null) : null;
	if (set)
		loadSet(set, { tier: pickTier(set, SYMBOL_SIZE) })
			.then((data) => {
				skeletons = data as Record<string, SkeletonData>;
				// board.l2dRest: the shell keeps its own squash, jump and win timing, so the rig is not 'animated' in that sense
				stateTumble.animated = !game.board?.l2dRest;
			})
			.catch((error) => console.error('animated symbols failed, using pictures', error));
	// game.board.l2dSkip: symbols whose rig is retired (new art without a rig yet) draw as pictures / live clips
	const skipRig = new Set(game.board?.l2dSkip ?? []);
	// game.board.l2dRest (Hot Mess, 30 Dec 2026; docs/STUDIO-RULES.md rule 21): the layered rig is the symbol at rest, as it
	// lands and in a small win (its loose parts turn on their joints, its eyes blink). The game's drawn sheet still takes over
	// for a big win, a trigger, a boost and a glance, and the blurred picture while the reel rolls.
	const restOnly = Boolean(game.board?.l2dRest);
	const SHEET_CLIPS = ['win', 'trigger', 'boost', 'glance'];
	const rigFor = (cell: Cell, clip = cell.clip) => {
		const name = cell.symbol.name;
		if (skipRig.has(name)) return undefined;
		const data = skeletons?.[name.toLowerCase()];
		if (!data || !restOnly) return data;
		if (clip === 'roll' && blurTex[name]) return undefined;
		if (SHEET_CLIPS.includes(clip) && liveReady && liveFrames(name)) return undefined;
		return data;
	};
	const skeletonOf = (cell: Cell) => rigFor(cell);
	/** the rig's clip for the cell's state; a state the rig has no clip for holds its still pose */
	const rigClip = (cell: Cell, data: SkeletonData) => {
		const want = cell.clip === 'glance' ? 'win' : cell.clip;
		return !restOnly || data.animations.some((a) => a.name === want) ? want : 'static';
	};
	/** at rest every symbol keeps its own time (0.7 to 1.3 of the clip's), so a board never blinks as one (board.l2dRest):
	 *  with the reels landing one after the other, a first blink falls anywhere in about a second and a half */
	const ownPace = (cell: Cell) => (restOnly && cell.clip === 'idle' ? 0.7 + ((cell.id * 7919) % 13) * 0.05 : 1);
	// symbol clips keep their own speed in every turbo; only a press (hurry) fast-forwards them
	const speed = $derived(stateShell.hurry ? 1 / stateShellDerived.pace() : 1);
	// upright screens have the logo over the frame's top bar, so there the plaque sits on the bottom bar
	const upright = $derived(['portrait', 'tablet'].includes(context.stateLayoutDerived.layoutType()));
	const multAt = $derived(upright ? { x: MULT_AT.x + SYMBOL_SIZE * (game.board?.signShift ?? 0), y: SYMBOL_SIZE * (numRows + 0.62) } : MULT_AT);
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
	// board.roll: each symbol smeared by its speed (symbols/blur/<ID>.webp), drawn while its column turns
	let blurTex = $state.raw<Record<string, Texture>>({});
	if (game.board?.roll)
		for (const { name } of symbols) {
			const url = fileUrl(`symbols/blur/${name}.webp`);
			if (url) Assets.load<Texture>(url).then((t) => (blurTex = { ...blurTex, [name]: t })).catch(() => {});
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
	// board.calmWin.acts: a small win plays the symbol's filmed act too, over the same light (without it a game whose wins are all
	// 'calm' never shows its films: God of Dice failed review with "Poor animations" that way, 31 Dec 2026)
	const acts = Boolean(game.board?.calmWin?.acts);
	const LIVE_CLIPS = ['win', 'trigger', 'boost', 'glance', ...(acts ? ['calm'] : [])];
	const filmed = (cell: Cell) => acts && liveReady && cell.clip === 'calm' && Boolean(liveFrames(cell.symbol.name));
	/** the act has its own squash and jump: the shell only lifts it a little */
	const actPose = (t: number) => { const k = 1 + 0.1 * Math.min(1, Math.max(0, t) / 0.14); return { x: 0, y: 0, rotation: 0, scaleX: k, scaleY: k }; };
	// which symbol draws over which, in games whose clips reach out of their cell (anchorY). Fire standing over a symbol
	// never hides the one above it: lower rows go behind. Something that climbs out of its symbol (clip.front: the ghost, a
	// blast) is over every neighbour, winning or not, lower rows in front.
	const roomy = Object.values(game.liveSymbols?.clips ?? {}).some((clip) => clip.anchorY);
	// films for the intro cards show no amounts of money (tools/film-game.mjs with NO_MONEY=1); never in a build
	const noMoney = import.meta.env.DEV && '__noMoney' in window;
	/** seconds since a winner's jump began; a bigger win's comes round again (board.calmWin.strong) */
	const sinceWin = (cell: Cell) => {
		const t = idleClock.now - (cell.wonAt ?? 0);
		const strong = game.board?.calmWin?.strong;
		return stateTumble.strong && strong && t > 0 ? t % strong.beat : t;
	};
	const depth = (cell: Cell) => {
		if (!roomy) return 0;
		const front = game.liveSymbols?.clips[cell.symbol.name]?.front && LIVE_CLIPS.includes(cell.clip);
		return front ? 100 + cell.row : cell.lit ? 50 - cell.row : cell.clip === 'glance' ? 1 : 0;
	};
	if (game.liveSymbols) preloadLiveSymbols().then(() => (liveReady = true));

	// game.polish.livingBoard: between spins the board never sits still. Every couple of seconds one or two symbols
	// play their own clip (a 'glance'), never two neighbours at once, never the same one twice running, and only while
	// nothing else is happening (Engine reviewer, Dec 2026: "games feel dead except the mascot").
	$effect(() => {
		// symbols with a rig (game.board.l2d) play their own win move; the rest need a live clip (game.liveSymbols)
		if (!game.polish?.livingBoard || (!game.liveSymbols && !set)) return;
		// never the bonus symbol: its move would read as a bonus about to start
		const canGlance = (cell: Cell) => cell.symbol.name !== game.bonus.triggerSymbol && game.liveSymbols?.clips[cell.symbol.name]?.glance !== false && (Boolean(rigFor(cell, 'glance')) || Boolean(liveFrames(cell.symbol.name)));
		const glanceMs = (cell: Cell) => (rigFor(cell, 'glance') ? 2000 : liveMs(cell.symbol.name) || 1800);
		let last = -1;
		let timer: ReturnType<typeof setTimeout>;
		const quiet = () =>
			(liveReady || Boolean(skeletons)) && stateShell.screen === 'game' && !stateShell.canStop && !stateShell.overlay && !stateShell.skipping && !document.hidden;
		const tick = () => {
			timer = setTimeout(tick, 1700 + Math.random() * 1500);
			if (!quiet() || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
			// (never while a win is on the board: it would pull the eye off it)
			if (stateTumble.dim > 0) return;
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
	/** Gear Jammer: a steel chain from the Big Rig to each load, link by link; it shortens as the number rides home */
	const drawChains = (g: PixiGraphics, h: NonNullable<typeof stateTumble.hitch>) => {
		for (const link of h.links) {
			if (link.ride >= 1) continue;
			const [ex, ey] = link.ride > 0 ? [link.x + (link.rx - link.x) * link.ride, link.y + (link.ry - link.y) * link.ride] : [link.rx + (link.x - link.rx) * link.reach, link.ry + (link.y - link.ry) * link.reach];
			const [dx, dy] = [ex - link.rx, ey - link.ry];
			const far = Math.hypot(dx, dy);
			const [ux, uy] = [dx / (far || 1), dy / (far || 1)];
			for (let i = 0, at = SYMBOL_SIZE * 0.2; at < far; i += 1, at += 21) {
				const sag = Math.sin((at / far) * Math.PI) * 14 * (1 - link.reach * 0.5);
				const [x, y, l, w] = [link.rx + ux * at, link.ry + uy * at + sag, 15, i % 2 ? 8 : 3.5];
				const ring = [x - ux * l - uy * w * 0.5, y - uy * l + ux * w * 0.5, x - ux * l * 0.4 - uy * w, y - uy * l * 0.4 + ux * w, x + ux * l * 0.4 - uy * w, y + uy * l * 0.4 + ux * w, x + ux * l - uy * w * 0.5, y + uy * l + ux * w * 0.5, x + ux * l + uy * w * 0.5, y + uy * l - ux * w * 0.5, x + ux * l * 0.4 + uy * w, y + uy * l * 0.4 - ux * w, x - ux * l * 0.4 + uy * w, y - uy * l * 0.4 - ux * w, x - ux * l + uy * w * 0.5, y - uy * l - ux * w * 0.5];
				g.poly(ring).stroke({ width: 12, color: 0x1a1016 });
				g.poly(ring).stroke({ width: 5.5, color: i % 2 ? 0xe8edf6 : 0xb4bdce });
			}
		}
	};
	// board.calmWin: the snap win's flash and shine are made from the symbols' own pictures, behind the title screen
	let lightsReady = $state(false);
	const blasts = game.board?.calmWin?.blast ?? game.board?.winBlast?.symbols;
	if (blasts) afterTitle.then(() => preloadBlasts(Object.keys(blasts)));
	if (game.board?.calmWin || game.board?.shadows) afterTitle.then(() => preloadLights(symbols.map((each) => each.name))).then(() => (lightsReady = true));
	/** what comes out from behind the winners of a small win (game/popFx.ts); it goes as they pop */
	const drawSnap = (g: import('pixi.js').Graphics) => {
		g.clear();
		if (!stateTumble.calm) return;
		const out = stateTumble.puffs ? Math.max(0, 1 - stateTumble.puffs.t * 2.2) : 1;
		for (const cell of stateTumble.cells)
			if (cell.clip === 'calm' && cell.lit && cell.wonAt) drawBehind(g, cellX(cell.reel), cell.y, game.board?.calmWin?.pop?.[cell.symbol.name] ?? 0xffffff, sinceWin(cell), cell.id % 6, SYMBOL_SIZE * (stateTumble.strong ? 1.25 : 1), out);
	};
	/** board.calmWin: each winner goes in a ring and a few drops of its own colour, kept inside its cell */
	const drawPuffs = (g: import('pixi.js').Graphics, puffs: typeof stateTumble.puffs) => {
		g.clear();
		if (!puffs) return;
		const k = Math.max(0, (puffs.t - 0.18) / 0.82);
		if (k <= 0) return;
		const out = 1 - (1 - k) ** 2.2;
		const fade = k < 0.5 ? 1 : 1 - ((k - 0.5) / 0.5) ** 1.5;
		for (const { x, y, color, seed } of puffs.at) {
			g.circle(x, y, SYMBOL_SIZE * (0.3 + 0.17 * out)).stroke({ width: SYMBOL_SIZE * 0.07 * (1 - k * 0.8), color, alpha: 0.7 * fade });
			for (let i = 0; i < 8; i += 1) {
				const angle = ((i + (seed % 5) * 0.2) / 8) * Math.PI * 2;
				const far = SYMBOL_SIZE * (0.26 + (0.2 + 0.06 * ((seed + i * 3) % 3)) * out);
				const size = SYMBOL_SIZE * (0.045 + 0.016 * ((seed + i) % 3)) * (1 - 0.5 * k);
				const [bx, by] = [x + Math.cos(angle) * far, y + Math.sin(angle) * far];
				g.circle(bx, by, size + 4).fill({ color: 0x1a0a05, alpha: fade });
				g.circle(bx, by, size).fill({ color: i % 4 ? color : 0xffffff, alpha: fade });
			}
		}
	};
	/** a win is over in well under a second on a tumbling board, so its clip plays faster to finish before the burst */
	const liveSpeed = (cell: Cell, frames: number) => {
		const quiet = game.board?.calmWin;
		const ms = cell.clip === 'calm' && quiet ? 180 + (stateTumble.strong ? (quiet.strong?.hold ?? quiet.hold) : quiet.hold) : cell.clip === 'win' ? 380 + (game.board?.winHold ?? 520) : liveMs(cell.symbol.name) || 1800;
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

{#snippet shadowView(cell: Cell)}
	<!-- board.shadows: it lies on the board, so it stays put and spreads a little as its symbol jumps -->
	{@const lit = lightsReady ? lightsOf(cell.symbol.name) : undefined}
	{#if lit && !cell.ghost && cell.clip !== 'roll'}
		{@const w = sizeOf(cell) * 1.25}
		<BaseSprite texture={lit.shadow} anchor={0.5} x={cellX(cell.reel) + SYMBOL_SIZE * 0.025} y={cell.y + SYMBOL_SIZE * 0.055} width={w * cell.scaleX} height={w * cell.scaleY} alpha={0.62 * cell.alpha} />
	{/if}
{/snippet}

{#snippet cellView(cell: Cell)}
	<!-- at rest each symbol makes its own small movement (game.idle), out of step with its neighbours, as on Goat's reels -->
	<!-- a winner without a clip or a rig of its own makes its own move (game.react) -->
	{@const move = filmed(cell) ? actPose(sinceWin(cell)) : cell.clip === 'calm' && cell.wonAt ? snapPose(sinceWin(cell), cell.id % 2 ? 1 : -1) : reactPose(cell.wonAt && ((cell.clip === 'win' && !skeletonOf(cell) && !liveFrames(cell.symbol.name))) ? game.react?.[cell.symbol.name] : undefined, (idleClock.now - (cell.wonAt ?? 0)) / 0.6)}
	{@const calmPose = softer(idlePose(!cell.lit && (cell.clip === 'idle' || cell.clip === 'land') ? game.idle?.[cell.symbol.name] : undefined, idleClock.now + cell.id * 1.37), game.idleGain)}
	<!-- game.landing: how this one arrives, weight first and then something only it would do -->
	{@const thud = landPose(cell.landAt ? game.landing?.[cell.symbol.name] : undefined, ((idleClock.now - (cell.landAt ?? 0)) * 1000) / LAND_MS)}
	{@const pose = { x: (calmPose.x ?? 0) + thud.x, y: calmPose.y + thud.y, rotation: calmPose.rotation + thud.rotation, scaleX: calmPose.scaleX * thud.scaleX, scaleY: calmPose.scaleY * thud.scaleY }}
	<Container
		x={cellX(cell.reel) + (cell.dx ?? 0) + ((cell.span ?? 1) - 1) * SYMBOL_SIZE * 0.5 + (pose.x + move.x) * SYMBOL_SIZE}
		y={cell.y + ((cell.span ?? 1) - 1) * SYMBOL_SIZE * 0.5 + (pose.y + move.y) * SYMBOL_SIZE}
		scale={{ x: cell.scaleX * pose.scaleX * move.scaleX, y: cell.scaleY * pose.scaleY * move.scaleY }}
		rotation={cell.rotation + pose.rotation + move.rotation}
		alpha={cell.ghost ? 0 : cell.alpha}
		zIndex={depth(cell)}
	>
		{@const data = skeletonOf(cell)}
		{#if data}
			{@const fit = game.board?.l2dFit?.[cell.symbol.name] ?? [1, 0.5, 0.5]}
			<L2DProvider {data} width={sizeOf(cell) * fit[0]} anchor={{ x: fit[1], y: fit[2] }} timeScale={speed}>
				<!-- a 'glance' on a rigged symbol is its win move, played between spins (polish.livingBoard) -->
				<L2DTrack animationName={rigClip(cell, data)} loop={cell.clip === 'idle'} timeScale={ownPace(cell)} />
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
					<AnimatedSprite textures={frames} anchor={liveAnchor(cell.symbol.name)} width={sizeOf(cell) * liveScale(cell.symbol.name)} height={sizeOf(cell) * liveScale(cell.symbol.name)} animationSpeed={liveSpeed(cell, frames.length)} loop={false} play />
				{/key}
			{:else if cell.clip === 'roll' && blurTex[cell.symbol.name]}
				<BaseSprite texture={blurTex[cell.symbol.name]} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell) * 1.25} />
			{:else}
				<Sprite key={`symbol.${cell.symbol.name}`} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell)} />
				{#if cell.clip === 'calm' && cell.wonAt}
					{@const lit = lightsOf(cell.symbol.name)}
					{@const since = sinceWin(cell)}
					{#if lit && flashAt(since) > 0}
						<BaseSprite texture={lit.white} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell)} alpha={flashAt(since) * (idleClock.now - cell.wonAt > since + 0.1 ? 0.45 : 1)} />
					{:else if lit && shineAt(since) >= 0}
						<BaseSprite texture={lit.shine[shineAt(since)]} anchor={0.5} width={sizeOf(cell)} height={sizeOf(cell)} />
					{/if}
				{/if}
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
		{#if game.board?.hitch}
			{#if cell.symbol.multiplier && !cell.ghost && cell.clip !== 'roll'}
				{@const span = cell.span ?? 1}
				{@const label = `x${cell.symbol.multiplier}`}
				<Text
					anchor={0.5}
					y={SYMBOL_SIZE * 0.25 * span}
					text={label}
					style={{ fontFamily: game.winFont ?? 'Titan One', fontSize: SYMBOL_SIZE * span * (label.length > 4 ? 0.27 : label.length > 3 ? 0.33 : 0.39), fontWeight: '700', fill: cell.symbol.name === 'R' ? 0xffffff : 0xffe27a, stroke: { color: cell.symbol.name === 'R' ? 0x0a1a66 : 0x3a1206, width: 13 * span ** 0.6, join: 'round' } }}
				/>
			{/if}
		{:else if cell.symbol.multiplier && !(roomy && game.board?.bombs && cell.lit && cell.clip === 'boost')}
			<!-- (as it goes off its value is drawn over the blasts instead, further down) -->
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
	{#if blasts}<SauceBlast splats />{/if}
	{#if game.board?.shadows}
		<Container>
			{#each stateTumble.cells as cell (cell.id)}
				{#if !cell.lit}{@render shadowView(cell)}{/if}
			{/each}
		</Container>
	{/if}
	<!-- in their own layer: cells that come in later must still draw under the Big Rig -->
	<Container sortableChildren={roomy}>
		{#each stateTumble.cells as cell (cell.id)}
			{#if !cell.lit && cell.symbol.name !== 'R'}{@render cellView(cell)}{/if}
		{/each}
	</Container>
	<!-- (Gear Jammer) the Big Rig drives over its neighbours -->
	{#if game.board?.hitch}
		<Container>
			{#each stateTumble.cells as cell (cell.id)}
				{#if !cell.lit && !cell.ghost && cell.symbol.name === 'R'}{@render cellView(cell)}{/if}
			{/each}
		</Container>
	{/if}
</BoardContainer>

<BoardContainer>
<Container x={stateTumble.shake * Math.sin(performance.now() / 18)} y={stateTumble.shake * 0.5 * Math.cos(performance.now() / 23)}>
	<!-- always mounted, so it sits under the lit symbols that are added after it -->
	<Rectangle width={layout.width} height={layout.height} backgroundColor={0x05030c} backgroundAlpha={0.66 * stateTumble.dim} />
	<!-- game.tease.style 'frost' / 'blaze': the slow tease freezes (TeaseFrost) or sets fire to (TeaseFire) the waiting columns -->
	{#if stateTumble.frost && (stateTumble.frost.length || game.tease?.style === 'aura')}
		{@const Tease = game.tease?.style === 'aura' ? TeaseAura : game.tease?.style === 'blaze' ? TeaseFire : TeaseFrost}
		<Tease
			reels={stateTumble.frost}
			height={layout.height}
			color={game.tease?.color}
			bonus={stateTumble.cells
				.filter((cell) => cell.clip !== 'static' && (cell.symbol.name === game.bonus.triggerSymbol || cell.symbol.name === game.board?.bombs?.superSymbol))
				.map((cell) => ({ x: cellX(cell.reel), y: cell.y }))}
		/>
	{/if}
	<!-- the winners' plates, under the light that comes out from behind the winners -->
	{#if tileSpec}
		<Container>
			{#each stateTumble.cells as cell (cell.id)}
				{#if cell.lit}{@render tileView(cell)}{/if}
			{/each}
		</Container>
	{/if}
	<!-- always mounted, so the puffs come out from behind the symbols they belong to -->
	{#if game.board?.calmWin}
		<Container>
		{#if stateTumble.calm}
			{#each stateTumble.cells as cell (cell.id)}
				{#if cell.clip === 'calm' && cell.lit && cell.wonAt}
					{@const open = lightAt(idleClock.now - cell.wonAt)}
					<BaseSprite texture={lightRays()} anchor={0.5} x={cellX(cell.reel)} y={cell.y} width={SYMBOL_SIZE * (stateTumble.strong ? 1.75 : 1.3) * open} height={SYMBOL_SIZE * (stateTumble.strong ? 1.75 : 1.3) * open} rotation={(idleClock.now - cell.wonAt) * 0.6 + (cell.id % 6)} tint={game.board.calmWin.pop?.[cell.symbol.name] ?? 0xffffff} alpha={0.85 * Math.min(1, open) * (stateTumble.puffs ? Math.max(0, 1 - stateTumble.puffs.t * 2.2) : 1)} blendMode="add" />
				{/if}
			{/each}
		{/if}
		</Container>
		<Graphics draw={(g) => drawSnap(g)} />
		<Graphics draw={(g) => drawPuffs(g, stateTumble.puffs)} />
	{/if}
	<!-- in their own layer, so the snow below always draws over the lit symbols whenever they light up -->
	<Container sortableChildren={roomy}>
		{#each stateTumble.cells as cell (cell.id)}
			{#if cell.lit}{@render cellView(cell)}{/if}
		{/each}
	</Container>
	{#if stateTumble.hitch}
		{@const h = stateTumble.hitch}
		<Graphics draw={(g) => drawChains(g, h)} />
		{#each h.links as link (link.id)}
			{#if link.ride > 0 && link.ride < 1}
				<Text
					anchor={0.5}
					x={link.x + (link.rx - link.x) * link.ride}
					y={link.y + (link.ry - link.y) * link.ride}
					scale={1 + 0.35 * Math.sin(link.ride * Math.PI)}
					text={`x${link.value}`}
					style={{ fontFamily: game.winFont ?? 'Titan One', fontSize: SYMBOL_SIZE * 0.5 * phoneUp, fontWeight: '700', fill: 0xffe27a, stroke: { color: 0x3a1206, width: 14, join: 'round' } }}
				/>
			{/if}
		{/each}
		<!-- the Big Rig again, over the ends of its chains -->
		{#each stateTumble.cells as cell (cell.id)}
			{#if cell.lit && !cell.ghost && cell.symbol.name === 'R'}{@render cellView(cell)}{/if}
		{/each}
	{/if}
	{#if stateTumble.slam}
		{@const s = stateTumble.slam}
		{@const pop = Math.min(1, s.t / 0.16)}
		<Text
			anchor={0.5}
			x={layout.width / 2 + Math.sin(s.t * 70) * Math.max(0, 0.32 - s.t) * 46}
			y={layout.height / 2}
			scale={1.9 - 0.9 * (1 - (1 - pop) ** 3)}
			alpha={Math.min(1, s.t * 14, (1 - s.t) * 7)}
			text={s.text}
			style={{ fontFamily: game.winFont ?? 'Titan One', fontSize: SYMBOL_SIZE * 2.3, fontWeight: '700', fill: s.blue ? 0x9fe0ff : 0xffcf3a, stroke: { color: s.blue ? 0x0a1a66 : 0x7a1206, width: 34, join: 'round' }, dropShadow: { color: 0x000000, alpha: 0.6, blur: 10, distance: 8, angle: Math.PI / 2 } }}
		/>
	{/if}
	<!-- board.winFx: frost, cracks, lumps of snow, glitter, splats and ribbons, from one pool of sprites -->
	{#if blasts}<SauceBlast />{/if}
	{#if game.board?.winFx === 'snow' || game.board?.winFx === 'fire'}<SnowFx />{/if}
	<!-- (living bombs) every value again over the blasts, so one bomb's fire never hides its neighbour's number -->
	{#if roomy && game.board?.bombs}
		{#each stateTumble.cells as cell (cell.id)}
			{#if cell.lit && cell.clip === 'boost' && cell.symbol.multiplier}
				<Text
					anchor={0.5}
					x={cellX(cell.reel) - SYMBOL_SIZE * 0.04}
					y={cell.y + SYMBOL_SIZE * 0.2}
					text={`x${cell.symbol.multiplier}`}
					style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.26 * phoneUp, fill: 0xffffff, stroke: { color: 0x1a0a05, width: 7 } }}
				/>
			{/if}
		{/each}
	{/if}
	{#if stateTumble.amount && !noMoney}
		<!-- a long amount shrinks to the board's width and never hangs over its edge -->
		{@const amountText = formatMoney(bookAmountToMoney(stateTumble.amount))}
		{@const amountW = amountText.length * SYMBOL_SIZE * phoneUp * (game.winFont && winFaceReady ? 0.62 : 0.5) + 20}
		{@const amountFit = Math.min(1, (layout.width * 0.96) / amountW)}
		{@const amountHalf = Math.max(SYMBOL_SIZE * 1.4, (amountW * amountFit) / 2)}
		{#if canPaint(amountText)}
			{@const h = SYMBOL_SIZE * 1.02 * phoneUp}
			{@const fit = Math.min(1, (layout.width * 0.96) / (paintedWidth(amountText) * h))}
			{@const half = Math.max(SYMBOL_SIZE * 1.4, (paintedWidth(amountText) * h * fit) / 2)}
			<PaintedAmount
				text={amountText}
				height={h}
				x={Math.min(layout.width - half, Math.max(half, stateTumble.amountAt.x))}
				y={stateTumble.amountAt.y}
				scale={(0.6 + 0.4 * stateTumble.amountPop) * fit * (stateTumble.calm && !stateTumble.strong ? (game.board?.calmWin?.amount ?? 0.7) : 1)}
				alpha={stateTumble.amountPop}
			/>
		{:else}
		<Text
			anchor={0.5}
			x={Math.min(layout.width - amountHalf, Math.max(amountHalf, stateTumble.amountAt.x))}
			y={stateTumble.amountAt.y}
			scale={(0.6 + 0.4 * stateTumble.amountPop) * amountFit * (stateTumble.calm && !stateTumble.strong ? (game.board?.calmWin?.amount ?? 0.7) : 1)}
			alpha={stateTumble.amountPop}
			text={amountText}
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
			style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.46 * phoneUp, fill: game.board?.flyColor ?? 0xff5ad0, stroke: { color: 0x2a0626, width: 9 } }}
		/>
	{/each}
	{#each stateTumble.gains as gain (gain.id)}
		{@const up = Math.min(1, gain.t * 4)}
		<Sprite key="frame.gain" anchor={0.5} x={gain.x} y={gain.y - SYMBOL_SIZE * 0.55 * up} width={SYMBOL_SIZE * 1.9 * (0.5 + 0.5 * up)} height={SYMBOL_SIZE * 0.633 * (0.5 + 0.5 * up)} alpha={gain.t > 0.75 ? (1 - gain.t) * 4 : up} />
	{/each}
	<!-- the fire multiplier: a sign on the frame's top bar (on the bottom bar when upright); it jumps on every rise -->
	{@const hot = stateTumble.mult > 1}
	{@const multText = game.diceRoll ? String(Math.max(0, stateTumble.mult)) : game.board?.bombs && stateTumble.mult < 1 ? '—' : `x${stateTumble.mult}`}
	{#if !stateTumble.plaque}
		<!-- board.signLines: what the frame's sign says while it holds no number (upright the logo stands on it) -->
		{#if game.board?.signLines?.length && !upright}
			{@const lines = game.board.signLines}
			{@const turn = idleClock.now / 5}
			{@const at = turn % 1}
			{@const line = lines[Math.floor(turn) % lines.length]}
			{@const show = lines.length < 2 ? 1 : Math.min(1, at * 14, (1 - at) * 14)}
			<Text
				anchor={0.5}
				x={multAt.x}
				y={multAt.y + SYMBOL_SIZE * 0.03}
				scale={{ x: Math.min(1, 16.5 / line.length), y: Math.min(1, 16.5 / line.length) * show }}
				text={line}
				style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * 0.255, fill: 0xffd85e, stroke: { color: 0x4a0604, width: 9, join: 'round' } }}
			/>
		{/if}
	{:else if plaqueArt}
		{@const signW = SYMBOL_SIZE * 2.25 * (upright ? 1 : (game.board?.signSize ?? 1))}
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
