<script lang="ts">
	// The scene's picture, alive (game.sceneLife, drawn by sceneLife.ts): it fades in over the still picture once it has
	// its first frame, so a device that cannot draw it, or a player who asked for less motion, keeps the still one.
	import { game } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell } from './stateShell.svelte';
	import { SceneLife } from './sceneLife';

	// `bonus`: the bonus scene's own picture (with its own life map, backgrounds/life-bonus*.png, if it has one). It is put on
	// the graphics card behind the title screen, so the change of scene is only a fade and never a stall.
	// `title`: the one behind the title screen; until it goes, the game's own holds its first frame under it
	const { src, bonus, portrait, title = false }: { src: string; bonus?: string; portrait: boolean; title?: boolean } = $props();
	const look = $derived(portrait ? game.sceneLife?.tall : game.sceneLife?.wide);
	const bonusLook = $derived((portrait ? game.sceneLife?.bonusTall : game.sceneLife?.bonusWide) ?? look);
	const map = $derived(fileUrl(portrait ? 'backgrounds/life.portrait.png' : 'backgrounds/life.png'));
	const bonusMap = $derived(fileUrl(portrait ? 'backgrounds/life-bonus.portrait.png' : 'backgrounds/life-bonus.png') ?? map);
	let scene = $state.raw<SceneLife>();
	let hold = $state(false);
	let still = $state(false);
	let second = $state(false);
	$effect(() => {
		if (!scene || !shown || !bonus || !bonusMap || second || stateShell.screen === 'loading') return;
		const drawer = scene;
		drawer.load(bonus, bonusMap, 1).then(() => scene === drawer && (second = true), () => undefined);
	});
	// the still pictures cross-fade underneath (Scene.svelte); the living one steps aside for it and comes back changed
	let showing = 0;
	$effect(() => {
		const want = bonus && stateShell.scene === 'bonus' ? 1 : 0;
		if (!scene || !shown || want === showing) return;
		hold = true;
		if (want && !second) return; // still on its way: the still picture stands in
		const drawer = scene;
		const timer = setTimeout(() => {
			showing = want;
			drawer.use(want);
			hold = false;
		}, 900);
		return () => {
			clearTimeout(timer);
			if (drawer) hold = false;
		};
	});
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
		const drawer = new SceneLife(node);
		scene = drawer;
		const fit = () => drawer.resize(node.clientWidth, node.clientHeight, window.devicePixelRatio);
		let frame = 0;
		let last = 0;
		let before = 0;
		let lag = 16;
		const tick = (time: number) => {
			frame = requestAnimationFrame(tick);
			// falling behind (under 30 frames a second): draw the scene coarser, and if that is not enough, go back to the still
			// picture for good: smooth reels matter more than a moving wall. (28 Dec 2026: it made Cauldron Queen two to four times
			// slower than the games that pass review, and the slowest devices were the ones it left out.)
			const gap = time - before;
			before = time;
			if (gap < 1000 && shown) lag = lag * 0.94 + Math.min(gap, 200) * 0.06;
			if (lag > 33) {
				lag = 16;
				if (!drawer.coarser()) {
					still = true;
					cancelAnimationFrame(frame);
					return;
				}
			}
			if (time - last < 40) return; // 25 a second is plenty behind the board
			// while a move plays, the scene is dark behind it: hold its last frame and leave the graphics card to the move
			if (drawer.ready && shown && (stateShell.move?.phase === 'hit' || (game.winShow && stateShell.overlay?.type === 'banner'))) return;
			if (!title && game.sceneLife?.title && drawer.ready && shown && stateShell.screen === 'intro') return;
			last = time;
			const since = (time - struck) / 1000;
			const flare = since < 0.05 ? since / 0.05 : Math.max(0, 1 - since / 2.2);
			drawer.draw((time / 1000) % 3600, showing && bonusLook ? bonusLook : now, Math.max(0, Math.min(1, flare)), (game.polish?.backgroundBlur ?? 0) * 3.4);
			if (drawer.ready) shown = true;
		};
		fit();
		window.addEventListener('resize', fit);
		drawer.load(picture, life).then(() => (frame = requestAnimationFrame(tick)), () => undefined);
		return () => {
			shown = false;
			second = false;
			showing = 0;
			scene = undefined;
			cancelAnimationFrame(frame);
			window.removeEventListener('resize', fit);
			drawer.destroy();
		};
	});
</script>

{#key `${src}${portrait}`}<canvas bind:this={canvas} class:shown={shown && !hold && !still} aria-hidden="true"></canvas>{/key}

<style>
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; transition: opacity 600ms ease; }
	.shown { opacity: 1; }
</style>
