<script lang="ts">
	// The Pixi canvas: reel frame and reels only. Background, character, logo,
	// control bar and every card are HTML, layered around it by Shell.svelte.
	import { onMount } from 'svelte';
	import type { TextureSource } from 'pixi.js';
	import { App } from 'pixi-svelte';
	import WipeRest from './WipeRest.svelte';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { gameActor } from '../game/actor';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import { game, features, staysOn } from '../game/gameConfig';
	import { stateBet, stateUrlDerived } from 'state-shared';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
	import { preloadLiveSymbols } from '../game/liveSymbols';
	import { preloadRigs } from '../game/rigs';

	const context = getContext();

	// A symbol's picture is several times bigger than its cell on a phone or a small window: with smaller copies of itself
	// (mipmaps) its edges stay smooth instead of shimmering. `unload` has the graphics card take it again, copies and all.
	$effect(() => {
		for (const [id, asset] of Object.entries(context.stateApp.loadedAssets ?? {})) {
			const source = id.startsWith('symbol.') ? (asset as { source?: TextureSource } | undefined)?.source : undefined;
			if (!source || source.autoGenerateMipmaps) continue;
			source.autoGenerateMipmaps = true;
			source.unload();
		}
	});

	onMount(() => {
		preloadLiveSymbols(() => context.stateApp.pixiApplication?.renderer);
		void preloadRigs();
		const { unsubscribe } = gameActor.subscribe((snapshot) => {
			context.stateXstate.value = snapshot.value;
		});
		gameActor.start();
		gameActor.send({ type: 'RENDERED' });

		return () => {
			unsubscribe();
			gameActor.stop();
		};
	});

	// What is sent to Engine is what the bar shows. A round picked up after a reload brings its own mode back with it
	// (Authenticate.svelte), and after a bought bonus the next plain $1.00 spin was charged as another $100.00 bonus
	// (seen on Engine, God of Dice, 31 Dec 2026).
	const asShown = () => stateShellDerived.arm(stateShell.armedMode);
	// A special spin or an enhancer stays on until the player switches it off (Dylan, 31 Dec 2026), also when he left in the middle
	// of one and comes back: it is on again and the bar shows its price. A bought bonus is one buy, one round.
	const stillOn = () => {
		const round = stateBet.betToResume as { active?: boolean; mode?: string } | null;
		if (stateUrlDerived.replay() || !round?.active) return;
		const feature = features.find((each) => each.mode === round.mode?.toLowerCase());
		if (feature && staysOn(feature)) stateShellDerived.arm(feature.mode);
	};
	context.eventEmitter.subscribeOnMount({
		bet: () => (asShown(), gameActor.send({ type: 'BET' })),
		autoBet: () => (asShown(), gameActor.send({ type: 'AUTO_BET' })),
		resumeBet: () => (stillOn(), gameActor.send({ type: 'RESUME_BET' })),
	});
</script>

<App>
	<WipeRest />
	{#if context.stateApp.loaded}
		<MainContainer>
			<BoardFrame part={game.frameOnTop ? 'back' : 'all'} />
		</MainContainer>
		<MainContainer>
			{#if game.board?.kind === 'tumble'}<TumbleBoard />{:else}<Board />{/if}
		</MainContainer>
	{/if}
</App>
