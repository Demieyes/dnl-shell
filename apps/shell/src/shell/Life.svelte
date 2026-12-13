<script lang="ts">
	// Scene life from the Only on Stake study: the top games never stand still. Two layers, both
	// optional and driven by game.life:
	//   back  (inside the scene, behind the board): string lights that twinkle, a lamp that glows and
	//          now and then stutters, steam rising from vents, and painted fires brought to life;
	//   front (over the board): embers rising, and flames on the board frame's corners.
	// Positions are fractions of the background picture, so they follow its crop. Nothing takes input.
	import { getContext } from '../game/context';
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { stateTumble } from '../game/stateTumble.svelte';

	let { layer }: { layer: 'back' | 'front' } = $props();

	const context = getContext();
	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	const wide = $derived(layoutType === 'desktop' || layoutType === 'landscape');
	const life = game.life;
	const set = $derived(life ? (wide ? life.wide : life.tall) : undefined);
	const flame = life?.flame ? fileUrl(life.flame) : undefined;
	const steamArt = life?.steam ? fileUrl(life.steam) : undefined;
	const bonus = $derived(stateShell.scene === 'bonus');

	let width = $state(0);
	let height = $state(0);
	// the picture is drawn to cover, as the scene draws it
	const PICTURE = $derived(wide ? [2560, 1440] : [1440, 2560]);
	const at = (x: number, y: number) => {
		const [bw, bh] = PICTURE;
		const scale = Math.max(width / bw, height / bh);
		return { left: width / 2 + (x - 0.5) * bw * scale, top: height / 2 + (y - 0.5) * bh * scale, unit: bh * scale / 100 };
	};

	const seeded = (n: number) => {
		const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
		return x - Math.floor(x);
	};

	const lights = $derived((set?.lights ?? []).map(([x, y, size = 1], index) => ({ ...at(x, y), size, delay: -seeded(index) * 4, time: 2.2 + seeded(index + 40) * 2.6 })));
	const lamp = $derived(set?.lamp ? at(set.lamp[0], set.lamp[1]) : undefined);
	// each vent sends a puff every so often; several puffs in flight at once, staggered
	const steam = $derived(
		(set?.steam ?? []).flatMap(([x, y, size = 1], vent) =>
			Array.from({ length: 5 }, (_, index) => ({ ...at(x, y), size, time: 5.5, delay: -index * 1.1 - vent * 0.4, drift: (seeded(vent * 9 + index) - 0.3) * 6 })),
		),
	);
	const fires = $derived(
		(set?.fires ?? [])
			.filter((fire) => (fire.scene ?? 'both') === 'both' || fire.scene === stateShell.scene)
			.map((fire, index) => ({ ...at(fire.x, fire.y), w: fire.w, time: 0.62 + seeded(index) * 0.2, delay: -seeded(index + 7) * 0.6, flip: seeded(index + 3) < 0.5 })),
	);

	// fires painted into the background, cut out (make_painted_fires.py) and set flickering in place
	const painted = $derived(
		(set?.painted ?? [])
			.filter((fire) => (fire.scene ?? 'both') === 'both' || fire.scene === stateShell.scene)
			.map((fire, index) => {
				const a = at(fire.box[0], fire.box[1]);
				const b = at(fire.box[2], fire.box[3]);
				return { src: fileUrl(fire.img), left: a.left, top: a.top, w: b.left - a.left, h: b.top - a.top, time: 0.9 + seeded(index + 50) * 0.3, delay: -seeded(index + 51) };
			}),
	);

	// embers rise from the bottom; more of them, and faster, in the bonus
	const emberCount = life?.embers ?? 0;
	const embers = Array.from({ length: emberCount }, (_, index) => {
		const r = (k: number) => seeded(index * 11 + k);
		const rise = 7 + r(1) * 7;
		return { left: r(2) * 100, size: 0.35 + r(3) * 0.55, rise, delay: -r(4) * rise, sway: 1.8 + r(5) * 2.2, swing: (r(6) - 0.5) * 7, hot: r(7) < 0.35 };
	});

	// board-frame flames: [x, y, width] in frame-art pixels, at the flame's bottom centre
	const frame = game.frameArt;
	const boardFlames = (life?.boardFlames ?? []).map(([x, y, w], index) => {
		if (!frame) return null;
		const [wx, wy, ww, wh] = frame.window;
		return { fx: (x - wx) / ww, fy: (y - wy) / wh, fw: w / ww, time: 0.6 + seeded(index + 20) * 0.15, delay: -seeded(index + 21) * 0.5, flip: index % 2 === 1 };
	}).filter(Boolean) as { fx: number; fy: number; fw: number; time: number; delay: number; flip: boolean }[];

	// the fire on the board grows with the fire multiplier
	const heat = $derived(Math.min(1.6, 1 + Math.log10(Math.max(1, stateTumble.mult ?? 1)) * 0.35));
</script>

{#if life}
	<div class="life {layer}" class:bonus aria-hidden="true" bind:clientWidth={width} bind:clientHeight={height}>
		{#if layer === 'back'}
			{#each lights as light}
				<span class="bulb" style:left="{light.left}px" style:top="{light.top}px" style:--u="{light.unit * light.size}px" style:animation-duration="{light.time}s" style:animation-delay="{light.delay}s"></span>
			{/each}
			{#if lamp}
				<span class="lamp" style:left="{lamp.left}px" style:top="{lamp.top}px" style:--u="{lamp.unit}px"></span>
				<span class="cone" style:left="{lamp.left}px" style:top="{lamp.top}px" style:--u="{lamp.unit}px"></span>
			{/if}
			{#if steamArt}
				{#each steam as puff}
					<span class="puff" style:left="{puff.left}px" style:top="{puff.top}px" style:--u="{puff.unit * puff.size}px" style:--drift="{puff.drift}" style:animation-duration="{puff.time}s" style:animation-delay="{puff.delay}s">
						<img src={steamArt} alt="" draggable="false" />
					</span>
				{/each}
			{/if}
			{#if flame}
				{#each painted as pf}
			{#if pf.src}
				<img class="painted" src={pf.src} alt="" style:left="{pf.left}px" style:top="{pf.top}px" style:width="{pf.w}px" style:height="{pf.h}px" style:--t="{pf.time}s" style:animation-delay="{pf.delay}s" />
			{/if}
		{/each}
		{#each fires as fire}
					<span class="fire" class:flip={fire.flip} style:left="{fire.left}px" style:top="{fire.top}px" style:width="{fire.w * fire.unit * 100}px">
						<i style:background-image="url({flame})" style:animation-duration="{fire.time}s" style:animation-delay="{fire.delay}s"></i>
					</span>
				{/each}
			{/if}
		{:else}
			{#each embers as ember}
				<span
					class="ember"
					class:hot={ember.hot}
					style:left="{ember.left}%"
					style:width="{ember.size}vmin"
					style:animation-duration="{(bonus ? ember.rise * 0.7 : ember.rise).toFixed(1)}s"
					style:animation-delay="{ember.delay.toFixed(1)}s"
				><span class="sway" style:animation-duration="{ember.sway.toFixed(1)}s" style:--swing="{ember.swing.toFixed(1)}vw"></span></span>
			{/each}
			{#if flame}
				{#each boardFlames as bf}
					<span
						class="board-flame"
						class:flip={bf.flip}
						style:left="calc(var(--board-left) + var(--board-width) * {bf.fx})"
						style:top="calc(var(--board-top) + var(--board-height) * {bf.fy})"
						style:width="calc(var(--board-width) * {bf.fw})"
						style:--heat={heat}
					><i style:background-image="url({flame})" style:animation-duration="{bf.time}s" style:animation-delay="{bf.delay}s"></i></span>
				{/each}
			{/if}
		{/if}
	</div>
{/if}

<style>
	.life {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	/* a warm glow on each painted bulb, each on its own slow twinkle */
	.bulb {
		position: absolute;
		width: calc(var(--u) * 5.2);
		aspect-ratio: 1;
		transform: translate(-50%, -50%);
		border-radius: 50%;
		background: radial-gradient(circle, rgba(255, 246, 196, 0.95) 0%, rgba(255, 214, 110, 0.55) 18%, rgba(255, 170, 60, 0) 62%);
		mix-blend-mode: screen;
		animation: twinkle ease-in-out infinite;
	}
	@keyframes twinkle {
		0%, 100% { opacity: 0.35; transform: translate(-50%, -50%) scale(0.85); }
		45% { opacity: 1; transform: translate(-50%, -50%) scale(1.08); }
		60% { opacity: 0.8; }
	}

	/* the lamp over the door: a steady glow that stutters, as a tired bulb does */
	.lamp {
		position: absolute;
		width: calc(var(--u) * 16);
		aspect-ratio: 1;
		transform: translate(-50%, -50%);
		border-radius: 50%;
		background: radial-gradient(circle, rgba(255, 244, 200, 0.95) 0%, rgba(255, 210, 110, 0.5) 20%, rgba(255, 170, 60, 0) 64%);
		mix-blend-mode: screen;
		animation: stutter 7.3s linear infinite;
	}
	.cone {
		position: absolute;
		width: calc(var(--u) * 22);
		height: calc(var(--u) * 46);
		transform: translate(-50%, 0);
		background: linear-gradient(to bottom, rgba(255, 220, 140, 0.32), rgba(255, 220, 140, 0) 85%);
		clip-path: polygon(44% 0, 56% 0, 100% 100%, 0 100%);
		mix-blend-mode: screen;
		filter: blur(4px);
		animation: stutter 7.3s linear infinite;
	}
	@keyframes stutter {
		0%, 61%, 63.5%, 65%, 67%, 100% { opacity: 1; }
		62% { opacity: 0.1; }
		64% { opacity: 0.25; }
		66% { opacity: 0.05; }
		30% { opacity: 0.92; }
	}

	/* steam: a puff leaves the vent, swells, drifts up and thins out */
	.puff {
		position: absolute;
		width: calc(var(--u) * 6);
		aspect-ratio: 1;
		animation: puff linear infinite;
		will-change: transform, opacity;
	}
	.puff img {
		width: 100%;
		height: 100%;
		display: block;
	}
	@keyframes puff {
		0% { transform: translate(-50%, -50%) scale(0.35); opacity: 0; }
		12% { opacity: 0.8; }
		100% { transform: translate(calc(-50% + var(--drift) * var(--u)), calc(-50% - var(--u) * 26)) scale(1.9); opacity: 0; }
	}

	/* a painted fire frame played as a flipbook, standing on its bottom centre */
	.fire,
	/* the painted fire itself, flickering: it stretches and leans from its base, and brightens */
	.painted {
		position: absolute;
		transform-origin: 50% 92%;
		animation: painted var(--t) ease-in-out infinite alternate;
		pointer-events: none;
	}
	@keyframes painted {
		0% { transform: scale(1, 1) skewX(0deg); filter: brightness(1); }
		30% { transform: scale(1.01, 1.05) skewX(-1.6deg); filter: brightness(1.12); }
		60% { transform: scale(0.99, 0.97) skewX(1.2deg); filter: brightness(0.95); }
		100% { transform: scale(1.015, 1.07) skewX(-0.6deg); filter: brightness(1.18); }
	}

	.board-flame {
		position: absolute;
		aspect-ratio: 277 / 225;
		transform: translate(-50%, -100%);
		transform-origin: 50% 100%;
	}
	.fire.flip i,
	.board-flame.flip i {
		transform: scaleX(-1);
	}
	.fire i,
	.board-flame i {
		position: absolute;
		inset: 0;
		background-size: 600% 100%;
		background-repeat: no-repeat;
		animation: flip-frames steps(6) infinite;
	}
	.board-flame {
		transform: translate(-50%, -100%) scale(var(--heat, 1));
		transition: transform 400ms ease;
		filter: drop-shadow(0 0 0.6vmin rgba(255, 140, 30, 0.7));
	}
	@keyframes flip-frames {
		from { background-position: 0 0; }
		to { background-position: 120% 0; }
	}

	/* embers: hot sparks that rise, waver and burn out */
	.ember {
		position: absolute;
		bottom: -4%;
		aspect-ratio: 1;
		animation: rise linear infinite;
	}
	.ember .sway {
		display: block;
		width: 100%;
		height: 100%;
		border-radius: 50%;
		background: radial-gradient(circle, #fff3c0 0%, #ffb340 45%, rgba(255, 90, 20, 0) 75%);
		box-shadow: 0 0 0.8vmin 0.2vmin rgba(255, 120, 30, 0.6);
		animation: waver ease-in-out infinite alternate;
	}
	.ember.hot .sway {
		background: radial-gradient(circle, #ffffff 0%, #ffd060 40%, rgba(255, 110, 20, 0) 75%);
	}
	@keyframes rise {
		0% { transform: translateY(0); opacity: 0; }
		8% { opacity: 1; }
		70% { opacity: 0.9; }
		100% { transform: translateY(-75vh); opacity: 0; }
	}
	@keyframes waver {
		from { transform: translateX(calc(var(--swing) * -1)) scale(1); }
		to { transform: translateX(var(--swing)) scale(0.7); }
	}
</style>
