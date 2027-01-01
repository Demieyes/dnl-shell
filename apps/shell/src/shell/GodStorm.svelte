<script lang="ts">
	// Gold lightning over (or behind) whatever it is laid in (game.lightning 'gold', game/lightning.ts). Each strike: when, from where to where
	// (parts of the box), how big. `every`: with no strikes of its own, one far off in the sky every so often, now left, now right (the bonus sky).
	// The canvas is only drawn while something strikes; the sky lights up once per strike, softly, never a full white screen.
	import { onMount } from 'svelte';
	import { drawBolt, makeBolt, STRIKE_MS, type Bolt } from '../game/lightning';

	type Strike = { at: number; from: [number, number]; to: [number, number]; size?: number; hit?: boolean; power?: number };
	const { strikes = [], every = 0, dim = 1 }: { strikes?: Strike[]; every?: number; dim?: number } = $props();
	let canvas: HTMLCanvasElement;
	const still = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

	onMount(() => {
		if (still) return;
		const box = canvas.getBoundingClientRect();
		const [w, h] = [canvas.clientWidth || box.width, canvas.clientHeight || box.height];
		const dpr = Math.min(1.5, window.devicePixelRatio || 1);
		canvas.width = Math.round(w * dpr);
		canvas.height = Math.round(h * dpr);
		const ctx = canvas.getContext('2d');
		if (!ctx || !w || !h) return;
		const unit = Math.min(w, h) / 100;
		const live: { at: number; bolt: Bolt; sky: number; x: number }[] = [];
		const add = (s: Strike, now: number) => live.push({ at: now + s.at, sky: s.hit === false ? 0.16 : 0.3, x: s.to[0] * w, bolt: makeBolt({ x: s.from[0] * w, y: s.from[1] * h }, { x: s.to[0] * w, y: s.to[1] * h }, unit * (s.size ?? 0.8), { hit: s.hit, power: s.power }) });
		let frame = 0;
		let timer: ReturnType<typeof setTimeout> | undefined;
		const draw = (now: number) => {
			ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
			ctx.clearRect(0, 0, w, h);
			for (let i = live.length - 1; i >= 0; i -= 1) {
				const one = live[i];
				const t = now - one.at;
				if (t > 60 && t < STRIKE_MS) {
					const k = one.sky * (t < 110 ? (t - 60) / 50 : Math.max(0, 1 - (t - 110) / 460) ** 1.5);
					const sky = ctx.createRadialGradient(one.x, 0, 0, one.x, 0, Math.max(w, h) * 0.9);
					sky.addColorStop(0, `rgba(255,214,110,${k})`);
					sky.addColorStop(0.5, `rgba(255,140,30,${k * 0.45})`);
					sky.addColorStop(1, 'rgba(255,110,10,0)');
					ctx.fillStyle = sky;
					ctx.fillRect(0, 0, w, h);
				}
				if (!drawBolt(ctx, one.bolt, t)) live.splice(i, 1);
			}
			frame = live.length ? requestAnimationFrame(draw) : 0;
			if (!live.length) ctx.clearRect(0, 0, w, h);
		};
		const go = () => (frame ||= requestAnimationFrame(draw));
		for (const s of strikes) add(s, performance.now());
		if (strikes.length) go();
		if (every) {
			let side = 0;
			const next = () => {
				timer = setTimeout(() => {
					side = 1 - side;
					const x = side ? 0.02 + Math.random() * 0.14 : 0.8 + Math.random() * 0.16;
					if (!document.hidden) add({ at: 0, from: [x + (Math.random() - 0.5) * 0.1, -0.02], to: [x, 0.5 + Math.random() * 0.16], size: 0.42, hit: false }, performance.now()), go();
					next();
				}, every * (0.7 + Math.random() * 0.6));
			};
			next();
		}
		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(timer);
		};
	});
</script>

<canvas bind:this={canvas} style:opacity={dim} aria-hidden="true"></canvas>

<style>
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
</style>
