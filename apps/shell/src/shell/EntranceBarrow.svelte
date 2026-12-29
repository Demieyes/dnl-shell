<script lang="ts">
	// The entrance after the title screen for Dice Yard (game.entrance 'barrow'): the plank board drops in with a thud, the logo slams on,
	// then he comes riding across the screen in a wheelbarrow, close to the camera, skids to a stop at his place and hops out; the barrow
	// rolls on without him. Shell moves the board, logo and bar with the `entering` class; he is hidden until the `landed` class.
	import { onMount } from 'svelte';
	import { game } from '../game/gameConfig';
	import { assetUrl, fileUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { audio } from './audio';

	const cart = fileUrl(game.entrance!.barrow!);
	const him = assetUrl('character.poster');
	const RIDE = 1500;
	let rig = $state<HTMLElement>();
	let box = $state<{ x: number; y: number; w: number; h: number }>();
	let gone = $state(false);

	onMount(() => {
		const timers: ReturnType<typeof setTimeout>[] = [];
		const land = () => document.querySelector('.dnl')?.classList.add('landed');
		timers.push(
			setTimeout(() => audio.play('sfx.reelstop'), 1650),
			setTimeout(() => {
				const spot = [...document.querySelectorAll('.character video, .character img')].map((el) => el.getBoundingClientRect()).find((r) => r.width > 20 && r.height > 20);
				if (!spot || !rig || matchMedia('(prefers-reduced-motion: reduce)').matches) return land();
				const stage = rig.parentElement!.getBoundingClientRect();
				box = { x: spot.left - stage.left, y: spot.top - stage.top, w: spot.width, h: spot.height };
				const w = stage.width;
				const near = Math.min(1.5, Math.max(1.1, (stage.height * 0.8) / box.h));
				audio.fx('barrow');
				rig.animate(
					[
						{ transform: `translate(${-box.x - box.w * 2}px, 4%) scale(${near}) rotate(-3deg)`, easing: 'cubic-bezier(0.3, 0, 0.7, 1)' },
						{ offset: 0.2, transform: `translate(${-box.x - box.w * 0.4}px, -3%) scale(${near}) rotate(3deg)`, easing: 'linear' },
						{ offset: 0.4, transform: `translate(${-box.x + w * 0.3}px, 3%) scale(${near}) rotate(-3deg)`, easing: 'linear' },
						{ offset: 0.6, transform: `translate(${(-box.x + w * 0.3) * 0.4}px, -2%) scale(${1 + (near - 1) * 0.5}) rotate(2deg)`, easing: 'cubic-bezier(0.2, 0.6, 0.4, 1)' },
						{ offset: 0.85, transform: 'translate(2%, 0) rotate(9deg)' },
						{ transform: 'none' },
					],
					{ duration: RIDE, fill: 'forwards' },
				).onfinish = () => {
					gone = true;
					land();
					audio.play('sfx.wildland');
					timers.push(setTimeout(() => stateShellDerived.react('win'), 420));
				};
			}, 1950),
			setTimeout(() => (stateShell.entering = false), 4500),
		);
		return () => {
			timers.forEach(clearTimeout);
			document.querySelector('.dnl')?.classList.remove('landed');
		};
	});
</script>

<div class="ride" aria-hidden="true">
	<div class="shade"></div>
	<div class="rig" bind:this={rig} style:visibility={box ? 'visible' : 'hidden'} style:left="{box?.x ?? 0}px" style:top="{box?.y ?? 0}px" style:width="{box?.w ?? 0}px" style:height="{box?.h ?? 0}px">
		{#if !gone}<img class="him" src={him} alt="" />{/if}
		<img class="cart" class:gone src={cart} alt="" />
	</div>
	<b></b><b class="low"></b>
	{#if gone && box}
		{#each [0, 1, 2, 3, 4, 5, 6, 7] as i}<i style:left="{box.x + box.w * 0.5}px" style:top="{box.y + box.h * 0.95}px" style:--s="{box.w * (0.14 + (i % 3) * 0.05)}px" style:--dx="{(i - 3.5) * box.w * 0.15}px" style:--dy="{-box.w * (0.04 + ((i * 5) % 4) * 0.03)}px"></i>{/each}
	{/if}
</div>

<style>
	.ride { position: absolute; inset: 0; overflow: hidden; z-index: 8; pointer-events: none; }
	/* wide-screen bars and a dusk while he rides, as on Captain Squawk's rope */
	b { position: absolute; left: 0; right: 0; top: 0; height: 9vh; background: #120a08; transform: translateY(-101%); animation: bar 2000ms 1700ms both; }
	b.low { top: auto; bottom: 0; animation-name: low; }
	@keyframes bar { 0%, 100% { transform: translateY(-101%); } 12%, 84% { transform: translateY(0); } }
	@keyframes low { 0%, 100% { transform: translateY(101%); } 12%, 84% { transform: translateY(0); } }
	.shade { position: absolute; inset: 0; background: #2a1008; opacity: 0; animation: shade 2000ms 1700ms both; }
	@keyframes shade { 0%, 100% { opacity: 0; } 15%, 82% { opacity: 0.45; } }
	.rig { position: absolute; transform-origin: 50% 90%; will-change: transform; }
	img { position: absolute; max-width: none; }
	.him { inset: 0; width: 100%; height: 100%; }
	.cart { left: -8%; top: 62%; width: 112%; }
	.cart.gone { animation: off 900ms cubic-bezier(0.5, 0, 0.9, 0.6) both; }
	@keyframes off { 30% { transform: translate(6%, -4%) rotate(8deg); } to { transform: translate(230%, 0) rotate(26deg); } }
	i { position: absolute; width: var(--s); height: var(--s); margin: calc(var(--s) / -2); border-radius: 50%; background: #e9c78a; animation: dust 620ms ease-out both; }
	@keyframes dust { 0% { transform: scale(0.3); opacity: 1; } 60% { opacity: 1; } 100% { transform: translate(var(--dx), var(--dy)); opacity: 0; } }
</style>
