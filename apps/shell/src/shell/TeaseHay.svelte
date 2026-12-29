<script lang="ts">
	// The slow-spin tease in a barn (game.tease.style 'hay', Dice Yard): hay pours down over the reels still turning, each inside a
	// thick hen-house-yellow frame that thumps. Drawn pieces that only move, in flat colours; it stops the moment the reel is down.
	import { getContext } from '../game/context';
	import { numRows } from '../game/gameConfig';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const context = getContext();
	const reels = $derived(context.stateGame.board.length);
	const from = $derived(context.stateGame.teaseFrom);
	const waiting = $derived(from === null ? [] : Array.from({ length: reels - from }, (_, i) => from + i));
	const cell = $derived(rect.width / reels);
	const straws = Array.from({ length: 13 }, (_, i) => ({ x: 6 + ((i * 37) % 84), turn: ((i * 53) % 150) - 75, long: 30 + ((i * 29) % 26), time: 620 + ((i * 71) % 420), lag: -((i * 97) % 900), tone: ['#ffce18', '#ffe27a', '#e89a10'][i % 3] }));
</script>

{#each waiting as reel (reel)}
	<div class="column" style:left="{rect.left + reel * cell}px" style:top="{rect.top}px" style:width="{cell}px" style:height="{rect.height}px" style:--s="{cell}px" style:--drop="{rect.height + cell * 0.6}px" data-rows={numRows} aria-hidden="true">
		<div class="fall">
			{#each straws as straw}<i style:left="{straw.x}%" style:width="{straw.long}%" style:--t="{straw.turn}deg" style:background={straw.tone} style:animation-duration="{straw.time}ms" style:animation-delay="{straw.lag}ms"></i>{/each}
		</div>
		<b></b>
	</div>
{/each}

<style>
	.column { position: absolute; pointer-events: none; }
	.fall { position: absolute; inset: 0; overflow: hidden; }
	i { position: absolute; top: calc(var(--s) * -0.3); height: calc(var(--s) * 0.055); border: calc(var(--s) * 0.014) solid #120a08; border-radius: calc(var(--s) * 0.03); animation: fall linear infinite; }
	@keyframes fall { from { transform: translateY(0) rotate(var(--t)); } to { transform: translateY(var(--drop)) rotate(calc(var(--t) + 160deg)); } }
	b { position: absolute; inset: 0; box-sizing: border-box; border: calc(var(--s) * 0.06) solid #ffce18; border-radius: calc(var(--s) * 0.12); outline: calc(var(--s) * 0.025) solid #120a08; animation: thump 300ms cubic-bezier(0.3, 0, 0.4, 1) infinite alternate; }
	@keyframes thump { from { transform: scale(0.97, 0.99); } to { transform: scale(1.04, 1.012); } }
	@media (prefers-reduced-motion: reduce) { i { display: none; } b { animation: none; } }
</style>
