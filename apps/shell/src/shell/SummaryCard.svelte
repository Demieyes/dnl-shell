<script lang="ts">
	// Step 5 of the bonus flow: total win, press to continue. The game waits
	// here; it does not return to the main game on its own.
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney } from './format';
	import Backdrop from './Backdrop.svelte';
	import PaintedNumber from './PaintedNumber.svelte';
	import { audio } from './audio';
	import { game } from '../game/gameConfig';

	type Props = { overlay: Extract<Overlay, { type: 'summary' }> };
	const props: Props = $props();

	const amount = $derived(formatMoney(bookAmountToMoney(props.overlay.amount)));
	// (a long amount in a wide face ran off a phone's sides: Captain Squawk, Dec 2026)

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

<button class="card" class:cast={Boolean(game.cardScene)} class:road={Boolean(game.road)} onclick={proceed} aria-label="Total win {formatMoney(bookAmountToMoney(props.overlay.amount))}: press to continue">
	<Backdrop figure="end" bonus />
	<div class="inner">
		{#if game.digits}<h2>Total win</h2>{:else}<h2 class="own"><PaintedNumber text="TOTAL WIN" height="calc(21 * var(--c))" /></h2>{/if}
		<strong class="amount"><PaintedNumber text={amount} height="calc({game.digits ? 23 : Math.min(34, 184 / amount.length)} * var(--c))" /></strong>
	</div>
	<span class="tap" class:ready>Press to continue</span>
</button>

<style>
	/* game.cardScene: she stands on the right (below, on a phone), and the win is as big as it deserves */
	.cast .inner { --c: calc(min(84vw, 74vh, 860px) / 100); }
	@media (orientation: landscape) { .cast .inner, .cast .tap { translate: -11vw 0; } }
	@media (orientation: portrait) { .cast .inner { margin-top: -26vh; } .cast .tap { left: 5vw; right: auto; width: 38vw; bottom: 7vh; line-height: 1.3; z-index: 2; } }
	@media (orientation: landscape) { .road .inner, .road .tap { translate: -24vw 0; } .road .inner { --c: calc(min(44vw, 70vh, 640px) / 100); } }
	@media (orientation: portrait) { .card.road .tap { left: 0; right: 0; width: auto; } }
	.card {
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		padding: 0;
		border: 0;
		background: none;
		color: #fff;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
		z-index: 30;
		animation: fade 420ms ease both;
		--c: calc(min(64vw, 46vh, 520px) / 100);
	}

	.inner {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
		margin-top: -6vh;
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	h2 {
		margin: 0;
		font: 400 calc(12 * var(--c)) / 1 'Titan One', sans-serif;
		text-transform: uppercase;
		-webkit-text-stroke: calc(1.4 * var(--c)) #241a36;
		paint-order: stroke fill;
	}

	.amount {
		margin-top: calc(3 * var(--c));
		font: 400 calc(18 * var(--c)) / 1.05 'Titan One', sans-serif;
		color: #ffb81f;
	}

	.tap {
		position: absolute;
		left: 0;
		right: 0;
		bottom: 9vh;
		font: 400 max(calc(4.6 * var(--c)), 13px) / 1 'Titan One', sans-serif;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		text-align: center;
		visibility: hidden;
		animation: pulse 1.6s ease-in-out infinite;
	}

	.tap.ready {
		visibility: visible;
	}

	@keyframes fade {
		from { opacity: 0; }
	}
	@keyframes pop {
		from { transform: scale(0.6); opacity: 0; }
	}
	@keyframes pulse {
		0%, 100% { opacity: 0.35; }
		50% { opacity: 1; }
	}
</style>
