<script lang="ts">
	// DNL Studios splash while the art loads, then the intro card.
	import { onMount } from 'svelte';

	import { getContext } from '../game/context';
	import { assetUrl, htmlPreloadUrls } from '../game/assets';
	import { stateShell } from './stateShell.svelte';

	const context = getContext();
	const studio = assetUrl('title.studio');

	let htmlLoaded = $state(0);
	let fontsReady = $state(false);
	let minimumShown = $state(false);

	const progress = $derived(
		(context.stateApp.loadingProgress / 100) * 0.6 +
			(htmlPreloadUrls.length ? htmlLoaded / htmlPreloadUrls.length : 1) * 0.4,
	);
	const ready = $derived(
		context.stateApp.loaded && htmlLoaded >= htmlPreloadUrls.length && fontsReady && minimumShown,
	);

	onMount(() => {
		for (const url of htmlPreloadUrls) {
			const image = new Image();
			image.onload = image.onerror = () => (htmlLoaded += 1);
			image.src = url;
		}
		// The canvas draws wild multipliers in the display font, so it must be in before the reels show.
		Promise.all([
			document.fonts.load("900 40px 'Cinzel'"),
			document.fonts.load("700 20px 'Barlow Condensed'"),
			document.fonts.load("400 20px 'Titan One'"),
		]).finally(() => (fontsReady = true));
		const timeout = setTimeout(() => (minimumShown = true), 1200);
		return () => clearTimeout(timeout);
	});

	$effect(() => {
		if (ready) stateShell.screen = 'intro';
	});
</script>

<div class="loading">
	{#if studio}
		<img src={studio} alt="DNL Studios" draggable="false" />
	{:else}
		<span class="display">DNL Studios</span>
	{/if}
	<div class="track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.round(progress * 100)}>
		<div class="fill" style:width="{Math.round(progress * 100)}%"></div>
	</div>
</div>

<style>
	.loading {
		position: absolute;
		inset: 0;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: calc(30 * var(--u));
		background: #07060a;
	}

	img {
		width: calc(380 * var(--u));
		max-width: 70vw;
		height: auto;
	}

	span {
		font-size: calc(64 * var(--u));
	}

	.track {
		width: calc(360 * var(--u));
		max-width: 60vw;
		height: calc(8 * var(--u));
		border-radius: calc(4 * var(--u));
		background: rgba(255, 255, 255, 0.12);
		overflow: hidden;
	}

	.fill {
		height: 100%;
		border-radius: inherit;
		background: var(--secondary);
		transition: width 200ms ease;
	}
</style>
