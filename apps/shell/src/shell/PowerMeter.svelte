<script lang="ts">
	// Cauldron Queen's bonus: how strong her next spell is (the maths' `power` event), as five flasks on the bottom
	// edge of the frame (the top edge touches the top of the screen on a computer). Each spell she casts fills the next one. Drawn in code, no art files.
	import { stateShell } from './stateShell.svelte';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const power = $derived(stateShell.power);
	const size = $derived(Math.max(15, rect.width * 0.04));
	const COLORS = ['#7de04a', '#3fd7c4', '#b06bff', '#ff5fb8', '#ffb52e'];
</script>

{#if power && stateShell.scene === 'bonus'}
	<div class="meter" style:left="{rect.left + rect.width / 2}px" style:top="{rect.top + rect.height}px" style:--s="{size}px" role="img" aria-label="Spell power {power.now} of 5">
		<span>{power.now >= 5 ? 'Max power' : 'Spell power'}</span>
		{#each COLORS as color, i (i)}
			{#key power.now === i + 1 ? power.key : 0}
				<svg viewBox="0 0 40 52" class:on={i < power.now} class:new={i + 1 === power.now && power.was < power.now} style:--c={color}>
					<path class="glass" d="M15 4h10v13l10 20a7 7 0 0 1-6 11H11a7 7 0 0 1-6-11l10-20z" />
					<path class="brew" d="M11.5 28q8.5-5 17 0l5 10.4a5 5 0 0 1-4.4 7.4H10.900a5 5 0 0 1-4.4-7.400z" />
					<circle class="bub" cx="16" cy="38" r="2.3" /><circle class="bub b" cx="23" cy="41" r="1.7" />
					<path class="cork" d="M13.5 1.500h13v6h-13z" />
				</svg>
			{/key}
		{/each}
	</div>
{/if}

<style>
	.meter { position: absolute; z-index: 5; display: flex; align-items: center; gap: calc(var(--s) * 0.16); padding: calc(var(--s) * 0.1) calc(var(--s) * 0.5); transform: translate(-50%, -12%); border-radius: 999px; background: linear-gradient(#3a1d5c, #1b0b30); box-shadow: 0 0 0 2px #e9b94a, 0 4px 14px #0009; pointer-events: none; animation: drop 420ms cubic-bezier(0.2, 1.6, 0.4, 1) both; }
	span { margin-right: calc(var(--s) * 0.25); font-family: 'Titan One', sans-serif; font-size: calc(var(--s) * 0.58); line-height: 1; color: #fff3cf; white-space: nowrap; }
	svg { width: var(--s); height: calc(var(--s) * 1.3); overflow: visible; }
	.glass { fill: #ffffff1c; stroke: #d9c8ff; stroke-width: 2.4; }
	.brew { fill: transparent; }
	.bub { fill: transparent; }
	.cork { fill: #a86b35; stroke: #2a1408; stroke-width: 1.5; }
	.on .brew { fill: var(--c); }
	.on .bub { fill: #fffb; animation: up 1.5s linear infinite; }
	.on .b { animation-delay: -0.7s; }
	.on { filter: drop-shadow(0 0 calc(var(--s) * 0.18) var(--c)); }
	.new { animation: pop 700ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	@keyframes drop { from { transform: translate(-50%, 120%); opacity: 0; } }
	@keyframes pop { 0% { transform: scale(0.6); } 40% { transform: scale(2.1) rotate(-12deg); } 100% { transform: none; } }
	@keyframes up { 0% { transform: translateY(4px); opacity: 0; } 30% { opacity: 1; } 100% { transform: translateY(-9px); opacity: 0; } }
	@media (prefers-reduced-motion: reduce) { .meter, .new, .bub { animation: none !important; } }
</style>
