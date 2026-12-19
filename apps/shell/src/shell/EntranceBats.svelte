<script lang="ts">
	// The entrance after the title screen for a vampire game (game.entrance 'bats'), about 3.3 s: the scene dims to a
	// moonlit purple; a swarm of bats sweeps across the screen from one side to the other; the board drops in and
	// lands with a thud; the logo slams in; the character appears in a burst of bats that scatter outward from where
	// he stands; the controls rise. This draws the hush, the swarm and the burst; Shell moves the board, logo,
	// character and bar with the `entering` class (data-entrance="bats"). The bat is game.entrance.bat, a strip of
	// flapping frames in one row. Silent unless the game has an entrance sound (game.audio.fx.entrance).
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { portrait: boolean };
	const props: Props = $props();

	const heroLeft = $derived(
		props.portrait
			? '77%'
			: game.character.side === 'left'
				? 'calc((var(--board-left) - var(--board-width) / 12) / 2)'
				: 'calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2)',
	);
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	const strip = game.entrance?.bat;
	const sheet = strip ? fileUrl(strip.src) : undefined;
	const frames = strip?.frames ?? 4;
	const aspect = strip ? strip.size[0] / strip.size[1] : 4 / 3;
	// the swarm: flies in from the side away from the character, across and off the other side, in a loose wave
	const fromLeft = game.character.side !== 'left';
	const swarm = Array.from({ length: 34 }, (_, i) => ({
		y: rand(8, 78),
		size: rand(6, 13),
		delay: rand(0, 1100) + (i % 3) * 60,
		ms: rand(1300, 1900),
		bob: rand(2, 6),
		flap: rand(180, 260),
	}));
	// the burst he appears in: bats thrown outward from where he stands, each its own direction
	const burst = Array.from({ length: 16 }, (_, i) => {
		const a = -Math.PI / 2 + (i / 15 - 0.5) * Math.PI * 1.6;
		const d = rand(22, 46);
		return { dx: Math.cos(a) * d, dy: Math.sin(a) * d * 0.9, size: rand(6, 11), delay: 2300 + rand(0, 120), flap: rand(150, 220), flip: Math.cos(a) < 0 };
	});

	onMount(() => {
		audio.fx('entrance');
		const timer = setTimeout(() => (stateShell.entering = false), 3400);
		return () => clearTimeout(timer);
	});
</script>

<div class="entrance" aria-hidden="true">
	<div class="hush"></div>
	{#if sheet}
		{#each swarm as b}
			<div
				class="flyer"
				class:rtl={!fromLeft}
				style:top="{b.y}%"
				style:--bob="{b.bob}vh"
				style:animation-delay="{b.delay}ms"
				style:animation-duration="{b.ms}ms"
			>
				<b
					class="bat"
					style:height="{b.size}vh"
					style:width="{b.size * aspect}vh"
					style:background-image="url({sheet})"
					style:background-size="{frames * 100}% 100%"
					style:--cols={frames}
					style:--flap="{b.flap}ms"
				></b>
			</div>
		{/each}
		<i class="mist" style:left={heroLeft}></i>
		{#each burst as b}
			<div class="out" style:left={heroLeft} style:--dx="{b.dx}vh" style:--dy="{b.dy}vh" style:animation-delay="{b.delay}ms">
				<b
					class="bat"
					class:flip={b.flip}
					style:height="{b.size}vh"
					style:width="{b.size * aspect}vh"
					style:background-image="url({sheet})"
					style:background-size="{frames * 100}% 100%"
					style:--cols={frames}
					style:--flap="{b.flap}ms"
				></b>
			</div>
		{/each}
	{/if}
</div>

<style>
	.entrance {
		position: absolute;
		inset: 0;
		pointer-events: none;
		z-index: 5;
		overflow: hidden;
	}
	/* a moonlit purple hush, clearing as the board lands */
	.hush {
		position: absolute;
		inset: 0;
		background:
			radial-gradient(circle at 50% 18%, rgba(255, 240, 200, 0.22), transparent 30%),
			radial-gradient(ellipse at 50% 40%, rgba(40, 14, 60, 0.45), rgba(12, 4, 22, 0.85));
		animation: hush 2100ms ease-in both;
	}
	@keyframes hush {
		0% { opacity: 0; }
		12% { opacity: 1; }
		72% { opacity: 1; }
		100% { opacity: 0; }
	}
	/* one bat crossing the screen, bobbing as it flies */
	.flyer {
		position: absolute;
		left: 0;
		opacity: 0;
		animation-name: cross;
		animation-timing-function: linear;
		animation-fill-mode: both;
	}
	.flyer.rtl { animation-name: cross-rtl; }
	.flyer.rtl .bat { scale: -1 1; }
	@keyframes cross {
		0% { opacity: 1; transform: translate(-15vw, 0); }
		25% { transform: translate(18vw, calc(var(--bob) * -1)); }
		50% { transform: translate(50vw, var(--bob)); }
		75% { transform: translate(82vw, calc(var(--bob) * -1)); }
		100% { opacity: 1; transform: translate(115vw, 0); }
	}
	@keyframes cross-rtl {
		0% { opacity: 1; transform: translate(115vw, 0); }
		25% { transform: translate(82vw, calc(var(--bob) * -1)); }
		50% { transform: translate(50vw, var(--bob)); }
		75% { transform: translate(18vw, calc(var(--bob) * -1)); }
		100% { opacity: 1; transform: translate(-15vw, 0); }
	}
	/* the strip's frames played round and round: the wings flap */
	.bat {
		display: block;
		background-repeat: no-repeat;
		animation: flap var(--flap) steps(var(--cols)) infinite;
	}
	.bat.flip { scale: -1 1; }
	@keyframes flap { from { background-position: 0% 0; } to { background-position: calc(100% * var(--cols) / (var(--cols) - 1)) 0; } }
	/* a puff of purple mist where he appears */
	.mist {
		position: absolute;
		bottom: 18%;
		width: 60vh;
		height: 60vh;
		translate: -50% 25%;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(220, 170, 255, 0.85), rgba(140, 60, 200, 0.45) 35%, rgba(60, 10, 90, 0) 68%);
		mix-blend-mode: screen;
		opacity: 0;
		animation: mist 760ms 2260ms ease-out both;
	}
	@keyframes mist { 0% { opacity: 0; transform: scale(0.3); } 22% { opacity: 1; } 100% { opacity: 0; transform: scale(1.25); } }
	/* a bat thrown out of the burst, shrinking away */
	.out {
		position: absolute;
		bottom: 34%;
		translate: -50% 50%;
		opacity: 0;
		animation: out 950ms ease-out both;
	}
	@keyframes out {
		0% { opacity: 0; transform: translate(0, 0) scale(0.4); }
		12% { opacity: 1; }
		80% { opacity: 1; }
		100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(0.85); }
	}
</style>
