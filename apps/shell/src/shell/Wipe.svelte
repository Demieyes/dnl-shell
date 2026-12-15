<script lang="ts">
	// The scene wipe into and out of the bonus, in three depth layers: a swarm of the game's
	// flyer (decor/flyer.png) crosses the screen over a quick fade to dark, the scene changes
	// underneath, and the swarm clears. Without flyer art it is the fade alone.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { WIPE_MS } from './stateShell.svelte';

	// A game can give a fire wave instead (game.wipe.flame): a curtain of flame sweeps up the screen with the
	// game's own symbols tossed up in it, the scene changes behind the dark middle, and the curtain leaves at the top.
	const wave = game.wipe?.flame ? fileUrl(game.wipe.flame) : undefined;
	const tongues = wave ? Array.from({ length: 9 }, (_, index) => ({ left: index * 12 - 6, delay: (index * 83) % 240, flip: index % 2 === 1 })) : [];
	const debris = wave
		? (game.wipe?.debris ?? []).flatMap((id, n) =>
				[0, 1].map((k) => {
					const seed = n * 2 + k;
					return {
						src: assetUrl(`symbol.${id}`),
						left: (seed * 37) % 95,
						size: 9 + ((seed * 13) % 8),
						spin: ((seed * 71) % 720) - 360,
						lag: (seed * 47) % 22,
						drop: (seed * 29) % 70,
					};
				}),
			).filter((piece) => piece.src)
		: [];

	const flyer = assetUrl('decor.flyer');
	const LAYERS = [
		{ size: 20, shade: 0.42, count: 26 },
		{ size: 27, shade: 0.7, count: 20 },
		{ size: 36, shade: 1, count: 15 },
	];
	// game.wipe.flyers false: the flyer only crosses the sky now and then (Captain Squawk's gulls), never as a swarm
	const pieces = flyer && !wave && game.wipe?.flyers !== false
		? LAYERS.flatMap((layer, depth) =>
				Array.from({ length: layer.count }, (_, index) => {
					const seed = depth * 100 + index;
					return {
						size: layer.size,
						shade: layer.shade,
						start: -30 - ((seed * 61) % 170),
						top: ((seed * 37) % 130) - 15,
						rise: ((seed * 53) % 50) - 25,
						flap: 110 + ((seed * 29) % 60),
						tilt: ((seed * 17) % 28) - 14,
					};
				}),
			)
		: [];
</script>

<div class="wipe" style:--ms="{WIPE_MS}ms" aria-hidden="true">
	<div class="dark"></div>
	{#if wave}
		<div class="curtain">
			{#each tongues as tongue}
				<span
					class="tongue"
					class:flip={tongue.flip}
					style:left="{tongue.left}vw"
					style:background-image="url({wave})"
					style:animation-delay="-{tongue.delay}ms"
				></span>
			{/each}
			<!-- over the flames' feet, so no seam shows -->
			<div class="body"></div>
		</div>
		{#each debris as piece}
			<img
				class="debris"
				src={piece.src}
				alt=""
				style:left="{piece.left}vw"
				style:width="{piece.size}vmin"
				style:--spin="{piece.spin}deg"
				style:animation-delay="{piece.lag * 14}ms"
				style:top="{105 + piece.drop}vh"
			/>
		{/each}
	{/if}
	{#each pieces as piece}
		<i
			style:--start="{piece.start}vw"
			style:--rise="{piece.rise}vh"
			style:top="{piece.top}vh"
			style:width="{piece.size}vmax"
			style:rotate="{piece.tilt}deg"
			style:filter="brightness({piece.shade})"
		><b style:background-image="url({flyer})" style:animation-duration="{piece.flap * 4}ms"></b></i>
	{/each}
</div>

<style>
	.wipe {
		position: absolute;
		inset: 0;
		z-index: 36;
		overflow: hidden;
		pointer-events: none;
	}

	.dark {
		position: absolute;
		inset: 0;
		background: #07030d;
		animation: dark var(--ms) linear both;
	}

	i {
		position: absolute;
		left: 0;
		aspect-ratio: 1;
		animation: cross var(--ms) linear both;
	}

	/* four flap frames in a 2 by 2 sheet, played forward and back */
	b {
		position: absolute;
		inset: 0;
		background-size: 200% 200%;
		animation: flap steps(1) infinite;
	}

	/* the fire wave: flame tongues on top of a glowing body that runs to dark */
	.curtain {
		position: absolute;
		left: 0;
		right: 0;
		top: 0;
		height: 190vh;
		animation: rise var(--ms) cubic-bezier(0.45, 0, 0.55, 1) both;
	}

	.body {
		position: absolute;
		left: 0;
		right: 0;
		top: 20vh;
		bottom: 0;
		background: linear-gradient(rgba(255, 176, 46, 0) 0%, #ffb02e 2%, #ff5a12 8%, #a3180a 20%, #2a0605 38%, #120304 62%, #2a0605 82%, rgba(163, 24, 10, 0.6) 92%, transparent 100%);
	}

	.tongue {
		position: absolute;
		top: 0;
		width: 24vw;
		height: 26vh;
		background-size: 600% 100%;
		background-repeat: no-repeat;
		animation: tongue 0.48s steps(6) infinite;
		filter: drop-shadow(0 0 2vh rgba(255, 120, 20, 0.7));
	}

	.tongue.flip {
		transform: scaleX(-1);
	}

	.debris {
		position: absolute;
		aspect-ratio: 1;
		object-fit: contain;
		animation: toss var(--ms) cubic-bezier(0.3, 0, 0.7, 1) both;
	}

	@keyframes rise {
		from { transform: translateY(100vh); }
		to { transform: translateY(-250vh); }
	}
	@keyframes tongue {
		from { background-position: 0 0; }
		to { background-position: 120% 0; }
	}
	@keyframes toss {
		0% { transform: translateY(0) rotate(0); opacity: 0; }
		12% { opacity: 1; }
		62% { opacity: 1; }
		74%, 100% { opacity: 0; }
		100% { transform: translateY(-190vh) rotate(var(--spin)); }
	}

	@keyframes cross {
		from { transform: translate3d(var(--start), 0, 0); }
		to { transform: translate3d(calc(var(--start) + 330vw), var(--rise), 0); }
	}
	@keyframes dark {
		0%, 100% { opacity: 0; }
		25%, 75% { opacity: 0.96; }
	}
	@keyframes flap {
		0% { background-position: 0 0; }
		17% { background-position: 100% 0; }
		34% { background-position: 0 100%; }
		50% { background-position: 100% 100%; }
		67% { background-position: 0 100%; }
		84% { background-position: 100% 0; }
	}
</style>
