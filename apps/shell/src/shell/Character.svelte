<script lang="ts">
	// One full-figure character beside the reels, same scale and placement in
	// every game. Clips are video with transparency; with no clips the poster
	// stands in so the layout can be judged before the character is animated.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { fade } from 'svelte/transition';
	import { stateShell } from './stateShell.svelte';
	import CharacterLlm2d from './CharacterLlm2d.svelte';

	// on a phone held upright (game.character.portrait) he stands smaller, bottom-left, between the board and the bar
	const { portrait = false }: { portrait?: boolean } = $props();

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
		// disappointed: after a run of dead spins, a tease that missed, or a bonus that paid little
		letdown: assetUrl('character.letdown'),
		// leaning in while a reel spins on for the last bonus symbol (looped until it lands)
		tease: assetUrl('character.tease'),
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
				tease: fileUrl(`${outfitFolder}/tease.webm`),
			}
		: null;
	const outfitPoster = outfitFolder ? fileUrl(`${outfitFolder}/poster.png`) : undefined;
	const inOutfit = $derived(Boolean(outfit?.idle) && stateShell.scene === 'bonus');
	const outfitSrc = $derived(outfit ? (outfit[stateShell.characterClip as keyof typeof outfit] ?? outfit.idle) : undefined);
	const outfitLooping = $derived(['idle', 'tease'].includes(stateShell.characterClip) || outfitSrc === outfit?.idle);

	// A seat (game.character.seat): he sits in something, so he stands higher on the screen.
	// The back of it is drawn behind him and its front panel over his lower body.
	const seat = game.character.seat;
	const seatVars = seat
		? `--seat-w:${seat.width}vh;--seat-h:${seat.width / seat.aspect}vh;--seat-bottom:${seat.bottom}vh;--lift:${seat.lift}vh;--sit-scale:${seat.scale ?? 1};--shift:${seat.shift ?? 0}vh`
		: '';

	const src = $derived(clips[stateShell.characterClip] ?? clips.idle);
	const looping = $derived(['idle', 'tease'].includes(stateShell.characterClip) || src === clips.idle);
	// one clip hands over to the next with a short cross-fade, so a reaction that cuts in on another never jumps
	const CROSS_MS = 220;
	let reacting = $state(false);

	const backToIdle = () => {
		stateShell.characterClip = 'idle';
	};
	// a clip that ends while it is fading out (another has already taken over) must not send him back to idle
	const endedFor = (clipSrc: string | undefined) => () => {
		if (clipSrc === src || (inOutfit && clipSrc === outfitSrc)) backToIdle();
	};

	// Without a reaction clip the poster gives a short bounce instead.
	$effect(() => {
		if (llm2d) return;
		if (stateShell.characterClip === 'idle') return;
		if (clips[stateShell.characterClip]) return;
		// there is no stand-in for the let-down: a happy bounce would be the wrong reaction; without a tease
		// clip he simply waits on idle (the tease ends itself)
		if (stateShell.characterClip === 'letdown') return backToIdle();
		if (stateShell.characterClip === 'tease') return;
		reacting = true;
		const timeout = setTimeout(() => {
			reacting = false;
			backToIdle();
		}, 700);
		return () => clearTimeout(timeout);
	});
</script>

{#if seat}<span class="seat-shadow" data-side={game.character.side} style={seatVars}></span>{/if}
{#if seat}<img class="seat" data-side={game.character.side} style={seatVars} src={fileUrl(seat.back)} alt="" draggable="false" />{/if}
{#if seat?.fire && stateShell.scene === 'bonus'}
	<div class="seat-fire" data-side={game.character.side} style="{seatVars};background-image:url({fileUrl(seat.fire)})"></div>
{/if}
<div class="character" class:port={portrait} data-side={game.character.side} class:flip={Boolean(game.character.flip)} class:reacting class:seated={Boolean(seat)} style="{seatVars ?? ''};--char-scale:{game.character.scale ?? 1}">
	{#if inOutfit && outfitSrc}
		{#key outfitSrc}
			<video src={outfitSrc} poster={outfitPoster} autoplay muted playsinline loop={outfitLooping} onended={endedFor(outfitSrc)} transition:fade={{ duration: CROSS_MS }}></video>
		{/key}
	{/if}
	{#if llm2d}
		{#if !llm2dReady && poster && !inOutfit}<img class="still" src={poster} alt="" draggable="false" />{/if}
		<div class="layer" class:hidden={inOutfit}><CharacterLlm2d onfail={() => (llm2d = false)} onready={() => (llm2dReady = true)} /></div>
	{:else if inOutfit}
		<!-- the outfit above stands in -->
	{:else if src}
		{#key src}
			<video {src} {poster} autoplay muted playsinline loop={looping} onended={endedFor(src)} transition:fade={{ duration: CROSS_MS }}></video>
		{/key}
	{:else if poster}
		<img src={poster} alt="" draggable="false" />
	{/if}
</div>
{#if seat}<img class="seat front" class:hot={stateShell.scene === 'bonus'} data-side={game.character.side} style={seatVars} src={fileUrl(seat.front)} alt="" draggable="false" />{/if}

<style>
	/* He stands on the floor in front of the reels, large enough that his feet are below
	   the bottom of the screen and behind the foreground bushes, so he never floats.
	   Sideways he is centred in the space between the reel frame and the edge of the screen. */
	.character {
		position: absolute;
		--h: calc(100vh * var(--char-scale, 1));
		--w: calc(var(--h) * 900 / 1400);
		--frame: calc(var(--board-width) / 12);
		height: var(--h);
		width: var(--w);
		/* his feet stay the same distance below the screen edge whatever his size */
		top: calc(115vh - var(--h));
		pointer-events: none;
	}

	/* turned to face the board: mirrored about his own centre (the scale property sits on top of any
	   transform his clips or a seat use) */
	.character.flip {
		scale: -1 1;
	}

	.character[data-side='left'] {
		left: max(calc((var(--board-left) - var(--frame)) / 2 - var(--w) / 2), 0px);
	}

	/* never past the screen edge: what he holds (a hammer behind his head) stays whole */
	.character[data-side='right'] {
		left: min(calc((var(--board-left) + var(--board-width) + var(--frame) + 100vw) / 2 - var(--w) / 2), calc(100vw - var(--w)));
	}

	/* seated: lifted by the seat's height and scaled about his feet */
	.character.seated {
		top: calc(15vh - var(--lift));
		transform: translateX(var(--shift)) scale(var(--sit-scale));
		transform-origin: 50% 100%;
	}

	.seat {
		position: absolute;
		width: var(--seat-w);
		height: var(--seat-h);
		bottom: var(--seat-bottom);
		pointer-events: none;
		animation: none;
		object-fit: fill;
	}

	.seat[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) / 2 + var(--shift));
	}

	.seat[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) / 2);
	}

	/* the seat stands on the ground: a soft contact shadow under it */
	.seat-shadow {
		position: absolute;
		width: calc(var(--seat-w) * 1.08);
		height: calc(var(--seat-w) * 0.14);
		bottom: calc(var(--seat-bottom) - var(--seat-w) * 0.05);
		border-radius: 50%;
		background: radial-gradient(ellipse at 50% 50%, rgba(10, 4, 16, 0.62), rgba(10, 4, 16, 0.35) 45%, rgba(10, 4, 16, 0) 72%);
		pointer-events: none;
	}
	.seat-shadow[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) * 0.54 + var(--shift));
	}
	.seat-shadow[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) * 0.54);
	}

	/* in free spins the bin burns behind him: a 6-frame flame strip rising from the rim */
	.seat-fire {
		position: absolute;
		width: calc(var(--seat-w) * 0.95);
		height: calc(var(--seat-w) * 0.95 * 225 / 277);
		bottom: calc(var(--seat-bottom) + var(--seat-h) * 0.5);
		background-size: 600% 100%;
		background-repeat: no-repeat;
		animation: seat-burn 0.6s steps(6) infinite;
		pointer-events: none;
		filter: drop-shadow(0 0 2vh rgba(255, 110, 20, 0.6));
	}

	.seat-fire[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) * 0.475 + var(--shift));
	}

	.seat-fire[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) * 0.475);
	}

	@keyframes seat-burn {
		from {
			background-position: 0 0;
		}
		to {
			background-position: 120% 0;
		}
	}

	.seat.front.hot {
		filter: drop-shadow(0 0 1.5vh rgba(255, 120, 30, 0.55));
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

	/* A clip is as wide as the box and stands on its bottom edge. A clip taller than 900 x 1400
	   (a hammer raised overhead) reaches above the box instead of shrinking him. */
	video,
	img {
		position: absolute;
		inset: auto 0 0 0;
	}

	img,
	video {
		width: 100%;
		height: 100%;
		object-fit: contain;
		object-position: bottom;
	}

	video,
	img {
		height: auto;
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

	/* on a phone held upright: smaller, standing in the open scene under the board, right, above the bar */
	.character.port,
	.character.port[data-side='left'],
	.character.port[data-side='right'] {
		--h: 31vh;
		top: auto;
		bottom: 13vh;
		left: auto;
		right: -3vw;
	}
</style>
