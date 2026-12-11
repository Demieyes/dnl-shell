<script lang="ts">
	// Life in the scene, after the first Vampire Husband build: rose bushes rooted in the
	// bottom corners that sway, a garland hung over the reel frame on wide screens, and
	// petals drifting down. All of it is optional art (decor/ in the asset manifest) and
	// none of it takes input.
	import { getContext } from '../game/context';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const context = getContext();
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	const wide = $derived(layoutType === 'desktop' || layoutType === 'landscape');
	const bush = assetUrl('decor.bush');
	const garland = assetUrl('decor.garland');

	const flyer = assetUrl('decor.flyer');
	const rays = Array.from({ length: game.ambient?.rays ?? 0 }, (_, index) => ({
		left: 12 + index * 19,
		pulse: 9 + ((index * 3) % 5),
		delay: -index * 2.3,
	}));

	// Candle warmth sits on the painted candles, so it follows how the background is cropped.
	let width = $state(0);
	let height = $state(0);
	const BACKGROUND = { wide: [1920, 1080], tall: [1080, 1920] };
	const candles = $derived.by(() => {
		const points = game.ambient?.candles?.[wide ? 'wide' : 'tall'] ?? [];
		const [bw, bh] = BACKGROUND[wide ? 'wide' : 'tall'];
		const scale = Math.max(width / bw, height / bh) * 1.03;
		return points.map(([x, y]) => ({
			left: width / 2 + (x - 0.5) * bw * scale,
			top: height / 2 + (y - 0.5) * bh * scale,
		}));
	});

	// A few flyers cross the top of the scene every six to eleven seconds.
	type Flyer = { id: number; top: number; size: number; delay: number; time: number; back: boolean };
	let flock = $state<Flyer[]>([]);
	let flockId = 0;
	$effect(() => {
		if (!flyer || !game.ambient?.flocks) return;
		let timer: ReturnType<typeof setTimeout>;
		const send = () => {
			const count = 2 + Math.floor(Math.random() * 3);
			const back = Math.random() < 0.5;
			const top = 5 + Math.random() * 15;
			const time = 5.5 + Math.random() * 2;
			flock = Array.from({ length: count }, (_, index) => ({
				id: (flockId += 1),
				top: top + index * 2.6 * (Math.random() - 0.3),
				size: 5 + Math.random() * 2.5,
				delay: index * 0.32,
				time,
				back,
			}));
			timer = setTimeout(send, 6000 + Math.random() * 5000 + time * 1000);
		};
		timer = setTimeout(send, 3500);
		return () => clearTimeout(timer);
	});

	const petals = Array.from({ length: game.ambient?.petals ?? 0 }, (_, index) => ({
		left: (index * 61 + 7) % 100,
		size: 30 + ((index * 37) % 18),
		fall: 14 + ((index * 53) % 10),
		delay: -((index * 97) % 24),
		drift: index % 2 ? 1 : -1,
	}));
</script>

<div class="ambient" class:wide aria-hidden="true" bind:clientWidth={width} bind:clientHeight={height}>
	{#each rays as ray}
		<span class="ray" style:left="{ray.left}%" style:animation-duration="{ray.pulse}s" style:animation-delay="{ray.delay}s"></span>
	{/each}
	{#each candles as candle}
		<span class="warm" style:left="{candle.left}px" style:top="{candle.top}px"></span>
	{/each}
	{#each flock as bat (bat.id)}
		<i
			class="flyer"
			class:back={bat.back}
			style:top="{bat.top}vh"
			style:width="{bat.size}vmax"
			style:animation-duration="{bat.time}s"
			style:animation-delay="{bat.delay}s"
		><b style:background-image="url({flyer})"></b></i>
	{/each}
	{#each petals as petal}
		<svg
			class="petal"
			viewBox="0 0 64 64"
			style:left="{petal.left}%"
			style:width="{(petal.size * 0.11).toFixed(2)}vmin"
			style:animation-duration="{petal.fall}s"
			style:animation-delay="{petal.delay}s"
			style:--drift={petal.drift}
		>
			<path d="M32 4C60 14 58 50 32 60C8 48 6 16 32 4Z" fill={game.ambient?.petalColor ?? '#d3243e'} stroke="rgba(40,0,10,.55)" stroke-width="2.5" />
		</svg>
	{/each}

	{#if garland && wide}
		<img class="garland" src={garland} alt="" draggable="false" />
	{/if}
	{#if bush}
		<img class="bush left" src={bush} alt="" draggable="false" />
		<img class="bush right" src={bush} alt="" draggable="false" />
	{/if}
</div>

<style>
	.ambient {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.ray {
		position: absolute;
		top: -5%;
		width: 16vh;
		height: 95%;
		margin-left: -8vh;
		transform-origin: 50% 0;
		transform: rotate(18deg);
		background: linear-gradient(to bottom, rgba(255, 244, 214, 0.55), rgba(255, 244, 214, 0) 92%);
		clip-path: polygon(38% 0, 62% 0, 100% 100%, 0 100%);
		mix-blend-mode: screen;
		filter: blur(6px);
		animation: ray ease-in-out infinite both;
	}

	.warm {
		position: absolute;
		width: 52vh;
		aspect-ratio: 1;
		margin: -26vh 0 0 -26vh;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(255, 160, 64, 0.5) 0%, rgba(255, 160, 64, 0) 62%);
		mix-blend-mode: screen;
		animation: flicker 1.7s ease-in-out infinite;
	}

	.flyer {
		position: absolute;
		left: 0;
		aspect-ratio: 1;
		filter: brightness(0.78) saturate(0.6);
		animation: flock linear both;
	}
	.flyer.back {
		animation-name: flock-back;
	}
	.flyer b {
		position: absolute;
		inset: 0;
		background-size: 200% 200%;
		animation: flap 620ms steps(1) infinite;
	}

	@keyframes ray {
		0%, 100% { opacity: 0.05; transform: rotate(16.5deg); }
		50% { opacity: 0.17; transform: rotate(20deg); }
	}
	@keyframes flicker {
		0%, 100% { opacity: 0.44; }
		23% { opacity: 0.56; }
		41% { opacity: 0.4; }
		68% { opacity: 0.6; }
		84% { opacity: 0.47; }
	}
	@keyframes flock {
		from { transform: translate3d(-12vw, 0, 0); }
		50% { transform: translate3d(50vw, 2.4vh, 0); }
		to { transform: translate3d(112vw, 0, 0); }
	}
	@keyframes flock-back {
		from { transform: translate3d(112vw, 0, 0) scaleX(-1); }
		50% { transform: translate3d(50vw, 2.4vh, 0) scaleX(-1); }
		to { transform: translate3d(-12vw, 0, 0) scaleX(-1); }
	}
	@keyframes flap {
		0% { background-position: 0 0; }
		17% { background-position: 100% 0; }
		34% { background-position: 0 100%; }
		50% { background-position: 100% 100%; }
		67% { background-position: 0 100%; }
		84% { background-position: 100% 0; }
	}

	.petal {
		position: absolute;
		top: -8%;
		height: auto;
		opacity: 0.9;
		animation: fall linear infinite;
	}

	/* the frame art overhangs the reel window by a twelfth of its width on each side */
	.garland {
		position: absolute;
		width: calc(var(--board-width) * 1.1667 * 0.66);
		left: calc(var(--board-left) + var(--board-width) / 2);
		top: calc(var(--board-top) - var(--board-height) * 0.125);
		transform: translate(-50%, -72%);
		transform-origin: 50% 0;
		animation: hang 7s ease-in-out infinite;
		filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.45));
	}

	.bush {
		position: absolute;
		bottom: -1.5vh;
		height: 36vh;
		width: auto;
		transform-origin: 0 100%;
		animation: sway 9s ease-in-out infinite;
		filter: drop-shadow(0 0 8px rgba(0, 0, 0, 0.4));
	}
	.bush.left {
		left: -2vh;
	}
	.bush.right {
		right: -2vh;
		transform-origin: 50% 100%;
		animation-name: sway-right;
		animation-delay: -4s;
	}

	/* upright screens: the bushes sit just above the bottom row of the control bar */
	.ambient:not(.wide) .bush {
		height: auto;
		width: 44vw;
		bottom: 9.5vh;
	}
	.ambient:not(.wide) .bush.left {
		left: -3vw;
	}
	.ambient:not(.wide) .bush.right {
		right: -3vw;
	}

	@keyframes fall {
		from { transform: translate3d(0, 0, 0) rotate(0deg) scaleY(1); }
		50% { transform: translate3d(calc(var(--drift) * 4vw), 58vh, 0) rotate(200deg) scaleY(0.3); }
		to { transform: translate3d(0, 116vh, 0) rotate(400deg) scaleY(1); }
	}
	@keyframes sway {
		0%, 100% { transform: skewX(0deg) rotate(0deg); }
		50% { transform: skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes sway-right {
		0%, 100% { transform: scaleX(-1) skewX(0deg) rotate(0deg); }
		50% { transform: scaleX(-1) skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes hang {
		0%, 100% { transform: translate(-50%, -72%) rotate(-0.7deg); }
		50% { transform: translate(-50%, -72%) rotate(0.7deg); }
	}
</style>
