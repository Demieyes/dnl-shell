<script lang="ts">
	// The entrance after the title screen for a fire game (game.entrance 'blaze'), about 3.3 s: the scene goes dark
	// and smoky; three flare-ups roar up from the bottom edge, throwing embers; the board drops in and lands with a
	// thud; the logo slams in; the character pops up out of a fireball where he stands; the controls rise. This
	// component draws the smoke, the flare-ups, the embers and the fireball; Shell moves the board, logo, character and
	// bar with the `entering` class (data-entrance="blaze") while stateShell.entering is on. No lightning: a fire.
	// Silent for now: no sound is wired to it until Dylan picks one by ear.
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { portrait: boolean };
	const props: Props = $props();

	// the character's spot: centred in his gutter on wide screens, bottom-left on a phone
	const heroX = $derived(props.portrait ? 77 : game.character.side === 'left' ? 14 : 84);
	// where he stands on a wide screen: centred in the gap beside the board, exactly as the character (and his seat) are
	const heroLeft = $derived(
		props.portrait
			? `${heroX}%`
			: game.character.side === 'left'
				? 'calc((var(--board-left) - var(--board-width) / 12) / 2)'
				: 'calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2)',
	);
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	// game.entrance.fire: a realistic fire strip (tools/fx/realfire.py flame) for the flare-ups; without it the game's
	// own drawn fire (its burning-bin strip, game.life.strips.pile); without either a painted tongue
	const pile = game.entrance?.fire ?? game.life?.strips?.pile;
	// game.entrance.burst: the fireball he pops out of (tools/fx/realfire.py burst), played once
	const burstStrip = game.entrance?.burst;
	const burstSheet = burstStrip ? fileUrl(burstStrip.src) : undefined;
	const sheet = pile ? fileUrl(pile.src) : undefined;
	// a strip: all its frames in one row
	const cols = pile?.frames ?? 1;
	// three flare-ups along the bottom edge, one after another
	// a wall of fire along the bottom edge, flaring up from the sides in towards the middle
	const flares = game.entrance?.fire
		? [4, 96, 16, 84, 28, 72, 40, 60, 50].map((x, i) => ({ x: x + rand(-3, 3), at: 60 + i * 70 + rand(0, 40), h: rand(78, 96) + (i > 6 ? 10 : 0) }))
		: [
				{ x: rand(16, 28), at: 150, h: rand(46, 58) },
				{ x: rand(70, 82), at: 420, h: rand(50, 62) },
				{ x: rand(42, 56), at: 690, h: rand(56, 68) },
			];
	// embers thrown up by each flare-up
	const embers = flares.flatMap((f) =>
		Array.from({ length: 14 }, () => ({
			x: f.x + rand(-6, 6),
			dx: rand(-14, 14),
			dy: -rand(30, 70),
			size: rand(0.5, 1.2),
			delay: f.at + rand(60, 320),
			ms: rand(900, 1500),
		})),
	);
	// the fireball he pops up out of
	const puffs = Array.from({ length: 12 }, (_, i) => {
		const a = -Math.PI / 2 + (i / 11 - 0.5) * Math.PI * 1.3;
		return { dx: Math.cos(a) * rand(6, 13), dy: Math.sin(a) * rand(8, 18), size: rand(7, 13), delay: 2360 + rand(0, 80) };
	});

	onMount(() => {
		// the game's entrance sound (game.audio.fx.entrance), timed to the fireball; silent if the game has none
		audio.fx('entrance');
		const timer = setTimeout(() => (stateShell.entering = false), 3400);
		return () => clearTimeout(timer);
	});
</script>

<div class="entrance" aria-hidden="true">
	<div class="smoke"></div>
	{#each flares as f}
		<div class="flare" style:left="{f.x}%" style:--h="{f.h}vh" style:--aspect={pile ? pile.size[0] / pile.size[1] : 0.6} style:animation-delay="{f.at}ms">
			{#if sheet && pile}
				<b
					class="fire"
					style:background-image="url({sheet})"
					style:background-size="{cols * 100}% 100%"
					style:--cols={cols}
					style:--ms="{(pile.frames / (pile.fps ?? 15)) * 1000}ms"
				></b>
			{:else}<i></i>{/if}
		</div>
		<i class="glow" style:left="{f.x}%" style:animation-delay="{f.at}ms"></i>
	{/each}
	{#each embers as e}
		<i
			class="ember"
			style:left="{e.x}%"
			style:--dx="{e.dx}vh"
			style:--dy="{e.dy}vh"
			style:width="{e.size}vh"
			style:height="{e.size}vh"
			style:animation-delay="{e.delay}ms"
			style:animation-duration="{e.ms}ms"
		></i>
	{/each}
	{#if burstSheet && burstStrip}
		<i class="flash" style:left={heroLeft}></i>
		<b
			class="burst"
			style:left={heroLeft}
			style:background-image="url({burstSheet})"
			style:background-size="{burstStrip.frames * 100}% 100%"
			style:--cols={burstStrip.frames}
			style:--ms="{burstStrip.ms ?? 950}ms"
		></b>
	{:else}{#each puffs as p}
		<i
			class="puff"
			style:left="{heroX}%"
			style:--dx="{p.dx}vh"
			style:--dy="{p.dy}vh"
			style:width="{p.size}vh"
			style:height="{p.size}vh"
			style:animation-delay="{p.delay}ms"
		></i>
	{/each}{/if}
</div>

<style>
	.entrance {
		position: absolute;
		inset: 0;
		pointer-events: none;
		z-index: 5;
		overflow: hidden;
	}
	/* a dark, smoky hush lit orange from below while the fire flares, clearing as the board lands */
	.smoke {
		position: absolute;
		inset: 0;
		background:
			radial-gradient(ellipse 90% 45% at 50% 100%, rgba(255, 110, 20, 0.35), transparent 70%),
			radial-gradient(ellipse at 50% 35%, rgba(40, 20, 16, 0.5), rgba(14, 6, 4, 0.82));
		animation: smoke 1900ms ease-in both;
	}
	@keyframes smoke {
		0% { opacity: 0; }
		12% { opacity: 1; }
		70% { opacity: 1; }
		100% { opacity: 0; }
	}
	/* a tongue of fire that roars up from the bottom edge and dies back */
	.flare {
		position: absolute;
		bottom: -4vh;
		width: calc(var(--h) * var(--aspect));
		height: var(--h);
		translate: -50% 0;
		transform-origin: 50% 100%;
		opacity: 0;
		animation: flare 1500ms cubic-bezier(0.2, 0.8, 0.4, 1) both;
		mix-blend-mode: screen;
	}
	/* the strip played frame by frame */
	.fire {
		display: block;
		width: 100%;
		height: 100%;
		background-repeat: no-repeat;
		animation: fire-x var(--ms) steps(var(--cols)) infinite;
	}
	@keyframes fire-x { from { background-position: 0% 0; } to { background-position: calc(100% * var(--cols) / (var(--cols) - 1)) 0; } }
	.flare i {
		display: block;
		width: 100%;
		height: 100%;
		border-radius: 50% 50% 40% 40% / 70% 70% 30% 30%;
		background: radial-gradient(ellipse at 50% 85%, #fff6c0, #ffc22e 30%, #ff6a10 60%, rgba(200, 30, 0, 0) 75%);
	}
	@keyframes flare {
		0% { opacity: 0; transform: scale(0.4, 0.1); }
		15% { opacity: 1; transform: scale(1.05, 1.12); }
		35% { transform: scale(0.97, 1); }
		70% { opacity: 1; transform: scale(1, 1.04); }
		100% { opacity: 0; transform: scale(0.8, 0.35); }
	}
	/* the light each flare-up throws on the scene */
	.glow {
		position: absolute;
		bottom: -20vh;
		width: 60vh;
		height: 60vh;
		translate: -50% 0;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(255, 150, 40, 0.45), rgba(255, 90, 10, 0) 65%);
		opacity: 0;
		animation: glow 1100ms ease-out both;
	}
	@keyframes glow {
		0% { opacity: 0; }
		20% { opacity: 1; }
		100% { opacity: 0; }
	}
	/* embers thrown up and drifting out */
	.ember {
		position: absolute;
		bottom: 6vh;
		border-radius: 50%;
		background: radial-gradient(circle, #fff3b0, #ffae2a 45%, rgba(255, 80, 0, 0) 70%);
		opacity: 0;
		animation: ember 1200ms ease-out both;
	}
	@keyframes ember {
		0% { opacity: 0; transform: translate(0, 0) scale(1); }
		10% { opacity: 1; }
		100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(0.4); }
	}
	/* the fireball he pops out of: the burst strip played once, over a white-hot flash */
	.burst {
		position: absolute;
		bottom: 8%;
		width: 52vh;
		height: 52vh;
		translate: -50% 0;
		background-repeat: no-repeat;
		mix-blend-mode: screen;
		opacity: 0;
		animation: burst-show var(--ms) 2280ms linear both, fire-x var(--ms) 2280ms steps(var(--cols)) both;
	}
	@keyframes burst-show { 0% { opacity: 0; } 1% { opacity: 1; } 96% { opacity: 1; } 100% { opacity: 0; } }
	.flash {
		position: absolute;
		bottom: 14%;
		width: 70vh;
		height: 70vh;
		translate: -50% 25%;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(255, 248, 220, 0.95), rgba(255, 170, 60, 0.5) 30%, rgba(255, 90, 10, 0) 65%);
		mix-blend-mode: screen;
		opacity: 0;
		animation: flash 520ms 2260ms ease-out both;
	}
	@keyframes flash { 0% { opacity: 0; transform: scale(0.3); } 18% { opacity: 1; } 100% { opacity: 0; transform: scale(1.2); } }
	/* the fireball he pops up out of */
	.puff {
		position: absolute;
		bottom: 22%;
		border-radius: 50%;
		background: radial-gradient(circle, #fff4c0 15%, #ffb42a 40%, rgba(255, 90, 10, 0.75) 60%, rgba(120, 30, 10, 0));
		translate: -50% 50%;
		opacity: 0;
		animation: puff 900ms ease-out both;
	}
	@keyframes puff {
		0% { opacity: 0; transform: translate(0, 0) scale(0.3); }
		15% { opacity: 1; }
		100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(1.6); }
	}
</style>
