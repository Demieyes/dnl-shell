<script lang="ts">
	// A character's named moves (game.moves, first used by Wicker Husband): the name card pops up beside the board, the
	// screen takes the move's colour, and its effect is drawn over the board on one 2D canvas (no art files). The camera
	// push, the shake and the timing are in Shell.svelte and bookEventHandlerMap.move.
	import { onMount } from 'svelte';
	import { game, numReels, numRows } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';

	type Rect = { left: number; top: number; width: number; height: number };
	const { rect, portrait = false }: { rect: Rect; portrait?: boolean } = $props();

	const move = $derived(stateShell.move);
	const look = $derived(move ? game.moves?.[move.id] : undefined);
	const lines = $derived(look?.name.split(' ') ?? []);

	type Bit = { k: 'glow' | 'smoke' | 'drop' | 'chip' | 'ring'; x: number; y: number; vx: number; vy: number; g: number; drag: number; t: number; life: number; r: number; grow: number; rot: number; vr: number; c: string; a: number };
	let canvas = $state<HTMLCanvasElement>();
	let bits: Bit[] = [];
	let frame = 0;
	let last = 0;
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	const pick = <T,>(list: T[]) => list[Math.floor(Math.random() * list.length)];

	// soft round sprites, one per colour, drawn once
	const sprites = new Map<string, HTMLCanvasElement>();
	const sprite = (colour: string) => {
		let s = sprites.get(colour);
		if (!s) {
			s = document.createElement('canvas');
			s.width = s.height = 64;
			const c = s.getContext('2d')!;
			const g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
			g.addColorStop(0, colour);
			g.addColorStop(0.35, colour + 'aa');
			g.addColorStop(1, colour + '00');
			c.fillStyle = g;
			c.fillRect(0, 0, 64, 64);
			sprites.set(colour, s);
		}
		return s;
	};
	const add = (b: Partial<Bit> & Pick<Bit, 'k' | 'x' | 'y' | 'c'>, delay = 0) => {
		if (bits.length < 900) bits.push({ vx: 0, vy: 0, g: 0, drag: 0, life: 600, r: 10, grow: 0, rot: 0, vr: 0, a: 1, ...b, t: -delay });
	};
	const draw = (now: number) => {
		const c = canvas?.getContext('2d');
		if (!canvas || !c) return;
		const dt = Math.min(50, now - last || 16);
		last = now;
		c.clearRect(0, 0, canvas.width, canvas.height);
		const alive: Bit[] = [];
		for (const b of bits) {
			b.t += dt;
			if (b.t >= b.life) continue;
			alive.push(b);
			if (b.t < 0) continue;
			const s = dt / 1000;
			b.vy += b.g * s;
			const keep = Math.max(0, 1 - b.drag * s);
			b.vx *= keep;
			b.vy *= keep;
			b.x += b.vx * s;
			b.y += b.vy * s;
			b.rot += b.vr * s;
			const p = b.t / b.life;
			const r = b.r * (1 + b.grow * p);
			c.globalAlpha = Math.max(0, b.a * (p < 0.12 ? p / 0.12 : 1 - (p - 0.12) / 0.88));
			c.globalCompositeOperation = b.k === 'glow' || b.k === 'ring' ? 'lighter' : 'source-over';
			if (b.k === 'glow' || b.k === 'smoke') c.drawImage(sprite(b.c), b.x - r, b.y - r, r * 2, r * 2);
			else if (b.k === 'ring') {
				c.strokeStyle = b.c;
				c.lineWidth = Math.max(2, b.r * 0.12 * (1 - p));
				c.beginPath();
				c.arc(b.x, b.y, r, 0, Math.PI * 2);
				c.stroke();
			} else {
				c.save();
				c.translate(b.x, b.y);
				c.rotate(b.k === 'drop' ? Math.atan2(b.vy, b.vx) : b.rot);
				c.fillStyle = b.c;
				if (b.k === 'drop') {
					c.beginPath();
					c.ellipse(0, 0, r * 1.5, r * 0.8, 0, 0, Math.PI * 2);
					c.fill();
				} else c.fillRect(-r, -r * 0.35, r * 2, r * 0.7);
				c.restore();
			}
		}
		bits = alive;
		if (bits.length || stateShell.move) frame = requestAnimationFrame(draw);
		else {
			frame = 0;
			c.clearRect(0, 0, canvas.width, canvas.height);
		}
	};

	const size = $derived(rect.width / numReels);
	const at = (cell: { reel: number; row: number }) => ({ x: rect.left + (cell.reel + 0.5) * size, y: rect.top + (cell.row - 0.5) * (rect.height / numRows) });
	const hand = () => ({ x: game.character?.side === 'left' ? rect.left - rect.width * 0.25 : rect.left + rect.width * 1.25, y: rect.top + rect.height * 0.42 });

	const FIRE = ['#fff2b0', '#ffc53a', '#ff8a1e', '#ff4a12'];
	const effects: Record<string, (cells: { reel: number; row: number }[], from: { reel: number; row: number }) => void> = {
		// a wall of flame runs along the row
		fire: (cells, from) => {
			const y = at(from).y;
			for (let i = 0; i < 230; i += 1) {
				const p = i / 230;
				const x = rect.left + rect.width * (1.02 - p);
				const wait = p * 520;
				add({ k: 'glow', x: x + rand(-size * 0.3, size * 0.3), y: y + size * 0.35, vx: rand(-60, 60), vy: rand(-size * 4.5, -size * 1.2), drag: 1.2, life: rand(420, 900), r: rand(size * 0.16, size * 0.42), grow: -0.5, c: pick(FIRE), a: 0.85 }, wait);
				if (i % 5 === 0) add({ k: 'smoke', x, y: y - size * 0.3, vy: -size * 1.4, vx: rand(-20, 20), life: 1300, r: size * 0.35, grow: 1.1, c: '#2b2320', a: 0.35 }, wait + 200);
				if (i % 4 === 0) add({ k: 'drop', x, y, vx: rand(-300, 300), vy: rand(-650, -200), g: 900, life: 800, r: rand(1.5, 3.5), c: '#ffd36a' }, wait);
			}
		},
		// the red cup's drink flies in arcs and bursts on each cell
		splash: (cells) => {
			const h = hand();
			cells.forEach((cell, n) => {
				const to = at(cell);
				const T = 0.42;
				const g = 1500;
				for (let i = 0; i < 26; i += 1) {
					const j = rand(-0.06, 0.06);
					add({ k: 'drop', x: h.x, y: h.y, vx: (to.x - h.x) / (T + j), vy: (to.y - h.y) / (T + j) - 0.5 * g * (T + j), g, life: (T + j) * 1000, r: rand(size * 0.03, size * 0.08), c: pick(['#ffe9b8', '#ffc94d', '#f0a020']) }, n * 90 + i * 5);
				}
				for (let i = 0; i < 24; i += 1) {
					const a = rand(0, Math.PI * 2);
					const v = rand(size * 1.5, size * 5);
					add({ k: 'drop', x: to.x, y: to.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - size, g: 1500, life: rand(350, 700), r: rand(size * 0.02, size * 0.06), c: pick(['#fff6d8', '#ffd76a', '#f3aa2a']) }, 420 + n * 90);
				}
				add({ k: 'glow', x: to.x, y: to.y, life: 420, r: size * 0.9, grow: 0.4, c: '#ffcf5a', a: 0.9 }, 410 + n * 90);
			});
		},
		// he lands belly first: shock rings, dirt, straw and dust
		quake: () => {
			const x = rect.left + rect.width / 2;
			const y = rect.top + rect.height;
			for (let i = 0; i < 4; i += 1) add({ k: 'ring', x, y, life: 900, r: size * 0.5, grow: 9, c: '#ffd98a', a: 0.8 }, i * 110);
			for (let i = 0; i < 150; i += 1) {
				const px = rect.left + rand(-0.05, 1.05) * rect.width;
				add({ k: 'chip', x: px, y: y + rand(-6, 10), vx: rand(-260, 260), vy: rand(-size * 9, -size * 2.5), g: size * 13, life: rand(700, 1300), r: rand(size * 0.03, size * 0.11), rot: rand(0, 6), vr: rand(-12, 12), c: pick(['#7a4a22', '#5a3416', '#d9a94e', '#f2c25a', '#4e8a2c']) }, rand(0, 120));
			}
			for (let i = 0; i < 40; i += 1) add({ k: 'smoke', x: rect.left + Math.random() * rect.width, y, vx: rand(-90, 90), vy: rand(-140, -30), life: rand(900, 1500), r: size * rand(0.4, 0.8), grow: 1, c: '#c9a878', a: 0.45 });
		},
		// the mower runs down the reel: grass and wicker clippings fly out both sides
		mow: (cells, from) => {
			const x = at(from).x;
			for (let i = 0; i < 260; i += 1) {
				const p = i / 260;
				const y = rect.top + rect.height * p;
				const dir = i % 2 ? 1 : -1;
				add({ k: 'chip', x: x + dir * size * 0.2, y, vx: dir * rand(size * 1.5, size * 6), vy: rand(-size * 3, size), g: 1100, life: rand(500, 1000), r: rand(size * 0.03, size * 0.1), rot: rand(0, 6), vr: rand(-16, 16), c: pick(['#5fc93a', '#3f9e24', '#9be05a', '#e8bd5a']) }, p * 620);
				if (i % 6 === 0) add({ k: 'glow', x: x + rand(-size * 0.3, size * 0.3), y, life: 380, r: size * 0.7, c: '#a8ff6a', a: 0.7 }, p * 620);
				if (i % 9 === 0) add({ k: 'smoke', x, y, vy: -30, life: 900, r: size * 0.35, grow: 1, c: '#d7d2c4', a: 0.3 }, p * 620);
			}
		},
		// a rolling green cloud blows across the board from his side
		burp: () => {
			const h = hand();
			const dir = game.character?.side === 'left' ? 1 : -1;
			for (let i = 0; i < 130; i += 1) {
				add({ k: 'smoke', x: h.x, y: h.y + rand(-14, 14), vx: dir * rand(rect.width * 1.1, rect.width * 2.4), vy: rand(-rect.height * 0.75, rect.height * 0.75), drag: 1.3, life: rand(700, 1300), r: size * rand(0.18, 0.4), grow: 2.4, c: pick(['#b6e04a', '#8fc92e', '#e0ee7a']), a: 0.42 }, i * 4);
				if (i % 4 === 0) add({ k: 'glow', x: h.x, y: h.y, vx: dir * rand(rect.width, rect.width * 2), vy: rand(-rect.height * 0.7, rect.height * 0.7), drag: 1.2, life: 900, r: size * 0.14, c: '#f4ffb0', a: 0.9 }, i * 4);
			}
		},
	};

	let played = 0;
	$effect(() => {
		if (!move || move.phase !== 'hit' || move.key === played || !look) return;
		played = move.key;
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		effects[look.effect]?.(move.cells, move.from);
		if (!frame) {
			last = performance.now();
			frame = requestAnimationFrame(draw);
		}
	});
	let w = $state(0);
	let h = $state(0);
	onMount(() => () => cancelAnimationFrame(frame));
	const icon = $derived(move ? fileUrl(`symbols/${move.id}.png`) : undefined);
</script>

<div class="moves" bind:clientWidth={w} bind:clientHeight={h} style:--c={look?.color ?? '#fff'} aria-hidden="true">
	{#if move}
		<div class="tint" class:hit={move.phase === 'hit'}></div>
		<div class="edge" class:hit={move.phase === 'hit'} style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px"></div>
	{/if}
	<canvas bind:this={canvas} width={w} height={h}></canvas>
	{#if move && look}
		{#key move.key}
			<div class="card" class:portrait style:--s="{portrait ? size * 0.44 : Math.min(size * 0.62, rect.left / 5.4)}px" style:left="{portrait ? rect.left + rect.width * (game.character?.side === 'left' ? 0.67 : 0.33) : game.character?.side === 'left' ? (w + rect.left + rect.width) / 2 : rect.left / 2}px" style:top="{portrait ? rect.top + rect.height * 1.2 : rect.top + rect.height * 0.43}px">
				{#if icon && !portrait}<img src={icon} alt="" />{/if}
				{#each lines as line}<b>{line}</b>{/each}
			</div>
		{/key}
	{/if}
</div>

<style>
	.moves { position: absolute; inset: 0; pointer-events: none; z-index: 6; }
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
	.tint { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, transparent 25%, color-mix(in srgb, var(--c) 32%, #05030a) 120%); opacity: 0.55; animation: in 260ms ease-out both; }
	.tint.hit { animation: flash 900ms ease-out both; }
	.edge { position: absolute; border-radius: 10px; box-shadow: 0 0 0 3px var(--c), 0 0 34px 6px var(--c), inset 0 0 40px color-mix(in srgb, var(--c) 45%, transparent); animation: in 260ms ease-out both; }
	.edge.hit { animation: pulse 520ms ease-in-out infinite alternate; }
	.card { position: absolute; display: grid; justify-items: center; font-family: 'Titan One', sans-serif; font-size: var(--s); line-height: 0.86; text-transform: uppercase; animation: slam 520ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	.card img { width: calc(var(--s) * 2.3); height: auto; margin-bottom: calc(var(--s) * -0.1); filter: drop-shadow(0 0 14px var(--c)); }
	.card b { font-weight: 400; color: #fff; -webkit-text-stroke: calc(var(--s) * 0.16) #1c0d05; paint-order: stroke fill; text-shadow: 0 calc(var(--s) * 0.09) 0 #1c0d05, 0 0 calc(var(--s) * 0.5) var(--c); }
	.card b + b { color: var(--c); font-size: 1.12em; }
	.card.portrait { display: flex; gap: 0.3em; white-space: nowrap; }
	@keyframes in { from { opacity: 0; } }
	/* a soft wash, never a full-screen flash (photosensitive players) */
	@keyframes flash { 0% { opacity: 0.55; } 25% { opacity: 0.8; } 100% { opacity: 0.6; } }
	@keyframes pulse { from { filter: brightness(1); } to { filter: brightness(1.6); } }
	@keyframes slam { 0% { transform: translate(-50%, -50%) scale(2.6) rotate(-14deg); opacity: 0; } 100% { transform: translate(-50%, -50%) scale(1) rotate(-5deg); opacity: 1; } }
</style>
