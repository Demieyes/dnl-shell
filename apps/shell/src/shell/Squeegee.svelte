<script lang="ts">
	// Round the bonus's two cards. game.foam: a big brass squeegee wipes the card in from the left, foam pushed along in front of it. The card
	// is cut to the blade's own slant: a slanted window slides across while the card in it slides back just as far, so it stands still
	// (two moves the graphics chip does alone; cutting with clip-path repaints the whole card on every frame). game.slash (Ribbit Ronin): his blade
	// crosses the screen and the card opens along the cut, from the line outwards, with the lines of DoorCut.svelte. Other games: the card as it is.
	// (harsh review, 31 Dec 2026: the board and the card faded through one another, two ghosts on one screen)
	import type { Snippet } from 'svelte';
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	const { children }: { children: Snippet } = $props();
	const fall = typeof window === 'undefined' ? 0 : window.innerHeight * 0.6;
	const angle = typeof window === 'undefined' ? 0 : (Math.atan2(fall, -window.innerWidth) * 180) / Math.PI;
	const long = typeof window === 'undefined' ? 0 : Math.hypot(window.innerWidth, fall);
	const clumps = Array.from({ length: 13 }, (_, i) => ({ pic: fileUrl(`decor/foam-${1 + ((i * 2) % 3)}.png`), y: i * 8.4 - 4, x: (i * 37) % 9, size: 19 + ((i * 29) % 9), lag: -((i * 170) % 620) }));
</script>

{#if game.slash}
<div class="opening">{@render children()}</div>
<div class="edge" aria-hidden="true" style:width="{long}px" style:transform="rotate({angle}deg)"><svg viewBox="0 0 1000 40" preserveAspectRatio="none"><path d="M0 20 Q500 -8 1000 20 Q500 48 0 20Z" fill="#14202a" /><path d="M0 20 Q500 0 1000 20 Q500 40 0 20Z" fill="#fff" /></svg></div>
{:else if !game.foam}
{@render children()}
{:else}
<div class="window"><div class="back"><div class="screen">{@render children()}</div></div></div>
<div class="squeegee" aria-hidden="true">
	<div class="lean">
		<i class="wet"></i>
		<i class="rubber"></i>
		<i class="brass"></i>
		{#each clumps as c}<img src={c.pic} alt="" draggable="false" style:top="{c.y}%" style:left="{c.x + 1}vmin" style:width="max({c.size}vmin, {c.size * 0.72}vh)" style:animation-delay="{c.lag}ms" />{/each}
	</div>
</div>
{/if}

<style>
	/* the cut runs from high on his side (20% down, right) to low on the left (80%): first the line, then the card opens from it both ways */
	.opening { position: absolute; inset: 0; z-index: 30; animation: open 560ms cubic-bezier(0.5, 0, 0.2, 1) both; }
	@keyframes open {
		0%, 26% { clip-path: polygon(0 80%, 100% 20%, 100% 20%, 0 80%); }
		100% { clip-path: polygon(0 -60%, 100% -120%, 100% 160%, 0 220%); }
	}
	.edge { position: absolute; left: 100%; top: 20%; height: 0; z-index: 31; transform-origin: 0 0; pointer-events: none; }
	.edge svg { position: absolute; left: 0; top: -1.6vmin; width: 100%; height: 3.2vmin; transform-origin: 0 50%; animation: edge 560ms linear both; }
	@keyframes edge { 0% { transform: scale(0, 1); } 24%, 34% { transform: none; } 62%, 100% { transform: scale(1, 0); } }
	/* the blade's middle runs from a tenth of the screen before its left edge to well past the right one, in step with the window's right edge */
	.squeegee { position: absolute; top: 0; bottom: 0; left: 0; width: 0; z-index: 31; pointer-events: none; animation: cross 860ms cubic-bezier(0.45, 0.05, 0.4, 1) both; }
	@keyframes cross { from { transform: translate3d(-22vw, 0, 0); } to { transform: translate3d(132vw, 0, 0); } }
	.window { position: absolute; top: 0; bottom: 0; left: -40vw; width: 172vw; overflow: hidden; z-index: 30; animation: slide 860ms cubic-bezier(0.45, 0.05, 0.4, 1) both; }
	@keyframes slide { from { transform: translate3d(-154vw, 0, 0) skewX(-8deg); } to { transform: translate3d(0, 0, 0) skewX(-8deg); } }
	.back { position: absolute; inset: 0; animation: stay 860ms cubic-bezier(0.45, 0.05, 0.4, 1) both; }
	@keyframes stay { from { transform: skewX(8deg) translate3d(154vw, 0, 0); } to { transform: skewX(8deg) translate3d(0, 0, 0); } }
	.screen { position: absolute; top: 0; bottom: 0; left: 40vw; width: 100vw; }
	.lean { position: absolute; top: -4%; bottom: -4%; left: 0; transform: skewX(-8deg); }
	i { position: absolute; top: 0; bottom: 0; }
	.wet { right: 0; width: 16vmin; background: linear-gradient(90deg, #d9f8fb00, #d9f8fb80); }
	.rubber { left: -1.5vmin; width: 1.6vmin; background: #2a1c1a; }
	.brass { left: 0; width: 3.4vmin; border: 0.45vmin solid #3a2208; background: linear-gradient(90deg, #8a5a14 0 18%, #e8b23c 18% 46%, #fff0b0 46% 58%, #e8b23c 58% 80%, #a06a18 80%); }
	img { position: absolute; max-width: none; height: auto; animation: churn 620ms ease-in-out infinite alternate; }
	@keyframes churn { from { transform: translate(0, 0) scale(1); } to { transform: translate(1.6vmin, -1.4vmin) scale(1.08, 0.95); } }
</style>
