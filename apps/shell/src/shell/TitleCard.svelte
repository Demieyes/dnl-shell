<script lang="ts">
	// Step 2 of the bonus flow: mode name, the trigger symbols, the number of
	// spins, press to continue. A won bonus waits here; it never starts itself.
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { overlay: Extract<Overlay, { type: 'title' }> };
	const props: Props = $props();

	const lettering = $derived(
		props.overlay.featureSlot ? assetUrl(`title.feature.${props.overlay.featureSlot}`) : undefined,
	);
	const symbol = assetUrl(`symbol.${game.bonus.triggerSymbol}`);

	// A short guard so the press that landed the bonus cannot also dismiss the card.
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

<button class="scrim card" onclick={proceed} aria-label="{props.overlay.name}: press to continue">
	<div class="inner">
		{#if lettering}
			<img class="lettering" src={lettering} alt={props.overlay.name} draggable="false" />
		{:else}
			<h2 class="display">{props.overlay.name}</h2>
		{/if}

		{#if symbol && !props.overlay.retrigger}
			<div class="symbols">
				{#each Array(game.bonus.triggerCount) as _}
					<img src={symbol} alt="" draggable="false" />
				{/each}
			</div>
		{/if}

		<p class="spins">
			<strong class="display">{props.overlay.retrigger ? '+' : ''}{props.overlay.spins}</strong>
			<span>{props.overlay.retrigger ? 'more free spins' : 'free spins'}</span>
		</p>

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
		gap: calc(18 * var(--u));
		animation: dnl-rise 320ms ease both;
	}

	h2 {
		margin: 0;
		font-size: calc(92 * var(--u));
		line-height: 1;
	}

	.lettering {
		width: calc(760 * var(--u));
		max-width: 90vw;
		height: auto;
	}

	.symbols {
		display: flex;
		gap: calc(10 * var(--u));
	}

	.symbols img {
		width: calc(130 * var(--u));
		height: calc(130 * var(--u));
	}

	.spins {
		display: flex;
		align-items: baseline;
		gap: calc(16 * var(--u));
		margin: 0;
		font-size: calc(34 * var(--u));
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
	}

	.spins strong {
		font-size: calc(110 * var(--u));
		line-height: 1;
	}

	.press {
		margin-top: calc(10 * var(--u));
		visibility: hidden;
	}

	.press.ready {
		visibility: visible;
	}
</style>
