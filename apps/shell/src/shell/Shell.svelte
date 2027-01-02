<script lang="ts">
	// Every DNL screen, layered around the Pixi canvas:
	//   scene (HTML) < reels (Pixi) < character, logo < control bar < banners and cards < panels < intro < loading
	import FrameName from './FrameName.svelte';
	import CutMeter from './CutMeter.svelte';
	import './theme.css';

	import { getContext } from '../game/context';
	import { game, configProblems, features, numRows, moveEffects } from '../game/gameConfig';
	import { bookAmountToMultiple } from './format';
	import { missingRequired, fileUrl, htmlLaterUrls } from '../game/assets';
	import { later, noAlphaVideo, openLater } from './preload';

	// the bonus scene, win titles, cards and lettering come in behind the title screen, decoded before they are needed
	later(htmlLaterUrls);
	$effect(() => {
		if (stateShell.screen !== 'loading') openLater();
	});
	import Game from '../components/Game.svelte';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { stateUrlDerived, stateBet } from 'state-shared';
	import { getMode } from '../game/gameConfig';
	import Scene from './Scene.svelte';
	import Ambient from './Ambient.svelte';
	import Life from './Life.svelte';
	import Wipe from './Wipe.svelte';
	import Character from './Character.svelte';
	import Logo from './Logo.svelte';
	import ControlBar from './ControlBar.svelte';
	import FeaturesMenu from './FeaturesMenu.svelte';
	import FeatureDeck from './FeatureDeck.svelte';
	import RulesPage from './RulesPage.svelte';
	import TitleCard from './TitleCard.svelte';
	import WinBanner from './WinBanner.svelte';
	import SummaryCard from './SummaryCard.svelte';
	import IntroCard from './IntroCard.svelte';
	import TitleScreen from './TitleScreen.svelte';
	import { moveFx } from './moveFx';
	import { winShow } from './winShow';
	import { washShow } from './washShow';
	import Entrance from './Entrance.svelte';
	import EntranceMove from './EntranceMove.svelte';
	import EntranceCut from './EntranceCut.svelte';
	import EntranceRise from './EntranceRise.svelte';
	import EntranceSnow from './EntranceSnow.svelte';
	import EntranceFire from './EntranceFire.svelte';
	import EntranceSauce from './EntranceSauce.svelte';
	import EntranceBats from './EntranceBats.svelte';
	import Throws from './Throws.svelte';
	import Road from './Road.svelte';
	import Moves from './Moves.svelte';
	import PowerMeter from './PowerMeter.svelte';
	import CoverMeter from './CoverMeter.svelte';
	import GaugeMeter from './GaugeMeter.svelte';
	import BonusLook from './BonusLook.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import MessagePanel from './MessagePanel.svelte';

	// a replay plays its round in the mode the link names: the board, prices and win tiers follow that mode
	if (stateUrlDerived.replay() && stateUrlDerived.mode() && getMode(stateUrlDerived.mode()).key.toLowerCase() === stateUrlDerived.mode().toLowerCase()) stateShellDerived.arm(getMode(stateUrlDerived.mode()).key);
	if (stateUrlDerived.replay() && stateBet.betToResume) stateShell.replayBet = JSON.parse(JSON.stringify($state.snapshot(stateBet.betToResume)));

	const context = getContext();
	const rect = $derived(context.stateGameDerived.boardRect());
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	// Skip settles the rest of the bonus at once; the summary card still waits for the player.
	// It asks first, and says so when a big win is still to come so the player can watch it:
	// at least twice the price of a bought bonus, or 200x the bet for one that was spun in.
	const bigWinAhead = $derived.by(() => {
		const bought = features.find((feature) => feature.mode === stateShell.armedMode && feature.kind !== 'chance');
		return bookAmountToMultiple(stateShell.roundWin) >= (bought ? bought.cost * 2 : 200);
	});
	// A click or tap anywhere on the scene during a round does what the spin button does then:
	// stops the reels at once and hurries what follows, in the main game and in a bonus.
	// It never starts a spin.
	const idle = $derived(context.stateXstateDerived.isIdle());
	const hurry = () => {
		if (stateShell.screen !== 'game' || stateShell.panel || stateShell.overlay || idle) return;
		if (stateShell.skipping || stateShellDerived.jurisdiction().disabledSlamstop) return;
		stateShell.hurry = true;
		context.eventEmitter.broadcast({ type: 'boardStop' });
	};
	// The skip button sits in the gap between the bottom of the reel frame and the control bar.
	const size = $derived(context.stateLayoutDerived.canvasSizes());
	const wide = $derived(size.width > size.height * 1.05);
	// where the frame art's bottom edge really is (its window cut in game.frameArt), else a third of a row down
	const frameArt = game.frameArt;
	const frameBelow = frameArt ? (frameArt.size[1] - frameArt.window[1] - frameArt.window[3]) / frameArt.window[3] : 0.33 / numRows;
	const frameBottom = $derived(rect.top + rect.height * (1 + frameBelow));
	const barTop = $derived.by(() => {
		if (!wide) return size.height - Math.min(size.width / 375, size.height / 640) * 121;
		const k = Math.min(size.width / 1622, size.height / 900) * (size.height < 500 ? 1.5 : 1);
		return size.height - k * 112;
	});
	const skipGap = $derived(Math.max(0, barTop - frameBottom));
	// as tall as the gap allows on wide screens (never under 16 px); a comfortable tap size on upright ones
	// wide screens: where the gap under the frame is thin, the button may also take the lower half of the frame's own
	// bottom rail (the riveted edge), never the symbols' window, so it can stay big enough to find at a glance
	const windowBottom = $derived(rect.top + rect.height);
	const skipRoom = $derived(Math.max(skipGap - 2, barTop - 1 - (windowBottom + (frameBottom - windowBottom) * 0.5)));
	// game.hud.skipGutter (Dylan, Dec 2026): on wide screens the button stands in the empty gutter left of the board,
	// level with its middle, instead of on the frame's bottom rail; upright it is smaller and lighter
	// (with the character on the left the gutter is the one on the right)
	const mirrored = game.character?.side === 'left';
	const boardLeft = $derived(mirrored ? size.width - rect.left - rect.width : rect.left);
	const gutterSkip = $derived(Boolean(game.hud?.skipGutter) && wide && boardLeft >= (game.moves ? 80 : 170));
	// upright with skipGutter: a small button under the fire plaque, at the board's left edge, so it clears both the
	// plaque above it and the character standing to the right (Dylan, Dec 2026: it covered the multi and the raccoon)
	const compactSkip = $derived(Boolean(game.hud?.skipGutter) && !wide);
	const skipHeight = $derived(
		gutterSkip
			? Math.max(boardLeft < 170 ? 17 : 30, Math.min(44, size.height * 0.058))
			: wide
				? Math.max(size.height < 300 ? 16 : 26, Math.min(skipRoom, 46))
				: game.hud?.skipGutter
					? Math.min(34, Math.max(28, skipGap * 0.38))
					: Math.min(44, Math.max(36, skipGap * 0.5)),
	);
	// centred in the gap on wide screens, and never over the bar; just under the frame on upright ones
	// (upright, a tumbling board's fire plaque hangs under the frame: the button goes under the plaque)
	const plaqueBottom = $derived(game.board?.kind === 'tumble' ? rect.top + rect.height + (rect.height / numRows) * (compactSkip ? 1.32 : 0.95) : 0);
	const skipTop = $derived(
		gutterSkip
			? rect.top + rect.height * (game.moves ? 0.72 : 0.5) - skipHeight / 2 // a game with moves keeps the middle for their name card
			: wide
			? Math.min(Math.max(windowBottom + 2, Math.min(frameBottom + (skipGap - skipHeight) / 2, barTop - skipHeight - 1)), barTop - skipHeight - 1)
			: game.road // the truck stands under the board: the button sits on its bumper, clear of the trucker
				? barTop - skipHeight - 12
				: Math.max(frameBottom + Math.min(14, (skipGap - skipHeight) / 2), plaqueBottom + 10),
	);
	const skip = () => {
		stateShell.askSkip = false;
		stateShell.skipping = true;
		if (stateShell.canStop) context.eventEmitter.broadcast({ type: 'boardStop' });
	};
	$effect(() => {
		if (!stateShell.freeSpins || (stateShell.overlay && stateShell.overlay.type !== 'banner')) stateShell.askSkip = false;
	});
	const problems = [...configProblems, ...missingRequired.map((slot) => `Empty required slot: ${slot.path}`)];

	// game.polish.spinZoom: as each spin's symbols arrive the board pushes in a little and eases back, so every spin
	// has a beat of its own (Engine reviewer, Dec 2026). Only the board moves; the scene behind it stays put.
	let canvasBox = $state<HTMLDivElement>();
	let lastPulse = 0;
	$effect(() => {
		const pulse = stateShell.spinPulse;
		if (!pulse || pulse === lastPulse || !canvasBox) return;
		lastPulse = pulse;
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		const push = layoutType === 'portrait' ? 1.025 : 1.04;
		canvasBox.animate(
			[{ transform: 'scale(1)' }, { transform: `scale(${push})`, offset: 0.35 }, { transform: 'scale(1)' }],
			{ duration: 620 * stateShellDerived.pace(), easing: 'cubic-bezier(0.3, 0, 0.2, 1)' },
		);
	});
	// the clip he opens the game with is fetched behind the title screen too (the rest follow once he is on the board)
	$effect(() => {
		const clip = game.entrance?.style === 'move' && `character/${game.entrance.move}`;
		const opening = clip && ((noAlphaVideo && fileUrl(`${clip}.webp`)) || fileUrl(`${clip}.webm`));
		if (opening && stateShell.screen === 'intro') fetch(opening).catch(() => undefined);
	});
	// (a character on the film player who opens the game himself: his standing and his swing wait behind the title screen)
	$effect(() => {
		if (!game.character?.film || game.entrance?.style !== 'cut' || stateShell.screen !== 'intro') return;
		const kind = document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"') ? 'mp4' : 'webm';
		for (const name of ['rest', 'slash']) { const url = fileUrl(`character/film/${name}.${kind}`); if (url) fetch(url).then((file) => file.blob()).catch(() => undefined); }
	});
	// the moves' effects are built while the title screen is up (moveFx.ts), so the first one never stalls the game
	$effect(() => {
		if (game.moves && stateShell.screen !== 'loading') moveFx(moveEffects);
		if (game.washShow && stateShell.screen !== 'loading') washShow();
		if (game.winShow && stateShell.screen !== 'loading') winShow(game.winShow.toss.flatMap((id) => fileUrl(`symbols/${id}.png`) ?? []));
	});
</script>

<div
	class="dnl"
	class:noglow={game.noGlow}
	style:--words={game.noGlow && game.labelFont ? `'${game.labelFont}'` : undefined}
	data-layout={layoutType}
	class:entering={stateShell.entering}
	data-entrance={game.entrance?.style}
	data-hero={game.entrance?.hero ? 'swing' : undefined}
	style:--u="{rect.unit}px"
	style:--label={game.labelFont ? `'${game.labelFont}'` : undefined}
	style:--primary={game.palette.primary}
	style:--secondary={game.palette.secondary}
	style:--board-left="{rect.left}px"
	style:--board-top="{rect.top}px"
	style:--board-width="{rect.width}px"
	style:--board-height="{rect.height}px"
>
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="stage" class:zoom={stateShell.zoom && !game.polish?.stillCamera} onclick={hurry}>
		<Scene />
		{#if game.road && stateShell.screen === 'game'}<Road {rect} />{/if}
		{#if stateShell.screen === 'game' && (game.ambient?.clouds || game.ambient?.glints || game.ambient?.petalsBehind)}<Ambient back avoid={rect} />{/if}

		{#if game.bonus.looks}<BonusLook layer="back" {rect} />{/if}

		<div class="canvas" bind:this={canvasBox}><Game />{#if game.bonus.looks}<BonusLook layer="front" {rect} />{/if}</div>

		{#if stateShell.screen === 'game'}
			{#if game.road}<!-- the truck is his place (Road.svelte) -->
			{:else if layoutType === 'desktop' || layoutType === 'landscape'}
				<Character room={game.character?.side === 'left' ? rect.left - rect.width / 12 : size.width - (rect.left + rect.width + rect.width / 12)} />
			{:else if layoutType === 'portrait' && game.character?.portrait}
				<Character portrait />
			{/if}
			{#if game.character?.throw}<Throws />{/if}
			{#if game.moves}<Moves {rect} portrait={layoutType === 'portrait'} />{/if}
			{#if stateShell.power}<PowerMeter {rect} />{/if}
			{#if stateShell.cover && game.coverUp}<CoverMeter {rect} portrait={layoutType === 'portrait'} />{/if}
			<!-- (only in the free spins: it hung over the normal board until the next spin, seen on Engine, 31 Dec 2026) -->
			{#if stateShell.gauge && game.wash && stateShell.scene === 'bonus'}<GaugeMeter {rect} portrait={layoutType === 'portrait'} />{/if}
			{#if stateShell.cutMeter && game.slash?.meter && stateShell.scene === 'bonus'}<CutMeter {rect} upright={layoutType === 'portrait' || layoutType === 'tablet'} />{/if}
			{#if game.frameName}<FrameName {rect} upright={layoutType === 'portrait' || layoutType === 'tablet'} />{/if}
			{#if stateShell.sign && fileUrl(stateShell.sign)}<img class="dropSign" src={fileUrl(stateShell.sign)} alt="" draggable="false" />{/if}
			<Logo />
			<Ambient />
			<Life layer="front" />
			{#if stateShell.entering}
				{#if game.entrance?.style === 'move'}<EntranceMove />{:else if game.entrance?.style === 'cut'}<EntranceCut />{:else if game.entrance?.style === 'rise'}<EntranceRise portrait={layoutType === 'portrait'} />{:else if game.entrance?.style === 'snowball'}<EntranceSnow portrait={layoutType === 'portrait'} />{:else if game.entrance?.style === 'blaze'}<EntranceFire portrait={layoutType === 'portrait'} />{:else if game.entrance?.style === 'sauce'}<EntranceSauce portrait={layoutType === 'portrait'} />{:else if game.entrance?.style === 'bats'}<EntranceBats portrait={layoutType === 'portrait'} />{:else}<Entrance portrait={layoutType === 'portrait'} />{/if}
			{/if}
		{/if}
	</div>

	{#if stateShell.screen === 'game'}
		<ControlBar />
		{#if !game.hud?.skipCoin && stateShell.freeSpins && stateShell.scene === 'bonus' && !stateShell.overlay && !stateShell.skipping}
			<button type="button" class="skip" class:aside={Boolean(game.hud?.skipAside)} class:gutter={gutterSkip} class:mirrored class:compact={compactSkip} class:sign={Boolean(game.hud?.skipSign)} style:--sign={game.hud?.skipSign ? `url("${fileUrl(game.hud.skipSign)}")` : undefined} style:top="{skipTop}px" style:height="{skipHeight}px" style:font-size="{skipHeight * 0.52}px" onclick={() => (stateShell.askSkip = true)}>Skip bonus</button>
		{/if}
		{#if stateShell.askSkip && stateShell.freeSpins}
			<div class="ask" style:--ask={game.hud?.deck?.tones?.[0]} style:--askNo={game.hud?.deck?.tones?.[1]} role="dialog" aria-modal="true" aria-label="Skip bonus">
				<div>
					<h2>{bigWinAhead ? 'A big win is coming' : 'Skip the bonus?'}</h2>
					<p>{bigWinAhead ? 'This bonus ends in a big win. Keep watching, or skip straight to the total?' : 'The rest of the bonus is settled at once and you go to the total.'}</p>
					<div class="btns">
						<button type="button" onclick={() => (stateShell.askSkip = false)}>Keep watching</button>
						<button type="button" class="yes" onclick={skip}>Skip</button>
					</div>
				</div>
			</div>
		{/if}

		{#if stateShell.overlay?.type === 'banner'}
			<WinBanner overlay={stateShell.overlay} />
		{:else if stateShell.overlay?.type === 'title'}
			<TitleCard overlay={stateShell.overlay} />
		{:else if stateShell.overlay?.type === 'summary'}
			<SummaryCard overlay={stateShell.overlay} />
		{/if}

		{#if stateShell.panel === 'features'}
			{#if game.hud?.deck}<FeatureDeck />{:else}<FeaturesMenu />{/if}
		{:else if stateShell.panel === 'rules'}
			<RulesPage />
		{/if}
	{/if}

	{#if stateShell.screen === 'intro' || stateShell.sailing}
		{#if game.titleScreen}<TitleScreen />{:else}<IntroCard />{/if}
	{/if}

	<!-- (outside the game's own block: a road game's title drives into the game behind it) -->
	{#if stateShell.wipe}
		{#key stateShell.wipe}<Wipe />{/key}
	{/if}

	{#if stateShell.screen === 'loading'}
		<LoadingScreen />
	{/if}

	<MessagePanel />

	{#if import.meta.env.VITE_DNL_DEMO === '1'}
		<div class="demo">Demo · pretend money</div>
	{/if}

	{#if import.meta.env.DEV && problems.length}
		<ul class="problems">
			{#each problems as problem}<li>{problem}</li>{/each}
		</ul>
	{/if}
</div>

<style>
	.stage {
		position: absolute;
		inset: 0;
		/* the scene and everything in it stays behind the control bar and the cards */
		isolation: isolate;
		z-index: 0;
		/* the character's feet and the bushes run past the bottom edge: clip them, never scroll */
		overflow: hidden;
		transform-origin: calc(var(--board-left) + var(--board-width) / 2) calc(var(--board-top) + var(--board-height) / 2);
		transition: transform 700ms cubic-bezier(0.3, 0, 0.2, 1);
	}

	.stage.zoom {
		transform: scale(1.16);
	}

	/* upright screens have the reels nearly edge to edge, so the push is smaller */
	.dnl[data-layout='portrait'] .stage.zoom {
		transform: scale(1.06);
	}

	.canvas {
		position: absolute;
		inset: 0;
		transform-origin: calc(var(--board-left) + var(--board-width) / 2) calc(var(--board-top) + var(--board-height) / 2);
	}

	.skip {
		position: absolute;
		left: calc(var(--board-left) + var(--board-width) / 2);
		transform: translateX(-50%);
		box-sizing: border-box;
		display: grid;
		place-items: center;
		padding: 0 1.6em;
		font-family: 'Titan One', sans-serif;
		font-weight: 400;
		line-height: 1;
		white-space: nowrap;
		letter-spacing: 0.05em;
		text-transform: uppercase;
		color: #fff;
		text-shadow: 0 2px 0 #6a1600, 0 0 6px rgba(80, 10, 0, 0.6);
		/* bright enough to find at a glance: the game's fire orange with a gold rim and a warm glow */
		background: linear-gradient(180deg, #ffb02e 0%, #ff6a1a 55%, #d63a0c 100%);
		border: 2px solid #ffe08a;
		box-shadow: 0 0 10px rgba(255, 120, 30, 0.75), inset 0 1px 0 rgba(255, 255, 255, 0.5);
		border-radius: 999px;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
		z-index: 5;
	}
	.ask {
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		background: rgba(5, 3, 12, 0.6);
		z-index: 32;
		font-family: 'Titan One', 'Rubik', sans-serif;
		color: #fff;
		text-align: center;
	}
	.ask > div {
		width: min(86vw, 380px);
		padding: 20px 18px 16px;
		background: var(--ask, #1a0812);
		border: 3px solid #ffd98a;
		border-radius: 16px;
		box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6);
	}
	.ask h2 {
		margin: 0 0 8px;
		font-size: 22px;
		font-weight: 400;
		color: #ffd21f;
	}
	.ask p {
		margin: 0 0 14px;
		font: 500 14px/1.4 'Rubik Variable', 'Rubik', sans-serif;
	}
	.ask .btns {
		display: flex;
		gap: 10px;
	}
	.ask button {
		flex: 1;
		min-height: 44px;
		font: 400 15px 'Titan One', sans-serif;
		text-transform: uppercase;
		color: #fff;
		background: var(--askNo, #3a2140);
		border: 2px solid rgba(255, 255, 255, 0.4);
		border-radius: 10px;
		cursor: pointer;
	}
	.ask button.yes {
		background: var(--primary);
		border-color: #ff6a5c;
	}

	/* a game with its own sign centred under the board (Goat of Valhalla's Thunder multiplier) moves the skip
	   button under the first reels, clear of that sign */
	.skip.aside {
		left: calc(var(--board-left) + var(--board-width) * 0.17);
	}
	/* game.hud.skipGutter: in the gutter left of the board on wide screens, never wider than it */
	.skip.gutter {
		left: calc(var(--board-left) / 2);
		max-width: calc(var(--board-left) - 16px);
		padding: 0 1.1em;
	}
	.skip.gutter.mirrored {
		left: calc((var(--board-left) + var(--board-width) + 100vw) / 2);
		max-width: calc(100vw - var(--board-left) - var(--board-width) - 16px);
	}
	/* game.hud.skipSign: the game's painted sign, its words in the picture (3.85 wide to 1) */
	.skip.sign.sign, :global(.dnl[data-layout]) .skip.sign.sign { --sh: calc(var(--board-height) * 0.1); height: max(var(--sh), 34px) !important; width: auto; aspect-ratio: 3.85; padding: 0; font-size: 0 !important; border: 0; border-radius: 0; box-shadow: none; background: var(--sign) center / contain no-repeat; }
	.dropSign { position: absolute; z-index: 3; left: calc(var(--board-left) + var(--board-width) * 0.265); top: calc(var(--board-top) - var(--board-width) * 0.085); width: calc(var(--board-width) * 0.47); pointer-events: none; animation: dropSign 520ms cubic-bezier(0.3, 1.5, 0.5, 1) both; }
	@keyframes dropSign { from { transform: translate3d(0, -130%, 0) rotate(-3deg); opacity: 0; } 30% { opacity: 1; } }
	.skip.sign:active { scale: 0.95; }
	.skip:hover {
		filter: brightness(1.12);
	}
	:global(.dnl[data-layout='portrait']) .skip {
		font-size: calc(var(--u) * 40);
	}
	:global(.dnl[data-layout='portrait']) .skip.compact {
		font-size: calc(var(--u) * 30);
		padding: 0 1.1em;
		border-width: 1.5px;
		left: calc(var(--board-left) + 4px);
		transform: none;
	}
	:global(.dnl[data-layout='portrait']) .skip.compact.mirrored {
		left: auto;
		right: calc(100vw - var(--board-left) - var(--board-width) + 4px);
	}
	:global(.dnl[data-layout='portrait']) .skip.aside {
		left: calc(var(--board-left) + 4px);
		transform: none;
	}

	.demo {
		position: absolute;
		left: 50%;
		bottom: 2px;
		transform: translateX(-50%);
		padding: 1px 8px;
		font: 600 10px/1.4 system-ui, sans-serif;
		letter-spacing: 0.04em;
		color: rgba(255, 255, 255, 0.75);
		background: rgba(0, 0, 0, 0.45);
		border-radius: 6px;
		pointer-events: none;
		z-index: 90;
	}

	.problems {
		position: absolute;
		top: 0;
		left: 0;
		right: 0;
		margin: 0;
		padding: 8px 12px 8px 28px;
		font: 13px/1.4 monospace;
		color: #fff;
		background: rgba(160, 20, 20, 0.92);
		z-index: 99;
	}

	/* ---------- the storm entrance (game.entrance; Entrance.svelte draws the sky and bolts) ---------- */
	/* individual translate/scale/opacity so nothing fights the parts' own transforms */
	.entering .canvas { animation: dnl-board-drop 860ms 900ms cubic-bezier(0.34, 1.3, 0.6, 1) both; }
	.entering .stage { animation: dnl-thud 420ms 1700ms ease-out; }
	.entering .stage :global(.logo) { animation: dnl-logo-slam 620ms 1800ms cubic-bezier(0.34, 1.56, 0.64, 1) both; }
	.entering :global(.character) { animation: dnl-hero-in 700ms 2420ms ease-out both; }
	.entering :global(.hud) { animation: dnl-hud-rise 600ms 2800ms cubic-bezier(0.2, 0.9, 0.3, 1) both; }
	@keyframes -global-dnl-board-drop { from { translate: 0 -115vh; } }
	@keyframes -global-dnl-thud { 25% { translate: 0 1.2vh; } 55% { translate: 0 -0.4vh; } }
	@keyframes -global-dnl-logo-slam { from { translate: 0 -45vh; scale: 1.5; opacity: 0; } }
	@keyframes -global-dnl-hero-in {
		from { opacity: 0; filter: brightness(4) saturate(0); }
		30% { opacity: 1; filter: brightness(2.5) saturate(0.4); }
	}
	@keyframes -global-dnl-hud-rise { from { translate: 0 30vh; opacity: 0; } }

	/* ---------- the sea entrance (game.entrance 'rise'; EntranceRise.svelte draws the spray and the cannon) ---------- */
	/* the board comes up out of the water and bobs to rest; the logo swings down on its ropes; he slides in */
	.entering[data-entrance='rise'] .canvas { animation: dnl-board-rise 1150ms 350ms cubic-bezier(0.25, 0.9, 0.35, 1) both; }
	.entering[data-entrance='rise'] .stage { animation: dnl-cannon-kick 380ms 1350ms ease-out; }
	.entering[data-entrance='rise'] .stage :global(.logo) {
		transform-origin: 50% 0;
		animation: dnl-logo-swing 1100ms 1650ms cubic-bezier(0.3, 1.2, 0.5, 1) both;
	}
	.entering[data-entrance='rise'] :global(.character) { animation: dnl-hero-slide 650ms 2150ms cubic-bezier(0.2, 1.1, 0.4, 1) both; }
	.entering[data-entrance='rise'] :global(.hud) { animation: dnl-hud-rise 600ms 2600ms cubic-bezier(0.2, 0.9, 0.3, 1) both; }
	/* he flies in on a rope (HeroSwing.svelte) and is there from the moment he lands: a squash, and the ship feels it */
	.entering[data-hero] :global(.character) { animation: none; opacity: 0; }
	.entering[data-hero] .stage { animation: none; }
	.entering[data-hero] :global(.hud) { animation-delay: 3150ms; }
	:global(.landed).entering[data-hero] :global(.character) { opacity: 1; transform-origin: 50% 100%; animation: dnl-hero-land 520ms ease-out; }
	:global(.landed).entering[data-hero] .stage { animation: dnl-cannon-kick 380ms ease-out; }
	@keyframes -global-dnl-hero-land { 0% { scale: 1.1 0.86; } 38% { scale: 0.96 1.05; } 68% { scale: 1.02 0.98; } 100% { scale: 1 1; } }
	@keyframes -global-dnl-board-rise {
		0% { translate: 0 110vh; rotate: 1.5deg; }
		62% { translate: 0 -2.2vh; rotate: -0.8deg; }
		80% { translate: 0 0.9vh; rotate: 0.4deg; }
		100% { translate: 0 0; rotate: 0deg; }
	}
	@keyframes -global-dnl-cannon-kick { 20% { translate: 0.8vh 0.5vh; } 50% { translate: -0.4vh -0.2vh; } }
	@keyframes -global-dnl-logo-swing {
		0% { translate: 0 -50vh; rotate: -14deg; opacity: 0; }
		35% { translate: 0 1vh; rotate: 9deg; opacity: 1; }
		60% { rotate: -5deg; }
		80% { rotate: 2.5deg; }
		100% { translate: 0 0; rotate: 0deg; }
	}
	@keyframes -global-dnl-hero-slide { from { translate: var(--from, 45vw) 0; opacity: 0; } 60% { opacity: 1; } }
	/* ---------- he opens the game with one of his moves (game.entrance 'move'; EntranceMove.svelte starts it) ---------- */
	.entering[data-entrance='move'] .canvas { animation: dnl-board-rise 1000ms 100ms cubic-bezier(0.25, 0.9, 0.35, 1) both; }
	.entering[data-entrance='move'] .stage { animation: none; }
	.entering[data-entrance='move'] .stage :global(.logo) {
		transform-origin: 50% 0;
		animation: dnl-logo-swing 1000ms 500ms cubic-bezier(0.3, 1.2, 0.5, 1) both;
	}
	.entering[data-entrance='move'] :global(.character) { animation: dnl-hero-slide 620ms 250ms cubic-bezier(0.2, 0.9, 0.3, 1) both; }
	.entering[data-entrance='move'] :global(.hud) { animation: dnl-hud-rise 600ms 900ms cubic-bezier(0.2, 0.9, 0.3, 1) both; }
	/* the cut doors (game.entrance 'cut'): board and hero stand behind them; the logo and the controls arrive as they fall */
	.entering[data-entrance='cut'] .canvas, .entering[data-entrance='cut'] .stage, .entering[data-entrance='cut'] :global(.character) { animation: none; }
	.entering[data-entrance='cut'] .stage :global(.logo) { transform-origin: 50% 0; animation: dnl-logo-swing 1000ms 800ms cubic-bezier(0.3, 1.2, 0.5, 1) both; }
	.entering[data-entrance='cut'] :global(.hud) { animation: dnl-hud-rise 600ms 1050ms cubic-bezier(0.2, 0.9, 0.3, 1) both; }
	/* ---------- the snow entrance (game.entrance 'snowball'; EntranceSnow.svelte draws the snowballs and the burst) ---------- */
	/* the board drops and thuds as in the storm; he pops up out of a burst of snow instead of a lightning flash */
	.entering[data-entrance='snowball'] :global(.character),
	.entering[data-entrance='blaze'] :global(.character),
	.entering[data-entrance='bats'] :global(.character) {
		transform-origin: 50% 100%;
		animation: dnl-hero-pop 620ms 2400ms cubic-bezier(0.3, 1.5, 0.5, 1) both;
	}
	@keyframes -global-dnl-hero-pop {
		0% { opacity: 0; scale: 0.55 0.3; filter: brightness(1.8); }
		45% { opacity: 1; scale: 1.06 1.08; }
		70% { scale: 0.97 0.96; filter: brightness(1); }
		100% { scale: 1 1; }
	}
	/* ---------- the hot sauce entrance (game.entrance 'sauce'; EntranceSauce.svelte pours it) ---------- */
	/* the board comes down as the sauce drains away, so the landing is seen */
	.entering[data-entrance='sauce'] .canvas { animation: dnl-board-drop 720ms 1330ms cubic-bezier(0.34, 1.3, 0.6, 1) both; }
	.entering[data-entrance='sauce'] .stage { animation: dnl-thud 420ms 2000ms ease-out; }
	.entering[data-entrance='sauce'] .stage :global(.logo) { animation-delay: 2080ms; }
	.entering[data-entrance='sauce'] :global(.character) { transform-origin: 50% 100%; animation: dnl-hero-pop 620ms 2460ms cubic-bezier(0.3, 1.5, 0.5, 1) both; }
	.entering[data-entrance='sauce'] :global(.hud) { animation-delay: 3150ms; }
	/* he slides in from his own side of the screen */
	[data-entrance='rise'] :global(.character[data-side='left']),
	[data-entrance='move'] :global(.character[data-side='left']) { --from: -45vw; }
</style>
