<script lang="ts">
	// The character's live rig on a screen of its own (the title screen, the bonus card, the total): she plays `clips` one after the other,
	// over and over. Her standing picture holds her place until the first frame is drawn.
	import { onMount } from 'svelte';
	import { Application, Container } from 'pixi.js';
	import { SkeletonView } from '../l2d/runtime/pixi/SkeletonView';
	import { loadRig, wholeFaces } from '../game/rigs';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	const { clips, on = true }: { clips: string[]; /** false: loaded, but not yet on */ on?: boolean } = $props();
	const rig = game.character.rig!;
	const poster = assetUrl('character.poster');
	let host: HTMLDivElement;
	let drawn = $state(false);

	onMount(() => {
		const app = new Application();
		const root = new Container();
		let stopped = false;
		const place = () => {
			const [x, y, w, h] = rig.frame;
			if (!host?.clientWidth || !host.clientHeight || !app.renderer) return;
			app.renderer.resize(host.clientWidth, host.clientHeight);
			const k = Math.min(host.clientWidth / w, host.clientHeight / h);
			root.scale.set(k);
			root.position.set((host.clientWidth - w * k) / 2 - x * k, host.clientHeight - h * k - y * k);
		};
		const watcher = new ResizeObserver(place);
		(async () => {
			try {
				await app.init({ backgroundAlpha: 0, antialias: true, resolution: Math.min(devicePixelRatio, 2), autoDensity: true, preference: 'webgl' });
				const data = await loadRig(rig.file);
				if (stopped || !data) return app.destroy(true);
				host.appendChild(app.canvas);
				const view = new SkeletonView(data, { autoUpdate: false });
				wholeFaces(view as never);
				root.addChild(view);
				app.stage.addChild(root);
				place();
				let at = 0;
				let step = -1;
				let length = 0;
				app.ticker.add((ticker) => {
					if (!on) return;
					const dt = Math.min(ticker.deltaMS, 100) / 1000;
					at += dt;
					if (at >= length - 0.02) {
						step = (step + 1) % clips.length;
						const name = rig.clips[clips[step]] ?? rig.clips.idle;
						length = data.findAnimation(name)!.duration;
						at = 0;
						view.state.setAnimation(0, name, false, 0.3);
					}
					view.update(dt);
					if (!drawn) requestAnimationFrame(() => (drawn = true));
				});
				watcher.observe(host);
			} catch (error) {
				console.warn('the rig could not start:', error);
			}
		})();
		return () => {
			stopped = true;
			watcher.disconnect();
			try { app.destroy(true, { children: true }); } catch { /* not started */ }
		};
	});
</script>

<div class="rig" bind:this={host} aria-hidden="true">{#if poster && !drawn}<img src={poster} alt="" draggable="false" />{/if}</div>

<style>
	.rig { position: absolute; inset: 0; }
	.rig :global(canvas) { display: block; }
	img { position: absolute; left: 0; bottom: 0; width: 100%; }
</style>
