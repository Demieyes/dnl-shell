<script lang="ts">
	// Seven Dead Husbands' change of scene (game.wipe.curtains): two painted velvet curtains are drawn shut across the screen, the scene
	// changes behind them, and they are drawn open again. One ready-made picture in two halves that only slide and gather (no fade, no black).
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	const { ms }: { ms: number } = $props();
	const upright = window.innerHeight > window.innerWidth;
	const art = fileUrl(upright ? game.wipe!.curtains!.replace('.webp', '.portrait.webp') : game.wipe!.curtains!);
</script>

<div class="curtains" style:--ms="{ms}ms" aria-hidden="true">
	<i class="left" style:background-image="url({art})"></i><i class="right" style:background-image="url({art})"></i>
</div>

<style>
	.curtains { position: absolute; inset: 0; overflow: hidden; }
	/* (a hair over half each, so no line of light stands between them) */
	i { position: absolute; top: -1%; bottom: -1%; width: 51%; background-size: 196.1% 100%; will-change: transform; animation: var(--ms) both; }
	.left { left: 0; background-position: 0 0; transform-origin: 0 50%; animation-name: left; }
	.right { right: 0; background-position: 100% 0; transform-origin: 100% 50%; animation-name: right; }
	/* drawn by a cord: quick to start, easing as they meet; gathered (narrower) while they travel; a small swing as they meet */
	@keyframes left {
		0% { transform: translate3d(-101%, 0, 0) scaleX(0.62); animation-timing-function: cubic-bezier(0.35, 0.1, 0.3, 1); }
		36% { transform: none; }
		41% { transform: scaleX(1.012); }
		47%, 60% { transform: none; animation-timing-function: cubic-bezier(0.6, 0, 0.75, 0.55); }
		100% { transform: translate3d(-101%, 0, 0) scaleX(0.55); }
	}
	@keyframes right {
		0% { transform: translate3d(101%, 0, 0) scaleX(0.62); animation-timing-function: cubic-bezier(0.35, 0.1, 0.3, 1); }
		36% { transform: none; }
		41% { transform: scaleX(1.012); }
		47%, 60% { transform: none; animation-timing-function: cubic-bezier(0.6, 0, 0.75, 0.55); }
		100% { transform: translate3d(101%, 0, 0) scaleX(0.55); }
	}
</style>
