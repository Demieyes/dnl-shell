<script lang="ts">
	// Game logo in a top corner: the corner away from the character on wide
	// screens, centred above the reels on upright ones.
	import { game } from '../game/gameConfig';
	import LogoArt from './LogoArt.svelte';
	// the lettering's own shape, so on an upright screen it can shrink to the room above the board
	let w = $state(0);
	let h = $state(0);
	const ratio = $derived(w && h ? w / h : 2);
</script>

<div class="logo" bind:clientWidth={w} bind:clientHeight={h} style:--ratio={ratio} style:--logo-wide={game.logoWide ?? 300} data-corner={game.road ? 'cab' : game.character.side === 'left' ? 'right' : 'left'}>
	<LogoArt />
</div>

<style>
	.logo {
		position: absolute;
		/* clear of the clock and studio name in the top corners */
		top: calc(14 * var(--u) + 22px);
		width: calc(var(--logo-wide) * var(--u));
		pointer-events: none;
	}

	.logo[data-corner='left'] {
		left: calc(22 * var(--u));
	}

	/* Gear Jammer: over the truck beside the board */
	.logo[data-corner='cab'] {
		top: calc(8 * var(--u) + 18px);
		left: calc((var(--board-left) + var(--board-width) * 1.05 + 100vw) / 2);
		transform: translateX(-50%);
	}
	/* a phone on its side: small enough to clear his hat */
	@media (min-aspect-ratio: 2/1) { .logo[data-corner='cab'] { width: calc(var(--logo-wide) * 0.76 * var(--u)); } }

	.logo[data-corner='right'] {
		right: calc(22 * var(--u));
	}

	:global(.dnl[data-layout='portrait']) .logo,
	:global(.dnl[data-layout='tablet']) .logo {
		left: 50%;
		right: auto;
		/* between the clock line and the frame: a short phone cut its top off (final review, Dec 2026) */
		--foot: calc(var(--board-top) - var(--board-height) * 0.05);
		--wide: min(560 * var(--u), (var(--foot) - 20px) * var(--ratio));
		top: calc(var(--foot) - var(--wide) / var(--ratio));
		width: calc(var(--wide));
		transform: translateX(-50%);
	}

</style>
