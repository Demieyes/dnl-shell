<script lang="ts">
	// The character on LLM2D's FlipStage player: clips cut from video that blend into each other from
	// any frame of the rest loop. It draws on a small canvas of its own, placed exactly where the plain
	// video version stands. If the player cannot start, `onfail` lets Character.svelte fall back to video.
	import { onMount } from 'svelte';
	import { Application, Container } from 'pixi.js';

	import { PixiCharacter, type CharacterGraph, type CharacterSet } from '../flipstage/character';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	type Props = { onfail: () => void; onready?: () => void };
	const props: Props = $props();
	const config = game.character.llm2d!;
	// the shell's reactions -> this character's cues
	const cues: Record<string, string | undefined> = config.cues;
	const url = (file: string) => new URL(`${config.folder}/${file}`, document.baseURI).href;

	let host: HTMLDivElement;
	let character: PixiCharacter<string> | null = null;

	onMount(() => {
		let stopped = false;
		const app = new Application();
		const root = new Container();
		const place = () => {
			// the same box the video version fills ("contain", bottom): `frame` is that picture's
			// rectangle in still pixels
			const [x0, y0, w, h] = config.frame;
			const width = host.clientWidth;
			const height = host.clientHeight;
			if (!width || !height || !app.renderer) return 0;
			app.renderer.resize(width, height);
			const k = Math.min(width / w, height / h);
			root.position.set((width - w * k) / 2 - x0 * k, height - h * k - y0 * k);
			return k;
		};
		(async () => {
			try {
				await app.init({ backgroundAlpha: 0, antialias: false, resolution: Math.min(window.devicePixelRatio, 2), autoDensity: true, preference: 'webgl' });
				if (stopped) return app.destroy(true);
				host.appendChild(app.canvas);
				app.stage.addChild(root);
				const k = place();
				const set = (await (await fetch(url('clips.json'))).json()) as CharacterSet<string>;
				root.scale.set(k / set.designPerStill);
				character = await PixiCharacter.create(app.renderer, set, config.graph as CharacterGraph<string>, {
					url,
					blockStream: 'blockstream.json',
					screenPx: config.stillHeight * k * Math.min(window.devicePixelRatio, 2),
				});
				if (stopped) return;
				root.addChild(character.root);
				let shown = false;
				app.ticker.add((ticker) => {
					// a game can play its character slower than cut (llm2d.speed), for calmer, smoother movement
					character!.tick(Math.min(ticker.deltaMS, 1000) * (config.speed ?? 1));
					// the still stands in until the rest clip can draw
					if (!shown && character!.isReady(config.graph.rest)) {
						shown = true;
						requestAnimationFrame(() => props.onready?.());
					}
				});
				character.loadRest();
				const onResize = () => root.scale.set(place() / set.designPerStill);
				window.addEventListener('resize', onResize);
				cleanup = () => window.removeEventListener('resize', onResize);
				(window as unknown as { __character?: unknown }).__character = character;
			} catch (error) {
				console.warn('LLM2D character player could not start, using video:', error);
				props.onfail();
			}
		})();
		let cleanup = () => {};
		return () => {
			stopped = true;
			cleanup();
			try {
				app.destroy(true);
			} catch {
				// not initialised yet
			}
		};
	});

	// A reaction asked for by the game: cue it, then hand the shell back to "idle" so the same
	// reaction can be asked for again. A cue the player refuses (another reaction is playing) is dropped.
	$effect(() => {
		const clip = stateShell.characterClip;
		if (clip === 'idle') return;
		const cue = cues[clip];
		if (cue && character) character.cue(cue);
		queueMicrotask(() => (stateShell.characterClip = 'idle'));
	});
</script>

<div class="llm2d" bind:this={host}></div>

<style>
	.llm2d {
		width: 100%;
		height: 100%;
	}
	.llm2d :global(canvas) {
		display: block;
	}
</style>
