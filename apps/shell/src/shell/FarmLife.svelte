<script lang="ts">
	// Dice Yard's yard moves by itself (game.farm; Dylan, 29 Dec 2026: "Have some background movement too, move the dice scarecrow over so it's
	// fully visible and have its head spin around"). Pieces cut out of the painting (games/dice-yard/source/tools/make_farm.py), each moved by the
	// browser alone. Only a few since 2 Jan 2027, so the dice stand out: clouds, and the scarecrow in the field on the left, whose dice head spins now
	// and then. In the bonus a lantern swings. Places are pixels of the 2560 x 1440 painting.
	import { getContext } from '../game/context';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';

	const { portrait, night }: { portrait: boolean; night: boolean } = $props();
	const context = getContext();
	const f = (name: string) => fileUrl(`farm/${name}.webp`)!;

	let w = $state(0);
	let h = $state(0);
	// the painting is drawn to cover; the phone's picture holds the same horizon, 1.036 times as big, 680 px in and 190 px down (make_phone_yard.py)
	const k = $derived(Math.max(w / (portrait ? 1440 : 2560), h / (portrait ? 2560 : 1440)));
	const K = 1440 / 1390;
	const u = $derived(k * (portrait ? K : 1));
	const X = $derived((x: number) => (portrait ? w / 2 + ((x - 680) * K - 720) * k : w / 2 + (x - 1280) * k));
	const Y = $derived((y: number) => (portrait ? h / 2 + (y * K + 190 - 1280) * k : h / 2 + (y - 720) * k));
	const at = $derived((x: number, y: number, width: number, height: number) => `left:${X(x)}px;top:${Y(y)}px;width:${width * u}px;height:${height * u}px`);

	// he stands where all of him shows: clear of the board's frame, and inside a phone's edge
	const ARM = 152;
	const post = $derived.by(() => {
		if (portrait) return Math.min(X(1892), w / 2 + (w / 2 - 8) / 1.03 - ARM * u);
		return Math.max((ARM + 10) * u, (context.stateGameDerived.boardRect().left - context.stateGameDerived.boardRect().width / 12) / 2);
	});

	// his head: 36 pictures of a dice going round. It looks about, then spins, overshoots and settles
	const FRAMES = 36;
	let turn = $state(0);
	let hop = $state(0);
	const shown = $derived(((Math.round(turn) % FRAMES) + FRAMES) % FRAMES);
	$effect(() => {
		if (night || !w) return;
		let frame = 0;
		let timer: ReturnType<typeof setTimeout>;
		let count = 0;
		const move = (to: number, ms: number, spin: boolean) => {
			const from = turn;
			const start = performance.now();
			const step = (now: number) => {
				const t = Math.min(1, (now - start) / ms);
				// a spin winds back a little, whips round and rocks to a stop; a look is one smooth turn
				const e = spin ? (t < 0.14 ? -0.045 * Math.sin((t / 0.14) * Math.PI * 0.5) : t < 0.74 ? -0.045 + 1.085 * (1 - (1 - (t - 0.14) / 0.6) ** 2.4) : 1 + 0.04 * Math.cos(((t - 0.74) / 0.26) * Math.PI * 2.5) * (1 - (t - 0.74) / 0.26)) : t * t * (3 - 2 * t);
				turn = from + (to - from) * e;
				hop = spin ? Math.sin(Math.min(1, t / 0.8) * Math.PI) : 0;
				if (t < 1) frame = requestAnimationFrame(step);
				else {
					turn = ((to % FRAMES) + FRAMES) % FRAMES;
					next();
				}
			};
			frame = requestAnimationFrame(step);
		};
		const next = () => {
			timer = setTimeout(() => {
				if (document.hidden) return next();
				count += 1;
				if (count % 3 === 0) move(turn + FRAMES * 3, 2100, true);
				else move(turn + (turn > 4 ? -turn : 9), 700, false);
			}, count ? 5000 + Math.random() * 5000 : 4000);
		};
		next();
		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(timer);
		};
	});

	const clouds = $derived(portrait ? [['cloud-2', 312, 146, 40, 74, -8], ['cloud-1', 510, 186, 150, 96, -58]] as const : [['cloud-2', 312, 146, 24, 58, -14], ['cloud-1', 380, 139, 40, 58, -43]] as const);
	const lit = $derived(stateShell.screen !== 'loading');
</script>

<div class="farm" class:tall={portrait} bind:clientWidth={w} bind:clientHeight={h} aria-hidden="true">
	{#if w && lit}
		<div class="day" class:off={night}>
			{#each clouds as [name, cw, ch, y, time, delay]}
				<i class="cloud" style="top:{Y(y)}px;width:{cw * u}px;height:{ch * u}px;background-image:url({f(name)});--from:{w + 20}px;--to:{portrait ? -cw * u - 20 : X(900)}px;animation-duration:{time}s;animation-delay:{delay}s"></i>
			{/each}
			<div class="crow" style="left:{post - 130 * u}px;top:{Y(portrait ? 150 : 590)}px;width:{335 * u}px;height:{390 * u}px">
				<i class="body" style="background-image:url({f('scarecrow')})"></i>
				<i class="head" style="width:{186 * u}px;height:{186 * u}px;left:{(1892 - 1725 - 93) * u}px;top:{(223 - 150 - 93) * u}px;background-image:url({f('head')});background-position:{((shown % 6) / 5) * 100}% {(Math.floor(shown / 6) / 5) * 100}%;translate:0 {-hop * 16 * u}px"></i>
			</div>
		</div>
		{#if !portrait}
			<div class="barn" class:off={!night}>
				<i class="lantern" style="{at(1810, 120, 296, 404)};background-image:url({f('lantern')});transform-origin:{((1965 - 1810) / 296) * 100}% {((226 - 120) / 404) * 100}%"></i>
			</div>
		{/if}
	{/if}
</div>

<style>
	.farm, .day, .barn { position: absolute; inset: 0; pointer-events: none; }
	.farm { overflow: hidden; }
	.day, .barn { transition: opacity 900ms ease, visibility 0s; }
	.off { opacity: 0; visibility: hidden; transition: opacity 900ms ease, visibility 0s 900ms; }
	/* what cannot be seen does not run */
	.off :global(*) { animation-play-state: paused !important; }
	i { position: absolute; display: block; background-size: 100% 100%; background-repeat: no-repeat; }

	.cloud { left: 0; animation: drift linear infinite; will-change: transform; }
	@keyframes drift { from { transform: translateX(var(--from)); opacity: 1; } 94% { opacity: 1; } to { transform: translateX(var(--to)); opacity: 0; } }


	.crow { position: absolute; transform-origin: 37% 98%; animation: sway 3.4s ease-in-out infinite; }
	.body { inset: 0; }
	.head { background-size: 600% 600%; transform-origin: 50% 80%; }
	@keyframes sway { 0%, 100% { transform: rotate(-3.2deg); } 50% { transform: rotate(3.2deg); } }


	.lantern { animation: swing 3.1s ease-in-out infinite; }
	@keyframes swing { 0%, 100% { transform: rotate(-5deg); } 50% { transform: rotate(5deg); } }
	@media (prefers-reduced-motion: reduce) { .farm :global(*) { animation-play-state: paused; } }
</style>
