<script lang="ts">
	// Gear Jammer: a special spin is called before its reels land. Its picture and name slam in over the board on a painted
	// road sign; the trucker's cab answers behind it (game/road.svelte.ts). Convoy is all four at once.
	import { fileUrl } from '../game/assets';
	import { stateRoad, type SpecialKind } from '../game/road.svelte';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const CALLS: Record<SpecialKind, { name: string; line: string; colour: string }> = {
		horn: { name: 'Air Horn', line: 'Blows low symbols off the board', colour: '#ffb52e' },
		nitro: { name: 'Nitro', line: 'Doubles the Big Rig', colour: '#4fb6ff' },
		hook: { name: 'Tow Hook', line: 'Drags in loaded wilds', colour: '#ff8a2e' },
		load: { name: 'Full Load', line: 'Dumps one symbol by the crate', colour: '#d98a3c' },
		convoy: { name: 'Convoy', line: 'Everything at once', colour: '#ff3b3b' },
	};
	const call = $derived(stateRoad.call);
	const all: SpecialKind[] = ['horn', 'nitro', 'hook', 'load'];
</script>

{#if call}
	{#key call.key}
		<div class="call" class:convoy={call.kind === 'convoy'} style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px" style:--c={CALLS[call.kind].colour} style:--w="{rect.width}px" role="status">
			{#if call.kind === 'horn' || call.kind === 'convoy'}{#each [0, 1, 2] as ring}<i class="ring" style:animation-delay="{ring * 130}ms"></i>{/each}{/if}
			<div class="art">
				{#each call.kind === 'convoy' ? all : [call.kind] as kind, i}<img src={fileUrl(`decor/call-${kind}.webp`)} alt="" draggable="false" style:animation-delay="{i * 70}ms" />{/each}
			</div>
			<div class="sign"><b>{CALLS[call.kind].name}</b><span>{CALLS[call.kind].line}</span></div>
		</div>
	{/key}
{/if}

<style>
	.call { position: absolute; display: grid; align-content: center; justify-items: center; pointer-events: none; z-index: 3; overflow: hidden; border-radius: 6px; background: radial-gradient(ellipse at 50% 45%, color-mix(in srgb, var(--c) 34%, rgba(6, 5, 20, 0.72)), rgba(6, 5, 20, 0.8)); animation: up 130ms ease-out; }
	.art { display: flex; justify-content: center; }
	.art img { width: calc(var(--w) * 0.42); animation: slam 380ms cubic-bezier(0.2, 1.6, 0.4, 1) both, rattle 90ms 380ms linear 5 alternate; }
	.convoy .art img { width: calc(var(--w) * 0.22); }
	.sign { margin-top: calc(var(--w) * 0.01); padding: calc(var(--w) * 0.012) calc(var(--w) * 0.05) calc(var(--w) * 0.02); text-align: center; border-radius: calc(var(--w) * 0.03); background: #14532f; border: calc(var(--w) * 0.009) solid #f4f1e4; outline: calc(var(--w) * 0.007) solid #14532f; box-shadow: 0 calc(var(--w) * 0.012) calc(var(--w) * 0.03) rgba(0, 0, 0, 0.55); animation: drop 340ms 60ms cubic-bezier(0.2, 1.5, 0.4, 1) both; }
	b { display: block; font: 400 calc(var(--w) * 0.125) / 1.05 'Rye', serif; color: #fff; }
	span { font: 700 calc(var(--w) * 0.043) / 1.2 'Barlow Condensed', sans-serif; letter-spacing: 0.03em; color: #ffe9b0; }
	.ring { position: absolute; left: 50%; top: 38%; width: calc(var(--w) * 0.3); aspect-ratio: 1; margin: calc(var(--w) * -0.15); border-radius: 50%; border: calc(var(--w) * 0.012) solid var(--c); opacity: 0; animation: ring 620ms ease-out both; }
	@keyframes up { from { opacity: 0; } }
	@keyframes slam { from { transform: scale(2.4) rotate(-14deg); opacity: 0; } }
	@keyframes rattle { to { translate: 1.2% 0.6%; } }
	@keyframes drop { from { transform: translateY(60%) scale(0.7); opacity: 0; } }
	@keyframes ring { 10% { opacity: 0.9; } to { scale: 4; opacity: 0; } }
	@media (prefers-reduced-motion: reduce) { .art img, .sign, .ring { animation: none; } }
</style>
