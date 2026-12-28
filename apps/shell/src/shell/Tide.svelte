<script lang="ts">
	// The scene change as a tide (game.wipe.tide): the sea rises with the game's ship riding its crest, one big swell lifts over
	// the whole screen, the scene changes under it, and the water drops away as the ship sails off. Flat colours and a dark
	// outline, like the symbols. The water wears the colours of the scene showing: day blue, or the bonus's sunset.
	// (Dylan, 28 Dec 2026: "there's no actual animation for the transition ... it just goes kind of blank")
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { WIPE_MS, stateShell } from './stateShell.svelte';

	const ship = fileUrl(game.wipe!.tide!);
	const bonus = $derived(stateShell.scene === 'bonus');
	// one breaking wave, 400 wide, repeated; the strip slides by whole waves so it never jumps
	const WAVES = 8;
	const crest = Array.from({ length: WAVES }, (_, i) => `c 90 0 150 -12 190 -52 c 16 -16 42 -21 67 -13 c -21 6 -28 23 -16 39 c 22 27 90 26 159 26`).join(' ');
	const line = `M 0 90 ${crest}`;
	// the swell: rows of waves one below the other, so a screen full of sea is still waves on the move, never one flat colour
	const ROWS = Array.from({ length: 7 }, (_, i) => ({ up: i * 21 - 7, tone: ['back', 'mid', 'front'][i % 3], from: i % 2 ? -400 - i * 40 : -i * 40, by: i % 2 ? 400 : -400, ms: 1500 + ((i * 370) % 900) }));
	const FRONT = { up: 5, tone: 'front', from: -150, by: -800, ms: 2300 };
	const LOW = { up: 27, tone: 'mid', from: -900, by: 800, ms: 2000 };
	const drops = Array.from({ length: 22 }, (_, i) => ({ left: (i * 47) % 100, size: 1.4 + ((i * 29) % 26) / 10, lift: 16 + ((i * 37) % 34), side: ((i * 53) % 24) - 12, lag: (i * 31) % 170 }));
</script>

{#snippet waves(row: typeof FRONT, deep: number)}
	<div class="layer {row.tone}" style:top="{row.up}vh">
		<svg viewBox="0 0 {WAVES * 400} 1000" style:--from="{row.from / 32}%" style:--to="{(row.from + row.by) / 32}%" style:animation-duration="{row.ms}ms">
			<path class="water" d="{line} V {deep} H 0 Z" />
			<path class="shade" d="M 0 200 {crest} V {deep} H 0 Z" />
			<path class="foam" d={line} transform="translate(0 15)" />
			<path class="ink" d={line} />
		</svg>
	</div>
{/snippet}

<div class="tide" class:bonus style:--ms="{WIPE_MS}ms" aria-hidden="true">
	<div class="sea">
		{#each ROWS as row, i (i)}{@render waves(row, i === ROWS.length - 1 ? 2400 : 900)}{/each}
	</div>
	<!-- the ship and the wave before it stay in view the whole way: the swell rises behind them -->
	<div class="near">
		<div class="course"><img class="ship" src={ship} alt="" /></div>
		{#each drops as drop, i (i)}
			<i style:left="{drop.left}vw" style:width="{drop.size}vmin" style:--lift="{-drop.lift}vh" style:--side="{drop.side}vw" style:animation-delay="{drop.lag}ms"></i>
		{/each}
		{@render waves(FRONT, 2400)}
		{@render waves(LOW, 2400)}
	</div>
</div>

<style>
	.tide { position: absolute; inset: 0; overflow: hidden; --back: #8be4ee; --mid: #35b9d6; --front: #1583b4; --dark: #0f6a98; --ink: #0c2540; }
	.tide.bonus { --back: #ffb27a; --mid: #c65fb4; --front: #6d3fb0; --dark: #56309a; --ink: #26103f; }
	/* the sea's level: it comes up to the middle, one swell goes over the top (the scene changes at 50%), and it falls away */
	.sea { position: absolute; left: 0; right: 0; top: 0; height: 100%; animation: level var(--ms) both; will-change: transform; }
	@keyframes level {
		0% { transform: translateY(118vh); animation-timing-function: cubic-bezier(0.3, 0, 0.4, 1); }
		21% { transform: translateY(62vh); animation-timing-function: ease-in-out; }
		32% { transform: translateY(66vh); animation-timing-function: cubic-bezier(0.6, 0, 0.5, 1); }
		44%, 58% { transform: translateY(-22vh); animation-timing-function: cubic-bezier(0.5, 0, 0.45, 1); }
		72% { transform: translateY(66vh); animation-timing-function: ease-in-out; }
		80% { transform: translateY(62vh); animation-timing-function: cubic-bezier(0.6, 0, 0.8, 0.7); }
		100% { transform: translateY(120vh); }
	}
	.near { position: absolute; left: 0; right: 0; top: 0; height: 100%; animation: ride var(--ms) both; will-change: transform; }
	@keyframes ride {
		0% { transform: translateY(118vh); animation-timing-function: cubic-bezier(0.3, 0, 0.4, 1); }
		21% { transform: translateY(62vh); animation-timing-function: ease-in-out; }
		32% { transform: translateY(68vh); animation-timing-function: ease-in-out; }
		48% { transform: translateY(56vh); animation-timing-function: ease-in-out; }
		66% { transform: translateY(68vh); animation-timing-function: ease-in-out; }
		80% { transform: translateY(62vh); animation-timing-function: cubic-bezier(0.6, 0, 0.8, 0.7); }
		100% { transform: translateY(120vh); }
	}
	.layer { position: absolute; left: 0; }
	/* eight waves; about four across a wide screen, two across a phone */
	svg { display: block; width: max(210vw, 230vh); height: auto; overflow: visible; animation: slide 2s linear infinite; }
	@keyframes slide { from { transform: translateX(var(--from)); } to { transform: translateX(var(--to)); } }
	.back .water { fill: var(--back); } .back .shade { fill: var(--mid); }
	.mid .water { fill: var(--mid); } .mid .shade { fill: var(--front); }
	.front .water { fill: var(--front); } .front .shade { fill: var(--dark); }
	path { transition: fill 0.32s linear, stroke 0.32s linear; }
	.foam { fill: none; stroke: #fffdf2; stroke-width: 17; stroke-linejoin: round; }
	.back .foam { stroke-width: 10; }
	.ink { fill: none; stroke: var(--ink); stroke-width: 11; stroke-linejoin: round; }

	.course { position: absolute; left: 0; top: 0; animation: sail var(--ms) both; }
	@keyframes sail {
		0% { transform: translateX(-75vmin); animation-timing-function: cubic-bezier(0.25, 0.4, 0.5, 1); }
		36% { transform: translateX(calc(42vw - 36vmin)); animation-timing-function: linear; }
		62% { transform: translateX(calc(56vw - 36vmin)); animation-timing-function: cubic-bezier(0.5, 0, 0.8, 0.6); }
		92%, 100% { transform: translateX(110vw); }
	}
	.ship { position: absolute; left: 0; bottom: -10vh; width: min(72vmin, 66vh); max-width: none; transform-origin: 50% 90%; animation: rock var(--ms) ease-in-out both; }
	@keyframes rock {
		0% { transform: rotate(-7deg); } 16% { transform: rotate(4deg); } 30% { transform: rotate(-5deg); } 42% { transform: rotate(-15deg); }
		60% { transform: rotate(11deg); } 74% { transform: rotate(-4deg); } 88%, 100% { transform: rotate(4deg); }
	}

	/* spray thrown up as the swell breaks, on the way up and again on the way down */
	i { position: absolute; top: 2vh; aspect-ratio: 1; border-radius: 50%; background: #fffdf2; border: 0.35vmin solid var(--ink); opacity: 0; animation: spray var(--ms) both; }
	@keyframes spray {
		0%, 30% { transform: translate(0, 4vh) scale(0.4); opacity: 0; } 32% { opacity: 1; animation-timing-function: cubic-bezier(0.2, 0.7, 0.6, 1); }
		44% { transform: translate(var(--side), var(--lift)) scale(1); opacity: 1; } 45%, 57% { transform: translate(0, 4vh) scale(0.4); opacity: 0; } 58% { opacity: 1; animation-timing-function: cubic-bezier(0.2, 0.7, 0.6, 1); }
		70% { transform: translate(calc(var(--side) * -1), var(--lift)) scale(0.9); opacity: 1; } 78%, 100% { transform: translate(calc(var(--side) * -1.4), 6vh) scale(0.5); opacity: 0; }
	}
</style>
