<script lang="ts">
	// The entrance of a game that opens by its doors being cut (game.entrance 'cut', with game.wipe.doors): the title screen shuts behind two
	// painted doors, he cuts them from inside, and the game stands there. The doors and his swing are the wipe's own (DoorCut.svelte); this
	// only ends the entrance. Shell brings the logo and the controls in (data-entrance="cut").
	import { onMount } from 'svelte';
	import { stateShell } from './stateShell.svelte';
	onMount(() => {
		const timer = setTimeout(() => (stateShell.entering = false), 2100);
		return () => clearTimeout(timer);
	});
</script>
