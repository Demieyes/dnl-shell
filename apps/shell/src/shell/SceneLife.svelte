<script lang="ts">
	// The scene's picture, alive (game.sceneLife, drawn by sceneLife.ts): it fades in over the still picture once it has
	// its first frame, so a device that cannot draw it, or a player who asked for less motion, keeps the still one.
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';
	import { SceneLife } from './sceneLife';

	const { src, portrait }: { src: string; portrait: boolean } = $props();
	const look = $derived(portrait ? game.sceneLife?.tall : game.sceneLife?.wide);
	const map = $derived(fileUrl(portrait ? 'backgrounds/life.portrait.png' : 'backgrounds/life.png'));
	let canvas = $state<HTMLCanvasElement>();
	let shown = $state(false);
	let struck = -1e9;
	$effect(() => {
		// his Grill Flare lights the backyard grill too
		if (stateShell.move?.phase === 'hit' && game.moves?.[stateShell.move.id]?.effect === 'fire') struck = performance.now();
	});

	$effect(() => {
		const [node, picture, life, now] = [canvas, src, map, look];
		if (!node || !life || !now || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		const scene = new SceneLife(node);
		const fit = () => scene.resize(node.clientWidth, node.clientHeight, window.devicePixelRatio);
		let frame = 0;
		let last = 0;
		let before = 0;
		let lag = 16;
		const tick = (time: number) => {
			frame = requestAnimationFrame(tick);
			// falling behind for a second and a half (under 22 frames a second): draw the scene coarser
			const gap = time - before;
			before = time;
			if (gap < 200 && shown) lag = lag * 0.97 + gap * 0.03;
			if (lag > 45) {
				lag = 16;
				scene.coarser();
			}
			if (time - last < 32) return; // 30 a second is plenty behind the board
			// while a move plays, the scene is dark behind it: hold its last frame and leave the graphics card to the move
			if (scene.ready && shown && (stateShell.move?.phase === 'hit' || (game.winShow && stateShell.overlay?.type === 'banner'))) return;
			last = time;
			const since = (time - struck) / 1000;
			const flare = since < 0.05 ? since / 0.05 : Math.max(0, 1 - since / 2.2);
			scene.draw((time / 1000) % 3600, now, Math.max(0, Math.min(1, flare)), (game.polish?.backgroundBlur ?? 0) * 3.4);
			if (scene.ready) shown = true;
		};
		fit();
		window.addEventListener('resize', fit);
		scene.load(picture, life).then(() => (frame = requestAnimationFrame(tick)), () => undefined);
		return () => {
			shown = false;
			cancelAnimationFrame(frame);
			window.removeEventListener('resize', fit);
			scene.destroy();
		};
	});
</script>

{#key `${src}${portrait}`}<canvas bind:this={canvas} class:shown aria-hidden="true"></canvas>{/key}

<style>
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; transition: opacity 600ms ease; }
	.shown { opacity: 1; }
</style>
