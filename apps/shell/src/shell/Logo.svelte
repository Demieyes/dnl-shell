<script lang="ts">
	// Game logo in a top corner: the corner away from the character on wide
	// screens, centred above the reels on upright ones.
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const logo = assetUrl('title.logo');
</script>

<div class="logo" data-corner={game.character.side === 'left' ? 'right' : 'left'}>
	{#if logo}
		<img src={logo} alt={game.title} draggable="false" />
	{:else}
		<span class="display">{game.title}</span>
	{/if}
</div>

<style>
	.logo {
		position: absolute;
		/* clear of the clock and studio name in the top corners */
		top: calc(14 * var(--u) + 22px);
		width: calc(300 * var(--u));
		pointer-events: none;
	}

	.logo[data-corner='left'] {
		left: calc(22 * var(--u));
	}

	.logo[data-corner='right'] {
		right: calc(22 * var(--u));
	}

	:global(.dnl[data-layout='portrait']) .logo,
	:global(.dnl[data-layout='tablet']) .logo {
		left: 50%;
		right: auto;
		top: calc(var(--board-top) - 56 * var(--u) - 268 * var(--u));
		width: calc(560 * var(--u));
		transform: translateX(-50%);
	}

	img {
		display: block;
		width: 100%;
		height: auto;
	}

	span {
		font-size: calc(40 * var(--u));
	}
</style>
