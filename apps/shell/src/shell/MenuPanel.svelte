<script lang="ts">
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';
	import { game } from '../game/gameConfig';
	import Panel from './Panel.svelte';

	const toggleSound = () => {
		stateShell.muted = !stateShell.muted;
		audio.setMuted(stateShell.muted);
	};
</script>

<Panel title="Menu" onclose={() => (stateShell.panel = null)}>
	<div class="rows">
		<button class="btn" onclick={() => (stateShell.panel = 'rules')}>Rules and paytable</button>
		<button class="btn quiet" aria-pressed={!stateShell.muted} onclick={toggleSound}>
			Sound: {stateShell.muted ? 'off' : 'on'}
		</button>
	</div>
	<p class="version">{game.title} · v{game.version}</p>
</Panel>

<style>
	.rows {
		display: grid;
		gap: calc(12 * var(--u));
	}

	.version {
		margin: calc(18 * var(--u)) 0 0;
		font-size: calc(16 * var(--u));
		color: var(--muted);
		text-align: center;
	}
</style>
