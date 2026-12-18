<script lang="ts">
	// Scene life from the Only on Stake study: the top games never stand still. Two layers, both
	// optional and driven by game.life:
	//   back  (inside the scene, behind the board): string lights that twinkle, a lamp that glows and
	//          now and then stutters, the painted smoke drifting, and fires burning as sprite strips;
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

	// fires as looping sprite strips (tools/fx/flames.py), each standing on its bottom centre; the strip is
	// moved a frame at a time with a stepped transform, which the browser does without repainting
	const strips = life?.strips ?? {};
	const inScene = (item: { scene?: string }) => (item.scene ?? 'both') === 'both' || item.scene === stateShell.scene;
	const burns = $derived(
		(set?.burns ?? []).filter(inScene).flatMap((burn, index) => {
			const strip = strips[burn.strip];
			const src = strip && fileUrl(strip.src);
			if (!strip || !src) return [];
			const p = at(burn.at[0], burn.at[1]);
			const w = burn.w * p.unit;
			const fps = strip.fps ?? 14;
			return [{ src, left: p.left, top: p.top, w, h: (w * strip.size[1]) / strip.size[0], frames: strip.frames, time: strip.frames / fps, delay: -seeded(index + 60) * (strip.frames / fps), flip: burn.flip, light: burn.light ?? true, screen: Boolean(burn.screen) }];
		}),
	);

	// pieces of the painting that hop as a spin starts (the rubbish in the bin): drawn exactly over the painting
	const jiggles = $derived(
		(set?.jiggle ?? []).filter(inScene).map((piece) => {
			const a = at(piece.box[0], piece.box[1]);
			const b = at(piece.box[2], piece.box[3]);
			return { src: fileUrl(piece.img), left: a.left, top: a.top, w: b.left - a.left, h: b.top - a.top };
		}),
	);
	// the hop restarts on every spin by switching between two identical animations
	const hop = $derived(stateShell.spins === 0 ? 'none' : stateShell.spins % 2 ? 'hop-a' : 'hop-b');

	// the background's own painted smoke, lifted out (source/tools/make_smoke.py) and drawn in slices that sway
	// one after the other from the vent upwards, so it drifts as smoke does; the foot stays where it was painted
	const SLICES = 5;
	const smoke = $derived(
		(set?.smoke ?? []).filter(inScene).map((puff) => {
			const a = at(puff.box[0], puff.box[1]);
			const b = at(puff.box[2], puff.box[3]);
			return { src: fileUrl(puff.img), left: a.left, top: a.top, w: b.left - a.left, h: b.top - a.top };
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
			{#each smoke as puff}
				{#if puff.src}
					<span class="smoke" style:left="{puff.left}px" style:top="{puff.top}px" style:width="{puff.w}px" style:height="{puff.h}px">
						{#each Array(SLICES) as _, index}
							{@const from = index / SLICES}
							<span
								class="slice"
								style:top="{(from - 0.06) * 100}%"
								style:height="{(1 / SLICES + 0.12) * 100}%"
								style:--sway="{((SLICES - 1 - index) / (SLICES - 1)) ** 1.4 * 0.09 * puff.w}px"
								style:animation-delay="{-index * 0.55}s"
							>
								<img src={puff.src} alt="" draggable="false" style:top="{-(from - 0.06) / (1 / SLICES + 0.12) * 100}%" style:height="{100 / (1 / SLICES + 0.12)}%" />
							</span>
						{/each}
					</span>
				{/if}
			{/each}
			{#each jiggles as piece}
				{#if piece.src}
					<img class="jiggle" src={piece.src} alt="" draggable="false" style:left="{piece.left}px" style:top="{piece.top}px" style:width="{piece.w}px" style:height="{piece.h}px" style:animation-name={hop} />
				{/if}
			{/each}
			{#each burns as burn}
				<span class="burn" class:flip={burn.flip} class:screen={burn.screen} style:left="{burn.left}px" style:top="{burn.top}px" style:width="{burn.w}px" style:height="{burn.h}px">
					{#if burn.light}<span class="glow"></span>{/if}
					<img src={burn.src} alt="" draggable="false" style:width="{burn.frames * 100}%" style:--frames={burn.frames} style:animation-duration="{burn.time}s" style:animation-delay="{burn.delay}s" />
				</span>
			{/each}
			{#if flame}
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

	/* the painted smoke in overlapping slices with soft edges; each slice sways a little later than the one
	   below it and further the higher it is, so a slow wave runs up the smoke */
	.smoke {
		position: absolute;
		pointer-events: none;
		animation: smoke-breathe 5.2s ease-in-out infinite alternate;
		transform-origin: 30% 100%;
	}
	.smoke .slice {
		position: absolute;
		left: -20%;
		width: 140%;
		overflow: hidden;
		-webkit-mask-image: linear-gradient(to bottom, transparent, #000 35%, #000 65%, transparent);
		mask-image: linear-gradient(to bottom, transparent, #000 35%, #000 65%, transparent);
		animation: smoke-sway 3.3s ease-in-out infinite alternate;
	}
	.smoke .slice:last-child {
		-webkit-mask-image: linear-gradient(to bottom, transparent, #000 35%);
		mask-image: linear-gradient(to bottom, transparent, #000 35%);
	}
	.smoke img {
		position: absolute;
		left: calc(100% / 7);
		width: calc(100% / 1.4);
		display: block;
	}
	@keyframes smoke-sway {
		from { transform: translateX(calc(var(--sway) * -1)); }
		to { transform: translateX(var(--sway)); }
	}
	@keyframes smoke-breathe {
		from { transform: scale(1, 1); opacity: 0.92; }
		to { transform: scale(1.04, 1.08); opacity: 1; }
	}

	/* rubbish in the bin, jolted by a spin: it jumps, settles and gives a smaller second bounce; it never sinks
	   below where it was painted */
	.jiggle {
		position: absolute;
		pointer-events: none;
		transform-origin: 40% 100%;
		animation-duration: 0.7s;
		animation-timing-function: ease-out;
		animation-fill-mode: both;
	}
	@keyframes hop-a {
		0% { transform: translateY(0) rotate(0deg) scale(1, 1); }
		12% { transform: translateY(0) scale(1.03, 0.96); }
		30% { transform: translateY(-9%) rotate(-1.2deg) scale(0.98, 1.03); }
		52% { transform: translateY(0) rotate(0.4deg) scale(1.02, 0.98); }
		70% { transform: translateY(-3%) rotate(0.5deg); }
		86%, 100% { transform: translateY(0) rotate(0deg) scale(1, 1); }
	}
	@keyframes hop-b {
		0% { transform: translateY(0) rotate(0deg) scale(1, 1); }
		12% { transform: translateY(0) scale(1.03, 0.96); }
		30% { transform: translateY(-9%) rotate(-1.2deg) scale(0.98, 1.03); }
		52% { transform: translateY(0) rotate(0.4deg) scale(1.02, 0.98); }
		70% { transform: translateY(-3%) rotate(0.5deg); }
		86%, 100% { transform: translateY(0) rotate(0deg) scale(1, 1); }
	}

	/* a fire strip: frames in one row, stepped through by moving the row, standing on its bottom centre */
	.burn {
		position: absolute;
		transform: translate(-50%, -100%);
		overflow: hidden;
		pointer-events: none;
	}
	.burn.screen {
		mix-blend-mode: screen;
		/* the fire's base melts into the pile instead of ending on a straight line */
		-webkit-mask-image: linear-gradient(to top, transparent 0%, #000 14%);
		mask-image: linear-gradient(to top, transparent 0%, #000 14%);
	}
	.burn.flip {
		transform: translate(-50%, -100%) scaleX(-1);
	}
	.burn img {
		position: absolute;
		left: 0;
		bottom: 0;
		height: 100%;
		max-width: none;
		display: block;
		animation: burn-frames steps(var(--frames)) infinite;
	}
	@keyframes burn-frames {
		from { transform: translateX(0); }
		to { transform: translateX(-100%); }
	}
	/* firelight on the wall round each fire, flickering */
	.burn .glow {
		position: absolute;
		left: -10%;
		right: -10%;
		bottom: 0;
		height: 70%;
		background: radial-gradient(ellipse at 50% 80%, rgba(255, 150, 40, 0.38), rgba(255, 120, 30, 0) 70%);
		mix-blend-mode: screen;
		animation: firelight 0.9s ease-in-out infinite alternate;
	}
	@keyframes firelight {
		from { opacity: 0.6; }
		to { opacity: 1; }
	}

	/* a fire frame played as a flipbook, standing on its bottom centre */
	.fire {
		position: absolute;
		transform: translate(-50%, -100%);
		aspect-ratio: 277 / 225;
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
