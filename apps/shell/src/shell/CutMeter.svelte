<script lang="ts">
	// Ribbit Ronin's free spins: the bonus's multiplier on a sign of its own, from x1. What a golden cut comes to flies from the middle of the
	// board to the sign, which swings as it lands and shows the new number; it gives a beat at every win it multiplies (the maths' `slash.bonus`).
	import { untrack } from 'svelte';
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import PaintedNumber from './PaintedNumber.svelte';

	const { rect, upright }: { rect: { left: number; top: number; width: number; height: number }; upright: boolean } = $props();
	const meter = $derived(stateShell.cutMeter);
	const wide = $derived(upright ? rect.width * 0.34 : Math.min(rect.width * 0.36, rect.left * 0.92));
	const x = $derived(upright ? rect.left + rect.width * 0.2 : (rect.left - rect.width * 0.03) / 2);
	const y = $derived(upright ? rect.top + rect.height * 1.15 : rect.top + rect.height * 0.36);
	const fromX = $derived(rect.left + rect.width / 2 - x);
	const fromY = $derived(rect.top + rect.height / 2 - y - wide * 0.25);
	let shown = $state(untrack(() => stateShell.cutMeter?.value ?? 1));
	let flying = $state<{ add: number; key: number; ms: number } | null>(null);
	let landed = $state(0);
	$effect(() => {
		const now = meter;
		if (!now) return;
		const { value, add, key } = now;
		if (value === untrack(() => shown)) return;
		if (!add) { shown = value; return; }
		const ms = 420 * Math.max(0.6, stateShellDerived.pace());
		flying = { add, key, ms };
		const timer = setTimeout(() => { flying = null; shown = value; landed += 1; }, ms);
		// (a skip or the next cut before it lands: it is there at once)
		return () => { clearTimeout(timer); flying = null; shown = value; };
	});
	const label = $derived(`x${shown.toLocaleString('en-US')}`);
	const tall = $derived(Math.min(0.27, 0.98 / label.length));
</script>

{#if meter}
	<div class="meter" style:left="{x}px" style:top="{y}px" style:--w="{wide}px" role="img" aria-label="Bonus multiplier {label}">
		{#key landed}
			<div class="sign" class:swing={landed > 0}>
				<img src={fileUrl(game.slash!.meter!)} alt="" draggable="false" />
				{#key meter.beat}<div class="value" class:beat={meter.beat > 0}><PaintedNumber text={label} height="calc(var(--w) * {tall})" /></div>{/key}
			</div>
		{/key}
		{#if flying}{#key flying.key}<div class="fly" style:--x="{fromX}px" style:--y="{fromY}px" style:animation-duration="{flying.ms}ms"><PaintedNumber text="x{flying.add}" height="calc(var(--w) * 0.5)" /></div>{/key}{/if}
	</div>
{/if}

<style>
	.meter { position: absolute; width: 0; height: 0; z-index: 6; pointer-events: none; animation: hang 420ms cubic-bezier(0.2, 1.3, 0.4, 1) both; }
	.sign { position: absolute; left: calc(var(--w) * -0.5); top: 0; width: var(--w); transform-origin: 50% 0; }
	.sign img { display: block; width: 100%; height: auto; }
	.value { position: absolute; left: 0; right: 0; top: 59%; display: grid; place-items: center; translate: 0 -50%; }
	.value.beat { animation: beat 420ms ease-out; }
	.swing { animation: swing 900ms ease-out; }
	.swing .value { animation: land 360ms cubic-bezier(0.2, 1.7, 0.4, 1); }
	.fly { position: absolute; left: 0; top: calc(var(--w) * 0.25); display: grid; place-items: center; width: 0; height: 0; animation: fly 420ms cubic-bezier(0.5, 0, 0.8, 0.5) both; }
	@keyframes hang { from { transform: translateY(-60vh); } }
	@keyframes fly { from { transform: translate(var(--x), var(--y)) scale(1.6); } to { transform: translate(0, 0) scale(0.55); } }
	@keyframes land { from { transform: scale(1.7); } }
	@keyframes beat { 35% { transform: scale(1.25); } }
	@keyframes swing { 15% { transform: rotate(-7deg); } 40% { transform: rotate(5deg); } 65% { transform: rotate(-2.5deg); } 85% { transform: rotate(1deg); } }
	@media (prefers-reduced-motion: reduce) { .meter, .swing, .swing .value, .value.beat { animation: none; } }
</style>
