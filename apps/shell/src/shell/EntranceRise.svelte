<script lang="ts">
	import Blast from './Blast.svelte';
	import HeroSwing from './HeroSwing.svelte';
	// The entrance after the title screen for a sea game (game.entrance 'rise'), about 3.2 s: the board rises up out
	// of the sea with spray thrown off its edges and bobs to rest; a cannon fires as it settles (a flash and a puff of
	// powder smoke); the logo swings down on its ropes from above; the character slides in from his side; the
	// controls rise. This component draws the spray, the flash and the smoke; Shell moves the board, logo, character
	// and bar with the `entering` class (data-entrance="rise") while stateShell.entering is on.
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { portrait: boolean };
	const props: Props = $props();

	// where the cannon smoke rises: beside the board, on the side away from the character
	const smokeX = $derived(props.portrait ? 78 : game.character.side === 'left' ? 82 : 16);
	// spray: droplets thrown up off the board's bottom edge as it breaks the surface
	const drops = Array.from({ length: 26 }, (_, i) => ({
		x: 22 + (i / 25) * 56 + (Math.random() - 0.5) * 4,
		rise: 18 + Math.random() * 26,
		drift: (Math.random() - 0.5) * 14,
		size: 0.5 + Math.random() * 1.1,
		delay: 520 + Math.random() * 260,
	}));
	const puffs = Array.from({ length: 7 }, (_, i) => ({
		dx: (Math.random() - 0.5) * 10,
		dy: -6 - Math.random() * 14,
		size: 9 + Math.random() * 9,
		delay: 1350 + i * 40,
	}));

	onMount(() => {
		const timers = [
			setTimeout(() => audio.play('sfx.reelstop'), 820),
			...(game.entrance?.hero ? [] : [setTimeout(() => audio.play('sfx.wildland'), 1350)]),
			setTimeout(() => (stateShell.entering = false), game.entrance?.hero ? 4150 : 3300),
		];
		return () => timers.forEach(clearTimeout);
	});
</script>

{#if game.entrance?.hero}<HeroSwing />{/if}
<div class="entrance" aria-hidden="true">
	<div class="dim"></div>
	{#each drops as drop}
		<i
			class="drop"
			style:left="{drop.x}%"
			style:--rise="{-drop.rise}vh"
			style:--drift="{drop.drift}vw"
			style:width="{drop.size}vh"
			style:height="{drop.size}vh"
			style:animation-delay="{drop.delay}ms"
		></i>
	{/each}
	{#if game.fx?.blast}
		<!-- game.fx.blast: the cannon fires a filmed fireball towards the board (Captain Squawk, Dec 2026) -->
		{#if !props.portrait}<Blast x={smokeX} y={60} delay={1340} size={40} flip={smokeX > 50} />{/if}
	{:else if game.fx}
	<div class="flash" style:--x="{smokeX}%"></div>
	{#each puffs as puff}
		<i
			class="puff"
			style:left="{smokeX}%"
			style:--dx="{puff.dx}vw"
			style:--dy="{puff.dy}vh"
			style:width="{puff.size}vh"
			style:height="{puff.size}vh"
			style:animation-delay="{puff.delay}ms"
		></i>
	{/each}
	{/if}
</div>

<style>
	.entrance {
		position: absolute;
		inset: 0;
		pointer-events: none;
		z-index: 5;
		overflow: hidden;
	}
	/* a light dusk over the scene while the board comes up, clearing as it settles */
	.dim {
		position: absolute;
		inset: 0;
		background: linear-gradient(to top, rgba(4, 40, 60, 0.55), rgba(4, 40, 60, 0.15) 60%, rgba(4, 40, 60, 0));
		animation: dim 1700ms ease-out both;
	}
	@keyframes dim {
		0% { opacity: 1; }
		55% { opacity: 1; }
		100% { opacity: 0; }
	}
	.drop {
		position: absolute;
		bottom: 18vh;
		border-radius: 50%;
		background: radial-gradient(circle at 35% 35%, #ffffff, #bfeaf4 55%, rgba(120, 200, 230, 0.6));
		opacity: 0;
		animation: spray 900ms cubic-bezier(0.2, 0.7, 0.4, 1) both;
	}
	@keyframes spray {
		0% { opacity: 0; translate: 0 0; }
		10% { opacity: 1; }
		60% { opacity: 0.9; translate: calc(var(--drift) * 0.7) var(--rise); }
		100% { opacity: 0; translate: var(--drift) calc(var(--rise) * 0.4); }
	}
	.flash {
		position: absolute;
		inset: 0;
		opacity: 0;
		background: radial-gradient(circle at var(--x) 62%, #fff6d0, rgba(255, 190, 90, 0.75) 10%, rgba(255, 140, 40, 0) 34%);
		animation: flash 520ms 1340ms ease-out both;
	}
	@keyframes flash {
		0% { opacity: 0; }
		12% { opacity: 1; }
		100% { opacity: 0; }
	}
	.puff {
		position: absolute;
		top: 58%;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(235, 232, 225, 0.85), rgba(200, 196, 188, 0.5) 55%, rgba(200, 196, 188, 0));
		opacity: 0;
		translate: -50% -50%;
		animation: puff 1600ms ease-out both;
	}
	@keyframes puff {
		0% { opacity: 0; scale: 0.3; }
		12% { opacity: 0.95; }
		100% { opacity: 0; scale: 2.2; translate: calc(-50% + var(--dx)) calc(-50% + var(--dy)); }
	}
	@media (prefers-reduced-motion: reduce) {
		.drop, .puff, .flash { display: none; }
	}
</style>
