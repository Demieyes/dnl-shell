<script lang="ts">
	// The scene wipe into and out of the bonus, in three depth layers: a swarm of the game's
	// flyer (decor/flyer.png) crosses the screen over a quick fade to dark, the scene changes
	// underneath, and the swarm clears. Without flyer art it is the fade alone.
	import { assetUrl } from '../game/assets';
	import { WIPE_MS } from './stateShell.svelte';

	const flyer = assetUrl('decor.flyer');
	const LAYERS = [
		{ size: 20, shade: 0.42, count: 26 },
		{ size: 27, shade: 0.7, count: 20 },
		{ size: 36, shade: 1, count: 15 },
	];
	const pieces = flyer
		? LAYERS.flatMap((layer, depth) =>
				Array.from({ length: layer.count }, (_, index) => {
					const seed = depth * 100 + index;
					return {
						size: layer.size,
						shade: layer.shade,
						start: -30 - ((seed * 61) % 170),
						top: ((seed * 37) % 130) - 15,
						rise: ((seed * 53) % 50) - 25,
						flap: 110 + ((seed * 29) % 60),
						tilt: ((seed * 17) % 28) - 14,
					};
				}),
			)
		: [];
</script>

<div class="wipe" style:--ms="{WIPE_MS}ms" aria-hidden="true">
	<div class="dark"></div>
	{#each pieces as piece}
		<i
			style:--start="{piece.start}vw"
			style:--rise="{piece.rise}vh"
			style:top="{piece.top}vh"
			style:width="{piece.size}vmax"
			style:rotate="{piece.tilt}deg"
			style:filter="brightness({piece.shade})"
		><b style:background-image="url({flyer})" style:animation-duration="{piece.flap * 4}ms"></b></i>
	{/each}
</div>

<style>
	.wipe {
		position: absolute;
		inset: 0;
		z-index: 36;
		overflow: hidden;
		pointer-events: none;
	}

	.dark {
		position: absolute;
		inset: 0;
		background: #07030d;
		animation: dark var(--ms) linear both;
	}

	i {
		position: absolute;
		left: 0;
		aspect-ratio: 1;
		animation: cross var(--ms) linear both;
	}

	/* four flap frames in a 2 by 2 sheet, played forward and back */
	b {
		position: absolute;
		inset: 0;
		background-size: 200% 200%;
		animation: flap steps(1) infinite;
	}

	@keyframes cross {
		from { transform: translate3d(var(--start), 0, 0); }
		to { transform: translate3d(calc(var(--start) + 330vw), var(--rise), 0); }
	}
	@keyframes dark {
		0%, 100% { opacity: 0; }
		25%, 75% { opacity: 0.96; }
	}
	@keyframes flap {
		0% { background-position: 0 0; }
		17% { background-position: 100% 0; }
		34% { background-position: 0 100%; }
		50% { background-position: 100% 100%; }
		67% { background-position: 0 100%; }
		84% { background-position: 100% 0; }
	}
</style>
