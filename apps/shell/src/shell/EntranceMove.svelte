<script lang="ts">
	// The entrance after the title screen in a game whose character opens it with one of his named moves (game.entrance
	// 'move'; Wicker Husband burps): the board rises, he strolls in from his side already playing the move, its sound and
	// effect come on the clip's own beat, then the controls are up. Nothing here holds the first spin back. Shell moves
	// the parts with the `entering` class (data-entrance="move").
	import { onMount } from 'svelte';

	import { stateBet, stateUrlDerived } from 'state-shared';

	import { game } from '../game/gameConfig';
	import { stateShell, stateShellDerived, moveClock, type MoveClip } from './stateShell.svelte';
	import { audio } from './audio';

	const id = (game.entrance?.move ?? 'M5') as MoveClip;
	const hitAt = game.moves?.[id]?.windMs ?? 1200;

	onMount(() => {
		let gone = false;
		const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));
		const done = setTimeout(() => (stateShell.entering = false), 2100);
		const open = async () => {
			await wait(420);
			// his clip is fetched behind the title screen; a slow line gets a moment more, never a frozen start
			const start = performance.now();
			while (!gone && moveClock.ready?.(id) === false && performance.now() - start < 2500) await wait(40);
			// a spin already under way (a replay, a round picked up again) comes first
			if (gone || stateShell.move || stateShell.characterClip !== 'idle' || stateShell.scene === 'bonus') return;
			stateShellDerived.react(id);
			const began = performance.now();
			while (!gone && (stateShell.characterClip as string) === id && performance.now() - began < hitAt + 900) {
				const at = (moveClock.id === id ? moveClock.now?.() : undefined) ?? performance.now() - began;
				if (at >= hitAt - 20) {
					audio.fx(id);
					if (!stateShell.move) stateShell.flourish = { id, key: 1 };
					return;
				}
				await wait(16);
			}
		};
		// a replay or a round being picked up starts its reels at once: he only strolls in, and nothing covers them
		if (!stateUrlDerived.replay() && !stateBet.betToResume) void open();
		return () => {
			clearTimeout(done);
			if (stateShell.entering) gone = true;
		};
	});
</script>
