<script lang="ts">
	// Draws winShow.ts behind a win's title for as long as the banner is up, stepping up with every tier it climbs.
	// The max win is its own scene (Dylan, Dec 2026: "very exciting and match the theme"): the yard goes dark while the
	// fire builds, then everything goes off at once and the husband himself steps up in the middle of it, in front of a
	// wall of fire, with fireworks over the fence and the whole cookout flying. `hit` is the moment it goes off.
	import { onMount } from 'svelte';

	import type { WinTier } from '../game/gameTypes';
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import RigFigure from './RigFigure.svelte';
	import { winShow } from './winShow';

	const { tier, max, done, hit, stepped = false }: { tier: WinTier; max: boolean; done: boolean; hit: number; /** he steps into the middle for this one (game.winShow.step) */ stepped?: boolean } = $props();
	// (polish.bigWins: even the first banner is a show)
	const POWER: Record<WinTier, number> = game.polish?.bigWins ? { nice: 0.32, amazing: 0.5, epic: 0.7, mega: 0.85, insane: 1, max: 1 } : { nice: 0, amazing: 0.22, epic: 0.45, mega: 0.65, insane: 0.88, max: 1 };

	const show = winShow();
	const flat = game.winShow?.flat;
	let behind = $state<HTMLDivElement>();
	let ahead = $state<HTMLDivElement>();
	let w = $state(0);
	let h = $state(0);
	let began = 0;
	let lit = $state(false);
	const clock = () => (performance.now() - began) / 1000;

	// who steps up for the max win: his own clips, one running into the next (they all start and end in one pose)
	const ua = typeof navigator === 'undefined' ? '' : navigator.userAgent;
	const pictures = /iPhone|iPad|iPod/.test(ua) || (/Safari\//.test(ua) && !/Chrome|Chromium|CriOS|FxiOS|Edg|Android/.test(ua)) || (typeof navigator !== 'undefined' && navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
	const acts = max ? (game.winShow?.hero ?? []) : (game.winShow?.step?.clips ?? []);
	const up = $derived(max ? lit : stepped);
	let act = $state(0);
	const zoom = $derived(game.character?.clipZoom?.[acts[act % acts.length]] ?? 1);
	const clip = $derived(acts.length ? fileUrl(`character/${acts[act % acts.length]}.${pictures ? 'webp' : 'webm'}`) : undefined);
	$effect(() => {
		if (!pictures || !up || !clip) return;
		const timer = setTimeout(() => (act += 1), game.character?.clipLengths?.[acts[act % acts.length]] ?? 3000);
		return () => clearTimeout(timer);
	});
	const films = $state<HTMLVideoElement[]>([]);
	let shown = $state(-1);
	$effect(() => {
		if (pictures || !up || !acts.length) return;
		const film = films[act % acts.length];
		if (!film) return;
		film.currentTime = 0;
		film.play().catch(() => undefined);
	});
	const fade = (_node: Element, { hold = false }: { hold?: boolean }) => ({ duration: game.character?.cut ? 0 : 200, css: (t: number) => (hold ? 'z-index:1' : `opacity:${t};z-index:2`) });

	onMount(() => {
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
			lit = true;
			return;
		}
		if (!flat) behind?.append(show.light);
		ahead?.append(show.front);
		show.resize(w || innerWidth, h || innerHeight, window.devicePixelRatio);
		show.begin({ power: max ? 0.1 : POWER[tier], max: false });
		began = performance.now();
		let frame = requestAnimationFrame(function run() {
			const t = clock();
			if (max && !lit && t * 1000 >= hit) {
				lit = true;
				show.set({ power: 1, max: true });
				show.boom(t, 1.6);
				show.salute(t, 5, 0.1);
			}
			show.draw(t);
			frame = requestAnimationFrame(run);
		});
		return () => cancelAnimationFrame(frame);
	});
	// each tier it climbs is a hit of its own
	let climbed: WinTier | undefined;
	$effect(() => {
		const now = tier;
		if (max || !began || climbed === now) return;
		climbed = now;
		show.set({ power: POWER[now], max: false, clear: stepped });
		show.boom(clock(), 0.45 + POWER[now] * 0.8);
		if (POWER[now] > 0.5) show.salute(clock(), 3);
	});
	// the count is over: the grand finale
	$effect(() => {
		if (!done || !began) return;
		show.boom(clock(), max ? 1.8 : 0.7 + POWER[tier]);
		if (max || POWER[tier] > 0.4) show.salute(clock(), max ? 14 : 4, max ? 0.12 : 0.18);
	});
	$effect(() => {
		if (w && h) show.resize(w, h, window.devicePixelRatio);
	});
</script>

<div class="show" class:max class:lit class:stepped={!max && stepped} class:flat={Boolean(flat)} bind:clientWidth={w} bind:clientHeight={h} aria-hidden="true">
	{#if flat}<div class="burst" class:full={max && lit} style:--a={flat[0]} style:--b={flat[1]} style:--k={max ? 0.5 : 0.42 + POWER[tier] * 0.75}><i></i></div>{/if}
	<div class="layer" bind:this={behind}></div>
	{#if acts.length && game.character?.rig && (max || stepped)}
		<div class="hero rigged" class:cut={true} class:raised={game.winShow?.raised} style:--grow={game.winShow?.grow ?? 1} style:--size={game.winShow?.size ?? 1} style:--lift={game.winShow?.lift ?? '0'} style:--size-up={game.winShow?.sizeUp ?? 1} style:visibility={up ? undefined : 'hidden'}><RigFigure clips={acts} on={up} /></div>
	{:else if clip && (max || stepped)}
		<div class="hero" class:cut={game.character?.cut} class:raised={game.winShow?.raised} style:--grow={game.winShow?.grow ?? 1} style:--size={game.winShow?.size ?? 1} style:--lift={game.winShow?.lift ?? '0'} style:--size-up={game.winShow?.sizeUp ?? 1}>
			{#if pictures}
				{#if up}{#key act}<img style:scale={zoom} src="{clip}#{act}" alt="" in:fade={{}} out:fade={{ hold: true }} />{/key}{/if}
			{:else}
				<!-- all her clips wait here from the start: the next one is shown once it is really running, and the last one stands
				     on its final frame until then, so she is never gone (28 Dec 2026) -->
				{#each acts as name, i (name)}
					<video bind:this={films[i]} class:up={up && shown === i} style:scale={game.character?.clipZoom?.[name] ?? 1} src={fileUrl(`character/${name}.webm`)} preload="auto" muted playsinline onplaying={() => (shown = i)} onended={() => (act += 1)}></video>
				{/each}
			{/if}
		</div>
	{/if}
	<div class="layer" bind:this={ahead}></div>
</div>

<style>
	.show { position: absolute; inset: 0; overflow: hidden; pointer-events: none; }
	.show.max { background: rgba(8, 3, 1, 0.9); animation: dark 500ms ease-out both; }
	.show.max.lit { background: radial-gradient(ellipse at 50% 45%, rgba(70, 20, 4, 0.72), rgba(10, 3, 1, 0.94) 75%); animation: jolt 620ms cubic-bezier(0.2, 0.7, 0.3, 1); }
	.layer { position: absolute; inset: 0; }
	.layer :global(canvas) { position: absolute; inset: 0; width: 100%; height: 100%; }
	/* he has stepped into the middle: his place beside the board is empty meanwhile */
	:global(.dnl:has(.show.max.lit) .stage .character), :global(.dnl:has(.show.stepped) .stage .character) { visibility: hidden; }
	/* he stands in the middle, cut at the knees by the fire in front of the lawn */
	.hero { position: absolute; left: 50%; bottom: -20vh; height: calc(116vh * var(--size) * var(--grow, 1)); aspect-ratio: 9 / 16; translate: -50% 0; }
	.lit .hero, .stepped .hero { animation: rise 900ms cubic-bezier(0.2, 1.25, 0.4, 1) both; }
	.hero video, .hero img { position: absolute; inset: auto 0 0 0; width: 100%; height: auto; transform-origin: 50% 100%; }
	.hero video { opacity: 0; transition: opacity 0s 200ms; }
	.hero video.up { opacity: 1; z-index: 2; transition: opacity 200ms; }
	.hero.cut video, .hero.cut video.up { transition: none; }
	/* (on the clip, not on the box: his arms reach out past the box) */
	.hero video, .hero img { -webkit-mask-image: linear-gradient(180deg, #000 80%, transparent 97%); mask-image: linear-gradient(180deg, #000 80%, transparent 97%); filter: drop-shadow(0 0 3vh rgba(255, 140, 30, 0.75)); }
	:global(.dnl[data-layout='portrait']) .hero { height: calc(78vh * var(--size-up) * var(--grow, 1)); bottom: 4vh; }
	/* game.winShow.raised: the title goes under the face, not across it */
	.hero.raised { bottom: var(--lift); }
	:global(.dnl[data-layout='portrait']) .hero.raised { bottom: 15vh; }
	/* game.winShow.flat: hard-edged rays, one ink line round them, no glow and no fades */
	.burst { position: absolute; left: 50%; top: 50%; width: 100vmin; height: 100vmin; margin: -50vmin 0 0 -50vmin; transform: scale(var(--k)); transition: transform 420ms cubic-bezier(0.3, 1.6, 0.5, 1); }
	.burst.full { transform: scale(3.2); }
	.burst i { position: absolute; inset: 0; border-radius: 50%; border: 1.2vmin solid #120a08; background: repeating-conic-gradient(var(--a) 0 11.25deg, var(--b) 11.25deg 22.5deg); animation: turn 26s linear infinite; }
	@keyframes turn { to { transform: rotate(360deg); } }
	.show.max.flat { background: rgba(18, 10, 8, 0.92); }
	.show.max.lit.flat { background: #120a08; }
	.flat .hero video, .flat .hero img { -webkit-mask-image: none; mask-image: none; filter: none; }
	@media (prefers-reduced-motion: reduce) { .burst i { animation: none; } }
	@keyframes dark { from { background: rgba(8, 3, 1, 0); } }
	@keyframes rise { 0% { transform: translateY(70%) scale(0.7); opacity: 0; } 35% { opacity: 1; } 100% { transform: none; } }
	@keyframes jolt { 12% { transform: translate(-1.2vh, 1vh) scale(1.04); } 26% { transform: translate(1vh, -0.9vh) scale(1.04); } 42% { transform: translate(-0.7vh, -0.5vh) scale(1.03); } 60% { transform: translate(0.4vh, 0.3vh) scale(1.02); } }
</style>
