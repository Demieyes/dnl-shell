<script lang="ts">
	// One full-figure character beside the reels, same scale and placement in
	// every game. Clips are video with transparency; with no clips the poster
	// stands in so the layout can be judged before the character is animated.
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	const poster = assetUrl('character.poster');
	const clips = {
		idle: assetUrl('character.idle'),
		win: assetUrl('character.win'),
		bonus: assetUrl('character.bonus') ?? assetUrl('character.win'),
		bigwin: assetUrl('character.bigwin') ?? assetUrl('character.win'),
	};

	const src = $derived(clips[stateShell.characterClip] ?? clips.idle);
	const looping = $derived(stateShell.characterClip === 'idle' || src === clips.idle);
	let reacting = $state(false);

	const backToIdle = () => {
		stateShell.characterClip = 'idle';
	};

	// Without a reaction clip the poster gives a short bounce instead.
	$effect(() => {
		if (stateShell.characterClip === 'idle') return;
		if (clips[stateShell.characterClip]) return;
		reacting = true;
		const timeout = setTimeout(() => {
			reacting = false;
			backToIdle();
		}, 700);
		return () => clearTimeout(timeout);
	});
</script>

<div class="character" data-side={game.character.side} class:reacting>
	{#if src}
		{#key src}
			<video {src} {poster} autoplay muted playsinline loop={looping} onended={backToIdle}></video>
		{/key}
	{:else if poster}
		<img src={poster} alt="" draggable="false" />
	{/if}
</div>

<style>
	.character {
		position: absolute;
		/* 900 x 1400 art, feet level with the bottom of the reel frame */
		height: calc(660 * var(--u));
		aspect-ratio: 900 / 1400;
		top: calc(var(--board-top) + var(--board-height) + 56 * var(--u) - 660 * var(--u));
		pointer-events: none;
	}

	.character[data-side='left'] {
		/* overlaps the frame slightly, as a cape or sleeve would */
		left: calc(var(--board-left) - 62 * var(--u) - 660 * var(--u) * 900 / 1400 + 34 * var(--u));
	}

	.character[data-side='right'] {
		left: calc(var(--board-left) + var(--board-width) + 62 * var(--u) - 34 * var(--u));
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
