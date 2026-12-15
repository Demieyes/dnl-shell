<script lang="ts">
	// The Pixi canvas: reel frame and reels only. Background, character, logo,
	// control bar and every card are HTML, layered around it by Shell.svelte.
	import { onMount } from 'svelte';
	import { App } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { gameActor } from '../game/actor';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import { game } from '../game/gameConfig';
	import { preloadLiveSymbols } from '../game/liveSymbols';

	const context = getContext();

	onMount(() => {
		preloadLiveSymbols();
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

	context.eventEmitter.subscribeOnMount({
		bet: () => gameActor.send({ type: 'BET' }),
		autoBet: () => gameActor.send({ type: 'AUTO_BET' }),
		resumeBet: () => gameActor.send({ type: 'RESUME_BET' }),
	});
</script>

<App>
	{#if context.stateApp.loaded}
		<MainContainer>
			<BoardFrame part={game.frameOnTop ? 'back' : 'all'} />
		</MainContainer>
		<MainContainer>
			{#if game.board?.kind === 'tumble'}<TumbleBoard />{:else}<Board />{/if}
		</MainContainer>
	{/if}
</App>
