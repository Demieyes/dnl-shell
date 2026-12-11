<script lang="ts">
	// Life in the scene, after the first Vampire Husband build: rose bushes rooted in the
	// bottom corners that sway, a garland hung over the reel frame on wide screens, and
	// petals drifting down. All of it is optional art (decor/ in the asset manifest) and
	// none of it takes input.
	import { getContext } from '../game/context';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const context = getContext();
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	const wide = $derived(layoutType === 'desktop' || layoutType === 'landscape');
	const bush = assetUrl('decor.bush');
	const garland = assetUrl('decor.garland');

	const petals = Array.from({ length: game.ambient?.petals ?? 0 }, (_, index) => ({
		left: (index * 61 + 7) % 100,
		size: 30 + ((index * 37) % 18),
		fall: 14 + ((index * 53) % 10),
		delay: -((index * 97) % 24),
		drift: index % 2 ? 1 : -1,
	}));
</script>

<div class="ambient" class:wide aria-hidden="true">
	{#each petals as petal}
		<svg
			class="petal"
			viewBox="0 0 64 64"
			style:left="{petal.left}%"
			style:width="{(petal.size * 0.11).toFixed(2)}vmin"
			style:animation-duration="{petal.fall}s"
			style:animation-delay="{petal.delay}s"
			style:--drift={petal.drift}
		>
			<path d="M32 4C60 14 58 50 32 60C8 48 6 16 32 4Z" fill={game.ambient?.petalColor ?? '#d3243e'} stroke="rgba(40,0,10,.55)" stroke-width="2.5" />
		</svg>
	{/each}

	{#if garland && wide}
		<img class="garland" src={garland} alt="" draggable="false" />
	{/if}
	{#if bush}
		<img class="bush left" src={bush} alt="" draggable="false" />
		<img class="bush right" src={bush} alt="" draggable="false" />
	{/if}
</div>

<style>
	.ambient {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.petal {
		position: absolute;
		top: -8%;
		height: auto;
		opacity: 0.9;
		animation: fall linear infinite;
	}

	/* the frame art overhangs the reel window by a twelfth of its width on each side */
	.garland {
		position: absolute;
		width: calc(var(--board-width) * 1.1667 * 0.66);
		left: calc(var(--board-left) + var(--board-width) / 2);
		top: calc(var(--board-top) - var(--board-height) * 0.125);
		transform: translate(-50%, -72%);
		transform-origin: 50% 0;
		animation: hang 7s ease-in-out infinite;
		filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.45));
	}

	.bush {
		position: absolute;
		bottom: -1.5vh;
		height: 36vh;
		width: auto;
		transform-origin: 0 100%;
		animation: sway 9s ease-in-out infinite;
		filter: drop-shadow(0 0 8px rgba(0, 0, 0, 0.4));
	}
	.bush.left {
		left: -2vh;
	}
	.bush.right {
		right: -2vh;
		transform-origin: 50% 100%;
		animation-name: sway-right;
		animation-delay: -4s;
	}

	/* upright screens: the bushes sit just above the bottom row of the control bar */
	.ambient:not(.wide) .bush {
		height: auto;
		width: 44vw;
		bottom: 9.5vh;
	}
	.ambient:not(.wide) .bush.left {
		left: -3vw;
	}
	.ambient:not(.wide) .bush.right {
		right: -3vw;
	}

	@keyframes fall {
		from { transform: translate3d(0, 0, 0) rotate(0deg) scaleY(1); }
		50% { transform: translate3d(calc(var(--drift) * 4vw), 58vh, 0) rotate(200deg) scaleY(0.3); }
		to { transform: translate3d(0, 116vh, 0) rotate(400deg) scaleY(1); }
	}
	@keyframes sway {
		0%, 100% { transform: skewX(0deg) rotate(0deg); }
		50% { transform: skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes sway-right {
		0%, 100% { transform: scaleX(-1) skewX(0deg) rotate(0deg); }
		50% { transform: scaleX(-1) skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes hang {
		0%, 100% { transform: translate(-50%, -72%) rotate(-0.7deg); }
		50% { transform: translate(-50%, -72%) rotate(0.7deg); }
	}
</style>
