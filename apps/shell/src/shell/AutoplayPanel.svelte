<script lang="ts">
	import { stateBet } from 'state-shared';

	import { getContext } from '../game/context';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';
	import Panel from './Panel.svelte';

	const context = getContext();
	const counts = [10, 25, 50, 100, 250, 500];

	const start = (count: number) => {
		audio.play('sfx.confirm');
		stateBet.autoSpinsLossLimitAmount = Infinity;
		stateBet.autoSpinsSingleWinLimitAmount = Infinity;
		stateBet.autoSpinsCounter = count;
		stateShell.panel = null;
		context.eventEmitter.broadcast({ type: 'autoBet' });
	};
</script>

<Panel title="Autoplay" onclose={() => (stateShell.panel = null)}>
	<p>Number of spins. Autoplay stops when a bonus lands, or when you press spin.</p>
	<div class="counts">
		{#each counts as count}
			<button class="btn quiet" onclick={() => start(count)}>{count}</button>
		{/each}
	</div>
</Panel>

<style>
	p {
		margin: 0 0 calc(16 * var(--u));
		font-size: calc(21 * var(--u));
		color: var(--muted);
	}

	.counts {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: calc(12 * var(--u));
	}
</style>
