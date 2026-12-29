<script lang="ts">
	// Each bonus with a look of its own (game.bonus.looks, first used by Wicker Husband): its light over the scene, things
	// drifting in the air, string lights, and the board's frame in its colour. All CSS, no art files.
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	const { layer, rect }: { layer: 'back' | 'front'; rect: { left: number; top: number; width: number; height: number } } = $props();
	const look = $derived(stateShell.scene === 'bonus' && stateShell.bonusTier ? game.bonus.looks?.[stateShell.bonusTier] : undefined);
	const air = Array.from({ length: 30 }, () => ({ x: Math.random() * 100, y: Math.random() * 100, s: 0.5 + Math.random(), t: 5 + Math.random() * 7, d: -Math.random() * 12, dx: (Math.random() - 0.5) * 16, r: Math.random() * 360 }));
	const bulbs = Array.from({ length: 23 }, (_, i) => ({ x: (i / 22) * 100, y: 3.2 + Math.abs(Math.sin((i / 22) * Math.PI * 3)) * 6, c: ['#ffd24a', '#ff6a4a', '#6ad8ff', '#9be05a'][i % 4], d: -Math.random() * 3 }));
	// the frame's own thickness, from the art (game.frameArt)
	const edge = $derived(game.frameArt ? (game.frameArt.window[0] / game.frameArt.window[2]) * rect.width : rect.width * 0.03);
</script>

{#if look}
	<div class="look {layer}" style:--c={look.color} style:--a={look.accent} aria-hidden="true">
		{#if layer === 'back'}
			<div class="light" style:background={look.light}></div>
			{#if look.stringLights}
				{#each bulbs as bulb}<i class="bulb" style:left="{bulb.x}%" style:top="{bulb.y}%" style:--b={bulb.c} style:animation-delay="{bulb.d}s"></i>{/each}
			{/if}
			{#each air as bit}
				<i class={look.air} style:left="{bit.x}%" style:top="{look.air === 'embers' ? 104 : bit.y}%" style:--s={bit.s} style:--dx="{bit.dx}vw" style:--r="{bit.r}deg" style:animation-duration="{bit.t}s" style:animation-delay="{bit.d}s"></i>
			{/each}
		{:else}
			<!-- a plain box frame is dyed and lit in the bonus's colour. A painted frame with ornaments (frameDye: false) gets no box at
			     all: an outline that does not follow its shape reads as an extra frame round the reels (Engine's Discord on Captain
			     Squawk, 29 Dec 2026). The painted frame itself takes the bonus's colour instead (BoardFrame). -->
			{#if game.frameDye !== false}
				<div class="frame" style:left="{rect.left - edge}px" style:top="{rect.top - edge}px" style:width="{rect.width + edge * 2}px" style:height="{rect.height + edge * 2}px" style:border-width="{edge}px"></div>
				<div class="glow" style:left="{rect.left - edge}px" style:top="{rect.top - edge}px" style:width="{rect.width + edge * 2}px" style:height="{rect.height + edge * 2}px"></div>
			{/if}
		{/if}
	</div>
{/if}

<style>
	.look { position: absolute; inset: 0; overflow: hidden; pointer-events: none; animation: in 900ms ease both; }
	/* the front layer must not be a group of its own, or the frame's dye cannot blend with the wood under it */
	.look.front { animation: none; overflow: visible; }
	.light { position: absolute; inset: 0; }
	.frame { position: absolute; box-sizing: border-box; border: solid var(--c); border-radius: 12px; mix-blend-mode: color; }
	.glow { position: absolute; box-sizing: border-box; border-radius: 12px; box-shadow: 0 0 0 2px var(--c), 0 0 26px 3px var(--c); animation: breathe 2.6s ease-in-out infinite alternate; }
	i { position: absolute; display: block; }
	.straw { width: calc(var(--s) * 2.6vmin); height: calc(var(--s) * 0.35vmin); border-radius: 9px; background: linear-gradient(90deg, #ffe39a, #d99a3a); opacity: 0; animation: drift linear infinite; }
	.fireflies { width: calc(var(--s) * 0.9vmin); height: calc(var(--s) * 0.9vmin); border-radius: 50%; background: #f6ff9a; box-shadow: 0 0 1.4vmin 0.5vmin #d8ff5a; opacity: 0; animation: wander ease-in-out infinite; }
	.embers { width: calc(var(--s) * 0.8vmin); height: calc(var(--s) * 0.8vmin); border-radius: 50%; background: #ffd27a; box-shadow: 0 0 1.2vmin 0.35vmin #ff5a1e; animation: rise linear infinite; }
	.bulb { width: 1.3vmin; height: 1.7vmin; border-radius: 50%; background: #fff8dc; box-shadow: 0 0 2.2vmin 0.9vmin var(--b); animation: twinkle 2.4s ease-in-out infinite alternate; }
	@keyframes in { from { opacity: 0; } }
	@keyframes breathe { from { opacity: 0.55; } }
	@keyframes twinkle { from { opacity: 0.55; } }
	@keyframes drift { 0% { transform: translate(-6vw, -4vh) rotate(var(--r)); opacity: 0; } 20%, 75% { opacity: 0.8; } 100% { transform: translate(calc(var(--dx) + 14vw), 26vh) rotate(calc(var(--r) + 260deg)); opacity: 0; } }
	@keyframes wander { 0%, 100% { transform: translate(0, 0); opacity: 0; } 25% { opacity: 1; } 50% { transform: translate(var(--dx), -7vh); opacity: 0.15; } 75% { transform: translate(calc(var(--dx) * 0.4), 4vh); opacity: 0.9; } }
	@keyframes rise { 0% { transform: translate(0, 0); opacity: 1; } 100% { transform: translate(var(--dx), -112vh); opacity: 0; } }
	@media (prefers-reduced-motion: reduce) { i { animation: none !important; } }
</style>
