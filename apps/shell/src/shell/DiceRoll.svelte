<script lang="ts">
	// God of Dice (game.diceRoll): the roll. A slash opens over the board, the giant fist powers up and throws the dice at the
	// player, they land on the board one after the other, their faces are added up as they land, and the total multiplies the win.
	// 2 to 6 dice in the main game, up to 10 in the last roll of a bonus (two rows from five on).
	// The hand is a short film (dice/hand.mp4, 2.2 s), or its second one where the game has it (dice/hand-up.mp4, the same clock: the
	// last roll of a bonus always has that one, the others take turns); the dice and the number are drawn here, so any roll fits it.
	// Turbo starts at the strike, super turbo and a press go straight to the dice landing.
	import { untrack } from 'svelte';
	import { diceStage, rollOver } from '../game/diceStage.svelte';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney } from './format';
	import { audio } from './audio';
	import { game } from '../game/gameConfig';
	import { drawBolt, makeBolt, type Bolt } from '../game/lightning';
	import PaintedNumber from './PaintedNumber.svelte';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const show = $derived(diceStage.show);

	const noMoney = import.meta.env.DEV && '__noMoney' in window; // filming intro clips
	const second = fileUrl('dice/hand-up.mp4');
	const films = [fileUrl('dice/hand.mp4'), ...(second ? [second] : [])].filter(Boolean) as string[];
	const film = films[0];
	let take = $state(films.length > 1 ? 1 : 0);
	const words = fileUrl('dice/final-roll.webp');
	const faces = [1, 2, 3, 4, 5, 6].map((n) => {
		const image = new Image();
		image.src = fileUrl(`dice/d${n}.webp`) ?? '';
		return image;
	});

	// the show's clock (ms at normal speed)
	const STRIKE = 960;
	const THROW = 1500;
	const FLASH = 2090;
	const LAND = 2470;
	/** where the palm is in the film, as parts of its picture */
	const PALMS = [[0.46, 0.58], [0.49, 0.39]];
	const PALM = $derived(PALMS[take]);

	let canvas = $state<HTMLCanvasElement>();
	const reels = $state<HTMLVideoElement[]>([]);
	const video = $derived(reels[take] as HTMLVideoElement | undefined);
	let w = $state(0);
	let h = $state(0);
	let filmOn = $state(false);
	let clip = $state('none');
	let figure = $state<{ text: string; key: number } | null>(null);
	let amount = $state<number | null>(null);
	let leaving = $state(false);

	const easeOut = (t: number) => 1 - (1 - Math.min(1, Math.max(0, t))) ** 3;
	const still = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

	$effect(() => {
		const roll = show;
		if (!roll) return;
		return untrack(() => play(roll));
	});

	const play = (roll: NonNullable<typeof show>) => {
		const n = roll.dice.length;
		if (films.length > 1) take = roll.final ? 1 : 1 - take;
		const turbo = roll.final ? 0 : stateShell.turbo;
		const skipFilm = turbo === 2 || stateShell.hurry || still || !film;
		// turbo comes in as the hand strikes; the last roll of a bonus always has the whole show
		const start = skipFilm ? FLASH + 60 : turbo === 1 ? STRIKE - 60 : 0;
		// they land one by one, slower in the last roll, and the very last dice keeps everyone waiting
		const gap = roll.final ? 300 : 190;
		const land = Array.from({ length: n }, (_, i) => LAND + gap * i + (roll.final && n > 1 && i === n - 1 ? 420 : 0));
		const slam = land[n - 1] + 420;
		const payAt = slam + 420;
		const paid = payAt + (roll.final ? 1100 : 560);
		const end = paid + (roll.final ? 1300 : roll.total >= 15 ? 900 : 560);
		// where each one stands: one row up to four, else two
		const rows = n <= 4 ? [n] : [Math.ceil(n / 2), Math.floor(n / 2)];
		const most = rows[0];
		const [unit, apart] = rows.length === 1 ? [[0.3, 0.29, 0.255, 0.225][n - 1], [0, 0.31, 0.28, 0.24][n - 1]] : [[0, 0, 0, 0.215, 0.19, 0.17][most] || 0.17, [0, 0, 0, 0.25, 0.215, 0.185][most] || 0.185];
		const spot = (i: number) => {
			const row = i < rows[0] ? 0 : 1;
			return { x: ((row ? i - rows[0] : i) - (rows[row] - 1) / 2) * apart, y: rows.length === 1 ? 0.33 : row ? 0.47 : 0.17 };
		};
		// game.lightning: every dice is struck down onto the board by a bolt out of the sky, and a big total by two more
		const struck = new Map<number, Bolt>();
		const strike = (ctx: CanvasRenderingContext2D, id: number, at: number, from: [number, number], to: [number, number], size: number, power = 1) => {
			if (game.lightning !== 'gold' || still || t < at - 75 || t > at + 700) return;
			if (!struck.has(id)) struck.set(id, makeBolt({ x: from[0], y: from[1] }, { x: to[0], y: to[1] }, size, { power }));
			const before = ctx.globalAlpha;
			ctx.globalAlpha = before * 0.95;
			drawBolt(ctx, struck.get(id)!, t - at + 75);
			ctx.globalAlpha = before;
		};
		let t = start;
		let last = performance.now();
		let frame = 0;
		let over = false;
		let added = 0;
		let slammed = false;
		const heard = new Set<string>();
		const once = (name: string, at: number, sound: () => void) => {
			if (t < at || heard.has(name)) return;
			heard.add(name);
			if (t < at + 400) sound();
		};
		figure = null;
		amount = null;
		leaving = false;
		filmOn = start < FLASH;
		diceStage.hand = filmOn;
		clip = 'polygon(0 0,0 0,0 0)';
		if (video && filmOn) {
			video.currentTime = start / 1000;
			if (!(roll.final && words)) void video.play().catch(() => {});
		}

		const draw = () => {
			const ctx = canvas?.getContext('2d');
			if (!canvas || !ctx || !w || !h) return;
			const dpr = Math.min(1.5, window.devicePixelRatio || 1);
			if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
				canvas.width = Math.round(w * dpr);
				canvas.height = Math.round(h * dpr);
			}
			ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
			ctx.clearRect(0, 0, w, h);
			const [bx, by, bw, bh] = [rect.left, rect.top, rect.width, rect.height];
			const upright = h > w * 1.05;
			const fh = panel.height;
			const fy = panel.top;
			const scale = Math.max(w / 16, panel.film / 9);
			const [vw, vh] = [scale * 16, scale * 9];
			const px = (w - vw) * PALM[0] + vw * PALM[0];
			const py = fy + (fh - vh) / 2 + vh * PALM[1];

			// ---- the film's opening
			if (t < FLASH && filmOn) {
				const k = easeOut((t - start) / 190);
				const slope = upright ? 0.12 : 0.42;
				const reach = (upright ? fh * 0.5 : (w * slope + h) * 0.62) * k;
				const teeth = 14;
				const jag = (upright ? 7 : 5) + 30 * (1 - k);
				const edge = (off: number, sign: number) =>
					Array.from({ length: teeth + 1 }, (_, i) => {
						const x = -40 + (i * (w + 80)) / teeth;
						return [x, fy + fh / 2 + (w / 2 - x) * slope + off + (i % 2 ? jag : -jag) * sign];
					});
				const top = edge(-reach, 1);
				const bottom = edge(reach, -1);
				clip = `polygon(${[...top, ...bottom.reverse()].map(([x, y]) => `${x.toFixed(1)}px ${y.toFixed(1)}px`).join(',')})`;
				if (k < 1 || upright) {
					bottom.reverse();
					for (const [line, color] of [[13, '#ff3c96'], [6, '#fff']] as const)
						for (const side of [top, bottom]) {
							ctx.beginPath();
							side.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
							ctx.lineWidth = line;
							ctx.lineJoin = 'miter';
							ctx.strokeStyle = color;
							ctx.stroke();
						}
				}
				// the dice fly out of the palm at the player
				for (let i = 0; i < n; i += 1) {
					const f = (t - THROW - i * Math.min(70, 280 / n)) / 520;
					if (f <= 0 || f >= 1) continue;
					const e = f ** 1.7;
					const size = Math.min(w, fh * 1.6) * (0.035 + 0.36 * e);
					const [ax, ay] = [[-0.34, 0.42], [-0.04, 0.55], [0.26, 0.5], [-0.46, 0.1], [0.44, 0.24], [-0.2, 0.56], [0.12, 0.56], [-0.42, 0.28], [0.36, 0.4], [-0.5, -0.06]][i % 10];
					const x = px + ax * vw * 0.8 * e * 1.25;
					const y = py + ay * vh * e * 1.25;
					const far = Math.hypot(x - px, y - py) + 1;
					const [ux, uy] = [-(y - py) / far, (x - px) / far];
					for (const [wide, color] of [[0.36, 'rgba(255,170,30,.5)'], [0.18, 'rgba(255,244,190,.7)']] as const) {
						ctx.fillStyle = color;
						ctx.beginPath();
						ctx.moveTo(px, py);
						ctx.lineTo(x + ux * size * wide, y + uy * size * wide);
						ctx.lineTo(x - ux * size * wide, y - uy * size * wide);
						ctx.fill();
					}
					tumbling(ctx, x, y, size, t / 38 + i * 2, t / 34 + i * 3);
				}
			}
			if (t < FLASH) return flash(ctx);

			// ---- the dice land on the board
			const dark = Math.min(1, (t - FLASH) / 120) * (t > end - 220 ? Math.max(0, (end - t) / 220) : 1);
			const jolt = [...land, slam].reduce((most, at) => (t >= at && t < at + 230 ? Math.max(most, (at === slam ? 9 : 5) * (1 - (t - at) / 230)) : most), 0);
			ctx.globalAlpha = dark;
			ctx.fillStyle = 'rgba(20,4,22,.74)';
			ctx.beginPath();
			ctx.rect(bx, by, bw, bh);
			// (the TOTAL MULTI sign hangs over the board's top edge in the bonus: it stays lit)
			if (roll.final) [[-0.116, 0], [-0.1, 0.035], [0.1, 0.035], [0.116, 0]].forEach(([x, y], i) => (i ? ctx.lineTo(bx + bw * (0.5 + x), by + bh * y) : ctx.moveTo(bx + bw * (0.5 + x), by + bh * y)));
			ctx.fill('evenodd');
			ctx.translate(jolt * Math.sin(t / 9), jolt * Math.cos(t / 11));
			const size = bw * unit;
			if (roll.total >= 15 || roll.final) for (const side of [-1, 1]) strike(ctx, 50 + side, slam + (side > 0 ? 90 : 0), [bx + bw * (0.5 + side * 0.3), -12], [bx + bw * (0.5 + side * 0.34), by + bh * 0.9], bw * 0.017, 1.1);
			for (let i = 0; i < n; i += 1) {
				const x = bx + bw * (0.5 + spot(i).x);
				const cy = by + bh * spot(i).y;
				strike(ctx, i, land[i], [x + bw * 0.14 * Math.sin(i * 2.4 + 1), -12], [x, cy + size * 0.48], size * 0.066, 0.9);
				const f = (t - land[i] + 330) / 330;
				if (f <= 0) continue;
				if (f < 1) {
					const e = f * f;
					const y = cy - bh * 0.8 * (1 - e);
					const s = size * (2.4 - 1.4 * e);
					ctx.fillStyle = 'rgba(255,150,30,.42)';
					ctx.beginPath();
					ctx.moveTo(x - s * 0.36, y);
					ctx.lineTo(x + s * 0.36, y);
					ctx.lineTo(x, y - bh * 0.72);
					ctx.fill();
					tumbling(ctx, x, y, s, t / 40 + i, t / 32 + i);
					continue;
				}
				const b = (t - land[i]) / 1000;
				const squash = Math.exp(-b * 9) * Math.cos(b * 30);
				const r = b / 0.4;
				if (r < 1) {
					const out = size * (0.4 + 0.75 * easeOut(r));
					ctx.lineWidth = size * 0.09 * (1 - r) + 1;
					ctx.strokeStyle = `rgba(255,230,150,${1 - r})`;
					ctx.beginPath();
					ctx.ellipse(x, cy + size * 0.48, out, out * 0.38, 0, 0, 7);
					ctx.stroke();
					ctx.fillStyle = `rgba(255,190,60,${1 - r})`;
					for (let q = 0; q < 8; q += 1) {
						const [sx, sy] = [x + Math.cos(q * 0.8 + i) * out * 1.1, cy + size * 0.48 + Math.sin(q * 0.8 + i) * out * 0.5 - size * 0.25 * Math.sin(r * 3)];
						const d = size * 0.06 * (1 - r);
						ctx.beginPath();
						ctx.moveTo(sx, sy - d * 1.6);
						ctx.lineTo(sx + d * 0.7, sy);
						ctx.lineTo(sx, sy + d * 1.6);
						ctx.lineTo(sx - d * 0.7, sy);
						ctx.fill();
					}
				}
				// it stands on the board and gives as it lands; its fire keeps licking
				const image = faces[roll.dice[i] - 1];
				const dw = size * (1 + 0.24 * squash);
				const dh = ((size * image.naturalHeight) / (image.naturalWidth || 1)) * (1 - 0.24 * squash) * (1 + 0.018 * Math.sin(t / 90 + i * 2));
				ctx.drawImage(image, x - dw / 2, cy + size * 0.52 - dh, dw, dh);
			}
			ctx.globalAlpha = 1;
			flash(ctx);
		};
		// the white-out hides the change from the hand to the board: over everything, solid while the film goes
		const flash = (ctx: CanvasRenderingContext2D) => {
			if (t <= FLASH - 90 || t >= FLASH + 240 || skipFilm) return;
			const k = t < FLASH ? (t - FLASH + 90) / 90 : t < FLASH + 50 ? 1 : 1 - (t - FLASH - 50) / 190;
			ctx.setTransform(1, 0, 0, 1, 0, 0);
			ctx.fillStyle = `rgba(255,248,220,${k})`;
			ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
		};
		const tumbling = (ctx: CanvasRenderingContext2D, x: number, y: number, size: number, face: number, turn: number) => {
			const image = faces[Math.floor(Math.abs(face)) % 6];
			ctx.save();
			ctx.translate(x, y);
			ctx.rotate(turn);
			ctx.drawImage(image, -size / 2, -size * 0.6, size, size * 1.2);
			ctx.restore();
		};

		let called = roll.final && words ? 1150 : 0;
		if (called) {
			naming = 1;
			audio.fx('multup', 0.8);
		}
		const step = (now: number) => {
			if (over) return;
			if (called > 0) {
				called -= Math.min(60, now - last) * (stateShell.skipping ? 9 : 1);
				last = now;
				if (called < 170) naming = 2;
				if (called <= 0) {
					naming = 0;
					if (video && filmOn) void video.play().catch(() => {});
				}
				frame = requestAnimationFrame(step);
				return;
			}
			const fast = [1, 1.25, 1.6][turbo];
			t += Math.min(60, now - last) * fast;
			last = now;
			// a press: straight to the landing, and after that straight to the end
			if (stateShell.skipping) t = end;
			else if (stateShell.hurry) {
				if (t < FLASH) t = FLASH + 60;
				else if (t > slam && t < paid) t = Math.max(t, paid - 120);
				stateShell.hurry = false;
			}
			once('power', 0, () => audio.fx('power'));
			once('strike', STRIKE, () => audio.fx('strike'));
			once('throw', THROW, () => audio.fx('throw'));
			land.forEach((at, i) => {
				once(`d${i}`, at - 20, () => audio.fx('dieland', 0.9 + 0.07 * i));
				// the sum so far, one dice at a time
				if (t >= at + 40 && i + 1 > added && t < slam) {
					added = i + 1;
					figure = { text: String(roll.dice.slice(0, added).reduce((sum, face) => sum + face, 0)), key: added };
				}
			});
			once('slam', slam, () => audio.fx('multup', 1.1));
			if (t >= FLASH && filmOn) {
				filmOn = false;
				diceStage.hand = false; // (the character, out of sight while the hand is up, comes back)
				clip = 'none';
				video?.pause();
			}
			if (t >= slam && !slammed) {
				slammed = true;
				figure = { text: `${roll.total}x`, key: 99 };
			}
			if (t >= FLASH + 200) amount = Math.round(roll.from + (roll.to - roll.from) * easeOut((t - payAt) / (paid - payAt)));
			if (t > end - 220) leaving = true;
			draw();
			if (t >= end) return finish();
			frame = requestAnimationFrame(step);
		};
		const finish = () => {
			if (over) return;
			over = true;
			cancelAnimationFrame(frame);
			video?.pause();
			canvas?.getContext('2d')?.clearRect(0, 0, 9999, 9999);
			filmOn = false;
			diceStage.hand = false; // (the character, out of sight while the hand is up, comes back)
			figure = null;
			amount = null;
			naming = 0;
			rollOver();
		};
		frame = requestAnimationFrame(step);
		// a hidden page gets no frames: the round must still go on
		const guard = setInterval(() => document.hidden && finish(), 1500);
		return () => {
			clearInterval(guard);
			finish();
		};
	};
	// upright, the film is a slanted panel across the board, a little taller than its slanted edges show; lying, the whole screen
	const panel = $derived.by(() => {
		if (h <= w * 1.05) return { top: 0, height: h, film: h };
		const height = Math.min(h, w * 0.74);
		return { top: Math.max(0, Math.min(h - height, rect.top + rect.height * 0.46 - height / 2)), height, film: height + w * 0.13 };
	});
	const long = $derived(figure ? Math.max(2, figure.text.length) : 2);
	let naming = $state(0);
</script>

<div class="roll" class:on={Boolean(show)} bind:clientWidth={w} bind:clientHeight={h} aria-hidden="true">
	{#if film}<div class="film" class:seen={filmOn} style:clip-path={clip}>{#each films as src, i (src)}<video bind:this={reels[i]} {src} class:off={i !== take} style:object-position="{PALMS[i][0] * 100}% 50%" muted playsinline preload="auto" style:top="{panel.top - (panel.film - panel.height) / 2}px" style:height="{panel.film}px"></video>{/each}</div>{/if}
	<canvas bind:this={canvas}></canvas>
	{#if show?.final && words && naming}<img class="words" class:leaving={naming === 2} src={words} alt="Final roll" style:left="{rect.left + rect.width / 2}px" style:top="{rect.top + rect.height * 0.5}px" style:width="{rect.width * 0.94}px" />{/if}
	{#if show && (figure || amount !== null)}
		<div class="over" class:leaving style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px">
			{#if figure}{#key figure.key}<strong class:sum={figure.key !== 99} style:--tilt={figure.key === 99 ? '-4deg' : '-2deg'} style:top={(show?.dice.length ?? 0) > 4 ? "75%" : undefined}><PaintedNumber text={figure.text} height="{Math.min(rect.height * ((show?.dice.length ?? 0) > 4 ? 0.21 : 0.27), (rect.width * 1.18) / long)}px" /></strong>{/key}{/if}
			{#if amount !== null && !noMoney}<b><PaintedNumber text={formatMoney(bookAmountToMoney(amount))} height="{rect.height * 0.115}px" /></b>{/if}
		</div>
	{/if}
</div>

<style>
	.roll { position: absolute; inset: 0; z-index: 6; pointer-events: none; overflow: hidden; }
	.film { position: absolute; inset: 0; visibility: hidden; }
	.film.seen { visibility: visible; }
	video { position: absolute; left: 0; width: 100%; object-fit: cover; }
	.off { visibility: hidden; }
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
	.over { position: absolute; }
	.over > * { position: absolute; left: 50%; translate: -50% -50%; }
	strong { top: 68%; animation: slam 240ms cubic-bezier(0.2, 1.3, 0.4, 1) both; }
	b { top: 91%; animation: rise 180ms ease-out both; }
	.words { position: absolute; translate: -50% -50%; animation: slam 260ms cubic-bezier(0.2, 1.3, 0.4, 1) both; --tilt: 0deg; }
	.sum { animation-duration: 150ms; }
	.leaving { opacity: 0; transition: opacity 180ms; }
	@keyframes slam { from { transform: scale(2.4) rotate(var(--tilt)); opacity: 0; } 40% { opacity: 1; } to { transform: scale(1) rotate(var(--tilt)); } }
	@keyframes rise { from { transform: scale(0.6); opacity: 0; } }
</style>
