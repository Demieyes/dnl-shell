<script lang="ts">
	// game.polish.bigWins (Dice Yard, 29 Dec 2026): the louder a win, the more coins and eggs are thrown up out of the board
	// and rain past it. Each throw is a handful of pictures on two simple tracks (across, and up then down), so it costs a phone
	// next to nothing, and it clears itself away.
	import { untrack } from 'svelte';
	import { fileUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const pictures = ['yard/coin.webp', 'yard/coin.webp', 'yard/golden.webp', 'yard/coin.webp', 'yard/egg.webp'].map((path) => fileUrl(path));
	const still = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

	type Bit = { src?: string; x: number; dx: number; up: number; size: number; delay: number; ms: number; turn: number };
	let throws = $state.raw<{ key: number; bits: Bit[] }[]>([]);
	$effect(() => {
		const { key, power } = stateShell.cheer;
		if (!key || still || power < 0.2) return;
		const pace = Math.max(0.6, stateShellDerived.pace());
		const n = Math.round(4 + power * 30);
		const bits = Array.from({ length: n }, (_, i) => {
			const side = (i + 0.5) / n - 0.5;
			return {
				src: pictures[i % pictures.length],
				x: 50 + side * 70,
				dx: (side * 90 + (Math.random() - 0.5) * 30) * (0.6 + power * 0.6),
				up: 45 + Math.random() * 40 + power * 35,
				size: (0.3 + Math.random() * 0.22) * (0.8 + power * 0.5),
				delay: Math.random() * 260 * pace,
				ms: (1050 + Math.random() * 500) * pace,
				turn: (Math.random() - 0.5) * 900,
			};
		});
		untrack(() => (throws = [...throws.filter((each) => each.key !== key).slice(-2), { key, bits }]));
		setTimeout(() => (throws = throws.filter((each) => each.key !== key)), 2000);
	});
</script>

<div class="punch" style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px" style:--s="{rect.width / 5}px" aria-hidden="true">
	{#each throws as each (each.key)}
		{#each each.bits as bit}
			<i style:left="{bit.x}%" style:--dx="calc({bit.dx} * var(--s) / 60)" style:--up="calc({-bit.up} * var(--s) / 24)" style:--ms="{bit.ms}ms" style:--d="{bit.delay}ms" style:--turn="{bit.turn}deg" style:--w="calc({bit.size} * var(--s))"><img src={bit.src} alt="" /></i>
		{/each}
	{/each}
</div>

<style>
	.punch { position: absolute; pointer-events: none; z-index: 3; }
	i { position: absolute; top: 78%; width: var(--w); height: var(--w); margin-left: calc(var(--w) / -2); animation: across var(--ms) var(--d) linear both; }
	img { display: block; width: 100%; height: 100%; object-fit: contain; animation: updown var(--ms) var(--d) both; }
	@keyframes across { 0% { transform: translateX(0); visibility: hidden; } 1% { visibility: visible; } 100% { transform: translateX(var(--dx)); visibility: hidden; } }
	@keyframes updown {
		0% { transform: translateY(0) scale(0.4) rotate(0); animation-timing-function: cubic-bezier(0.15, 0.6, 0.4, 1); }
		45% { transform: translateY(var(--up)) scale(1) rotate(calc(var(--turn) * 0.5)); animation-timing-function: cubic-bezier(0.6, 0, 0.9, 0.5); }
		100% { transform: translateY(calc(var(--s) * 3.2)) scale(1) rotate(var(--turn)); }
	}
</style>
