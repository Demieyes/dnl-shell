<script lang="ts">
	// The entrance after the title screen (game.entrance 'storm'), about 3.4 s: the sky goes dark and
	// three bolts strike; the board drops out of the sky and lands with a thud; the logo slams in; a
	// bolt strikes where the character stands and he appears in its flash; the controls rise up.
	// This component draws the dark sky and the bolts; Shell moves the board, logo, character and bar
	// with the `entering` class while stateShell.entering is on.
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';
	import GodStorm from './GodStorm.svelte';

	type Props = { portrait: boolean };
	const props: Props = $props();

	// the character's spot: centred in his gutter on wide screens, bottom-left on a phone
	const heroX = $derived(props.portrait ? 18 : game.character.side === 'left' ? 14 : 84);
	const jag = (x: number) => {
		const points: string[] = [];
		for (let i = 0; i <= 10; i += 1) {
			const t = i / 10;
			points.push(`${(x + (i === 0 || i === 10 ? 0 : (Math.random() - 0.5) * 9)).toFixed(1)},${(t * 100).toFixed(1)}`);
		}
		return points.join(' ');
	};
	const sky = [jag(20 + Math.random() * 8), jag(48 + Math.random() * 6), jag(74 + Math.random() * 8)];
	const hero = $derived(jag(heroX));

	// game.lightning 'gold': three gold bolts down to the temple floor, the biggest one where he stands
	const gold = game.lightning === 'gold';
	const strikes = $derived([[0.2, 180], [0.52, 520], [0.76, 860]].map(([x, at]) => ({ at, from: [x + (Math.random() - 0.5) * 0.22, -0.03] as [number, number], to: [x, props.portrait ? 0.74 : 0.82] as [number, number], size: 1 })).concat([{ at: 2340, from: [heroX / 100 - 0.06, -0.03], to: [heroX / 100, props.portrait ? 0.84 : 0.9], size: 1.7 }]));

	onMount(() => {
		const timers = [
			setTimeout(() => audio.play('sfx.wildland'), 250),
			setTimeout(() => audio.play('sfx.wildland'), 2400),
			setTimeout(() => (stateShell.entering = false), 3500),
		];
		return () => timers.forEach(clearTimeout);
	});
</script>

<div class="entrance" class:gold aria-hidden="true">
	<div class="night"></div>
	{#if gold}<GodStorm {strikes} />{:else}
	<svg viewBox="0 0 100 100" preserveAspectRatio="none">
		{#each sky as bolt, index}
			<polyline class="glow sky" points={bolt} style:animation-delay="{200 + index * 260}ms" />
			<polyline class="core sky" points={bolt} style:animation-delay="{200 + index * 260}ms" />
		{/each}
		<polyline class="glow hero" points={hero} />
		<polyline class="core hero" points={hero} />
	</svg>
	<div class="flash one"></div>
	<div class="flash two" style:--x="{heroX}%"></div>
	{/if}
</div>

<style>
	.entrance {
		position: absolute;
		inset: 0;
		pointer-events: none;
		z-index: 5;
	}
	/* the sky goes dark while the bolts strike, and clears as the board lands */
	.night {
		position: absolute;
		inset: 0;
		background: radial-gradient(ellipse at 50% 30%, rgba(10, 20, 50, 0.55), rgba(2, 4, 14, 0.85));
		animation: night 2000ms ease-in both;
	}
	.gold .night { background: radial-gradient(ellipse at 50% 30%, rgba(60, 14, 52, 0.6), rgba(14, 3, 18, 0.88)); }
	@keyframes night {
		0% { opacity: 0; }
		12% { opacity: 1; }
		70% { opacity: 1; }
		100% { opacity: 0; }
	}
	svg {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}
	polyline {
		fill: none;
		stroke-linejoin: round;
		stroke-linecap: round;
		opacity: 0;
	}
	.glow { stroke: #4f9dff; stroke-width: 2; filter: blur(1.1px); }
	.core { stroke: #fff; stroke-width: 0.55; }
	.sky { animation: strike 700ms ease-out both; }
	.hero { animation: strike 800ms 2400ms ease-out both; }
	@keyframes strike {
		0% { opacity: 0; }
		8% { opacity: 1; }
		20% { opacity: 0.2; }
		30% { opacity: 1; }
		100% { opacity: 0; }
	}
	.flash {
		position: absolute;
		inset: 0;
		opacity: 0;
	}
	.flash.one {
		background: radial-gradient(ellipse at 50% 30%, rgba(200, 230, 255, 0.85), rgba(80, 150, 255, 0) 70%);
		animation: flash 600ms 220ms ease-out both;
	}
	.flash.two {
		background: radial-gradient(circle at var(--x) 70%, #ffffff, rgba(160, 210, 255, 0.8) 18%, rgba(80, 150, 255, 0) 55%);
		animation: flash 700ms 2420ms ease-out both;
	}
	@keyframes flash {
		0% { opacity: 0; }
		15% { opacity: 1; }
		100% { opacity: 0; }
	}
</style>
