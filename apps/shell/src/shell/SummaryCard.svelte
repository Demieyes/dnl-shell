<script lang="ts">
	// Step 5 of the bonus flow: total win, press to continue. The game waits
	// here; it does not return to the main game on its own.
	import { assetUrl } from '../game/assets';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney, bookAmountToMultiple, formatMultiple } from './format';
	import { audio } from './audio';

	type Props = { overlay: Extract<Overlay, { type: 'summary' }> };
	const props: Props = $props();

	const lettering = assetUrl('title.totalwin');

	let ready = $state(false);
	$effect(() => {
		const timeout = setTimeout(() => (ready = true), 600);
		return () => clearTimeout(timeout);
	});

	const proceed = () => {
		if (!ready) return;
		audio.play('sfx.confirm');
		stateShellDerived.dismissOverlay();
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && proceed()} />

<button class="scrim card" onclick={proceed} aria-label="Total win {formatMoney(bookAmountToMoney(props.overlay.amount))}: press to continue">
	<div class="inner">
		{#if lettering}
			<img class="lettering" src={lettering} alt="Total win" draggable="false" />
		{:else}
			<h2 class="display">Total win</h2>
		{/if}
		<strong class="amount display">{formatMoney(bookAmountToMoney(props.overlay.amount))}</strong>
		<span class="multiple">{formatMultiple(bookAmountToMultiple(props.overlay.amount))}</span>
		<span class="press" class:ready>Press to continue</span>
	</div>
</button>

<style>
	.card {
		width: 100%;
		height: 100%;
	}

	.inner {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: calc(10 * var(--u));
		animation: dnl-rise 320ms ease both;
	}

	h2 {
		margin: 0;
		font-size: calc(64 * var(--u));
	}

	.lettering {
		width: calc(620 * var(--u));
		max-width: 86vw;
		height: auto;
	}

	.amount {
		font-size: calc(128 * var(--u));
		line-height: 1.05;
		font-variant-numeric: tabular-nums;
	}

	.multiple {
		font-size: calc(30 * var(--u));
		font-weight: 700;
		letter-spacing: 0.14em;
		color: var(--muted);
	}

	.press {
		margin-top: calc(22 * var(--u));
		visibility: hidden;
	}

	.press.ready {
		visibility: visible;
	}
</style>
