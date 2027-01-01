<script lang="ts">
	// Ribbit Ronin's change of scene (game.wipe.doors): two painted sliding doors slam shut over the screen, the scene changes behind them,
	// and he cuts them: a white line from corner to corner, and the doors fall apart along it in two pieces. He swings on the other side as it
	// happens (stateShell wipe plays his `slash` clip). Ready-made pictures that only slide and turn (studio rule: no fades, nothing redrawn).
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	const { ms }: { ms: number } = $props();
	const upright = window.innerHeight > window.innerWidth;
	const art = fileUrl(upright ? game.wipe!.doors!.replace('.webp', '.portrait.webp') : game.wipe!.doors!);
	// the cut runs from high on his side (right) to low on the left
	const high = upright ? 24 : 12;
	const low = upright ? 70 : 88;
	const angle = (Math.atan2(((low - high) / 100) * window.innerHeight, -window.innerWidth) * 180) / Math.PI;
	const long = Math.hypot(window.innerWidth, ((low - high) / 100) * window.innerHeight);
	const top = `polygon(0 0, 100% 0, 100% ${high}%, 0 ${low}%)`;
	const bottom = `polygon(0 ${low}%, 100% ${high}%, 100% 100%, 0 100%)`;
</script>

<div class="doors" style:--ms="{ms}ms" aria-hidden="true">
	<div class="slide"><i class="left" style:background-image="url({art})"></i><i class="right" style:background-image="url({art})"></i></div>
	<div class="piece up" style:background-image="url({art})" style:clip-path={top}></div>
	<div class="piece down" style:background-image="url({art})" style:clip-path={bottom}></div>
	<div class="line" style:top="{high}%" style:width="{long}px" style:transform="rotate({angle}deg)"><svg viewBox="0 0 1000 40" preserveAspectRatio="none"><path d="M0 20 Q500 -8 1000 20 Q500 48 0 20Z" fill="#14202a" /><path d="M0 20 Q500 0 1000 20 Q500 40 0 20Z" fill="#fff" /></svg></div>
</div>

<style>
	.doors, .slide, .piece { position: absolute; inset: 0; }
	.doors { overflow: hidden; }
	/* shut by 0.3 of the way; the whole doors give way to the two pieces, which stand exactly where they stood */
	.slide { animation: gone var(--ms) steps(1) both; }
	@keyframes gone { 0% { visibility: visible; } 68%, 100% { visibility: hidden; } }
	i { position: absolute; top: 0; bottom: 0; width: 50%; background-size: 200% 100%; will-change: transform; }
	.left { left: 0; background-position: 0 0; animation: left var(--ms) cubic-bezier(0.5, 0, 0.75, 0.6) both; }
	.right { right: 0; background-position: 100% 0; animation: right var(--ms) cubic-bezier(0.5, 0, 0.75, 0.6) both; }
	@keyframes left { 0% { transform: translate3d(-102%, 0, 0); } 27% { transform: none; } 30% { transform: translate3d(-1.6%, 0, 0); } 33%, 100% { transform: none; } }
	@keyframes right { 0% { transform: translate3d(102%, 0, 0); } 27% { transform: none; } 30% { transform: translate3d(1.6%, 0, 0); } 33%, 100% { transform: none; } }
	.piece { background-size: 100% 100%; visibility: hidden; will-change: transform; }
	.up { transform-origin: 0 100%; animation: show var(--ms) steps(1) both, up var(--ms) cubic-bezier(0.55, 0, 0.85, 0.45) both; }
	.down { transform-origin: 100% 0; animation: show var(--ms) steps(1) both, down var(--ms) cubic-bezier(0.55, 0, 0.85, 0.45) both; }
	@keyframes show { 0% { visibility: hidden; } 67%, 100% { visibility: visible; } }
	@keyframes up { 0%, 71% { transform: none; } 75% { transform: translate3d(1.2%, -1.6%, 0); } 100% { transform: translate3d(14%, -112%, 0) rotate(9deg); } }
	@keyframes down { 0%, 71% { transform: none; } 75% { transform: translate3d(-1.2%, 1.6%, 0); } 100% { transform: translate3d(-14%, 112%, 0) rotate(7deg); } }
	.line { position: absolute; left: 100%; height: 0; transform-origin: 0 0; }
	svg { position: absolute; left: 0; top: -1.6vmin; width: 100%; height: 3.2vmin; transform-origin: 0 50%; animation: line var(--ms) linear both; }
	@keyframes line { 0%, 67.5% { transform: scale(0, 1); } 71.5% { transform: none; } 75% { transform: none; } 83%, 100% { transform: scale(1, 0); } }
</style>
