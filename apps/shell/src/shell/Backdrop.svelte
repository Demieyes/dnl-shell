<script lang="ts">
	// Behind the bonus start card and the total-win card, as in Vampire Bride: the game's
	// own scene, blurred and dimmed, with a few slow motes of light.
	import { getContext } from '../game/context';
	import { assetUrl } from '../game/assets';

	const context = getContext();
	const upright = $derived(['portrait', 'tablet'].includes(context.stateLayoutDerived.layoutType()));
	const picture = $derived(assetUrl(upright ? 'background.base.portrait' : 'background.base'));
	const motes = Array.from({ length: 14 }, (_, index) => ({
		left: (index * 43 + 9) % 100,
		top: (index * 67 + 13) % 100,
		size: 3 + (index % 3) * 2,
		time: 5 + ((index * 7) % 6),
		delay: -((index * 13) % 9),
	}));
</script>

<div class="backdrop" aria-hidden="true">
	{#if picture}<div class="picture" style:background-image="url({picture})"></div>{/if}
	{#each motes as mote}
		<i
			style:left="{mote.left}%"
			style:top="{mote.top}%"
			style:width="{mote.size}px"
			style:animation-duration="{mote.time}s"
			style:animation-delay="{mote.delay}s"
		></i>
	{/each}
</div>

<style>
	.backdrop {
		position: absolute;
		inset: 0;
		overflow: hidden;
		background: #0b0812;
	}

	.picture {
		position: absolute;
		inset: -5%;
		background: center / cover no-repeat;
		filter: blur(max(1.6vmin, 10px)) brightness(0.3) saturate(0.4);
	}

	i {
		position: absolute;
		aspect-ratio: 1;
		border-radius: 50%;
		background: #ffe9b8;
		box-shadow: 0 0 6px 1px rgba(255, 220, 150, 0.7);
		opacity: 0;
		animation: mote ease-in-out infinite;
	}

	@keyframes mote {
		0%, 100% { opacity: 0; transform: translateY(0); }
		50% { opacity: 0.8; transform: translateY(-3vh); }
	}
</style>
