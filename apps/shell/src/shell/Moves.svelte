<script lang="ts">
	// A character's named moves (game.moves, first used by Wicker Husband): the name card pops up beside the board, the
	// screen takes the move's colour, and its effect is drawn over the board on the GPU (moveFx.ts, no art files). The
	// timing is in bookEventHandlerMap.move. The camera never moves for one (Dylan, Dec 2026: no zoom on these spins).
	import { onMount } from 'svelte';
	import { game, numReels, numRows } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { MOVE_HIT, moveStep, moveFx } from './moveFx';
	import { moveEffects } from '../game/gameConfig';

	type Rect = { left: number; top: number; width: number; height: number };
	const { rect, portrait = false }: { rect: Rect; portrait?: boolean } = $props();

	const move = $derived(stateShell.move);
	const look = $derived(move ? game.moves?.[move.id] : undefined);
	const lines = $derived(look?.name.split(' ') ?? []);

	let layer = $state<HTMLDivElement>();
	const fx = moveFx(moveEffects); // built behind the title screen, so a first move never waits for it
	let frame = 0;
	let began = 0;

	const size = $derived(rect.width / numReels);
	const at = (cell: { reel: number; row: number }) => ({ x: rect.left + (cell.reel + 0.5) * size, y: rect.top + (cell.row - 0.5) * (rect.height / numRows) });
	// where it comes from: his cup hand beside the board, or under it on a phone held upright
	const hand = (id = move?.id ?? '') => {
		const look = game.moves?.[id];
		// his own clip for the move: the point on it the move comes from (offsets ignore the camera's push)
		const him = layer?.closest('.stage')?.querySelector<HTMLElement>('.character');
		if (look?.source && him && him.offsetWidth) {
			const [cw, ch] = game.character?.canvas ?? [900, 1600];
			const zoom = game.character?.clipZoom?.[id] ?? 1;
			const tall = ((him.offsetWidth * ch) / cw) * zoom;
			return { x: him.offsetLeft + him.offsetWidth * (0.5 + (look.source[0] - 0.5) * zoom), y: him.offsetTop + him.offsetHeight - tall * (1 - look.source[1]) };
		}
		const left = game.character?.side === 'left';
		if (portrait) return { x: rect.left + rect.width * (left ? 0.3 : 0.7), y: rect.top + rect.height + size * 1.3 };
		return { x: left ? rect.left - rect.width * 0.22 : rect.left + rect.width * 1.22, y: rect.top + rect.height * 0.48 };
	};
	const run = (now: number) => {
		frame = fx.draw((now - began) / 1000, w, h) ? requestAnimationFrame(run) : 0;
	};

	$effect(() => {
		if (move?.phase === 'wind') fx.watch();
	});
	let played = 0;
	$effect(() => {
		if (!move || move.phase !== 'hit' || move.key === played || !look || !layer) return;
		played = move.key;
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		fx.resize(w, h, window.devicePixelRatio);
		const pace = game.character?.handOver ? (stateShell.turbo ? 0.85 : 1) : Math.max(0.35, stateShellDerived.pace()); // as bookEventHandlerMap.move
		fx.start({
			effect: look.effect,
			color: look.color,
			board: { left: rect.left, top: rect.top, width: rect.width, height: rect.height },
			cell: size,
			grid: [numReels, numRows],
			hand: hand(),
			from: at(move.from),
			cells: move.cells.map((cell, i) => ({ ...at(cell), at: ((MOVE_HIT.lead + i * moveStep(move.cells.length)) * pace) / 1000 })),
		});
		began = performance.now();
		cancelAnimationFrame(frame);
		frame = requestAnimationFrame(run);
	});
	// a move cut short by a tap: its effect goes straight to its last, fading moments and never plays on into the next spin
	$effect(() => {
		if (move || !frame) return;
		const now = performance.now();
		if (now - began < 1700) began = now - 1750;
	});
	// he opens the game with a move (EntranceMove.svelte): its effect alone, with nothing on the board to change
	$effect(() => {
		const opening = stateShell.flourish;
		const own = opening && game.moves?.[opening.id];
		if (!opening || !own || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		fx.resize(w, h, window.devicePixelRatio);
		const middle = { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
		fx.start({ effect: own.effect, color: own.color, board: { left: rect.left, top: rect.top, width: rect.width, height: rect.height }, cell: size, grid: [numReels, numRows], hand: hand(opening.id), from: middle, cells: [] });
		began = performance.now();
		cancelAnimationFrame(frame);
		frame = requestAnimationFrame(run);
	});
	let w = $state(0);
	let h = $state(0);
	onMount(() => {
		layer?.append(fx.light, fx.front);
		fx.resize(w || innerWidth, h || innerHeight, window.devicePixelRatio);
		return () => {
		cancelAnimationFrame(frame);
		};
	});
	const icon = $derived(move ? fileUrl(`symbols/${move.id}.png`) : undefined);
</script>

<div class="moves" bind:clientWidth={w} bind:clientHeight={h} style:--c={look?.color ?? '#fff'} aria-hidden="true">
	{#if move}
		<div class="tint" class:hit={move.phase === 'hit'}></div>
		<div class="edge" class:hit={move.phase === 'hit'} style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px"></div>
	{/if}
	<div class="fx" bind:this={layer}></div>
	{#if move && look}
		{#key move.key}
			<div class="card" class:portrait style:--s="{portrait ? size * 0.44 : Math.min(size * 0.62, rect.left / 5.4)}px" style:left="{portrait ? rect.left + rect.width * (game.character?.side === 'left' ? 0.67 : 0.33) : game.character?.side === 'left' ? (w + rect.left + rect.width) / 2 : rect.left / 2}px" style:top="{portrait ? rect.top + rect.height * (stateShell.scene === 'bonus' ? 1.31 : 1.2) : rect.top + rect.height * 0.43}px">
				{#if icon && !portrait}<img src={icon} alt="" />{/if}
				{#each lines as line}<b>{line}</b>{/each}
				{#if (move.power ?? 1) > 1}<em>Power {move.power}</em>{/if}
			</div>
		{/key}
	{/if}
</div>

<style>
	.moves { position: absolute; inset: 0; pointer-events: none; z-index: 6; }
	.fx { position: absolute; inset: 0; }
	.fx :global(canvas) { position: absolute; inset: 0; width: 100%; height: 100%; }
	.tint { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, transparent 25%, color-mix(in srgb, var(--c) 32%, #05030a) 120%); opacity: 0.55; animation: in 260ms ease-out both; }
	/* from the hit on, moveFx darkens and colours the scene itself */
	.tint.hit { opacity: 0; transition: opacity 160ms linear; animation: none; }
	.edge { position: absolute; border-radius: 10px; box-shadow: 0 0 0 3px var(--c), 0 0 34px 6px var(--c), inset 0 0 40px color-mix(in srgb, var(--c) 45%, transparent); animation: in 260ms ease-out both; }
	.edge.hit { animation: pulse 520ms ease-in-out infinite alternate; }
	.card { position: absolute; display: grid; justify-items: center; font-family: 'Titan One', sans-serif; font-size: var(--s); line-height: 0.86; text-transform: uppercase; animation: slam 520ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	.card img { width: calc(var(--s) * 2.3); height: auto; margin-bottom: calc(var(--s) * -0.1); filter: drop-shadow(0 0 14px var(--c)); }
	.card b { font-weight: 400; color: #fff; -webkit-text-stroke: calc(var(--s) * 0.16) #1c0d05; paint-order: stroke fill; text-shadow: 0 calc(var(--s) * 0.09) 0 #1c0d05, 0 0 calc(var(--s) * 0.5) var(--c); }
	.card b + b { color: var(--c); font-size: 1.12em; }
	.card em { margin-top: calc(var(--s) * 0.16); padding: 0.18em 0.6em 0.14em; border-radius: 999px; background: #1c0d05; color: #fff3cf; font-style: normal; font-size: 0.42em; line-height: 1; }
	.card.portrait em { align-self: center; margin: 0; }
	.card.portrait { display: flex; gap: 0.3em; white-space: nowrap; }
	@keyframes in { from { opacity: 0; } }
	@keyframes pulse { from { opacity: 0.6; } to { opacity: 1; } }
	@keyframes slam { 0% { transform: translate(-50%, -50%) scale(2.6) rotate(-14deg); opacity: 0; } 100% { transform: translate(-50%, -50%) scale(1) rotate(-5deg); opacity: 1; } }
</style>
