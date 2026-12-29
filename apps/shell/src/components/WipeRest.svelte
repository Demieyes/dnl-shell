<script lang="ts">
	// The reels rest while a scene change crosses the screen, so the phone's whole strength goes into the crossing: they are
	// drawn again only behind the full cover, where the scene changes, and from the end of it. (28 Dec 2026, "the transition lags")
	import { getContextApp } from 'pixi-svelte';
	import { WIPE_MS, stateShell } from '../shell/stateShell.svelte';

	const app = getContextApp();
	// a desktop has strength to spare, and reels that stop dead under the wave look like a stutter (Dylan, 28 Dec 2026)
	const weak = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches;
	$effect(() => {
		if (!weak) return;
		const ticker = app.stateApp.pixiApplication?.ticker;
		if (!stateShell.wipe || !ticker) return;
		ticker.stop();
		const timers = [setTimeout(() => ticker.start(), WIPE_MS * 0.47), setTimeout(() => ticker.stop(), WIPE_MS * 0.47 + 420)];
		return () => {
			timers.forEach(clearTimeout);
			ticker.start();
		};
	});
</script>
