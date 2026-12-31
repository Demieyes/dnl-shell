<script lang="ts">
	// game.wipe.dice (God of Dice): one of his flaming dice, as tall as the screen, rolls across and drags the next scene behind
	// it: slashed slabs in the game's plum, orange and gold with manga speed lines cover everything as the scene changes.
	import { fileUrl } from '../game/assets';
	import { WIPE_MS } from './stateShell.svelte';
	const die = fileUrl('dice/d6.webp');
	const small = fileUrl('dice/d3.webp');
	const lines = Array.from({ length: 16 }, (_, i) => ({ top: (i * 37) % 100, long: 24 + ((i * 53) % 46), thick: 0.3 + ((i * 7) % 5) * 0.16, late: (i * 71) % 260 }));
</script>

<div class="roll" style:--ms="{WIPE_MS}ms">
	<div class="slabs">
		<i class="gold"></i><i class="fire"></i><i class="plum">{#each lines as line}<b style:top="{line.top}%" style:width="{line.long}%" style:height="{line.thick}vh" style:animation-delay="{line.late}ms"></b>{/each}</i>
	</div>
	<div class="track"><img src={die} alt="" /></div>
	<div class="track two"><img src={small} alt="" /></div>
</div>

<style>
	.roll { position: absolute; inset: 0; overflow: hidden; }
	.slabs { position: absolute; top: -4%; height: 108%; left: 0; width: 100%; animation: sweep var(--ms) both; }
	.slabs i { position: absolute; top: 0; height: 100%; --edge: polygon(9% 0, 97% 0, 93% 12%, 100% 25%, 94% 38%, 99% 52%, 92% 64%, 98% 77%, 91% 89%, 95% 100%, 2% 100%, 7% 88%, 0 76%, 6% 63%, 1% 50%, 8% 37%, 3% 24%, 10% 11%); clip-path: var(--edge); }
	.gold { left: -26%; width: 158%; background: #ffd56a; }
	.fire { left: -23%; width: 150%; background: linear-gradient(168deg, #ffb01f 0 50%, #f0600c 50.3%); }
	.plum { left: -15%; width: 130%; background: linear-gradient(168deg, #5a2150 0 50%, #35112f 50.3%); }
	b { position: absolute; left: 20%; background: #ff3ca6; opacity: 0.55; clip-path: polygon(0 50%, 100% 0, 100% 100%); animation: rush 420ms linear infinite; }
	b:nth-child(3n) { background: #ffb51f; }
	@keyframes rush { from { transform: translateX(-60vw); } to { transform: translateX(110vw); } }
	@keyframes sweep {
		0% { transform: translateX(-140%); animation-timing-function: cubic-bezier(0.3, 0.1, 0.35, 1); }
		43% { transform: translateX(0); }
		57% { transform: translateX(0); animation-timing-function: cubic-bezier(0.6, 0, 0.75, 0.8); }
		100% { transform: translateX(145%); }
	}
	.track { position: absolute; left: 50%; top: 50%; width: 0; height: 0; animation: travel var(--ms) linear both; }
	.track img { position: absolute; width: 74vmin; translate: -50% -56%; animation: turn var(--ms) linear both; filter: drop-shadow(0 0 3vmin #ff7a1ab0); }
	.two { top: 82%; animation-delay: 130ms; }
	.two img { width: 34vmin; animation-duration: calc(var(--ms) * 0.7); }
	@keyframes travel {
		0% { transform: translate(calc(-50vw - 60vmin), -6vh); }
		22% { transform: translate(-28vw, 8vh); }
		36% { transform: translate(-6vw, -9vh); }
		50% { transform: translate(8vw, 6vh); }
		64% { transform: translate(24vw, -4vh); }
		100% { transform: translate(calc(50vw + 95vmin), 4vh); }
	}
	@keyframes turn { from { rotate: -200deg; } to { rotate: 560deg; } }
</style>
