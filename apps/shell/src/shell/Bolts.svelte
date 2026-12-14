<script lang="ts">
	// Live lightning over a painted image (the logo, a win banner): the game's bolt strip for that image
	// (game.bolts, cut from the art by tools/make-bolts.py) plays over it frame by frame, so the painted bolts
	// flicker, crawl and flare. Fills its parent, which must be positioned.
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const { asset }: { asset: string } = $props();
	const spec = game.bolts;
	const path = spec?.files?.[asset];
	const src = path ? fileUrl(path) : undefined;
	const frames = spec?.frames ?? 6;
	const fps = spec?.fps ?? 12;
</script>

{#if src}
	<span class="bolts" aria-hidden="true">
		<img {src} alt="" draggable="false" style:width="{frames * 100}%" style:--frames={frames} style:animation-duration="{frames / fps}s" />
	</span>
{/if}

<style>
	.bolts {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
		/* a brighter flare now and then, on an uneven beat */
		animation: flare 2.3s steps(1) infinite;
		mix-blend-mode: screen;
	}
	.bolts img {
		display: block;
		height: 100%;
		max-width: none;
		animation: run linear infinite;
		animation-timing-function: steps(var(--frames));
	}
	@keyframes run {
		from { transform: translateX(0); }
		to { transform: translateX(-100%); }
	}
	@keyframes flare {
		0%, 61%, 66%, 100% { filter: none; opacity: 1; }
		62% { filter: brightness(1.8) drop-shadow(0 0 6px #8fd8ff); }
		64% { filter: brightness(1.4); opacity: 0.7; }
	}
</style>
