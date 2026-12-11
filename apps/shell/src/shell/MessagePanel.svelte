<script lang="ts">
	// Messages raised by the SDK's bet flow: RGS errors and autoplay stops.
	import { stateModal } from 'state-shared';

	import Panel from './Panel.svelte';

	const AUTOPLAY_MESSAGES: Record<string, string> = {
		insufficientFunds: 'Autoplay stopped: the balance is too low for the next spin.',
		lossLimitReached: 'Autoplay stopped: the loss limit was reached.',
		singleWinLimitReached: 'Autoplay stopped: the single win limit was reached.',
	};

	const modal = $derived(stateModal.modal as null | { name: string; message?: string; error?: any });
	const text = $derived.by(() => {
		if (!modal) return '';
		if (modal.name === 'autoSpinMessage') return AUTOPLAY_MESSAGES[modal.message ?? ''] ?? 'Autoplay stopped.';
		const error = modal.error?.error ?? modal.error;
		return error?.message || error?.statusCode || 'The game server could not be reached. Please try again.';
	});
</script>

{#if modal && (modal.name === 'error' || modal.name === 'autoSpinMessage')}
	<Panel title={modal.name === 'error' ? 'Something went wrong' : 'Autoplay'} onclose={() => (stateModal.modal = null)}>
		<p>{text}</p>
		<div class="actions">
			<button class="btn" onclick={() => (stateModal.modal = null)}>OK</button>
		</div>
	</Panel>
{/if}

<style>
	p {
		margin: 0;
		font-size: calc(23 * var(--u));
		line-height: 1.35;
	}

	.actions {
		display: flex;
		justify-content: flex-end;
		margin-top: calc(18 * var(--u));
	}
</style>
