<script lang="ts">
	// The character on a live LLM2D rig (game.character.rig): she is posed afresh for every frame the screen shows, so there is no film to
	// decode, no seam between clips (one runs into the next by her joints) and nothing to go soft. It tells the shell what the film player
	// does: where she is in a clip, when it is over, and when her move lands on the board.
	import { onMount } from 'svelte';
	import { Application, Container } from 'pixi.js';
	import { SkeletonView } from '../l2d/runtime/pixi/SkeletonView';
	import { loadRig, wholeFaces } from '../game/rigs';
	import { game } from '../game/gameConfig';
	import { stateShell, stateShellDerived, clipClock, moveClock } from './stateShell.svelte';

	const { onready }: { onready?: () => void } = $props();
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
		let around: [number, number] | undefined;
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
				if (stopped || !data) { app.destroy(true); return; }
				host.appendChild(app.canvas);
				view = new SkeletonView(data, { autoUpdate: false });
				wholeFaces(view as never);
				root.addChild(view);
				app.stage.addChild(root);
				place();
				begin = (asked) => {
					const name = clipOf(asked);
					// (a look-up that turns into the tease is one clip, played on)
					if (now !== 'idle' && asked !== 'idle' && clipOf(now) === name && at < length * 0.5) return void (now = asked);
					now = asked;
					at = 0;
					rush = 1;
					length = data.findAnimation(name)!.duration;
					around = rig.hold?.[name];
					// (out of her calm rest a move starts at once; from one move to another she is given a little longer to get there)
					view!.state.setAnimation(0, name, asked === 'idle', asked === 'idle' ? 0.3 : 0.22);
					if (game.moves?.[asked]) moveClock.id = asked as never;
				};
				begin(stateShell.characterClip);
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
					const party = banner ? (['nice', 'amazing'].includes(banner.tier) ? 'win' : 'bigwin') : undefined;
					if (party && now === 'idle') begin!(party);
					const want = now === 'idle' ? 1 : stateShell.clipRush ? 1.8 : game.moves?.[now] ? (stateShell.hurry ? 1.6 : stateShell.turbo ? 1.18 : 1) : 1;
					rush += (want - rush) * 0.2;
					at += dt * rush;
					// (he leans in for as long as the board keeps him waiting: two moments of the clip that match)
					if (around && now === 'tease' && stateShell.characterClip === 'tease' && at >= around[1]) {
						const entry = view!.state.tracks[0];
						const back = around[1] - around[0];
						at -= back;
						if (entry) { entry.trackTime -= back; entry.lastTime = Math.min(entry.lastTime, entry.trackTime); }
					}
					view!.update(dt * rush);
					if (now !== 'idle' && at >= length - 0.02) { if (stateShell.characterClip === 'idle') begin!('idle'); else stateShellDerived.clipEnded(); }
					if (first) { first = false; requestAnimationFrame(() => onready?.()); }
				});
				window.addEventListener('resize', place);
				watcher.observe(host);
			} catch (error) {
				console.warn('the rig could not start:', error);
			}
		})();
		return () => {
			stopped = true;
			watcher.disconnect();
			window.removeEventListener('resize', place);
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
