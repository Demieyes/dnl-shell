<script lang="ts">
	// Life in the scene, after the first Vampire Husband build: rose bushes rooted in the
	// bottom corners that sway, a garland hung over the reel frame on wide screens, and
	// petals drifting down. All of it is optional art (decor/ in the asset manifest) and
	// none of it takes input.
	import { getContext } from '../game/context';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	// back: the layer behind the board (clouds and sea glints, painted-scene life); otherwise the layer in front
	const { back = false, avoid }: { back?: boolean; avoid?: { left: number; top: number; width: number; height: number } } = $props();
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

	// The clouds and glints are clipped to masks of the open sky and sea cut from the painted scene
	// (tools/make-scene-masks.py), so the mast, sails, palms and rail stay in front of them. The masks sit
	// exactly where the background is drawn: cover-fitted, centred.
	const maskFor = (name: string) => fileUrl(`decor/${name}${wide ? '' : '.portrait'}.png`);
	const maskBox = $derived.by(() => {
		const [bw, bh] = BACKGROUND[wide ? 'wide' : 'tall'];
		const scale = Math.max(width / bw, height / bh) * 1.03;
		return { size: `${bw * scale}px ${bh * scale}px`, at: `${width / 2 - (bw * scale) / 2}px ${height / 2 - (bh * scale) / 2}px` };
	});
	const skyMask = $derived(back ? maskFor('sky') : undefined);
	const seaMask = $derived(back ? maskFor('sea') : undefined);

	// Glints on the water (game.ambient.glints): small star sparkles scattered over the painted sea, each
	// twinkling in its own time, so the water never stands still. The sea band is given per crop as
	// [x0, y0, x1, y1] fractions of the background picture, like the candles.
	const seeded = (n: number) => {
		const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
		return x - Math.floor(x);
	};
	const toScreen = (x: number, y: number) => {
		const [bw, bh] = BACKGROUND[wide ? 'wide' : 'tall'];
		const scale = Math.max(width / bw, height / bh) * 1.03;
		return [width / 2 + (x - 0.5) * bw * scale, height / 2 + (y - 0.5) * bh * scale];
	};
	const glints = $derived.by(() => {
		if (!back || !seaMask) return [];
		const sea = game.ambient?.glints;
		const band = sea?.[wide ? 'wide' : 'tall'];
		if (!sea || !band || !width) return [];
		// only where the sea shows: none behind the board (a little margin round it)
		const hidden = (x: number, y: number) =>
			avoid && x > avoid.left - 8 && x < avoid.left + avoid.width + 8 && y > avoid.top - 8 && y < avoid.top + avoid.height + 8;
		const [, y0] = toScreen(0, band[1]);
		const [, y1] = toScreen(0, band[3]);
		const out: { left: number; top: number; size: number; time: number; delay: number }[] = [];
		for (let index = 0; out.length < (sea.count ?? 24) && index < 600; index += 1) {
			const r = (k: number) => seeded(index * 13 + k + 400);
			const [left, top] = toScreen(band[0] + r(1) * (band[2] - band[0]), band[1] + r(2) ** 1.4 * (band[3] - band[1]));
			if (left < 0 || left > width || top < 0 || top > height || hidden(left, top)) continue;
			// nearer the horizon a glint is smaller
			const near = (top - y0) / Math.max(1, y1 - y0);
			out.push({ left, top, size: 2.4 + near * 3 + r(3) * 1.2, time: 1.8 + r(4) * 2.4, delay: -r(5) * 5 });
		}
		return out;
	});

	// Clouds (game.ambient.clouds): soft white puffs drifting slowly across the sky band, [y0, y1] fractions
	// of the screen per crop, each taking a minute or two to cross.
	const clouds = $derived.by(() => {
		if (!back || !skyMask) return [];
		const sky = game.ambient?.clouds;
		const band = sky?.[wide ? 'wide' : 'tall'];
		if (!sky || !band) return [];
		return Array.from({ length: sky.count ?? 3 }, (_, index) => {
			const r = (k: number) => seeded(index * 17 + k + 900);
			const time = 45 + r(1) * 30;
			return { top: (band[0] + r(2) * (band[1] - band[0])) * 100, size: 18 + r(3) * 14, time, delay: -((index + r(4) * 0.6) / (sky.count ?? 3)) * time, dim: 0.85 + r(5) * 0.15 };
		});
	});

	// A few flyers cross the top of the scene every six to eleven seconds.
	type Flyer = { id: number; top: number; size: number; delay: number; time: number; back: boolean };
	let flock = $state<Flyer[]>([]);
	let flockId = 0;
	$effect(() => {
		if (!flyer || !game.ambient?.flocks || back !== (game.ambient.flocks === 'natural')) return;
		let timer: ReturnType<typeof setTimeout>;
		const send = () => {
			const count = 2 + Math.floor(Math.random() * 3);
			const back = Math.random() < 0.5;
			// above the reel frame on wide screens, across the window on upright ones
			const top = wide ? 1 + Math.random() * 5 : 5 + Math.random() * 15;
			const time = 5.5 + Math.random() * 2;
			flock = Array.from({ length: count }, (_, index) => ({
				id: (flockId += 1),
				top: top + index * 2.6 * (Math.random() - 0.3),
				// a painted gull sits smaller in its cell than a bat: drawn a third larger
				size: (5 + Math.random() * 2.5) * (game.ambient?.flocks === 'natural' ? 1.35 : 1),
				delay: index * 0.32,
				time,
				back,
			}));
			timer = setTimeout(send, 6000 + Math.random() * 5000 + time * 1000);
		};
		timer = setTimeout(send, 3500);
		return () => clearTimeout(timer);
	});

	// Petals fall in three depths, as on the Bride: small, slow and dim far away; large, fast
	// and soft close to the eye. Each one drifts on the air and tumbles as it falls.
	const petalArt = assetUrl('decor.petals');
	const DEPTHS = [
		{ share: 0.45, size: [1.6, 2.4], fall: [15, 21], dim: 0.62, blur: 0 },
		{ share: 0.38, size: [2.8, 4.0], fall: [10, 14], dim: 0.9, blur: 0 },
		{ share: 0.17, size: [5.6, 8.0], fall: [6.5, 8.5], dim: 1, blur: 1.4 },
	];
	const count = game.ambient?.petals ?? 0;
	const petals = Array.from({ length: count }, (_, index) => {
		const at = (index + 0.5) / Math.max(count, 1);
		const depth = at < DEPTHS[0].share ? 0 : at < DEPTHS[0].share + DEPTHS[1].share ? 1 : 2;
		const layer = DEPTHS[depth];
		const r = (k: number) => seeded(index * 7 + k);
		const fall = layer.fall[0] + r(1) * (layer.fall[1] - layer.fall[0]);
		return {
			depth,
			left: r(2) * 104 - 2,
			size: layer.size[0] + r(3) * (layer.size[1] - layer.size[0]),
			fall,
			delay: -r(4) * fall,
			sway: 2.6 + r(5) * 2.4,
			swing: (r(6) < 0.5 ? -1 : 1) * (3 + r(7) * 5),
			tumble: 3.5 + r(8) * 4,
			turn: r(9) * 360,
			kind: Math.floor(r(10) * 6),
			dim: layer.dim,
			blur: layer.blur,
		};
	});
</script>

{#snippet birds()}
{#each flock as bat (bat.id)}
	<i
		class="flyer"
		class:natural={game.ambient?.flocks === 'natural'}
		class:back={bat.back}
		style:top="{bat.top}vh"
		style:width="{bat.size}vmax"
		style:animation-duration="{bat.time}s"
		style:animation-delay="{bat.delay}s"
	><b style:background-image="url({flyer})"></b></i>
{/each}
{/snippet}

<div class="ambient" class:wide class:behind={back} aria-hidden="true" bind:clientWidth={width} bind:clientHeight={height}>
	<div class="clip" style:mask-image={skyMask ? `url(${skyMask})` : undefined} style:-webkit-mask-image={skyMask ? `url(${skyMask})` : undefined} style:mask-size={maskBox.size} style:-webkit-mask-size={maskBox.size} style:mask-position={maskBox.at} style:-webkit-mask-position={maskBox.at}>
		{#each clouds as cloud}
			<span class="cloud" style:top="{cloud.top}%" style:width="{cloud.size}vmax" style:animation-duration="{cloud.time}s" style:animation-delay="{cloud.delay}s" style:opacity={cloud.dim}><i></i><i></i><i></i></span>
		{/each}
	</div>
	<div class="clip" style:mask-image={seaMask ? `url(${seaMask})` : undefined} style:-webkit-mask-image={seaMask ? `url(${seaMask})` : undefined} style:mask-size={maskBox.size} style:-webkit-mask-size={maskBox.size} style:mask-position={maskBox.at} style:-webkit-mask-position={maskBox.at}>
		{#each glints as glint}
			<span class="glint" style:left="{glint.left}px" style:top="{glint.top}px" style:--g="{glint.size}vmin" style:animation-duration="{glint.time}s" style:animation-delay="{glint.delay}s"></span>
		{/each}
	</div>
	<!-- natural birds belong to the sky: behind the board and the character (they flew over the reels, Dec 2026) -->
	{#if back === (game.ambient?.flocks === 'natural')}{@render birds()}{/if}
	<!-- (game.ambient.petalsBehind: behind the board and him, so nothing crosses the symbols) -->
	{#if back === Boolean(game.ambient?.petalsBehind)}
	{#each petals as petal}
		<span
			class="petal"
			style:left="{petal.left.toFixed(1)}%"
			style:width="{petal.size.toFixed(2)}vmin"
			style:animation-duration="{petal.fall.toFixed(1)}s"
			style:animation-delay="{petal.delay.toFixed(1)}s"
			style:opacity={petal.dim}
			style:filter={petal.blur && !game.ambient?.petalsBehind ? `blur(${petal.blur}px)` : undefined}
			style:z-index={petal.depth}
		>
			<span class="sway" style:animation-duration="{petal.sway.toFixed(1)}s" style:--swing="{petal.swing.toFixed(1)}vw">
				{#if petalArt}
					<i
						class="art"
						style:background-image="url({petalArt})"
						style:background-position="{(petal.kind % 3) * 50}% {Math.floor(petal.kind / 3) * 100}%"
						style:animation-duration="{petal.tumble.toFixed(1)}s"
						style:--turn="{petal.turn.toFixed(0)}deg"
					></i>
				{:else}
					<svg viewBox="0 0 64 64" style:animation-duration="{petal.tumble.toFixed(1)}s" style:--turn="{petal.turn.toFixed(0)}deg">
						<defs>
							<radialGradient id="petal-{petal.kind}" cx="38%" cy="30%" r="75%">
								<stop offset="0" stop-color="#ff6b7d" />
								<stop offset="0.45" stop-color={game.ambient?.petalColor ?? '#d3243e'} />
								<stop offset="1" stop-color="#6d0a1c" />
							</radialGradient>
						</defs>
						<path d="M32 3C58 10 62 44 34 61C30 54 8 50 6 30C5 16 18 4 32 3Z" fill="url(#petal-{petal.kind})" />
						<path d="M30 10C22 24 22 42 33 58" fill="none" stroke="rgba(60,0,14,.45)" stroke-width="1.6" stroke-linecap="round" />
						<path d="M36 9C48 14 52 28 47 38" fill="none" stroke="rgba(255,190,200,.5)" stroke-width="2" stroke-linecap="round" />
					</svg>
				{/if}
			</span>
		</span>
	{/each}
	{/if}
	{#if !back}
	{#each rays as ray}
		<span class="ray" style:left="{ray.left}%" style:animation-duration="{ray.pulse}s" style:animation-delay="{ray.delay}s"></span>
	{/each}
	{#each candles as candle}
		<span class="warm" style:left="{candle.left}px" style:top="{candle.top}px"></span>
	{/each}

	{#if garland && wide}
		<img class="garland" src={garland} alt="" draggable="false" />
	{/if}
	{#if bush}
		<img class="bush left" src={bush} alt="" draggable="false" />
		<img class="bush right" src={bush} alt="" draggable="false" />
	{/if}
	{/if}
</div>

<style>
	.ambient {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.behind { isolation: isolate; } /* (its petals have depths of their own: kept inside this layer, under the board) */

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
	.flyer.natural {
		filter: drop-shadow(0 0.3vmax 0.4vmax rgba(40, 70, 110, 0.25));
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

	.clip { position: absolute; inset: 0; mask-repeat: no-repeat; -webkit-mask-repeat: no-repeat; }
	/* a puff of three soft circles, blurred, drifting left to right and off the far side */
	.cloud {
		position: absolute;
		left: 0;
		aspect-ratio: 3 / 1;
		filter: blur(3px) drop-shadow(0 0.6vmax 0.8vmax rgba(90, 130, 190, 0.35));
		animation: cloud linear infinite;
		will-change: transform;
	}
	.cloud i {
		position: absolute;
		border-radius: 50%;
		background: radial-gradient(circle at 50% 35%, #fff 0 50%, #eef5ff 62%, rgba(238, 245, 255, 0) 71%);
	}
	.cloud i:nth-child(1) { left: 0; top: 30%; width: 45%; height: 135%; }
	.cloud i:nth-child(2) { left: 25%; top: 0; width: 50%; height: 160%; }
	.cloud i:nth-child(3) { left: 55%; top: 28%; width: 45%; height: 130%; }
	@keyframes cloud {
		from { transform: translateX(-45vmax); }
		to { transform: translateX(calc(100vw + 10vmax)); }
	}
	/* a four-point star that flashes up and fades, over and over at its own pace */
	.glint {
		position: absolute;
		width: var(--g);
		height: var(--g);
		margin: calc(var(--g) / -2) 0 0 calc(var(--g) / -2);
		background:
			radial-gradient(ellipse 50% 12% at 50% 50%, rgba(255, 255, 255, 0.9), rgba(255, 255, 255, 0) 100%),
			radial-gradient(circle, #fff 0 9%, rgba(255, 255, 250, 0.85) 15%, rgba(255, 255, 255, 0) 32%),
			linear-gradient(90deg, transparent 44%, #fff 50%, transparent 56%) 50% 50% / 100% 100% no-repeat,
			linear-gradient(0deg, transparent 45%, #fff 50%, transparent 55%) 50% 50% / 100% 70% no-repeat;
		-webkit-mask: radial-gradient(circle, #000 0 28%, transparent 62%);
		mask: radial-gradient(circle, #000 0 28%, transparent 62%);
		filter: drop-shadow(0 0 3px rgba(255, 255, 230, 0.9));
		opacity: 0;
		animation: glint ease-in-out infinite;
	}
	@keyframes glint {
		0%, 62%, 100% { opacity: 0; transform: scale(0.3); }
		74% { opacity: 1; transform: scale(1.3); }
		86% { opacity: 0.4; transform: scale(0.6); }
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
		top: -12%;
		aspect-ratio: 1;
		animation: fall linear infinite;
		will-change: transform;
	}
	.petal .sway {
		display: block;
		width: 100%;
		height: 100%;
		animation: sway ease-in-out infinite alternate;
	}
	.petal svg,
	.petal .art {
		display: block;
		width: 100%;
		height: 100%;
		animation: tumble linear infinite;
	}
	/* decor/petals.png: six painted petals, three across and two down */
	.petal .art {
		/* painted petals already show their own angle, so they turn and rock instead of flipping flat */
		animation-name: turn;
		background-size: 300% 200%;
		background-repeat: no-repeat;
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
		animation: bush 9s ease-in-out infinite;
		filter: drop-shadow(0 0 8px rgba(0, 0, 0, 0.4));
	}
	.bush.left {
		left: -2vh;
	}
	.bush.right {
		right: -2vh;
		transform-origin: 50% 100%;
		animation-name: bush-right;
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
		from { transform: translate3d(0, 0, 0); }
		to { transform: translate3d(0, 128vh, 0); }
	}
	@keyframes sway {
		from { transform: translateX(calc(var(--swing) * -1)); }
		to { transform: translateX(var(--swing)); }
	}
	@keyframes turn {
		0% { transform: rotate(var(--turn)) rotate3d(1, 0.3, 0, -38deg); }
		25% { transform: rotate(calc(var(--turn) + 90deg)) rotate3d(1, 0.3, 0, 30deg); }
		50% { transform: rotate(calc(var(--turn) + 180deg)) rotate3d(1, 0.3, 0, -38deg); }
		75% { transform: rotate(calc(var(--turn) + 270deg)) rotate3d(1, 0.3, 0, 30deg); }
		100% { transform: rotate(calc(var(--turn) + 360deg)) rotate3d(1, 0.3, 0, -38deg); }
	}
	@keyframes tumble {
		from { transform: rotate(var(--turn)) rotate3d(1, 0.4, 0, 0deg); }
		to { transform: rotate(calc(var(--turn) + 360deg)) rotate3d(1, 0.4, 0, 720deg); }
	}
	@keyframes bush {
		0%, 100% { transform: skewX(0deg) rotate(0deg); }
		50% { transform: skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes bush-right {
		0%, 100% { transform: scaleX(-1) skewX(0deg) rotate(0deg); }
		50% { transform: scaleX(-1) skewX(-1.6deg) rotate(0.8deg); }
	}
	@keyframes hang {
		0%, 100% { transform: translate(-50%, -72%) rotate(-0.7deg); }
		50% { transform: translate(-50%, -72%) rotate(0.7deg); }
	}
</style>
