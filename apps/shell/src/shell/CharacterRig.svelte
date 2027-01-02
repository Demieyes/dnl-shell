<script lang="ts">
	// The character on a live LLM2D rig (game.character.rig): she is posed afresh for every frame the screen shows, so there is no film to
	// decode, no seam between clips (one runs into the next by her joints) and nothing to go soft. It tells the shell what the film player
	// does: where she is in a clip, when it is over, and when her move lands on the board.
	import { onMount } from 'svelte';
	import { Application, Container } from 'pixi.js';
	import { SkeletonView } from '../l2d/runtime/pixi/SkeletonView';
	import { loadRig } from '../game/rigs';
	import { game } from '../game/gameConfig';
	import { stateShell, stateShellDerived, clipClock, moveClock, characterFilm } from './stateShell.svelte';

	const { onfail, onready }: { onfail: () => void; onready?: () => void } = $props();
	const rig = game.character.rig!;
	const clipOf = (asked: string) => rig.clips[asked] ?? rig.clips.idle;
	let host: HTMLDivElement;
	let begin: ((asked: string) => void) | undefined;
	let now = 'idle';

	onMount(() => {
		const app = new Application();
		let stopped = false;
		let view: SkeletonView | undefined;
		let at = 0;
		let length = 1;
		let rush = 1;
		const root = new Container();
		const place = () => {
			const [x, y, w, h] = rig.frame;
			if (!host.clientWidth || !host.clientHeight || !app.renderer) return;
			app.renderer.resize(host.clientWidth, host.clientHeight);
			const k = Math.min(host.clientWidth / w, host.clientHeight / h);
			root.scale.set(k);
			root.position.set((host.clientWidth - w * k) / 2 - x * k, host.clientHeight - h * k - y * k);
		};
		const watcher = new ResizeObserver(place);
		(async () => {
			try {
				await app.init({ backgroundAlpha: 0, antialias: true, resolution: Math.min(devicePixelRatio, 2), autoDensity: true, preference: 'webgl', powerPreference: 'high-performance' });
				const data = await loadRig(rig.file);
				if (stopped || !data) { app.destroy(true); if (!data) onfail(); return; }
				host.appendChild(app.canvas);
				view = new SkeletonView(data, { autoUpdate: false });
				root.addChild(view);
				app.stage.addChild(root);
				place();
				begin = (asked) => {
					const name = clipOf(asked);
					now = asked;
					at = 0;
					rush = 1;
					length = data.findAnimation(name)!.duration;
					// (out of her calm rest a move starts at once; from one move to another she is given a little longer to get there)
					view!.state.setAnimation(0, name, asked === 'idle', asked === 'idle' ? 0.3 : 0.22);
					if (game.moves?.[asked]) moveClock.id = asked as never;
				};
				begin(stateShell.characterClip);
				characterFilm.on = true;
				characterFilm.name = () => now;
				characterFilm.away = () => (now === 'idle' ? 0 : Math.max(0, (length - at) * 1000));
				const hand = view.skeleton.findBone('hand_r');
				characterFilm.glass = () => {
					// (the rim, as it lies from the wrist in her picture)
					const [gx, gy] = [76, 142];
					const at = hand ? { x: hand.worldX + gx * hand.a + gy * hand.b, y: hand.worldY + gx * hand.c + gy * hand.d } : { x: 330, y: 1290 };
					const box = app.canvas.getBoundingClientRect();
					return { x: box.left + root.x + at.x * root.scale.x, y: box.top + root.y - at.y * root.scale.y };
				};
				moveClock.ready = () => true;
				moveClock.now = () => (game.moves?.[now] ? at * 1000 : undefined);
				clipClock.canHold = false;
				clipClock.now = () => at * 1000;
				let first = true;
				app.ticker.add((ticker) => {
					// (a card covers her: nothing is posed or drawn behind it)
					const covered = stateShell.overlay?.type === 'title' || stateShell.overlay?.type === 'summary';
					root.visible = !covered;
					if (covered && now === 'idle') return;
					const dt = Math.min(ticker.deltaMS, 100) / 1000;
					// (a big win is counting up: she celebrates for as long as it does)
					const banner = stateShell.overlay?.type === 'banner' ? stateShell.overlay : undefined;
					const party = banner && !banner.quick ? (['nice', 'amazing'].includes(banner.tier) ? 'win' : 'bigwin') : undefined;
					if (party && now === 'idle') begin!(party);
					const want = now === 'idle' ? 1 : stateShell.clipRush ? 1.6 : game.moves?.[now] ? (stateShell.hurry ? 1.6 : stateShell.turbo ? 1.18 : 1) : 1;
					rush += (want - rush) * 0.2;
					at += dt * rush;
					view!.update(dt * rush);
					if (now !== 'idle' && at >= length - 0.02) { if (stateShell.characterClip === 'idle') begin!('idle'); else stateShellDerived.clipEnded(); }
					if (first) { first = false; requestAnimationFrame(() => onready?.()); }
				});
				window.addEventListener('resize', place);
				watcher.observe(host);
			} catch (error) {
				console.warn('the rig could not start:', error);
				onfail();
			}
		})();
		return () => {
			stopped = true;
			watcher.disconnect();
			window.removeEventListener('resize', place);
			characterFilm.on = false;
			characterFilm.away = undefined;
			characterFilm.glass = undefined;
			try { app.destroy(true, { children: true }); } catch { /* not started */ }
		};
	});
	$effect(() => {
		const asked = stateShell.characterClip;
		if (asked !== now) begin?.(asked);
	});
</script>

<div class="rig" bind:this={host} aria-hidden="true"></div>

<style>
	.rig { position: absolute; inset: 0; }
	.rig :global(canvas) { display: block; }
</style>
