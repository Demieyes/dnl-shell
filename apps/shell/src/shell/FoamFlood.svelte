<script lang="ts">
	// Full Service (game.foam): painted car wash foam drops over the whole screen in two sheets, holds, and slides off the bottom, with
	// soap bubbles drifting up after it. Covered from about 40% to 58% of its time: the scene changes, or the board comes in, behind it.
	import { foamCurtains, foamEdge } from './foam';

	const { ms = 1900 }: { ms?: number } = $props();
	const edge = foamEdge();
	const tall = window.innerHeight * 1.12 + edge * 2;
	const bubbles = Array.from({ length: 22 }, (_, i) => ({ x: (i * 41) % 100, y: 20 + ((i * 29) % 80), size: 2 + ((i * 17) % 50) / 10, lag: 0.42 + ((i * 13) % 20) / 60, side: ((i * 23) % 16) - 8 }));
	const put = (node: HTMLElement, which: 'back' | 'front') => {
		foamCurtains().then((made) => {
			if (!made) return;
			const pic = made[which];
			pic.style.cssText = 'width:100%;height:100%;display:block';
			node.append(pic);
		});
	};
</script>

<div class="flood" style:--ms="{ms}ms" style:--in="{-tall - 20}px" style:--cover="{-edge - window.innerHeight * 0.06}px" style:--out="{window.innerHeight + 20}px" aria-hidden="true">
	<div class="sheet back" style:height="{tall}px" use:put={'back'}></div>
	<div class="sheet" style:height="{tall}px" use:put={'front'}></div>
	{#each bubbles as b}<i style:left="{b.x}%" style:top="{b.y}%" style:width="{b.size}vmin" style:height="{b.size}vmin" style:--side="{b.side}vw" style:animation-delay="{ms * b.lag}ms"></i>{/each}
</div>

<style>
	.flood { position: absolute; inset: 0; overflow: hidden; pointer-events: none; }
	.sheet { position: absolute; left: 0; top: 0; width: 100%; will-change: transform; animation: pour var(--ms) both; }
	.sheet.back { animation-duration: calc(var(--ms) * 1.05); animation-name: pourback; }
	@keyframes pour {
		0%, 5% { transform: translate3d(0, var(--in), 0); animation-timing-function: cubic-bezier(0.4, 0, 0.5, 1); }
		41% { transform: translate3d(0, var(--cover), 0); animation-timing-function: linear; }
		57% { transform: translate3d(0, calc(var(--cover) + 2.5vh), 0); animation-timing-function: cubic-bezier(0.6, 0, 0.85, 0.7); }
		100% { transform: translate3d(0, var(--out), 0); }
	}
	@keyframes pourback {
		0% { transform: translate3d(0, var(--in), 0); animation-timing-function: cubic-bezier(0.4, 0, 0.5, 1); }
		36% { transform: translate3d(0, var(--cover), 0); animation-timing-function: linear; }
		54% { transform: translate3d(0, calc(var(--cover) + 2.5vh), 0); animation-timing-function: cubic-bezier(0.6, 0, 0.85, 0.7); }
		96%, 100% { transform: translate3d(0, var(--out), 0); }
	}
	i { position: absolute; border-radius: 50%; opacity: 0; border: 0.18vmin solid #ffffffcc; background: radial-gradient(circle at 32% 28%, #fff 0 7%, #ffffff55 12%, #bfeaf422 45%, #ff9fd455 78%, #7fe3f266 100%); animation: rise 1500ms ease-out both; }
	@keyframes rise { 0% { opacity: 0; transform: scale(0.3); } 18% { opacity: 1; } 80% { opacity: 0.9; } 100% { opacity: 0; transform: translate(var(--side), -34vh) scale(1.1); } }
	@media (prefers-reduced-motion: reduce) { i { display: none; } }
</style>
