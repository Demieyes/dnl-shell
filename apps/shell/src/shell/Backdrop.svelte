<script lang="ts">
	// Behind the bonus start card and the total-win card, as in Vampire Bride: the game's
	// own scene, blurred and dimmed, with a few slow motes of light.
	import { getContext } from '../game/context';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import RigFigure from './RigFigure.svelte';
	import { noAlphaVideo, softPicture } from './preload';

	// game.cardScene: the scene stays bright and in the game's colours, and the character stands in it, celebrating
	// (reviewer, Dec 2026: the bonus's start and total cards were text on black, the dullest screens in the game)
	const { figure, bonus = false }: { figure?: 'start' | 'end'; bonus?: boolean } = $props();
	const lively = game.cardScene;
	const figureUrl = figure && lively ? fileUrl(`decor/card-${figure}.webp`) : undefined;

	// she really moves on the cards (game.cardScene.clips): a still picture that only sways was called out (Dylan, 28 Dec 2026).
	// The still stands in only if her clip is slow to come.
	let tall = $state(typeof window !== 'undefined' && window.innerHeight > window.innerWidth);
	const alone = $derived(figure === 'start' && Boolean(lively?.startAlone) && tall);
	const clip = figure && !game.character?.rig ? lively?.clips?.[figure] : undefined;
	const zoom = clip ? game.character?.clipZoom?.[clip] : undefined;
	const clipUrl = clip ? fileUrl(`character/${clip}.${noAlphaVideo ? 'webp' : 'webm'}`) : undefined;
	let moving = $state(false);
	let late = $state(false);
	$effect(() => {
		if (!clipUrl) return;
		const timer = setTimeout(() => (late = true), 900);
		return () => clearTimeout(timer);
	});

	const context = getContext();
	const upright = $derived(['portrait', 'tablet'].includes(context.stateLayoutDerived.layoutType()));
	const picture = $derived(assetUrl(`background.${lively && bonus ? 'bonus' : 'base'}${upright ? '.portrait' : ''}`));
	const soft = $derived(softPicture(picture));
	const motes = Array.from({ length: 14 }, (_, index) => ({
		left: (index * 43 + 9) % 100,
		top: (index * 67 + 13) % 100,
		size: 3 + (index % 3) * 2,
		time: 5 + ((index * 7) % 6),
		delay: -((index * 13) % 9),
	}));
</script>

<svelte:window onresize={() => (tall = window.innerHeight > window.innerWidth)} />

<div class="backdrop" style:--film={lively?.filmHeight} style:--film-up={(figure === 'start' ? lively?.uprightStart : undefined) ?? lively?.uprightHeight} style:--film-bottom={lively?.filmHeight ? '0' : undefined} aria-hidden="true">
	{#if picture}<div class="picture" class:lively class:bright={lively?.bright && !lively.crisp} class:crisp={lively?.crisp} class:soft={Boolean(soft) && !lively?.crisp} style:background-image="url({lively?.crisp ? picture : (soft ?? picture)})"></div>{/if}
	{#if lively}<div class="vignette" class:bright={lively.bright} style:--glow={lively.glow}></div>{/if}
	{#if game.character?.rig && figure && lively && !alone}<div class="figure film rigged" class:left={lively.left} class:upright><RigFigure clips={[lively.clips?.[figure] ?? 'win', 'idle']} /></div>{/if}
	{#if alone}<!-- the card has the screen to itself -->{:else if clipUrl && noAlphaVideo}
		<img class="figure film" style:scale={zoom} class:left={lively?.left} class:upright src={clipUrl} alt="" draggable="false" />
	{:else if clipUrl}
		<video class="figure film" style:scale={zoom} class:left={lively?.left} class:upright class:moving src={clipUrl} autoplay loop muted playsinline preload="auto" onplaying={() => (moving = true)}></video>
	{/if}
	{#if figureUrl && !game.character?.rig && !alone && (!clipUrl || (late && !moving && !noAlphaVideo))}<img class="figure" class:upright class:truck={Boolean(game.road)} src={figureUrl} style:right={upright ? lively?.uprightRight : lively?.figureRight} alt="" draggable="false" />{/if}
	{#each motes as mote}
		<i
			style:left="{mote.left}%"
			style:top="{mote.top}%"
			style:width="{mote.size}px"
			style:animation-duration="{mote.time}s"
			style:animation-delay="{mote.delay}s"
		></i>
	{/each}
</div>

<style>
	.backdrop {
		position: absolute;
		inset: 0;
		overflow: hidden;
		background: #0b0812;
	}

	.picture {
		position: absolute;
		inset: -5%;
		background: center / cover no-repeat;
		filter: blur(max(1.6vmin, 10px)) brightness(0.3) saturate(0.4);
	}

	.picture.soft.soft.soft { filter: none; }
	.picture.lively { filter: blur(max(0.7vmin, 4px)) brightness(0.62) saturate(1.05); }
	.picture.lively.crisp { filter: brightness(0.62); }
	.picture.lively.bright { filter: blur(max(0.5vmin, 3px)) brightness(0.92) saturate(1.12); }
	.vignette.bright { opacity: 0.55; }
	.vignette {
		position: absolute;
		inset: 0;
		background: radial-gradient(ellipse 52% 62% at 42% 46%, color-mix(in srgb, var(--glow) 34%, transparent), transparent 72%), radial-gradient(ellipse 80% 80% at 45% 48%, rgba(10, 2, 18, 0.28), rgba(10, 2, 18, 0.72));
	}
	.figure {
		position: absolute;
		right: 3vw;
		bottom: -14vh;
		height: 92vh;
		transform-origin: 50% 100%;
		filter: drop-shadow(0 1.2vh 2vh rgba(0, 0, 0, 0.55));
		animation: enter 560ms 160ms cubic-bezier(0.25, 1.5, 0.45, 1) both, sway 3.4s 800ms ease-in-out infinite;
	}
	.figure.upright { right: -4vw; bottom: -5vh; height: 42vh; }
	/* her film: she stands in the lower half of it, feet on its bottom edge */
	.figure.film { right: 0; bottom: -4vh; height: var(--film, 118vh); aspect-ratio: 9 / 16; filter: none; animation: enter 560ms 160ms cubic-bezier(0.25, 1.5, 0.45, 1) both; }
	.figure.film:not(.upright) { bottom: var(--film-bottom, -4vh); }
	.figure.film.upright { right: -4vw; bottom: 3vh; height: var(--film-up, 52vh); }
	/* game.cardScene.left */
	.figure.film.left { right: auto; left: 1vw; bottom: 1vh; height: 98vh; animation-name: enterleft; }
	.figure.film.left.upright { left: 50%; translate: -50% 0; bottom: 7.5vh; height: 47vh; animation: enterup 560ms 160ms cubic-bezier(0.25, 1.4, 0.45, 1) both; }
	@keyframes enterleft { from { translate: -40vw 0; } }
	@keyframes enterup { from { translate: -50% 60vh; } }
	video.film:not(.moving) { visibility: hidden; }
	/* Gear Jammer: the whole truck and him, all in view: in the middle over the line that says to press, or beside the words
	   (the picture is 1000 x 741) */
	.figure.upright.truck { --w: min(92vw, 47vh); width: var(--w); height: auto; right: calc(50vw - var(--w) / 2); bottom: 15vh; }
	.figure.truck:not(.upright) { width: min(47vw, 100vh); height: auto; right: 2vw; bottom: 9vh; }
	@keyframes enter { from { translate: 40vw 0; } }
	@keyframes sway { 0%, 100% { rotate: -1.4deg; scale: 1 1; } 50% { rotate: 1.4deg; scale: 0.985 1.015; } }

	i {
		position: absolute;
		aspect-ratio: 1;
		border-radius: 50%;
		background: #ffe9b8;
		box-shadow: 0 0 6px 1px rgba(255, 220, 150, 0.7);
		opacity: 0;
		animation: mote ease-in-out infinite;
	}

	@keyframes mote {
		0%, 100% { opacity: 0; transform: translateY(0); }
		50% { opacity: 0.8; transform: translateY(-3vh); }
	}
</style>
