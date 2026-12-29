<script lang="ts">
	// DNL Studios splash while the art loads, then the intro card.
	import { onMount } from 'svelte';
	import { studioName } from 'virtual:dnl-assets';

	import { getContext } from '../game/context';
	import { assetUrl, htmlPreloadUrls } from '../game/assets';
	import { stateShell } from './stateShell.svelte';

	const context = getContext();
	const studio = assetUrl('title.studio');
	// The animated studio intro, when the game has it. It plays through once; the game
	// opens when both the intro and the loading are done (or after 8 s at the latest).
	const intro = assetUrl('title.intro');
	let introDone = $state(!intro);
	let playing = $state(false);
	// shown only once frames are really moving: before that iOS draws a grey frame with its play button
	let showing = $state(false);
	let failed = $state(false);
	const endIntro = () => (introDone = true);
	// a browser that cannot play the film gets the still logo instead
	const failIntro = () => ((failed = true), endIntro());
	const playIntro = (event: Event) => {
		const video = event.currentTarget as HTMLVideoElement;
		if (playing) return;
		playing = true;
		video.play().catch(failIntro);
	};

	let htmlLoaded = $state(0);
	let fontsReady = $state(false);
	let minimumShown = $state(false);

	const progress = $derived(
		(context.stateApp.loadingProgress / 100) * 0.6 +
			(htmlPreloadUrls.length ? htmlLoaded / htmlPreloadUrls.length : 1) * 0.4,
	);
	const ready = $derived(
		context.stateApp.loaded && htmlLoaded >= htmlPreloadUrls.length && fontsReady && minimumShown && introDone,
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
		const latest = setTimeout(endIntro, 8000);
		return () => {
			clearTimeout(timeout);
			clearTimeout(latest);
		};
	});

	$effect(() => {
		if (ready) stateShell.screen = 'intro';
	});
</script>

<div class="loading" class:film={Boolean(intro) && !failed}>
	{#if intro && !failed}
		<!-- 16:9 film, sized as on Vampire Bride: it overfills a wide screen a little and an
		     upright one a lot, so the mark stays large. The bar sits under the mark. -->
		<div class="stage">
			<video
				class:on={showing}
				onplaying={() => (showing = true)}
				disablepictureinpicture
				src={intro}
				muted
				playsinline
				preload="auto"
				oncanplaythrough={playIntro}
				onended={endIntro}
				onerror={failIntro}
			></video>
			<div class="track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.round(progress * 100)}>
				<div class="fill" style:width="{Math.round(progress * 100)}%"></div>
			</div>
		</div>
	{:else}
		{#if studio}
			<img src={studio} alt={studioName} draggable="false" />
		{:else}
			<span class="display">{studioName}</span>
		{/if}
		<div class="track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.round(progress * 100)}>
			<div class="fill" style:width="{Math.round(progress * 100)}%"></div>
		</div>
	{/if}
</div>

<style>
	.loading {
		position: absolute;
		inset: 0;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: min(4vh, 6vw);
		background: #07060a;
	}

	/* The studio mark fills most of the screen's height, as on Vampire Bride and Voodoo Doll.
	   The art is a wide sheet with the mark in its middle, so the box crops to the mark. */
	img {
		height: min(60vh, 96vw);
		aspect-ratio: 240 / 300;
		object-fit: cover;
		object-position: center;
	}

	span {
		font-size: calc(64 * var(--u));
	}

	.track {
		width: min(48vh, 70vw);
		height: max(3px, 0.6vh);
		border-radius: 1vh;
		background: rgba(255, 255, 255, 0.12);
		overflow: hidden;
	}

	.film {
		background: #000;
		overflow: hidden;
	}
	.stage {
		position: absolute;
		top: 50%;
		left: 50%;
		width: 170vw;
		max-width: 178vh;
		aspect-ratio: 16 / 9;
		transform: translate(-50%, -50%);
	}
	video {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		visibility: hidden;
		mask-image: linear-gradient(to bottom, transparent 0%, #000 12%, #000 88%, transparent 100%);
	}
	video.on {
		visibility: visible;
	}
	video::-webkit-media-controls,
	video::-webkit-media-controls-start-playback-button,
	video::-webkit-media-controls-overlay-play-button {
		display: none !important;
		-webkit-appearance: none;
	}
	.film .track {
		position: absolute;
		left: 39%;
		top: 87%;
		width: 22%;
		max-width: none;
		height: max(3px, 0.37%);
		border-radius: 999px;
		background: rgba(232, 190, 100, 0.16);
	}
	.film .fill {
		background: #e8be64;
	}

	.fill {
		height: 100%;
		border-radius: inherit;
		background: var(--secondary);
		transition: width 200ms ease;
	}
</style>
