<script lang="ts">
	// What the character throws at the board (game.character.throw): a snowball that leaves his hand and arcs to a
	// spot on the board, spinning and shrinking a little as it goes away from the camera. stateShell.throws holds
	// them; each is taken off when it lands (the board then plays the hit).
	import { stateShell, throwHits } from './stateShell.svelte';

	// a short trail of smaller, fainter snowballs follows each one along the same path, a few frames behind
	// (vfx/snowball-multi-hit); they only follow: the ball itself lands and plays the hit
	const TRAIL = [1, 2, 3];
	const fly = (node: HTMLElement, t: (typeof stateShell.throws)[number] & { lag?: number }) => {
		const steps = 14;
		const lift = Math.max(60, Math.abs(t.x1 - t.x0) * 0.35);
		const frames: Keyframe[] = Array.from({ length: steps + 1 }, (_, i) => {
			const k = i / steps;
			const x = t.x0 + (t.x1 - t.x0) * k;
			const y = t.y0 + (t.y1 - t.y0) * k - Math.sin(k * Math.PI) * lift;
			// it vanishes on the last step by itself (the compositor does it), so even a busy page never leaves it on the board
			return { transform: `translate(${x}px, ${y}px) translate(-50%, -50%) rotate(${k * 540}deg) scale(${1.15 - 0.35 * k})`, opacity: i === steps ? 0 : 1 };
		});
		// the moment it lands it is gone and the hit plays (no timer of its own that could run late and leave it
		// sitting on the board)
		const lag = t.lag ?? 0;
		const anim = node.animate(frames, { duration: t.ms, delay: lag * 34, easing: 'cubic-bezier(0.3, 0.1, 0.7, 1)', fill: 'both' });
		if (lag) return { destroy: () => anim.cancel() };
		anim.onfinish = () => {
			stateShell.throws = stateShell.throws.filter((other) => other.id !== t.id);
			const hit = throwHits.get(t.id);
			throwHits.delete(t.id);
			hit?.();
		};
		return { destroy: () => anim.cancel() };
	};
</script>

<div class="throws" aria-hidden="true">
	{#each stateShell.throws as t (t.id)}
		{#each TRAIL as lag (lag)}
			<i class="ball ghost" style:--lag={lag} use:fly={{ ...t, lag }}></i>
		{/each}
		<i class="ball" use:fly={t}></i>
	{/each}
</div>

<style>
	.throws {
		position: absolute;
		inset: 0;
		pointer-events: none;
		z-index: 6;
		overflow: hidden;
	}
	/* the trail: smaller and fainter the further behind (sized, not scaled, so its place on the path is the same;
	   faded with a filter, so the path's own fade-out still applies) */
	.ball.ghost {
		width: calc(6vh * (1 - var(--lag) * 0.18));
		height: calc(6vh * (1 - var(--lag) * 0.18));
		filter: opacity(calc(0.55 - var(--lag) * 0.13));
		box-shadow: none;
	}
	.ball {
		position: absolute;
		left: 0;
		top: 0;
		width: 6vh;
		height: 6vh;
		border-radius: 50%;
		background: radial-gradient(circle at 35% 30%, #ffffff, #e9f3fc 50%, #a7c4e0);
		box-shadow:
			inset -0.6vh -0.8vh 1vh rgba(70, 110, 160, 0.35),
			0 0.8vh 1.4vh rgba(10, 30, 60, 0.35);
	}
</style>
