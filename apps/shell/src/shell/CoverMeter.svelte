<script lang="ts">
	// Bad Ink's Cover-Up (the maths' `coverUp` event): the five bottle colours in the order they get covered, on the frame's
	// edge. A covered colour is splashed with ink and tagged WILD; the one a needle covers next is ringed and tagged NEXT, so
	// the player can see what one more needle would turn wild (Dylan, 29 Dec 2026: "they feel they only need one more symbol
	// turned into a wild for a huge win"). Once all five are covered the win multiplier takes the last place and grows.
	// The bottles are the game's own symbol pictures; the splash is drawn in code.
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	const { rect, portrait = false }: { rect: { left: number; top: number; width: number; height: number }; portrait?: boolean } = $props();
	const order = game.coverUp?.order ?? [];
	const cover = $derived(stateShell.cover);
	const size = $derived(Math.max(30, rect.width * (portrait ? 0.098 : 0.085)));
	const next = $derived(order.find((id) => !cover?.covered.includes(id)));
	const all = $derived(Boolean(cover) && order.every((id) => cover!.covered.includes(id)));
	// on a computer it sits on the frame's top edge (the wall above the board is free); on a phone held upright the logo is
	// there, so it hangs from the bottom edge, its right end at the frame's right end: he stands under the left of the board
	const left = $derived(rect.left + rect.width * (portrait ? 1 : 0.5));
	const top = $derived(portrait ? rect.top + rect.height : rect.top);
</script>

{#if cover}
	<div class="meter" class:portrait style:left="{left}px" style:top="{top}px" style:--s="{size}px" role="img" aria-label="{cover.covered.length} of {order.length} bottle colours covered, win multiplier {cover.multiplier}">
		<span class="word">{all ? 'All covered' : (game.coverUp?.label ?? 'Covered')}</span>
		{#each order as id (id)}
			{@const on = cover.covered.includes(id)}
			{#key cover.fresh.includes(id) ? cover.key : 0}
				<div class="bottle" class:on class:next={id === next} class:new={cover.fresh.includes(id)}>
					<img src={fileUrl(`symbols/${id}.png`)} alt="" draggable="false" />
					{#if on}
						<svg class="splat" viewBox="0 0 100 100" aria-hidden="true">
							<path d="M50 8c7 0 9 9 15 11s14-6 19-1-4 13-2 19 12 7 12 14-10 8-12 14 6 14 1 19-13-3-19-1-8 11-15 11-8-9-14-11-14 5-19 0 3-13 1-19-12-7-12-14 10-8 12-14-6-14-1-19 13 3 19 1 8-10 15-10z" />
							<circle cx="12" cy="20" r="5" /><circle cx="91" cy="78" r="4" /><circle cx="84" cy="12" r="3" />
						</svg>
						<i>WILD</i>
					{:else if id === next}
						<b>NEXT</b>
					{/if}
				</div>
			{/key}
		{/each}
		{#if all || cover.multiplier > 1}
			{#key cover.grew ? cover.key : 0}
				<span class="mult" class:new={cover.grew}>x{cover.multiplier}</span>
			{/key}
		{/if}
	</div>
{/if}

<style>
	.meter { position: absolute; z-index: 5; display: flex; align-items: center; gap: calc(var(--s) * 0.14); padding: calc(var(--s) * 0.12) calc(var(--s) * 0.4); transform: translate(-50%, -78%); border-radius: calc(var(--s) * 0.5); background: #140c18ee; border: calc(var(--s) * 0.05) solid #ff2f92; box-shadow: 0 calc(var(--s) * 0.08) calc(var(--s) * 0.3) #000a; pointer-events: none; animation: drop 420ms cubic-bezier(0.2, 1.4, 0.4, 1) both; }
	.meter.portrait { transform: translate(-100%, 2%); }
	.word { margin-right: calc(var(--s) * 0.26); font-family: 'Titan One', sans-serif; font-size: calc(var(--s) * 0.34); line-height: 1; letter-spacing: 0.02em; color: #ffe9f4; text-transform: uppercase; white-space: nowrap; }
	.bottle { position: relative; width: var(--s); height: var(--s); }
	.bottle img { width: 100%; height: 100%; object-fit: contain; filter: saturate(0.7) brightness(0.78); transition: filter 300ms; }
	.bottle.next img { filter: none; animation: nudge 1.3s ease-in-out infinite; }
	.bottle.next::before { content: ''; position: absolute; inset: -6%; border-radius: 50%; border: calc(var(--s) * 0.05) dashed #ffd23f; animation: turn 6s linear infinite; }
	.bottle.on img { filter: saturate(0.9) brightness(0.8); }
	.splat { position: absolute; inset: 4%; width: 92%; height: 92%; overflow: visible; fill: #ff2f92; stroke: #5a0a3a; stroke-width: 3; opacity: 0.93; filter: drop-shadow(0 0 calc(var(--s) * 0.12) #ff2f92aa); }
	i, b { position: absolute; left: 50%; font-family: 'Titan One', sans-serif; font-style: normal; font-weight: 400; line-height: 1; white-space: nowrap; transform: translateX(-50%); }
	i { top: 50%; font-size: calc(var(--s) * 0.3); color: #fff8d6; text-shadow: 0 calc(var(--s) * 0.03) 0 #5a0a3a, 0 0 calc(var(--s) * 0.08) #5a0a3a; transform: translate(-50%, -50%) rotate(-8deg); }
	b { bottom: -18%; padding: calc(var(--s) * 0.03) calc(var(--s) * 0.1); border-radius: calc(var(--s) * 0.1); font-size: calc(var(--s) * 0.22); color: #2a1408; background: #ffd23f; }
	.bottle.new .splat { animation: splash 520ms cubic-bezier(0.2, 1.6, 0.4, 1) both; }
	.bottle.new i { animation: stamp 520ms 160ms cubic-bezier(0.2, 1.6, 0.4, 1) both; }
	.mult { margin-left: calc(var(--s) * 0.1); font-family: 'Titan One', sans-serif; font-size: calc(var(--s) * 0.78); line-height: 1; color: #ffd23f; text-shadow: 0 calc(var(--s) * 0.05) 0 #5a0a3a, 0 0 calc(var(--s) * 0.2) #ff2f92; }
	.mult.new { animation: grow 700ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	@keyframes drop { from { opacity: 0; scale: 0.7; } }
	@keyframes nudge { 50% { transform: translateY(-7%) rotate(-5deg); } }
	@keyframes turn { to { rotate: 360deg; } }
	@keyframes splash { 0% { scale: 0.1; opacity: 0; } 55% { scale: 1.5; opacity: 1; } }
	@keyframes stamp { 0% { scale: 2.6; opacity: 0; } }
	@keyframes grow { 0% { scale: 0.6; } 40% { scale: 2.2; rotate: -10deg; } }
	@media (prefers-reduced-motion: reduce) { .meter, .bottle img, .bottle::before, .splat, i, .mult { animation: none !important; } }
</style>
