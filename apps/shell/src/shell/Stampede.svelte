<script lang="ts">
	// Into and out of Dice Yard's bonus (game.wipe.stampede): a flock of hens tears across the screen pushing a wall of straw; the other
	// scene is behind it when it has passed. Two pictures, only moved, so it stays smooth on a phone.
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { WIPE_MS } from './stateShell.svelte';
	const { wall, hens } = game.wipe!.stampede!;
	const [straw, sheet] = [fileUrl(wall), fileUrl(hens)];
	// at: where in the wall each one runs (1 its leading edge), low: how far down the screen
	const flock = Array.from({ length: 27 }, (_, i) => ({ at: i < 9 ? 0.985 + ((i * 37) % 9) / 100 : 0.03 + ((i * 53) % 88) / 100, low: (i * 41) % 88, size: 17 + ((i * 29) % 13), lag: -((i * 71) % 400), hop: 230 + ((i * 17) % 80) })).sort((a, b) => a.low + a.size - b.low - b.size);
</script>

<div class="run" style:--ms="{WIPE_MS}ms" aria-hidden="true">
	<img src={straw} alt="" />
	{#each flock as hen}
		<i style:left="{hen.at * 100}%" style:top="{hen.low}%" style:--w="{hen.size}vmax" style:animation-duration="{hen.hop}ms" style:animation-delay="{hen.lag}ms"><b style:background-image="url({sheet})" style:animation-delay="{hen.lag}ms"></b></i>
	{/each}
</div>

<style>
	.run { position: absolute; left: 0; top: -2vh; width: max(230vw, 200vh); height: 104vh; will-change: transform; animation: run var(--ms) cubic-bezier(0.4, 0.15, 0.6, 0.85) both; }
	img { position: absolute; inset: 0; width: 100%; height: 100%; }
	@keyframes run { from { transform: translateX(calc(-100% - 45vmax)); } 50% { transform: translateX(calc(50vw - 50%)); } to { transform: translateX(calc(100vw + 12vmax)); } }
	i { position: absolute; width: var(--w); height: var(--w); margin-left: calc(var(--w) * -0.4); animation: hop ease-in-out infinite alternate; }
	b { position: absolute; inset: 0; background-size: 400% 100%; animation: legs 260ms steps(1) infinite; }
	@keyframes hop { from { transform: translateY(6%) rotate(3deg); } to { transform: translateY(-9%) rotate(-5deg); } }
	@keyframes legs { 0% { background-position: 0 0; } 25% { background-position: 33.333% 0; } 50% { background-position: 66.667% 0; } 75% { background-position: 100% 0; } }
</style>
