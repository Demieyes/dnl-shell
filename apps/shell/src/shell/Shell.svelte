<script lang="ts">
	// Every DNL screen, layered around the Pixi canvas:
	//   scene (HTML) < reels (Pixi) < character, logo < control bar < banners and cards < panels < intro < loading
	import './theme.css';

	import { getContext } from '../game/context';
	import { game, configProblems } from '../game/gameConfig';
	import { missingRequired } from '../game/assets';
	import Game from '../components/Game.svelte';
	import { stateShell } from './stateShell.svelte';
	import Scene from './Scene.svelte';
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
	const skip = () => {
		stateShell.skipping = true;
		if (stateShell.canStop) context.eventEmitter.broadcast({ type: 'boardStop' });
	};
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
	<Scene />

	<div class="canvas"><Game /></div>

	{#if stateShell.screen === 'game'}
		{#if layoutType === 'desktop' || layoutType === 'landscape'}
			<Character />
		{/if}
		<Logo />
		<ControlBar />

		{#if stateShell.freeSpins && stateShell.scene === 'bonus' && !stateShell.overlay && !stateShell.skipping}
			<button type="button" class="skip" onclick={skip}>Skip bonus</button>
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
	.canvas {
		position: absolute;
		inset: 0;
	}

	.skip {
		position: absolute;
		left: calc(var(--board-left) + var(--board-width) / 2);
		top: calc(var(--board-top) + var(--board-height) * 1.125 + 6px);
		transform: translateX(-50%);
		padding: 0.5em 1.3em;
		font: 400 calc(var(--u) * 20) 'Titan One', sans-serif;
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
