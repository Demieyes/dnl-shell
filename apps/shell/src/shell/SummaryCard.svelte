<script lang="ts">
	// Step 5 of the bonus flow: total win, press to continue. The game waits
	// here; it does not return to the main game on its own.
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney } from './format';
	import Backdrop from './Backdrop.svelte';
	import Squeegee from './Squeegee.svelte';
	import PaintedNumber from './PaintedNumber.svelte';
	import { audio } from './audio';
	import WashShow from './WashShow.svelte';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	type Props = { overlay: Extract<Overlay, { type: 'summary' }> };
	const props: Props = $props();

	const amount = $derived(formatMoney(bookAmountToMoney(props.overlay.amount)));
	// (a long amount in a wide face ran off a phone's sides: Captain Squawk, Dec 2026)

	let ready = $state(false);
	$effect(() => {
		audio.fx('bonusEnd'); // a closing phrase of its own, if the game has one
		const timeout = setTimeout(() => (ready = true), 600);
		return () => clearTimeout(timeout);
	});

	const proceed = () => {
		if (!ready) return;
		ready = false;
		audio.play('sfx.confirm');
		stateShellDerived.dismissOverlay();
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && proceed()} />

<Squeegee>
<button class="card" class:still={Boolean(game.foam || game.slash)} class:cast={Boolean(game.cardScene)} class:leftcast={game.cardScene?.left} class:road={Boolean(game.road)} onclick={proceed} aria-label="Total win {formatMoney(bookAmountToMoney(props.overlay.amount))}: press to continue">
	<Backdrop figure="end" bonus />
	{#if game.washShow}<WashShow tier="amazing" done={false} />{/if}
	<div class="inner">
		{#if game.washShow || game.slash || game.noGlow}<img class="painted" src={assetUrl('title.totalwin')} alt="Total win" draggable="false" />{:else if game.digits}<h2>Total win</h2>{:else}<h2 class="own"><PaintedNumber text="TOTAL WIN" height="calc(21 * var(--c))" /></h2>{/if}
		<strong class="amount"><PaintedNumber text={amount} height="calc({game.washShow ? Math.min(38, 170 / amount.length) : game.digits ? 23 : Math.min(34, 184 / amount.length)} * var(--c))" /></strong>
	</div>
	<span class="tap" class:ready>Press to continue</span>
</button>
</Squeegee>

<style>
	/* game.cardScene: she stands on the right (below, on a phone), and the win is as big as it deserves */
	.cast .inner { --c: calc(min(84vw, 74vh, 860px) / 100); }
	@media (orientation: landscape) { .cast .inner, .cast .tap { translate: -11vw 0; } }
	@media (orientation: portrait) { .cast .inner { margin-top: -26vh; } .cast .tap { left: 5vw; right: auto; width: 38vw; bottom: 7vh; line-height: 1.3; z-index: 2; } }
	@media (orientation: landscape) { .road .inner, .road .tap { translate: -24vw 0; } .road .inner { --c: calc(min(44vw, 70vh, 640px) / 100); } }
	@media (orientation: portrait) { .card.road .tap { left: 0; right: 0; width: auto; } }
	@media (orientation: portrait) { .cast.leftcast .inner { margin-top: -34vh; } }
	/* game.cardScene.left: she stands on the left (below the words, on a phone, with the line to press under her) */
	@media (orientation: landscape) { .cast.leftcast .inner, .cast.leftcast .tap { translate: 13vw 0; } }
	@media (orientation: portrait) { .cast.leftcast .tap { left: 0; right: 0; width: auto; bottom: 3.5vh; } }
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

	.painted { width: calc(112 * var(--c)); max-width: 88vw; height: auto; }
	:global(.noglow) .painted { margin: calc(-8 * var(--c)) 0; }
	h2 {
		margin: 0;
		font: 400 calc(12 * var(--c)) / 1 var(--words, 'Titan One'), sans-serif;
		text-transform: uppercase;
		-webkit-text-stroke: calc(1.4 * var(--c)) #241a36;
		paint-order: stroke fill;
	}

	.amount {
		margin-top: calc(3 * var(--c));
		font: 400 calc(18 * var(--c)) / 1.05 var(--words, 'Titan One'), sans-serif;
		color: #ffb81f;
	}

	.tap {
		position: absolute;
		left: 0;
		right: 0;
		bottom: 9vh;
		font: 400 max(calc(4.6 * var(--c)), 13px) / 1 var(--words, 'Titan One'), sans-serif;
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
	.still { animation: none; } /* (the squeegee brings it in: no fade) */
</style>
