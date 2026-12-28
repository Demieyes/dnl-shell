<script lang="ts">
	// The scene change as a tide (game.wipe.tide): the sea rises with the game's ship riding its crest, one big swell lifts over
	// the whole screen, the scene changes behind it, and the water drops away as the ship sails off. Flat colours and a dark
	// outline, like the symbols. The water wears the colours of the scene showing: day blue, or the bonus's sunset.
	// (Dylan, 28 Dec 2026: "there's no actual animation for the transition ... it just goes kind of blank")
	// Only ready-made pictures (tide.ts) that slide: nothing is drawn, filtered or recoloured while it runs.
	import { WIPE_MS, stateShell } from './stateShell.svelte';
	import { game } from '../game/gameConfig';
	import { tideArt } from './tide';

	const art = tideArt();
	const bonus = $derived(stateShell.scene === 'bonus');
	const tone = $derived(game.wipe?.tones?.[bonus ? 1 : 0]);
	const drops = Array.from({ length: 10 }, (_, i) => ({ left: 6 + ((i * 47) % 88), size: 1.6 + ((i * 29) % 26) / 10, lift: 16 + ((i * 37) % 30), side: ((i * 53) % 24) - 12, lag: (i * 31) % 170 }));
	// the brew thrown up by the front of the board as it cuts the wave
	const spray = Array.from({ length: 14 }, (_, i) => ({ size: 1.1 + ((i * 31) % 24) / 10, x: ((i * 37) % 34) - 6, y: -8 - ((i * 43) % 20), lag: -((i * 113) % 640) }));
	const put = (node: HTMLElement, pics: (HTMLElement | undefined)[]) => {
		for (const pic of pics) if (pic) {
			pic.className = 'pic'; pic.style.cssText = ''; node.append(pic);
			if (pic instanceof HTMLVideoElement) { pic.currentTime = 0; pic.play().catch(() => undefined); }
		}
		return { destroy: () => pics.forEach((pic) => pic instanceof HTMLVideoElement && pic.pause()) };
	};
</script>

<div class="tide" class:bonus style:--ms="{WIPE_MS}ms" style:--wave="{art.wave}px" style:--drop={tone?.mid} style:--foam={tone?.foam} style:--dropInk={tone?.ink} aria-hidden="true">
	<div class="sea"><div class="run" style:width="{art.wide}px" style:height="{art.sea.tall}px" style:top="{-art.top - window.innerHeight * 0.07}px" use:put={art.sea.pics}></div></div>
	<!-- the ship and the wave before it stay in view the whole way: the swell rises behind them -->
	<div class="near">
		<div class="course"><div class="ship" class:filmed={Boolean(game.wipe?.rider)} use:put={[art.ship]}></div>
			{#if game.wipe?.rider}<div class="wake">{#each spray as s, i (i)}<b style:width="{s.size}vmin" style:--x="{s.x}vmin" style:--y="{s.y}vmin" style:animation-delay="{s.lag}ms"></b>{/each}</div>{/if}
		</div>
		{#each drops as drop, i (i)}
			<i style:left="{drop.left}vw" style:width="{drop.size}vmin" style:--lift="{-drop.lift}vh" style:--side="{drop.side}vw" style:animation-delay="{drop.lag}ms"></i>
		{/each}
		<div class="run other" style:width="{art.wide}px" style:height="{art.near.tall}px" style:top="{-art.top + window.innerHeight * 0.05}px" use:put={art.near.pics}></div>
	</div>
</div>

<style>
	.tide { position: absolute; inset: 0; overflow: hidden; contain: strict; }
	/* the sea's level: it comes up to the middle, one swell goes over the top (the scene changes at 50%), and it falls away */
	.sea { position: absolute; left: 0; right: 0; top: 0; height: 100%; animation: level var(--ms) both; will-change: transform; }
	@keyframes level {
		0% { transform: translate3d(0, 118vh, 0); animation-timing-function: cubic-bezier(0.3, 0, 0.4, 1); }
		21% { transform: translate3d(0, 62vh, 0); animation-timing-function: ease-in-out; }
		32% { transform: translate3d(0, 66vh, 0); animation-timing-function: cubic-bezier(0.6, 0, 0.5, 1); }
		44%, 58% { transform: translate3d(0, -14vh, 0); animation-timing-function: cubic-bezier(0.5, 0, 0.45, 1); }
		72% { transform: translate3d(0, 66vh, 0); animation-timing-function: ease-in-out; }
		80% { transform: translate3d(0, 62vh, 0); animation-timing-function: cubic-bezier(0.6, 0, 0.8, 0.7); }
		100% { transform: translate3d(0, 122vh, 0); }
	}
	.near { position: absolute; left: 0; right: 0; top: 0; height: 100%; animation: ride var(--ms) both; will-change: transform; }
	@keyframes ride {
		0% { transform: translate3d(0, 118vh, 0); animation-timing-function: cubic-bezier(0.3, 0, 0.4, 1); }
		21% { transform: translate3d(0, 62vh, 0); animation-timing-function: ease-in-out; }
		32% { transform: translate3d(0, 68vh, 0); animation-timing-function: ease-in-out; }
		48% { transform: translate3d(0, 56vh, 0); animation-timing-function: ease-in-out; }
		66% { transform: translate3d(0, 68vh, 0); animation-timing-function: ease-in-out; }
		80% { transform: translate3d(0, 62vh, 0); animation-timing-function: cubic-bezier(0.6, 0, 0.8, 0.7); }
		100% { transform: translate3d(0, 122vh, 0); }
	}
	.run { position: absolute; left: 0; animation: run var(--ms) linear both; will-change: transform; }
	.run.other { animation-name: other; }
	@keyframes run { from { transform: translate3d(0, 0, 0); } to { transform: translate3d(calc(var(--wave) * -1.6), 0, 0); } }
	@keyframes other { from { transform: translate3d(calc(var(--wave) * -1.6), 0, 0); } to { transform: translate3d(0, 0, 0); } }
	.run :global(.pic) { position: absolute; inset: 0; width: 100%; height: 100%; }
	/* the sunset water lies over the day's and only fades in or out */
	.run :global(.pic:last-child) { opacity: 0; transition: opacity 0.3s linear; will-change: opacity; }
	.bonus .run :global(.pic:last-child) { opacity: 1; }

	.course { position: absolute; left: 0; top: 0; animation: sail var(--ms) both; will-change: transform; }
	@keyframes sail {
		0% { transform: translate3d(-75vmin, 0, 0); animation-timing-function: cubic-bezier(0.25, 0.4, 0.5, 1); }
		36% { transform: translate3d(calc(42vw - 36vmin), 0, 0); animation-timing-function: linear; }
		62% { transform: translate3d(calc(56vw - 36vmin), 0, 0); animation-timing-function: cubic-bezier(0.5, 0, 0.8, 0.6); }
		92%, 100% { transform: translate3d(110vw, 0, 0); }
	}
	.ship { position: absolute; left: 0; bottom: -10vh; width: min(72vmin, 66vh); transform-origin: 50% 90%; animation: rock var(--ms) ease-in-out both; will-change: transform; }
	.ship.filmed { width: min(86vmin, 74vh); bottom: -9vh; animation-name: ease; }
	/* she does her own rocking in the film: the board only leans a little with the swell */
	@keyframes ease { 0% { transform: rotate(-3deg); } 30% { transform: rotate(-2deg); } 42% { transform: rotate(-9deg); } 60% { transform: rotate(6deg); } 100% { transform: rotate(0); } }
	.wake { position: absolute; left: min(62vmin, 53vh); top: 1vh; }
	.wake b { position: absolute; aspect-ratio: 1; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #fff 0 14%, var(--foam, #fff) 30%, var(--drop) 78%); animation: throw 640ms cubic-bezier(0.2, 0.6, 0.6, 1) infinite; will-change: transform, opacity; }
	@keyframes throw { 0% { transform: translate(0, 0) scale(0.5); opacity: 0; } 14% { opacity: 1; } 60% { transform: translate(calc(var(--x) * 0.75), var(--y)) scale(1); opacity: 1; } 100% { transform: translate(var(--x), 3vmin) scale(0.6); opacity: 0; } }
	.ship :global(.pic) { display: block; width: 100%; height: auto; }
	@keyframes rock {
		0% { transform: rotate(-7deg); } 16% { transform: rotate(4deg); } 30% { transform: rotate(-5deg); } 42% { transform: rotate(-15deg); }
		60% { transform: rotate(11deg); } 74% { transform: rotate(-4deg); } 88%, 100% { transform: rotate(4deg); }
	}

	/* spray thrown up as the swell breaks, on the way up and again on the way down */
	i { position: absolute; top: 2vh; aspect-ratio: 1; border-radius: 50%; background: var(--drop, #fffdf2); border: 0.35vmin solid var(--dropInk, #0c2540); opacity: 0; animation: spray var(--ms) both; will-change: transform, opacity; }
	@keyframes spray {
		0%, 30% { transform: translate(0, 4vh) scale(0.4); opacity: 0; } 32% { opacity: 1; animation-timing-function: cubic-bezier(0.2, 0.7, 0.6, 1); }
		44% { transform: translate(var(--side), var(--lift)) scale(1); opacity: 1; } 45%, 57% { transform: translate(0, 4vh) scale(0.4); opacity: 0; } 58% { opacity: 1; animation-timing-function: cubic-bezier(0.2, 0.7, 0.6, 1); }
		70% { transform: translate(calc(var(--side) * -1), var(--lift)) scale(0.9); opacity: 1; } 78%, 100% { transform: translate(calc(var(--side) * -1.4), 6vh) scale(0.5); opacity: 0; }
	}
</style>
