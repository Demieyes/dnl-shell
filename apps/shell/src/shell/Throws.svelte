<script lang="ts">
	// What the character throws at the board (game.character.throw): a snowball that leaves his hand and arcs to a
	// spot on the board, spinning and shrinking a little as it goes away from the camera. stateShell.throws holds
	// them; each is taken off when it lands (the board then plays the hit).
	import { stateShell } from './stateShell.svelte';

	const fly = (node: HTMLElement, t: (typeof stateShell.throws)[number]) => {
		const steps = 14;
		const lift = Math.max(60, Math.abs(t.x1 - t.x0) * 0.35);
		const frames: Keyframe[] = Array.from({ length: steps + 1 }, (_, i) => {
			const k = i / steps;
			const x = t.x0 + (t.x1 - t.x0) * k;
			const y = t.y0 + (t.y1 - t.y0) * k - Math.sin(k * Math.PI) * lift;
			return { transform: `translate(${x}px, ${y}px) translate(-50%, -50%) rotate(${k * 540}deg) scale(${1.15 - 0.35 * k})` };
		});
		const anim = node.animate(frames, { duration: t.ms, easing: 'cubic-bezier(0.3, 0.1, 0.7, 1)', fill: 'forwards' });
		anim.onfinish = () => (stateShell.throws = stateShell.throws.filter((other) => other.id !== t.id));
		return { destroy: () => anim.cancel() };
	};
</script>

<div class="throws" aria-hidden="true">
	{#each stateShell.throws as t (t.id)}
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
