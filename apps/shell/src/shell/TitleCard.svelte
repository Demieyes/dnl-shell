<script lang="ts">
	// Step 2 of the bonus flow: the start card. The bonus's picture in a gold frame, its
	// title lettering across the bottom of the picture, a line saying what is coming, and
	// "tap to start". A won bonus waits here; it never starts itself.
	import { assetUrl } from '../game/assets';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { audio } from './audio';

	type Props = { overlay: Extract<Overlay, { type: 'title' }> };
	const props: Props = $props();

	const slot = $derived(props.overlay.featureSlot);
	const picture = $derived(slot ? assetUrl(`card.feature.${slot}`) : undefined);
	const lettering = $derived(slot ? assetUrl(`title.feature.${slot}`) : undefined);
	const line = $derived(
		props.overlay.retrigger
			? `+${props.overlay.spins} more free spins`
			: (props.overlay.line ?? `${props.overlay.spins} free spins`),
	);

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

<button class="start" onclick={proceed} aria-label="{props.overlay.name}: {line}. Tap to start">
	<div class="box">
		{#if picture && !props.overlay.retrigger}
			<div class="picture"><img src={picture} alt="" draggable="false" /></div>
		{/if}
		{#if lettering}
			<img class="lettering" class:over={picture && !props.overlay.retrigger} src={lettering} alt={props.overlay.name} draggable="false" />
		{:else}
			<h2 class="name" class:over={picture && !props.overlay.retrigger}>{props.overlay.name}</h2>
		{/if}
		<p class="line"><span class="spins">{props.overlay.spins}</span>{line}</p>
		<span class="tap" class:ready>{props.overlay.retrigger ? 'Tap to continue' : 'Tap to start'}</span>
	</div>
</button>

<style>
	.start {
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		padding: 0;
		border: 0;
		background: rgba(5, 3, 12, 0.78);
		color: #fff;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
		z-index: 30;
		animation: fade 220ms ease both;
		/* one unit: a 100th of the card's width */
		--c: calc(min(86vw, 62vh, 560px) / 100);
	}

	.box {
		display: flex;
		flex-direction: column;
		align-items: center;
		width: calc(100 * var(--c));
		animation: pop 340ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.picture {
		width: 100%;
		aspect-ratio: 3 / 2;
		border-radius: calc(4.5 * var(--c));
		border: calc(1 * var(--c)) solid #ffd98a;
		outline: calc(1.1 * var(--c)) solid #1a0812;
		overflow: hidden;
		box-shadow: 0 calc(3 * var(--c)) calc(8 * var(--c)) rgba(0, 0, 0, 0.6);
	}

	.picture img {
		display: block;
		width: 100%;
		height: 100%;
		object-fit: cover;
	}

	.lettering {
		width: calc(104 * var(--c));
		max-width: none;
		height: auto;
		filter: drop-shadow(0 calc(1 * var(--c)) calc(2 * var(--c)) rgba(0, 0, 0, 0.7));
		animation: rock 2.6s ease-in-out infinite;
	}

	.lettering.over {
		margin-top: calc(-17 * var(--c));
	}

	.name {
		margin: 0;
		padding: 0 calc(4 * var(--c));
		font: 400 calc(13 * var(--c)) / 1 'Titan One', sans-serif;
		text-transform: uppercase;
		text-align: center;
		color: #ffd21f;
		-webkit-text-stroke: calc(1.1 * var(--c)) #8a1206;
		paint-order: stroke fill;
		text-shadow: 0 calc(0.9 * var(--c)) 0 #8a1206, 0 calc(2 * var(--c)) calc(3 * var(--c)) rgba(0, 0, 0, 0.7);
		animation: rock 2.6s ease-in-out infinite;
	}

	.name.over {
		margin-top: calc(-9 * var(--c));
	}

	.line {
		margin: calc(2.5 * var(--c)) 0 0;
		max-width: 100%;
		font: 400 calc(4.6 * var(--c)) / 1.25 'Titan One', sans-serif;
		text-align: center;
		-webkit-text-stroke: calc(0.9 * var(--c)) #1a0f2e;
		paint-order: stroke fill;
	}

	/* the count is read by tests and screen readers from the line itself */
	.spins {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
	}

	.tap {
		margin-top: calc(3.5 * var(--c));
		font: 400 calc(5.6 * var(--c)) / 1 'Titan One', sans-serif;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #ffd98a;
		-webkit-text-stroke: calc(1 * var(--c)) #1a0f2e;
		paint-order: stroke fill;
		visibility: hidden;
		animation: pulse 1.3s ease-in-out infinite;
	}

	.tap.ready {
		visibility: visible;
	}

	@keyframes fade {
		from { opacity: 0; }
	}
	@keyframes pop {
		from { transform: scale(0.72); opacity: 0; }
	}
	@keyframes rock {
		0%, 100% { transform: rotate(-1.4deg) scale(1); }
		50% { transform: rotate(1.4deg) scale(1.035); }
	}
	@keyframes pulse {
		0%, 100% { opacity: 0.65; transform: scale(1); }
		50% { opacity: 1; transform: scale(1.05); }
	}
</style>
