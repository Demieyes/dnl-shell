<script lang="ts">
	// The slow-spin tease in a barn (game.tease.style 'hay', Dice Yard): hay pours down over the reels still turning, each inside a
	// thick hen-house-yellow frame that thumps. The eggs already down jump in the spotlight (the rest goes dark) and a sign counts the eggs still wanted.
	// Drawn pieces that only move, in flat colours; it stops the moment the reel is down.
	import { getContext } from '../game/context';
	import { game, numRows } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { sweat } from '../game/yard.svelte';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const context = getContext();
	const reels = $derived(context.stateGame.board.length);
	const from = $derived(context.stateGame.teaseFrom);
	const waiting = $derived(from === null ? [] : Array.from({ length: reels - from }, (_, i) => from + i));
	const down = $derived(
		from === null ? [] : context.stateGame.board.slice(0, from).flatMap((reel, reelIndex) => Array.from({ length: numRows }, (_, row) => ({ reel: reelIndex, row, egg: Boolean(reel.reelState.symbols[row + 1]?.rawSymbol?.scatter) }))),
	);
	const need = $derived(game.bonus.triggerCount - down.filter((at) => at.egg).length);
	// he leans in as soon as he is free, whatever he was up to
	const teasing = $derived(from !== null);
	$effect(() => (teasing ? sweat() : undefined));
	const picture = fileUrl('symbols/S.png');
	const cell = $derived(rect.width / reels);
	const straws = Array.from({ length: 13 }, (_, i) => ({ x: 6 + ((i * 37) % 84), turn: ((i * 53) % 150) - 75, long: 30 + ((i * 29) % 26), time: 620 + ((i * 71) % 420), lag: -((i * 97) % 900), tone: ['#ffce18', '#ffe27a', '#e89a10'][i % 3] }));
</script>

{#each down as at (`${at.reel}:${at.row}`)}
	<div class="down" class:egg={at.egg} style:left="{rect.left + at.reel * cell}px" style:top="{rect.top + (at.row * rect.height) / numRows}px" style:width="{cell}px" style:height="{rect.height / numRows}px" aria-hidden="true">
		{#if at.egg}<img src={picture} alt="" style:animation-delay="{at.reel * -90}ms" />{/if}
	</div>
{/each}
{#if from !== null}
	{#key need}<span class="need" style:left="{rect.left + rect.width / 2}px" style:top="{rect.top - cell * 0.04}px" style:--s="{cell}px" aria-hidden="true">{need > 0 ? `${need} MORE!` : 'BONUS!'}</span>{/key}
{/if}
{#each waiting as reel (reel)}
	<div class="column" style:left="{rect.left + reel * cell}px" style:top="{rect.top}px" style:width="{cell}px" style:height="{rect.height}px" style:--s="{cell}px" style:--drop="{rect.height + cell * 0.6}px" data-rows={numRows} aria-hidden="true">
		<div class="fall">
			{#each straws as straw}<i style:left="{straw.x}%" style:width="{straw.long}%" style:--t="{straw.turn}deg" style:background={straw.tone} style:animation-duration="{straw.time}ms" style:animation-delay="{straw.lag}ms"></i>{/each}
		</div>
		<b></b>
	</div>
{/each}

<style>
	.down { position: absolute; pointer-events: none; background: #1a0808b0; }
	.down.egg { background: none; }
	.down img { position: absolute; inset: -9%; width: 118%; height: 118%; object-fit: contain; transform-origin: 50% 90%; animation: jump 260ms ease-in-out infinite alternate; }
	@keyframes jump { from { transform: scale(1.06, 0.92) rotate(-4deg); } to { transform: translateY(-6%) scale(0.97, 1.06) rotate(4deg); } }
	.need { position: absolute; translate: -50% -50%; white-space: nowrap; pointer-events: none; z-index: 1; font: 400 calc(var(--s) * 0.6) / 1 'Titan One', sans-serif; color: #ffce18; -webkit-text-stroke: calc(var(--s) * 0.14) #120a08; paint-order: stroke fill; animation: need 420ms cubic-bezier(0.3, 1.6, 0.5, 1) both; }
	@keyframes need { from { transform: scale(2.2) rotate(-8deg); opacity: 0; } to { transform: rotate(-3deg); } }
	.column { position: absolute; pointer-events: none; }
	.fall { position: absolute; inset: 0; overflow: hidden; }
	i { position: absolute; top: calc(var(--s) * -0.3); height: calc(var(--s) * 0.055); border: calc(var(--s) * 0.014) solid #120a08; border-radius: calc(var(--s) * 0.03); animation: fall linear infinite; }
	@keyframes fall { from { transform: translateY(0) rotate(var(--t)); } to { transform: translateY(var(--drop)) rotate(calc(var(--t) + 160deg)); } }
	b { position: absolute; inset: 0; box-sizing: border-box; border: calc(var(--s) * 0.06) solid #ffce18; border-radius: calc(var(--s) * 0.12); outline: calc(var(--s) * 0.025) solid #120a08; animation: thump 300ms cubic-bezier(0.3, 0, 0.4, 1) infinite alternate; }
	@keyframes thump { from { transform: scale(0.97, 0.99); } to { transform: scale(1.04, 1.012); } }
	@media (prefers-reduced-motion: reduce) { i { display: none; } b { animation: none; } }
</style>
