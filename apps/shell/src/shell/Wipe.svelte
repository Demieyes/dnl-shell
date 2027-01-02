<script lang="ts">
	// The scene wipe into and out of the bonus, in three depth layers: a swarm of the game's
	// flyer (decor/flyer.png) crosses the screen over a quick fade to dark, the scene changes
	// underneath, and the swarm clears. Without flyer art it is the fade alone.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { WIPE_MS, stateShell } from './stateShell.svelte';
	import { stateRoad } from '../game/road.svelte';
	import Tide from './Tide.svelte';
	import FoamFlood from './FoamFlood.svelte';
	import DoorCut from './DoorCut.svelte';
	import CurtainCut from './CurtainCut.svelte';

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

	// Gear Jammer (game.road): the truck comes straight at the player, its lamps fill the screen, and the other scene is there
	// as the glare clears (harsh review, 25 Dec 2026: it was a second of plain black)
	const opening = stateShell.screen === 'intro';
	const truck = game.road ? fileUrl('decor/card-start.webp') : undefined;
	const from = (() => {
		const { left, top, width, height } = stateRoad.cab;
		const [w, h] = [window.innerWidth, window.innerHeight];
		return { x: left + width * 0.38 - w * 0.5, y: top + height * 0.62 - h * 0.56, scale: width / Math.min(w * 0.9, h * 0.88) || 0.2 };
	})();
	const rays = truck ? Array.from({ length: 26 }, (_, i) => ({ turn: i * 13.85 + ((i * 47) % 9), long: 60 + ((i * 31) % 50), wide: 0.5 + ((i * 17) % 10) / 9, lag: (i * 53) % 260 })) : [];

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

<div class="wipe" class:opening style:--ms="{WIPE_MS}ms" aria-hidden="true">
	{#if truck}
		<div class="hush"></div>
		<div class="rush">{#each rays as ray}<i class="ray" style:--turn="{ray.turn}deg" style:--long="{ray.long}vmax" style:--wide="{ray.wide}vmin" style:animation-delay="{ray.lag}ms"></i>{/each}</div>
		<img class="truck" src={truck} alt="" style:--x="{from.x}px" style:--y="{from.y}px" style:--from={from.scale} />
		<div class="glare"></div>
	{:else if game.wipe?.curtains}
		<CurtainCut ms={WIPE_MS} />
	{:else if game.wipe?.doors}
		<DoorCut ms={WIPE_MS} />
	{:else if game.foam}
		<FoamFlood ms={WIPE_MS} />
	{:else if game.wipe?.tide}
		<Tide />
	{:else}
	<div class="dark"></div>
	{/if}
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

	/* out of the title screen: over it */
	.wipe.opening { z-index: 95; }

	.dark {
		position: absolute;
		inset: 0;
		background: #07030d;
		animation: dark var(--ms) linear both;
	}

	.hush { position: absolute; inset: 0; background: #0b0712; animation: hush var(--ms) linear both; }
	@keyframes hush { 0% { opacity: 0; } 14%, 40% { opacity: 0.6; } 52%, 100% { opacity: 0; } }
	.rush { position: absolute; left: 50%; top: 56%; }
	.rush .ray { left: 0; top: 0; width: var(--long); height: var(--wide); aspect-ratio: auto; border-radius: 50%; background: linear-gradient(90deg, transparent, #fff2c8 60%, #fff); transform-origin: 0 50%; opacity: 0; animation: ray 420ms ease-in 3; }
	@keyframes ray { 0% { transform: rotate(var(--turn)) translateX(8vmax) scaleX(0.1); opacity: 0; } 30% { opacity: 0.75; } 100% { transform: rotate(var(--turn)) translateX(80vmax) scaleX(1); opacity: 0; } }
	/* grown about its grille, so it is the lamps and the bumper that reach the player */
	.truck { position: absolute; left: 50%; top: 56%; width: min(90vw, 88vh); translate: -38% -62%; transform-origin: 38% 62%; animation: charge var(--ms) both; }
	@keyframes charge {
		/* it is the one on the road: it sits back, then comes */
		0% { transform: translate(var(--x), var(--y)) scale(var(--from)); }
		11% { transform: translate(var(--x), calc(var(--y) - 1vh)) scale(calc(var(--from) * 0.93)); animation-timing-function: cubic-bezier(0.55, 0, 0.85, 0.5); }
		42% { transform: scale(5.4) rotate(2deg); opacity: 1; }
		49% { opacity: 1; }
		50%, 100% { transform: scale(5.8) rotate(2deg); opacity: 0; }
	}
	.glare { position: absolute; inset: -20%; background: radial-gradient(closest-side, #ffe9b4 0%, #ffcf74 30%, #f98a22 62%, #8f2a08 100%) #8f2a08; animation: glare var(--ms) linear both; }
	@keyframes glare { 0%, 24% { opacity: 0; } 43%, 51% { opacity: 1; scale: 1; } 72%, 100% { opacity: 0; scale: 1.5; } }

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
