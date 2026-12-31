<script lang="ts">
	// The entrance after the title screen for a hot sauce game (game.entrance 'sauce'), about 3.5 s: two sheets of sauce
	// pour down over the whole screen, thick drips first, and drain away off the bottom; the board drops in and lands with
	// a splash; the logo slams in; the character bursts up out of the sauce; the controls rise. This draws the sauce;
	// Shell moves the board, logo, character and bar with the `entering` class (data-entrance="sauce").
	// (Dylan, Dec 26 2026: "use a different effect that's not lightning")
	import { onMount } from 'svelte';

	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';
	import FoamFlood from './FoamFlood.svelte';

	type Props = { portrait: boolean };
	const props: Props = $props();

	// the liquid's colours, back sheet then front sheet (dark, mid, light); hot sauce unless the game pours something else (ink)
	const tones = game.entrance?.tones ?? ['#6d0a0a', '#a3140d', '#d8452a', '#b3140c', '#e92a18', '#ff8a5c'];

	const W = window.innerWidth;
	const H = window.innerHeight;
	const unit = Math.min(W, H) / 100;
	const rand = (a: number, b: number) => a + Math.random() * (b - a);
	const heroX = $derived(game.character.side === 'left' ? (props.portrait ? 22 : 14) : props.portrait ? 78 : 84);

	/** A sheet as wide as the screen and a little taller: a lumpy top edge, and round-ended drips of all lengths below. */
	const sheet = (columns: number, longest: number, shift: number) => {
		const w = (W * 1.12) / columns;
		const left = -W * 0.06 - shift * w;
		const top = longest * 0.5;
		const base = top + H * 1.04;
		const lip = w * 0.17;
		const r = w / 2 - lip;
		const drips = Array.from({ length: columns + 1 }, (_, i) => ({ x: left + i * w, len: longest * (i % 3 === 1 ? rand(0.75, 1) : i % 3 === 2 ? rand(0.12, 0.3) : rand(0.35, 0.62)) }));
		let d = `M ${left} ${top}`;
		for (let i = 0; i <= columns; i += 1) d += ` q ${w / 2} ${-(i % 2 ? 0.2 : 0.62) * w} ${w} 0`;
		d += ` V ${base}`;
		for (const { x, len } of [...drips].reverse()) d += ` Q ${x + w - lip} ${base} ${x + w - lip} ${base + lip} V ${base + lip + len} a ${r} ${r * 1.12} 0 0 1 ${-2 * r} 0 V ${base + lip} Q ${x + lip} ${base} ${x} ${base}`;
		d += ' Z';
		const flakes = Array.from({ length: Math.round(columns * 4) }, () => ({ x: rand(0, W), y: rand(top + w, base - w * 0.3), r: rand(0.5, 1.15) * unit, turn: rand(0, 180), seed: Math.random() < 0.55 }));
		// runs in the sauce: long glossy streams and darker ones, so the flood reads as liquid and not a red wall
		const runs = Array.from({ length: columns * 3 }, (_, i) => ({ x: ((i + rand(0.1, 0.9)) / (columns * 3)) * W, y: rand(top + w * 0.6, base - H * 0.3), len: rand(0.1, 0.34) * H, wide: rand(0.05, 0.16) * w, light: i % 2 === 0 }));
		return { d, runs, drips, base, lip, r, w, flakes, tall: base + lip + longest + r * 1.3 + unit * 3 };
	};
	const columns = Math.max(5, Math.round(W / Math.max(74, unit * 15)));
	const back = sheet(columns, H * 0.34, 0.5);
	const front = sheet(columns, H * 0.26, 0);

	// drops thrown up as the board lands, and as he bursts out: teardrops that arc and fall
	const drop = (x: number, y: number, spread: number, high: number, delay: number) => ({ x: x + rand(-3, 3), y, dx: rand(-spread, spread), up: rand(high * 0.45, high), size: rand(2.6, 7), delay: delay + rand(0, 90), turn: rand(-200, 200) });
	const landing = Array.from({ length: 14 }, (_, i) => drop(props.portrait ? 6 + i * 6.8 : 24 + i * 3.4, props.portrait ? 65 : 80, 20, 30, 2010));
	const burst = $derived(Array.from({ length: 13 }, (_, i) => ({ ...drop(heroX, props.portrait ? 82 : 84, 0, 62, 2430), x: heroX + (i / 12 - 0.5) * (props.portrait ? 44 : 24), dx: (i / 12 - 0.5) * 70 })));

	onMount(() => {
		audio.fx('flood');
		const timers = [setTimeout(() => audio.play('sfx.reelstop'), 2000), setTimeout(() => (stateShell.entering = false), 3600)];
		return () => timers.forEach(clearTimeout);
	});
</script>

{#snippet sauce(s: typeof front, name: string, dark: string, mid: string, light: string)}
	<svg class="sheet {name}" width={W} height={s.tall} viewBox="0 0 {W} {s.tall}">
		<defs><clipPath id="sauce-{name}"><path d={s.d} /></clipPath></defs>
		<path d={s.d} fill={dark} stroke="#25060a" stroke-width={unit * 2.2} stroke-linejoin="round" />
		<g clip-path="url(#sauce-{name})">
			<path d={s.d} fill={mid} transform="translate({-s.w * 0.12} {-s.w * 0.1})" />
			{#each s.runs as v}
				<path d="M {v.x} {v.y} v {v.len}" stroke={v.light ? light : dark} stroke-width={v.wide} stroke-linecap="round" opacity={v.light ? 0.75 : 0.6} />
				{#if v.light}<circle cx={v.x} cy={v.y + v.len + v.wide * 1.7} r={v.wide * 0.5} fill={light} opacity="0.75" />{/if}
			{/each}
			{#each s.flakes as f}
				<ellipse cx={f.x} cy={f.y} rx={f.r * (f.seed ? 1.25 : 1.5)} ry={f.r * 0.75} transform="rotate({f.turn} {f.x} {f.y})" fill={f.seed ? '#ffd25e' : dark} stroke={f.seed ? '#8a1608' : 'none'} stroke-width={unit * 0.35} />
			{/each}
			{#each s.drips as { x, len }}
				<path d="M {x + s.lip + s.r * 0.5} {s.base - s.w * 0.35} V {s.base + s.lip + len - s.r * 0.1}" stroke={light} stroke-width={s.r * 0.3} stroke-linecap="round" fill="none" />
				<circle cx={x + s.lip + s.r * 0.62} cy={s.base + s.lip + len + s.r * 0.42} r={s.r * 0.15} fill="#fff" />
			{/each}
		</g>
	</svg>
{/snippet}

{#snippet drops(list: typeof landing)}
	{#each list as d}
		<i class="arc" style:left="{d.x}%" style:top="{d.y}%" style:--dx="{d.dx}vmin" style:--up="{-d.up}vmin" style:animation-delay="{d.delay}ms">
			<b style:width="{d.size}vmin" style:height="{d.size}vmin" style:--turn="{d.turn}deg" style:animation-delay="{d.delay}ms"></b>
		</i>
	{/each}
{/snippet}

<div class="entrance" aria-hidden="true" style:--in="{-back.tall - 10}px" style:--cover="{-front.base + H * 1.02}px" style:--out="{H + 20}px">
	{#if game.foam}<FoamFlood ms={2100} />{:else}
	{@render sauce(back, 'back', tones[0], tones[1], tones[2])}
	{@render sauce(front, 'front', tones[3], tones[4], tones[5])}
	{@render drops(landing)}
	{@render drops(burst)}
	{/if}
</div>

<style>
	.entrance { position: absolute; inset: 0; pointer-events: none; z-index: 5; overflow: hidden; }
	/* it pours in fast, hangs for a moment, thick, then lets go */
	.sheet { position: absolute; left: 0; top: 0; overflow: visible; will-change: transform; animation: pour 1900ms both; }
	.sheet.back { animation-duration: 2000ms; }
	.sheet.front { animation-delay: 90ms; }
	@keyframes pour {
		0% { transform: translateY(var(--in)); animation-timing-function: cubic-bezier(0.45, 0.05, 0.6, 1); }
		43% { transform: translateY(var(--cover)); animation-timing-function: linear; }
		54% { transform: translateY(calc(var(--cover) + 2.5vh)); animation-timing-function: cubic-bezier(0.55, 0, 0.8, 0.6); }
		100% { transform: translateY(var(--out)); }
	}
	.arc { position: absolute; opacity: 0; animation: across 900ms linear both; }
	.arc b {
		position: absolute;
		translate: -50% -50%;
		border-radius: 0 58% 58% 58%;
		background: radial-gradient(circle at 42% 38%, #ffb08a 0 9%, #ee2f1b 20% 58%, #b3140c 62%);
		border: 0.45vmin solid #25060a;
		animation: up 900ms both;
	}
	@keyframes across {
		0% { opacity: 0; transform: translateX(0); }
		1% { opacity: 1; }
		88% { opacity: 1; }
		100% { opacity: 0; transform: translateX(var(--dx)); }
	}
	@keyframes up {
		0% { transform: translateY(4vmin) scale(0.4) rotate(45deg); animation-timing-function: cubic-bezier(0.15, 0.6, 0.45, 1); }
		45% { transform: translateY(var(--up)) scale(1) rotate(calc(45deg + var(--turn) * 0.4)); animation-timing-function: cubic-bezier(0.5, 0, 0.85, 0.5); }
		100% { transform: translateY(14vmin) scale(0.8) rotate(calc(45deg + var(--turn))); }
	}
</style>
