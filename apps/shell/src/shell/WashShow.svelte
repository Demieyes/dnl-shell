<script lang="ts">
	// Puts washShow.ts behind and in front of a win's title for as long as the banner is up (game.washShow, Full Service).
	import { onMount } from 'svelte';

	import type { WinTier } from '../game/gameTypes';
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { noAlphaVideo } from './preload';
	import { washShow } from './washShow';

	const { tier, done }: { tier: WinTier; done: boolean } = $props();
	const show = washShow();
	let behind = $state<HTMLDivElement>();
	let ahead = $state<HTMLDivElement>();
	let w = $state(0);
	let h = $state(0);
	let began = 0;
	let running = $state(false);
	const clock = () => (performance.now() - began) / 1000;

	// from the fifth tier she steps out in front of it all; her clips begin and end in one pose, so one runs into the next
	const full = $derived(['insane', 'max'].includes(tier));
	const ACTS = game.character.calm ? ['bigwin'] : ['bigwin', 'bonus'];
	let act = $state(0);
	const films = $state<HTMLVideoElement[]>([]);
	let shown = $state(-1);
	$effect(() => {
		if (!full) return;
		if (noAlphaVideo) {
			const timer = setTimeout(() => (act += 1), game.character?.clipLengths?.[ACTS[act % ACTS.length]] ?? 5000);
			return () => clearTimeout(timer);
		}
		const film = films[act % ACTS.length];
		if (!film) return;
		film.currentTime = 0;
		film.play().catch(() => undefined);
	});

	onMount(() => {
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		behind?.append(show.back);
		ahead?.append(show.front);
		show.resize(w || innerWidth, h || innerHeight);
		show.begin();
		began = performance.now();
		running = true;
		let frame = requestAnimationFrame(function run() {
			show.draw(clock());
			frame = requestAnimationFrame(run);
		});
		return () => cancelAnimationFrame(frame);
	});
	$effect(() => {
		if (running) show.climb(tier, clock());
	});
	$effect(() => {
		if (running && done) show.finale(clock());
	});
	$effect(() => {
		if (w && h) show.resize(w, h);
	});
</script>

<div class="show" bind:clientWidth={w} bind:clientHeight={h} bind:this={behind} aria-hidden="true"></div>
<!-- (her clips are fetched as the banner opens, so she is there the moment the fifth tier is reached) -->
<div class="star" class:out={full} aria-hidden="true">
	{#if noAlphaVideo}
		{#if full}{#key act}<img class="up" src="{fileUrl(`character/${ACTS[act % ACTS.length]}.webp`)}#{act}" alt="" />{/key}{/if}
	{:else}
		{#each ACTS as name, i (name)}
			<video bind:this={films[i]} class:up={shown === i} src={fileUrl(`character/${name}.webm`)} preload="auto" muted playsinline onplaying={() => (shown = i)} onended={() => (act += 1)}></video>
		{/each}
	{/if}
</div>
<div class="show ahead" bind:this={ahead} aria-hidden="true"></div>

<style>
	.show { position: absolute; inset: 0; overflow: hidden; pointer-events: none; }
	.ahead { z-index: 2; }
	.show :global(canvas) { position: absolute; inset: 0; width: 100%; height: 100%; }
	/* beside the title on a wide screen, under it on a tall one */
	.star { position: absolute; left: -1vw; bottom: 0; height: 104vh; aspect-ratio: 9 / 16; pointer-events: none; visibility: hidden; filter: drop-shadow(0 0 2.4vh rgba(255, 244, 200, 0.55)); }
	.star.out { visibility: visible; animation: strut 620ms cubic-bezier(0.2, 1.2, 0.4, 1) both; }
	.star video, .star img { position: absolute; left: 0; bottom: 0; width: 100%; height: auto; opacity: 0; transition: opacity 0s 130ms; }
	.star .up { opacity: 1; z-index: 1; transition: opacity 130ms; }
	:global(.dnl[data-layout='portrait']) .star { left: 50%; height: 60vh; translate: -50% 0; bottom: 2vh; }
	:global(.dnl:has(.star.out) .stage .character) { visibility: hidden; }
	@keyframes strut { from { transform: translateX(-60%); opacity: 0; } }
	:global(.dnl[data-layout='portrait']) .star.out { animation-name: rise; }
	@keyframes rise { from { transform: translateY(60%); opacity: 0; } }
</style>
