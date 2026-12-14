<script lang="ts">
	// Live lightning over a painted image (the logo, a win banner). The painted bolts, cut out by
	// tools/make-bolts.py (game.bolts), are laid over the art twice: once dimmed, so the painted lightning rests
	// low, and once lit, seen only through a band of light that travels from one end to the other. The lightning
	// lights up at one end and the light runs along it, never just flickering. Fills its parent, which must be positioned.
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const { asset }: { asset: string } = $props();
	const spec = game.bolts;
	const path = spec?.files?.[asset];
	const src = path ? fileUrl(path) : undefined;
	const period = spec?.period ?? 2.8;
</script>

{#if src}
	<span class="bolts" aria-hidden="true" style:--period="{period}s">
		<img class="dim" {src} alt="" draggable="false" />
		<img class="lit" {src} alt="" draggable="false" />
	</span>
{/if}

<style>
	.bolts {
		position: absolute;
		inset: 0;
		pointer-events: none;
	}
	.bolts img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}
	/* the painted bolts at rest: darker, a deep electric blue */
	.dim {
		filter: brightness(0.6) saturate(1.2);
	}
	/* the lit bolts, white-hot with a glow, seen through a band of light that travels from the left end to the
	   right, then starts again from the left */
	.lit {
		filter: brightness(1.7) saturate(1.1) drop-shadow(0 0 4px #9fe0ff) drop-shadow(0 0 10px #3fa8ff);
		-webkit-mask-image: linear-gradient(100deg, transparent 0%, transparent 38%, #000 46%, #000 54%, transparent 62%, transparent 100%);
		mask-image: linear-gradient(100deg, transparent 0%, transparent 38%, #000 46%, #000 54%, transparent 62%, transparent 100%);
		-webkit-mask-size: 300% 100%;
		mask-size: 300% 100%;
		-webkit-mask-repeat: no-repeat;
		mask-repeat: no-repeat;
		animation: travel var(--period) linear infinite;
	}
	@keyframes travel {
		from { -webkit-mask-position: 100% 0; mask-position: 100% 0; }
		to { -webkit-mask-position: 0% 0; mask-position: 0% 0; }
	}
</style>
