<script lang="ts">
	// One full-figure character beside the reels, same scale and placement in
	// every game. Clips are video with transparency; with no clips the poster
	// stands in so the layout can be judged before the character is animated.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import CharacterLlm2d from './CharacterLlm2d.svelte';

	// A game can give its character on LLM2D's player; the video clips below stay as the fallback.
	let llm2d = $state(Boolean(game.character.llm2d));
	// until the player has its first frame, the poster (the rest clip's first frame) stands in
	let llm2dReady = $state(false);

	const poster = assetUrl('character.poster');
	const clips = {
		idle: assetUrl('character.idle'),
		win: assetUrl('character.win'),
		bonus: assetUrl('character.bonus') ?? assetUrl('character.win'),
		bigwin: assetUrl('character.bigwin') ?? assetUrl('character.win'),
		// disappointed: after a run of dead spins, or a bonus that paid little
		letdown: assetUrl('character.letdown'),
	};

	// A bonus outfit (game.character.bonusOutfit): its own clips, shown from the scene change into free spins
	// until the scene changes back. The main character stays loaded underneath, so coming back is instant.
	const outfitFolder = game.character.bonusOutfit;
	const outfit = outfitFolder
		? {
				idle: fileUrl(`${outfitFolder}/idle.webm`),
				win: fileUrl(`${outfitFolder}/win.webm`),
				bonus: fileUrl(`${outfitFolder}/tease.webm`),
				bigwin: fileUrl(`${outfitFolder}/bigwin.webm`),
				letdown: fileUrl(`${outfitFolder}/letdown.webm`),
			}
		: null;
	const outfitPoster = outfitFolder ? fileUrl(`${outfitFolder}/poster.png`) : undefined;
	const inOutfit = $derived(Boolean(outfit?.idle) && stateShell.scene === 'bonus');
	const outfitSrc = $derived(outfit ? (outfit[stateShell.characterClip as keyof typeof outfit] ?? outfit.idle) : undefined);
	const outfitLooping = $derived(stateShell.characterClip === 'idle' || outfitSrc === outfit?.idle);

	const src = $derived(clips[stateShell.characterClip] ?? clips.idle);
	const looping = $derived(stateShell.characterClip === 'idle' || src === clips.idle);
	let reacting = $state(false);

	const backToIdle = () => {
		stateShell.characterClip = 'idle';
	};

	// Without a reaction clip the poster gives a short bounce instead.
	$effect(() => {
		if (llm2d) return;
		if (stateShell.characterClip === 'idle') return;
		if (clips[stateShell.characterClip]) return;
		// there is no stand-in for the let-down: a happy bounce would be the wrong reaction
		if (stateShell.characterClip === 'letdown') return backToIdle();
		reacting = true;
		const timeout = setTimeout(() => {
			reacting = false;
			backToIdle();
		}, 700);
		return () => clearTimeout(timeout);
	});
</script>

<div class="character" data-side={game.character.side} class:reacting>
	{#if inOutfit && outfitSrc}
		{#key outfitSrc}
			<video src={outfitSrc} poster={outfitPoster} autoplay muted playsinline loop={outfitLooping} onended={backToIdle}></video>
		{/key}
	{/if}
	{#if llm2d}
		{#if !llm2dReady && poster && !inOutfit}<img class="still" src={poster} alt="" draggable="false" />{/if}
		<div class="layer" class:hidden={inOutfit}><CharacterLlm2d onfail={() => (llm2d = false)} onready={() => (llm2dReady = true)} /></div>
	{:else if inOutfit}
		<!-- the outfit above stands in -->
	{:else if src}
		{#key src}
			<video {src} {poster} autoplay muted playsinline loop={looping} onended={backToIdle}></video>
		{/key}
	{:else if poster}
		<img src={poster} alt="" draggable="false" />
	{/if}
</div>

<style>
	/* He stands on the floor in front of the reels, large enough that his feet are below
	   the bottom of the screen and behind the foreground bushes, so he never floats.
	   Sideways he is centred in the space between the reel frame and the edge of the screen. */
	.character {
		position: absolute;
		--h: 100vh;
		--w: calc(var(--h) * 900 / 1400);
		--frame: calc(var(--board-width) / 12);
		height: var(--h);
		width: var(--w);
		top: 15vh;
		pointer-events: none;
	}

	.character[data-side='left'] {
		left: calc((var(--board-left) - var(--frame)) / 2 - var(--w) / 2);
	}

	.character[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--frame) + 100vw) / 2 - var(--w) / 2);
	}

	.layer {
		position: absolute;
		inset: 0;
	}

	img.still {
		position: absolute;
		inset: 0;
		animation: none;
	}

	.hidden {
		visibility: hidden;
	}

	video {
		position: absolute;
		inset: 0;
	}

	img,
	video {
		width: 100%;
		height: 100%;
		object-fit: contain;
		object-position: bottom;
	}

	img {
		animation: breathe 4.5s ease-in-out infinite;
		transform-origin: 50% 100%;
	}

	.reacting img {
		animation: react 700ms ease;
	}

	@keyframes breathe {
		0%,
		100% {
			transform: scale(1);
		}
		50% {
			transform: scale(1.012, 1.02);
		}
	}

	@keyframes react {
		0%,
		100% {
			transform: none;
		}
		35% {
			transform: translateY(-3%) scale(1.04);
		}
	}
</style>
