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

	type Props = { portrait: boolean };
	const props: Props = $props();

	// the character's spot: centred in his gutter on wide screens, bottom-left on a phone
	const heroX = $derived(props.portrait ? 82 : game.character.side === 'left' ? 14 : 84);
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	// the game's own drawn fire (its burning-bin strip, game.life.strips.pile), played as a sheet; else a painted tongue
	const pile = game.life?.strips?.pile;
	const sheet = pile ? fileUrl(pile.src) : undefined;
	// a strip: all its frames in one row
	const cols = pile?.frames ?? 1;
	// three flare-ups along the bottom edge, one after another
	const flares = [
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
	{#each puffs as p}
		<i
			class="puff"
			style:left="{heroX}%"
			style:--dx="{p.dx}vh"
			style:--dy="{p.dy}vh"
			style:width="{p.size}vh"
			style:height="{p.size}vh"
			style:animation-delay="{p.delay}ms"
		></i>
	{/each}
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
		animation: flare 1100ms cubic-bezier(0.2, 0.8, 0.4, 1) both;
		filter: drop-shadow(0 0 2vh rgba(255, 140, 30, 0.8));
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
		18% { opacity: 1; transform: scale(1.05, 1.15); }
		40% { transform: scale(0.95, 1); }
		60% { opacity: 1; transform: scale(1.02, 1.05); }
		100% { opacity: 0; transform: scale(0.7, 0.4); }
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
