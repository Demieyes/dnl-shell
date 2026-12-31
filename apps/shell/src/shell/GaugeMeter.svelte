<script lang="ts">
	// Full Service's pressure gauge (the maths' `pressureWash` event, free spins only): the least multiplier a wash can give, with a
	// lamp for each wash towards the next step and what that step is. A dial, so the climb reads at a glance.
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	const { rect, portrait = false }: { rect: { left: number; top: number; width: number; height: number }; portrait?: boolean } = $props();
	const steps = game.wash?.gauge ?? [];
	const each = game.wash?.perStep ?? 3;
	const gauge = $derived(stateShell.gauge);
	const size = $derived(Math.max(34, rect.width * (portrait ? 0.13 : 0.1)));
	const at = $derived(Math.max(0, steps.indexOf(gauge?.least ?? 0)));
	const next = $derived(steps[at + 1]);
	const lamps = $derived(next ? (gauge?.level ?? 0) % each : each);
	// the needle sweeps from lower left to lower right over the whole climb
	const angle = $derived(-120 + (240 * (at + (next ? lamps / each : 0))) / Math.max(1, steps.length - 1));
	const left = $derived(rect.left + rect.width * (portrait ? 1 : 0.5));
	const top = $derived(portrait ? rect.top + rect.height : rect.top);
</script>

{#if gauge}
	<div class="gauge" class:portrait style:left="{left}px" style:top="{top}px" style:--s="{size}px" role="img" aria-label="Every wash gives at least x{gauge.least}">
		<svg class="dial" viewBox="0 0 100 100" aria-hidden="true">
			<circle cx="50" cy="50" r="47" fill="#7a1420" />
			<circle cx="50" cy="50" r="43" fill="#ffcf4a" />
			<circle cx="50" cy="50" r="37" fill="#fff6e0" />
			{#each steps as step, i (step)}
				{@const a = ((-120 + (240 * i) / Math.max(1, steps.length - 1)) * Math.PI) / 180}
				<circle cx={50 + Math.sin(a) * 29} cy={50 - Math.cos(a) * 29} r={i === at ? 6.4 : 4.4} fill={i <= at ? '#e3262f' : '#1797a6'} />
			{/each}
			<g class="needle" style:transform="rotate({angle}deg)"><path d="M46.5 56 50 20l3.5 36z" fill="#3a0d14" /></g>
			<circle cx="50" cy="50" r="7" fill="#3a0d14" />
		</svg>
		<div class="words">
			<span>Every wash at least</span>
			{#key gauge.least}<b>x{gauge.least}</b>{/key}
		</div>
		<div class="next">
			<span>{next ? `x${next} next` : 'Full pressure'}</span>
			<i>{#each Array(each) as _, i}<em class:on={i < lamps}></em>{/each}</i>
		</div>
	</div>
{/if}

<style>
	.gauge { position: absolute; z-index: 5; display: flex; align-items: center; gap: calc(var(--s) * 0.16); padding: calc(var(--s) * 0.05) calc(var(--s) * 0.3) calc(var(--s) * 0.05) calc(var(--s) * 0.75); height: calc(var(--s) * 0.74); transform: translate(-50%, -74%); border-radius: calc(var(--s) * 0.4); background: linear-gradient(#c8202b, #8e1220); border: calc(var(--s) * 0.05) solid #ffcf4a; box-shadow: 0 calc(var(--s) * 0.06) calc(var(--s) * 0.24) #000a; font-family: 'Titan One', sans-serif; color: #fff6e0; white-space: nowrap; pointer-events: none; animation: drop 420ms cubic-bezier(0.2, 1.4, 0.4, 1) both; }
	.gauge.portrait { transform: translate(-100%, 4%); }
	.dial { position: absolute; left: calc(var(--s) * -0.35); top: 50%; width: var(--s); height: var(--s); margin-top: calc(var(--s) * -0.5); filter: drop-shadow(0 calc(var(--s) * 0.04) calc(var(--s) * 0.06) #0009); }
	.needle { transform-origin: 50px 50px; transition: transform 620ms cubic-bezier(0.3, 1.8, 0.5, 1); }
	.words, .next { display: flex; align-items: center; gap: calc(var(--s) * 0.12); font-size: calc(var(--s) * 0.24); line-height: 1; }
	.next { flex-direction: column; gap: calc(var(--s) * 0.07); font-size: calc(var(--s) * 0.19); color: #ffe39a; }
	b { font-weight: 400; font-size: calc(var(--s) * 0.6); color: #ffdf4f; text-shadow: 0 calc(var(--s) * 0.04) 0 #4a0810; animation: slam 620ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	i { display: flex; gap: calc(var(--s) * 0.07); }
	em { width: calc(var(--s) * 0.14); height: calc(var(--s) * 0.14); border-radius: 50%; background: #4a0810; box-shadow: inset 0 0 0 calc(var(--s) * 0.02) #ffcf4a; transition: background 200ms; }
	em.on { background: #6ff0ff; box-shadow: 0 0 calc(var(--s) * 0.1) #6ff0ff; }
	@keyframes drop { from { opacity: 0; scale: 0.7; } }
	@keyframes slam { 0% { scale: 2.4; opacity: 0; } }
	@media (prefers-reduced-motion: reduce) { .gauge, b { animation: none; } .needle { transition: none; } }
</style>
