<script lang="ts">
	// A realistic cannon blast (game.fx.blast: a see-through clip, fire to the right) at x%, y% of its parent after
	// `delay` ms; `flip` fires it to the left. Plays once and fades. A browser without see-through WebM (Safari on an
	// iPhone) gets the animated WebP beside it. Captain Squawk, Dec 2026: "the cannon explosions should be more realistic".
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';

	type Props = { x: number; y: number; delay?: number; size?: number; flip?: boolean };
	const { x, y, delay = 0, size = 42, flip = false }: Props = $props();

	const base = game.fx?.blast ?? '';
	const webm = fileUrl(`${base}.webm`);
	const webp = fileUrl(`${base}.webp`);
	const canWebm =
		typeof document !== 'undefined' &&
		!/iPhone|iPad|iPod/.test(navigator.userAgent) &&
		!!document.createElement('video').canPlayType('video/webm; codecs="vp9"');
	let shown = $state(false);
	$effect(() => {
		const timer = setTimeout(() => (shown = true), delay);
		return () => clearTimeout(timer);
	});
</script>

{#if shown}
	{#if canWebm && webm}
		<video class="blast" class:flip src={webm} autoplay muted playsinline style:left="{x}%" style:top="{y}%" style:--s="{size}vmin" aria-hidden="true"></video>
	{:else if webp}
		<img class="blast" class:flip src={webp} alt="" style:left="{x}%" style:top="{y}%" style:--s="{size}vmin" aria-hidden="true" />
	{/if}
{/if}

<style>
	.blast {
		position: absolute;
		width: var(--s);
		height: var(--s);
		translate: -20% -50%;
		pointer-events: none;
		animation: blast-out 4.6s linear both;
	}
	.blast.flip {
		translate: -80% -50%;
		scale: -1 1;
	}
	@keyframes blast-out {
		0%, 70% { opacity: 1; }
		100% { opacity: 0; }
	}
</style>
