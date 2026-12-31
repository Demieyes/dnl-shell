<script lang="ts">
	// The character's cinematic entrance (game.entrance.hero): the picture goes wide, he flies in on a rope from off the screen on
	// his own side, sweeps across the board close to the camera, swings back and drops into his place with a thud and dust, and
	// goes straight into a flourish. (Dylan, 28 Dec 2026: "lets have the character intro a bit more dramatic or cinematic")
	// He is one picture in his clips' own canvas (hero.art), held at the fist (hero.grip): only turned, moved and scaled.
	import { onMount } from 'svelte';
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShellDerived } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { start?: number };
	const { start = 1450 }: Props = $props();
	const hero = game.entrance!.hero!;
	const art = fileUrl(hero.art);
	const FLY = 1750;
	const side = game.character.side === 'left' ? -1 : 1;
	let rig = $state<HTMLElement>();
	let rope = $state<HTMLElement>();
	let him = $state<HTMLImageElement>();
	let feet = $state<{ x: number; y: number; size: number }>();

	onMount(() => {
		const timers: ReturnType<typeof setTimeout>[] = [];
		const reveal = () => document.querySelector('.dnl')?.classList.add('landed');
		timers.push(
			setTimeout(() => {
				const box = [...document.querySelectorAll('.character video, .character img')].map((el) => el.getBoundingClientRect()).find((r) => r.width > 20 && r.height > 20);
				if (!box || !rig || !him || !rope || matchMedia('(prefers-reduced-motion: reduce)').matches) return reveal();
				const stage = rig.parentElement!.getBoundingClientRect();
				const [w, h] = [stage.width, stage.height];
				const grip = { x: box.left - stage.left + box.width * hero.grip[0], y: box.top - stage.top + box.height * hero.grip[1] };
				const pivot = { x: w * (0.5 + 0.06 * side), y: -h * 0.3 };
				const long = Math.hypot(grip.x - pivot.x, grip.y - pivot.y);
				const end = Math.atan2(grip.x - pivot.x, grip.y - pivot.y);
				const [from, far] = [side * 1.5, -side * Math.min(0.75, Math.atan2(w * 0.34, long * 0.8))];
				Object.assign(rig.style, { left: `${pivot.x}px`, top: `${pivot.y}px` });
				rope.style.height = `${long}px`;
				Object.assign(him.style, { width: `${box.width}px`, height: `${box.height}px`, left: `${-box.width * hero.grip[0]}px`, top: `${long - box.height * hero.grip[1]}px`, transformOrigin: `${hero.grip[0] * 100}% ${hero.grip[1] * 100}%` });
				const near = Math.min(1.75, Math.max(1.12, (h * 0.62) / (box.height * 0.6)));
				const wave = (t: number) => (1 - Math.cos(Math.PI * Math.min(1, Math.max(0, t)))) / 2;
				const swing: Keyframe[] = [];
				const body: Keyframe[] = [];
				for (let i = 0; i <= 40; i++) {
					const t = i / 40;
					const a = t < 0.54 ? from + (far - from) * wave(t / 0.54) : far + (end - far) * wave((t - 0.54) / 0.46);
					// he trails a little behind the rope, and hangs straight as he lets go
					const k = t < 0.8 ? 0.55 : 0.55 + 0.45 * wave((t - 0.8) / 0.2);
					const size = t < 0.3 ? 1 + (near - 1) * wave(t / 0.3) : near + (1 - near) * wave((t - 0.3) / 0.7);
					swing.push({ offset: t, transform: `rotate(${-a}rad)` });
					body.push({ offset: t, transform: `rotate(${a * k}rad) scale(${size})` });
				}
				rig.style.visibility = 'visible';
				him.animate(body, { duration: FLY, fill: 'forwards' });
				rig.animate(swing, { duration: FLY, fill: 'forwards' }).onfinish = () => {
					if (!him || !rig) return; // the entrance was left before he landed
					him.style.visibility = 'hidden';
					feet = { x: box.left - stage.left + box.width * 0.5, y: box.top - stage.top + box.height * 0.93, size: box.width };
					reveal();
					audio.play('sfx.wildland');
					// the rope swings away without him
					rig.animate([{ transform: `rotate(${-end}rad)`, opacity: 1 }, { transform: `rotate(${-end - side * 0.5}rad)`, opacity: 0 }], { duration: 650, easing: 'ease-out', fill: 'forwards' });
					timers.push(setTimeout(() => hero.flourish && stateShellDerived.react(hero.flourish), 420));
				};
			}, start),
		);
		return () => {
			timers.forEach(clearTimeout);
			document.querySelector('.dnl')?.classList.remove('landed');
		};
	});
</script>

<div class="hero" style:--start="{start}ms" style:--fly="{FLY}ms" aria-hidden="true">
	<div class="shade"></div>
	<div class="rig" bind:this={rig}>
		<div class="rope" bind:this={rope}></div>
		<img src={art} alt="" bind:this={him} />
	</div>
	{#if feet}
		{#each Array.from({ length: 8 }, (_, i) => i) as i (i)}
			<i style:left="{feet.x}px" style:top="{feet.y}px" style:--s="{feet.size * (0.16 + (i % 3) * 0.05)}px" style:--dx="{(i - 3.5) * feet.size * 0.13}px" style:--dy="{-feet.size * (0.03 + ((i * 5) % 4) * 0.025)}px"></i>
		{/each}
	{/if}
	<b></b><b class="low"></b>
</div>

<style>
	.hero { position: absolute; inset: 0; overflow: hidden; z-index: 8; pointer-events: none; }
	/* wide-screen bars and a dusk round the edges while he flies */
	b { position: absolute; left: 0; right: 0; top: 0; height: 9vh; background: #050308; transform: translateY(-101%); animation: bar calc(var(--fly) + 500ms) calc(var(--start) - 250ms) both; }
	b.low { top: auto; bottom: 0; animation-name: low; }
	@keyframes bar { 0%, 100% { transform: translateY(-101%); } 12%, 86% { transform: translateY(0); } }
	@keyframes low { 0%, 100% { transform: translateY(101%); } 12%, 86% { transform: translateY(0); } }
	.shade { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(4, 6, 20, 0.12) 30%, rgba(4, 6, 20, 0.72)); opacity: 0; animation: shade calc(var(--fly) + 500ms) calc(var(--start) - 250ms) both; }
	@keyframes shade { 0%, 100% { opacity: 0; } 15%, 84% { opacity: 1; } }
	.rig { position: absolute; width: 0; height: 0; visibility: hidden; transform-origin: 0 0; will-change: transform; }
	.rope { position: absolute; left: -1vmin; top: 0; width: 2vmin; padding-bottom: 7vmin; box-sizing: content-box; border-radius: 0 0 1vmin 1vmin; border: 0.35vmin solid #3a1708; background: repeating-linear-gradient(-32deg, #f0c26a 0 1.1vmin, #d79a3c 1.1vmin 1.7vmin, #8a4b16 1.7vmin 2vmin); }
	img { position: absolute; max-width: none; will-change: transform; }
	i { position: absolute; width: var(--s); height: var(--s); margin: calc(var(--s) / -2); border-radius: 50%; background: radial-gradient(circle at 40% 35%, #fff6e0, #ecd8b0 60%, #cfb083); animation: dust 620ms ease-out both; }
	@keyframes dust { 0% { transform: scale(0.3); opacity: 1; } 60% { opacity: 1; } 100% { transform: translate(var(--dx), var(--dy)) scale(1); opacity: 0; } }
</style>
