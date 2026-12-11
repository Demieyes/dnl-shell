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
	import ConfirmCard from './ConfirmCard.svelte';
	import RulesPage from './RulesPage.svelte';
	import MenuPanel from './MenuPanel.svelte';
	import AutoplayPanel from './AutoplayPanel.svelte';
	import TitleCard from './TitleCard.svelte';
	import WinBanner from './WinBanner.svelte';
	import SummaryCard from './SummaryCard.svelte';
	import IntroCard from './IntroCard.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import MessagePanel from './MessagePanel.svelte';

	const context = getContext();
	const rect = $derived(context.stateGameDerived.boardRect());
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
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

		{#if stateShell.overlay?.type === 'banner'}
			<WinBanner overlay={stateShell.overlay} />
		{:else if stateShell.overlay?.type === 'title'}
			<TitleCard overlay={stateShell.overlay} />
		{:else if stateShell.overlay?.type === 'summary'}
			<SummaryCard overlay={stateShell.overlay} />
		{/if}

		{#if stateShell.panel === 'features'}
			<FeaturesMenu />
		{:else if stateShell.panel === 'confirm'}
			<ConfirmCard />
		{:else if stateShell.panel === 'rules'}
			<RulesPage />
		{:else if stateShell.panel === 'menu'}
			<MenuPanel />
		{:else if stateShell.panel === 'autoplay'}
			<AutoplayPanel />
		{/if}
	{/if}

	{#if stateShell.screen === 'intro'}
		<IntroCard />
	{/if}

	{#if stateShell.screen === 'loading'}
		<LoadingScreen />
	{/if}

	<MessagePanel />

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
