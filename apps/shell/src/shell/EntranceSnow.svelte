<script lang="ts">
	// The entrance after the title screen for a snow game (game.entrance 'snowball'), about 3.3 s: three snowballs
	// are thrown at the screen and splat on the glass; the board drops in and lands with a thud; the logo slams in;
	// the character pops up out of a burst of snow where he stands; the controls rise. This component draws the
	// snowballs, the splats and the burst; Shell moves the board, logo, character and bar with the `entering` class
	// (data-entrance="snowball") while stateShell.entering is on. No lightning and no thunder: a snowball fight.
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { portrait: boolean };
	const props: Props = $props();

	// the character's spot: centred in his gutter on wide screens, bottom-left on a phone
	const heroX = $derived(props.portrait ? 18 : game.character.side === 'left' ? 14 : 84);
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	// three throws, each from off one side of the screen, landing across the upper half
	const throws = [
		{ x: rand(18, 30), y: rand(22, 34), from: -1, at: 250 },
		{ x: rand(62, 76), y: rand(16, 28), from: 1, at: 520 },
		{ x: rand(40, 54), y: rand(38, 48), from: -1, at: 790 },
	].map((t) => ({
		...t,
		size: rand(15, 20),
		// the splat: a core and lumps of snow thrown out around it
		lumps: Array.from({ length: 9 }, (_, i) => {
			const a = (i / 9) * Math.PI * 2 + rand(-0.3, 0.3);
			const d = rand(0.32, 0.62);
			return { x: 50 + Math.cos(a) * d * 50, y: 50 + Math.sin(a) * d * 50, r: rand(5, 11) };
		}),
		drips: Array.from({ length: 3 }, () => ({ x: rand(36, 64), len: rand(10, 26), w: rand(3, 5) })),
	}));
	// the burst he pops up out of
	const puffs = Array.from({ length: 12 }, (_, i) => {
		const a = -Math.PI / 2 + ((i / 11) - 0.5) * Math.PI * 1.3;
		return { dx: Math.cos(a) * rand(6, 13), dy: Math.sin(a) * rand(8, 18), size: rand(6, 12), delay: 2380 + rand(0, 80) };
	});

	onMount(() => {
		const timers = [
			setTimeout(() => audio.play('sfx.wildland'), throws[0].at + 330),
			setTimeout(() => audio.play('sfx.wildland', 1.08), throws[2].at + 330),
			setTimeout(() => audio.play('sfx.reelstop'), 1700),
			setTimeout(() => audio.play('sfx.wildland', 0.92), 2400),
			setTimeout(() => (stateShell.entering = false), 3400),
		];
		return () => timers.forEach(clearTimeout);
	});
</script>

<div class="entrance" aria-hidden="true">
	<div class="chill"></div>
	{#each throws as t}
		<i
			class="ball"
			style:left="{t.x}%"
			style:top="{t.y}%"
			style:--from="{t.from * 70}vw"
			style:width="{t.size * 0.35}vh"
			style:height="{t.size * 0.35}vh"
			style:animation-delay="{t.at}ms"
		></i>
		<svg
			class="splat"
			viewBox="0 0 100 130"
			style:left="{t.x}%"
			style:top="{t.y}%"
			style:width="{t.size}vh"
			style:height="{t.size * 1.3}vh"
			style:animation-delay="{t.at + 330}ms"
		>
			{#each t.drips as d}
				<rect x={d.x - d.w / 2} y="50" width={d.w} height={d.len + 20} rx={d.w / 2} class="snow" />
			{/each}
			<circle cx="50" cy="50" r="27" class="snow" />
			{#each t.lumps as l}
				<circle cx={l.x} cy={l.y} r={l.r} class="snow" />
			{/each}
			<circle cx="44" cy="44" r="12" class="shine" />
		</svg>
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
	/* a cold blue hush while the snowballs fly, clearing as the board lands */
	.chill {
		position: absolute;
		inset: 0;
		background: radial-gradient(ellipse at 50% 40%, rgba(40, 80, 140, 0.25), rgba(8, 20, 50, 0.6));
		animation: chill 1900ms ease-in both;
	}
	@keyframes chill {
		0% { opacity: 0; }
		12% { opacity: 1; }
		70% { opacity: 1; }
		100% { opacity: 0; }
	}
	/* a snowball thrown from off the side, growing as it comes at the glass */
	.ball {
		position: absolute;
		border-radius: 50%;
		translate: -50% -50%;
		background: radial-gradient(circle at 35% 30%, #ffffff, #e4f0fb 55%, #a9c6e2);
		box-shadow: 0 0 1vh rgba(255, 255, 255, 0.5);
		opacity: 0;
		animation: throw 330ms cubic-bezier(0.4, 0, 0.9, 0.6) both;
	}
	@keyframes throw {
		0% { opacity: 1; transform: translate(var(--from), -18vh) scale(0.5); }
		99% { opacity: 1; transform: translate(0, 0) scale(2.6); }
		100% { opacity: 0; transform: translate(0, 0) scale(2.6); }
	}
	/* it splats on the glass, holds, then slides and fades */
	.splat {
		position: absolute;
		translate: -50% -38%;
		opacity: 0;
		overflow: visible;
		filter: drop-shadow(0 0.4vh 0.6vh rgba(30, 60, 110, 0.35));
		animation: splat 2300ms ease-out both;
	}
	.snow { fill: #f7fbff; }
	.shine { fill: #ffffff; opacity: 0.9; }
	@keyframes splat {
		0% { opacity: 1; transform: scale(0.35); }
		8% { opacity: 1; transform: scale(1.12, 0.92); }
		16% { transform: scale(1); }
		70% { opacity: 1; transform: translateY(1.5vh); }
		100% { opacity: 0; transform: translateY(5vh); }
	}
	/* the burst of snow he pops up out of */
	.puff {
		position: absolute;
		bottom: 22%;
		border-radius: 50%;
		background: radial-gradient(circle, #ffffff 30%, rgba(230, 242, 255, 0.85) 60%, rgba(230, 242, 255, 0));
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
