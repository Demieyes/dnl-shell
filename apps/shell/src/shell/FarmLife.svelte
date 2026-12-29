<script lang="ts">
	// Dice Yard's yard moves by itself (game.farm; Dylan, 29 Dec 2026: "Have some background movement too, move the dice scarecrow over so it's
	// fully visible and have its head spin around"). Pieces cut out of the painting (games/dice-yard/source/tools/make_farm.py), each moved by the
	// browser alone: clouds, sun rays, chimney smoke, a hen in the loft and a chick in the hen house, straw on the wind, and the scarecrow, whose
	// dice head spins every few seconds. In the bonus: a lantern swings, the wheel turns. Places are pixels of the 2560 x 1440 painting.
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
		const edge = w / 2 + (w / 2 - 8) / 1.03 - ARM * u;
		if (portrait) return Math.min(X(1892), edge);
		const b = context.stateGameDerived.boardRect();
		const right = b.left + b.width * (1 + 1 / 12);
		return Math.min(edge, Math.max(X(2090), w / 2 + (right - w / 2) / 1.03 + (ARM + 6) * u));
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
				if (count % 2) move(turn + FRAMES * 3, 2100, true);
				else move(turn + (turn > 4 ? -turn : 9), 700, false);
			}, count ? 2400 + Math.random() * 1800 : 1500);
		};
		next();
		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(timer);
		};
	});

	const clouds = $derived(portrait ? [['cloud-2', 312, 146, 40, 74, -8], ['cloud-1', 510, 186, 150, 96, -58]] as const : [['cloud-2', 312, 146, 24, 58, -14], ['cloud-1', 380, 139, 40, 58, -43]] as const);
	const straws = Array.from({ length: 6 }, (_, i) => ({ top: 14 + ((i * 37) % 62), time: 9 + ((i * 5) % 6), delay: -i * 2.7, size: 0.8 + (i % 3) * 0.25 }));
	const lit = $derived(stateShell.screen !== 'loading');
</script>

<div class="farm" class:tall={portrait} bind:clientWidth={w} bind:clientHeight={h} aria-hidden="true">
	{#if w && lit}
		<div class="day" class:off={night}>
			{#each clouds as [name, cw, ch, y, time, delay]}
				<i class="cloud" style="top:{Y(y)}px;width:{cw * u}px;height:{ch * u}px;background-image:url({f(name)});--from:{w + 20}px;--to:{portrait ? -cw * u - 20 : X(900)}px;animation-duration:{time}s;animation-delay:{delay}s"></i>
			{/each}
			<i class="rays" style="{at(1040, 15, 650, 247)};background-image:url({f('rays')});transform-origin:{((1363 - 1040) / 650) * 100}% {((394 - 15) / 247) * 100}%"></i>
			{#each [0, 1, 2, 3] as i}
				<i class="smoke" style="{portrait ? at(862, 205, 46, 46) : at(2392, 128, 62, 62)};--rise:{-52 * u}px;--lean:{60 * u}px;animation-delay:{-i * 1.15}s"></i>
			{/each}
			{#if !portrait}
				<div class="hole" style="{at(236, 320, 254, 170)};clip-path:polygon(11% 9%, 75% 36%, 72% 100%, 6% 100%)"><i class="hen" style="background-image:url({fileUrl('yard/hens.webp')});--h:{150 * u}px;left:{52 * u}px"></i></div>
				<i class="over" style="{at(236, 390, 254, 170)};background-image:url({f('straw-loft')})"></i>
				<div class="hole" style="{at(2222, 526, 108, 116)};clip-path:ellipse(50% 52% at 50% 52%)"><i class="chick" style="background-image:url({f('chick')});width:{104 * u}px;height:{70 * u}px"></i></div>
				<i class="over" style="{at(2180, 596, 160, 84)};background-image:url({f('straw-hole')})"></i>
			{:else}
				<i class="trot" style="top:{h / 2 + (1770 - 1280) * k}px;--h:{230 * k}px;background-image:url({fileUrl('yard/hens.webp')});--from:{-240 * k}px;--to:{w + 20}px"></i>
			{/if}
			<div class="crow" style="left:{post - 130 * u}px;top:{Y(150)}px;width:{335 * u}px;height:{390 * u}px">
				<i class="body" style="background-image:url({f('scarecrow')})"></i>
				<i class="head" style="width:{186 * u}px;height:{186 * u}px;left:{(1892 - 1725 - 93) * u}px;top:{(223 - 150 - 93) * u}px;background-image:url({f('head')});background-position:{((shown % 6) / 5) * 100}% {(Math.floor(shown / 6) / 5) * 100}%;translate:0 {-hop * 16 * u}px"></i>
			</div>
			{#each straws as s}
				<i class="straw" style="top:{s.top}%;width:{34 * s.size * u}px;--across:{-w - 80}px;--dip:{70 * u}px;animation-duration:{s.time}s;animation-delay:{s.delay}s"></i>
			{/each}
		</div>
		{#if !portrait}
			<div class="barn" class:off={!night}>
				<i class="spokes" style={at(2307 - 141, 475 - 158, 282, 316)}><b style="background-image:url({f('spokes')})"></b></i>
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
	.rays { animation: shine 2.6s ease-in-out infinite alternate; }
	@keyframes shine { from { transform: scale(0.97) rotate(-3deg); } to { transform: scale(1.07) rotate(3deg); } }
	.smoke { border-radius: 50%; background: #fdf0dc; box-shadow: inset 0 0 0 max(1.5px, 0.22vmin) #160c08; animation: puff 4.6s linear infinite; will-change: transform, opacity; }
	@keyframes puff { 0% { transform: translate(0, 30%) scale(0.25); opacity: 0; } 12% { opacity: 1; } 70% { opacity: 0.9; } 100% { transform: translate(var(--lean), var(--rise)) scale(1.35); opacity: 0; } }

	.hole { position: absolute; overflow: hidden; }
	/* the hen comes up out of the straw, looks round, ducks, comes up again */
	.hen { width: var(--h); height: var(--h); top: 24%; background-size: 400% 100%; background-position: 66.667% 0; animation: peek 7.5s ease-in-out infinite; }
	@keyframes peek { 0%, 12% { transform: translateY(95%); } 17% { transform: translateY(-6%) rotate(-5deg); } 20%, 30% { transform: translateY(0) rotate(0); } 33%, 40% { transform: translateY(2%) rotate(9deg); } 44%, 50% { transform: translateY(0) rotate(-6deg); } 54%, 66% { transform: translateY(95%); } 70% { transform: translateY(-9%); } 73%, 84% { transform: translateY(0); } 88%, 100% { transform: translateY(95%); } }
	.chick { left: 2%; top: 26%; animation: pop 5.6s ease-in-out infinite; }
	@keyframes pop { 0%, 20% { transform: translateY(130%); } 27% { transform: translateY(-14%) scaleY(1.1); } 31%, 36% { transform: translateY(0); } 40% { transform: translateY(-12%) rotate(-7deg); } 44% { transform: translateY(0); } 48% { transform: translateY(-12%) rotate(7deg); } 52%, 62% { transform: translateY(0); } 70%, 100% { transform: translateY(130%); } }
	/* a phone shows the open yard under the board: a hen runs across it */
	.trot { left: 0; width: var(--h); height: var(--h); background-size: 400% 100%; animation: cross 13s linear infinite, legs 420ms step-end infinite; }
	@keyframes cross { 0%, 42% { transform: translateX(var(--from)); } 86%, 100% { transform: translateX(var(--to)); } }
	@keyframes legs { 0% { background-position: 0 0; } 25% { background-position: 33.333% 0; } 50% { background-position: 66.667% 0; } 75% { background-position: 100% 0; } }

	.crow { position: absolute; transform-origin: 37% 98%; animation: sway 3.4s ease-in-out infinite; }
	.body { inset: 0; }
	.head { background-size: 600% 600%; transform-origin: 50% 80%; }
	@keyframes sway { 0%, 100% { transform: rotate(-3.2deg); } 50% { transform: rotate(3.2deg); } }

	.straw { left: calc(100% + 20px); height: max(3px, 0.55vmin); border-radius: 2px; background: #ffce24; box-shadow: 0 0 0 max(1px, 0.16vmin) #160c08; animation: blow linear infinite; will-change: transform; }
	@keyframes blow { 0% { transform: translate(0, 0) rotate(0); } 25% { transform: translate(calc(var(--across) * 0.25), var(--dip)) rotate(160deg); } 50% { transform: translate(calc(var(--across) * 0.5), 0) rotate(330deg); } 75% { transform: translate(calc(var(--across) * 0.75), var(--dip)) rotate(500deg); } 100% { transform: translate(var(--across), 0) rotate(700deg); } }

	.lantern { animation: swing 3.1s ease-in-out infinite; }
	@keyframes swing { 0%, 100% { transform: rotate(-5deg); } 50% { transform: rotate(5deg); } }
	/* the wheel is an oval in the painting: it turns as a circle inside that oval */
	.spokes b { position: absolute; inset: 0; display: block; background-size: 100% 100%; }
	.spokes { overflow: hidden; border-radius: 50%; }
	.spokes b { animation: roll 14s linear infinite; }
	@keyframes roll { from { transform: scaleY(1.12) rotate(0); } to { transform: scaleY(1.12) rotate(360deg); } }
	@media (prefers-reduced-motion: reduce) { .farm :global(*) { animation-play-state: paused; } }
</style>
