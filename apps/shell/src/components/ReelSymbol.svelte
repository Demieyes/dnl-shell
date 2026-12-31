<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import Symbol from './Symbol.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import type { ReelSymbol } from '../game/stateGame.svelte';
	import { game } from '../game/gameConfig';
	import { stateGame } from '../game/stateGame.svelte';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { reelIndex: number; reelSymbol: ReelSymbol };

	const props: Props = $props();
	const boardContext = getContextBoard();

	const winning = $derived(props.reelSymbol.symbolState === 'win');
	const y = $derived(props.reelSymbol.symbolY());
	const moving = $derived(stateGame.board[props.reelIndex]?.reelState.motion !== 'stopped' || Math.abs((y / SYMBOL_SIZE) % 1) !== 0.5);
	// Drawn as long as any of it is inside the window (y is its middle; the board's mask cuts the rest). It used to go by its
	// middle, so symbols popped in and out half-way at the top and bottom of every spin (Dylan, Dec 2026). At rest the
	// hidden rows above and below stay hidden: a tall symbol's tip never peeks in.
	const reach = $derived(moving ? SYMBOL_SIZE * 0.62 : 0);
	const inFrame = $derived(y >= -reach && y <= SYMBOL_SIZE * BOARD_DIMENSIONS.y + reach);
	// The top (unmasked) board shows only winning symbols; the masked board shows the rest.
	// A cell is hidden only while a flying bat (or zombie, hammer) stands in for it. Once none is up, it shows again:
	// skipping a bonus mid-flight left those cells empty on the board after it (Dylan, Vampire Husband, Dec 2026).
	const hidden = $derived(Boolean(props.reelSymbol.rawSymbol.hidden) && (stateGame.flyingBats?.length ?? 0) > 0);
	const show = $derived(boardContext.animate === winning && inFrame && !hidden);

	// Every symbol gives as its reel lands: a squash as the reel hits its stop, a stretch as it bounces back, then still.
	// The reel itself already ran on and bounced back, but the pictures on it stayed rigid tiles (Dylan, 29 Dec 2026:
	// "symbols feel stiff"). The lower rows give a touch more, as the weight of the reel comes down on them.
	// game.polish.landSquash: false turns it off.
	const motion = $derived(stateGame.board[props.reelIndex]?.reelState.motion);
	const give = new Tween(0, { duration: 0 });
	let was: string | undefined;
	$effect(() => {
		const now = motion;
		if (now === 'bouncing' && was === 'spinning' && game.polish?.landSquash !== false) give.set(0, { duration: 0 }).then(() => give.set(1, { duration: 480 * Math.max(0.55, stateShellDerived.pace()) }));
		was = now;
	});
	const squash = $derived.by(() => {
		const k = give.current;
		if (k <= 0 || k >= 1) return 0;
		const row = Math.min(1, Math.max(0, y / (SYMBOL_SIZE * BOARD_DIMENSIONS.y)));
		return Math.sin(k * Math.PI * 3) * (1 - k) ** 1.6 * (0.8 + 0.4 * row);
	});
	const size = game.symbolScale ?? 1;

</script>

{#if show}
	<!-- game.symbolScale: every symbol a little smaller than its cell, so the frame's corners never cover one -->
	<Container visible={!stateGame.washed.includes(props.reelIndex)} x={getSymbolX(props.reelIndex)} y={y + SYMBOL_SIZE * 0.065 * squash} scale={{ x: size * (1 + 0.12 * squash), y: size * (1 - 0.13 * squash) }} zIndex={game.grabbers?.includes(props.reelSymbol.rawSymbol.name) ? 5 : 0}>
		<Symbol
			state={props.reelSymbol.symbolState}
			rawSymbol={props.reelSymbol.rawSymbol}
			place={props.reelIndex * 1.6 + Math.floor(y / SYMBOL_SIZE)}
			oncomplete={() => {
				if (props.reelSymbol.symbolState === 'win') props.reelSymbol.oncomplete();
				if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
			}}
		/>
	</Container>
{/if}
