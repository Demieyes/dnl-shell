<script lang="ts">
	// Every DNL screen, layered around the Pixi canvas:
	//   scene (HTML) < reels (Pixi) < character, logo < control bar < banners and cards < panels < intro < loading
	import './theme.css';

	import { getContext } from '../game/context';
	import { game, configProblems, features, numRows } from '../game/gameConfig';
	import { bookAmountToMultiple } from './format';
	import { missingRequired, assetUrl } from '../game/assets';
	import { ready } from './preload';

	// the win titles and the number sheet are decoded while the game loads, so a win never waits for them
	for (const name of ['nice', 'amazing', 'epic', 'mega', 'insane', 'max']) ready(assetUrl(`banner.${name}`));
	ready(assetUrl('ui.digits'));
	import Game from '../components/Game.svelte';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import Scene from './Scene.svelte';
	import Ambient from './Ambient.svelte';
	import Life from './Life.svelte';
	import Wipe from './Wipe.svelte';
	import Character from './Character.svelte';
	import Logo from './Logo.svelte';
	import ControlBar from './ControlBar.svelte';
	import FeaturesMenu from './FeaturesMenu.svelte';
	import RulesPage from './RulesPage.svelte';
	import TitleCard from './TitleCard.svelte';
	import WinBanner from './WinBanner.svelte';
	import SummaryCard from './SummaryCard.svelte';
	import IntroCard from './IntroCard.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import MessagePanel from './MessagePanel.svelte';

	const context = getContext();
	const rect = $derived(context.stateGameDerived.boardRect());
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	// Skip settles the rest of the bonus at once; the summary card still waits for the player.
	// It asks first, and says so when a big win is still to come so the player can watch it:
	// at least twice the price of a bought bonus, or 200x the bet for one that was spun in.
	let asking = $state(false);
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
	const skipHeight = $derived(wide ? Math.max(16, Math.min(skipGap - 6, rect.unit * 42, 44)) : Math.min(34, Math.max(26, skipGap * 0.4)));
	// centred in the gap on wide screens, and never over the bar; just under the frame on upright ones
	// (upright, a tumbling board's fire plaque hangs under the frame: the button goes under the plaque)
	const plaqueBottom = $derived(game.board?.kind === 'tumble' ? rect.top + rect.height + (rect.height / numRows) * 0.95 : 0);
	const skipTop = $derived(
		wide
			? Math.min(frameBottom + (skipGap - skipHeight) / 2, barTop - skipHeight - 2)
			: Math.max(frameBottom + Math.min(14, (skipGap - skipHeight) / 2), plaqueBottom + 10),
	);
	const skip = () => {
		asking = false;
		stateShell.skipping = true;
		if (stateShell.canStop) context.eventEmitter.broadcast({ type: 'boardStop' });
	};
	$effect(() => {
		if (!stateShell.freeSpins) asking = false;
	});
	const problems = [...configProblems, ...missingRequired.map((slot) => `Empty required slot: ${slot.path}`)];
</script>

<div
	class="dnl"
	data-layout={layoutType}
	style:--u="{rect.unit}px"
	style:--primary={game.palette.primary}
	style:--secondary={game.palette.secondary}
	style:--board-left="{rect.left}px"
	style:--board-top="{rect.top}px"
	style:--board-width="{rect.width}px"
	style:--board-height="{rect.height}px"
>
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="stage" class:zoom={stateShell.zoom} onclick={hurry}>
		<Scene />

		<div class="canvas"><Game /></div>

		{#if stateShell.screen === 'game'}
			{#if layoutType === 'desktop' || layoutType === 'landscape'}
				<Character />
			{/if}
			<Logo />
			<Ambient />
			<Life layer="front" />
		{/if}
	</div>

	{#if stateShell.screen === 'game'}
		<ControlBar />
		{#if stateShell.wipe}
			{#key stateShell.wipe}<Wipe />{/key}
		{/if}

		{#if stateShell.freeSpins && stateShell.scene === 'bonus' && !stateShell.overlay && !stateShell.skipping}
			<button type="button" class="skip" style:top="{skipTop}px" style:height="{skipHeight}px" style:font-size="{skipHeight * 0.44}px" onclick={() => (asking = true)}>Skip bonus</button>
		{/if}
		{#if asking && stateShell.freeSpins}
			<div class="ask" role="dialog" aria-modal="true" aria-label="Skip bonus">
				<div>
					<h2>{bigWinAhead ? 'A big win is coming' : 'Skip the bonus?'}</h2>
					<p>{bigWinAhead ? 'This bonus ends in a big win. Keep watching, or skip straight to the total?' : 'The rest of the bonus is settled at once and you go to the total.'}</p>
					<div class="btns">
						<button type="button" onclick={() => (asking = false)}>Keep watching</button>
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
			<FeaturesMenu />
		{:else if stateShell.panel === 'rules'}
			<RulesPage />
		{/if}
	{/if}

	{#if stateShell.screen === 'intro'}
		<IntroCard />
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
	}

	.skip {
		position: absolute;
		left: calc(var(--board-left) + var(--board-width) / 2);
		transform: translateX(-50%);
		box-sizing: border-box;
		display: grid;
		place-items: center;
		padding: 0 1.3em;
		font-family: 'Titan One', sans-serif;
		font-weight: 400;
		line-height: 1;
		white-space: nowrap;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #fff;
		background: rgba(12, 8, 14, 0.78);
		border: 2px solid rgba(255, 255, 255, 0.55);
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
		background: #1a0812;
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
		font: 500 14px/1.4 'Rubik', sans-serif;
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
		background: #3a2140;
		border: 2px solid rgba(255, 255, 255, 0.4);
		border-radius: 10px;
		cursor: pointer;
	}
	.ask button.yes {
		background: var(--primary);
		border-color: #ff6a5c;
	}

	.skip:hover {
		background: rgba(12, 8, 14, 0.95);
	}
	:global(.dnl[data-layout='portrait']) .skip {
		font-size: calc(var(--u) * 34);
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
</style>
