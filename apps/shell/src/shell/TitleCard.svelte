<script lang="ts">
	// Step 2 of the bonus flow: the start card, laid out as Vampire Bride's. Over the
	// blurred scene: the bonus's title lettering, the trigger symbols that landed, the
	// number of free spins, and "press to continue". A won bonus waits here; it never
	// starts itself.
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { audio } from './audio';
	import Backdrop from './Backdrop.svelte';
	import LogoArt from './LogoArt.svelte';

	type Props = { overlay: Extract<Overlay, { type: 'title' }> };
	const props: Props = $props();

	const slot = $derived(props.overlay.featureSlot);
	// a tier's own lettering wins over the lettering of the feature it borrows its slot from
	const lettering = $derived(
		(props.overlay.lettering ? assetUrl(props.overlay.lettering) : undefined) ??
			(slot ? assetUrl(`title.feature.${slot}`) : undefined),
	);
	// the bonus named after the game shows the game's own (living) logo instead of plain lettering
	const useLogo = $derived(props.overlay.name.trim().toLowerCase() === game.title.trim().toLowerCase() && Boolean(assetUrl('title.logo')));
	const symbol = assetUrl(`symbol.${game.bonus.triggerSymbol}`);
	const symbols = $derived(props.overlay.retrigger ? 0 : Math.min(props.overlay.symbols ?? 3, 5));

	// A short guard so the press that landed the bonus cannot also dismiss the card.
	let ready = $state(false);
	$effect(() => {
		const timeout = setTimeout(() => (ready = true), 600);
		return () => clearTimeout(timeout);
	});

	// game.bonusStart 'storm': the bonus opens with lightning striking across the screen and a white
	// flash, then the card lands bigger, in a gold-rimmed panel (the top games sweep a themed transition in)
	const storm = game.bonusStart?.style === 'storm';
	const jag = (x0: number, x1: number) => {
		const points: string[] = [];
		const steps = 9;
		for (let i = 0; i <= steps; i += 1) {
			const t = i / steps;
			const x = x0 + (x1 - x0) * t + (i === 0 || i === steps ? 0 : (Math.random() - 0.5) * 14);
			points.push(`${x.toFixed(1)},${(t * 100).toFixed(1)}`);
		}
		return points.join(' ');
	};
	// game.bonusStart 'broadside' (a sea game): three cannons fire across the screen, flash and smoke, then the card
	// lands in an oak-and-gold panel
	const broadside = game.bonusStart?.style === 'broadside';
	const shots = broadside ? [16, 50, 84].map((x, i) => ({ x: x + (Math.random() - 0.5) * 6, y: 38 + Math.random() * 24, delay: i * 170 })) : [];
	const bolts = storm ? [jag(18 + Math.random() * 10, 30 + Math.random() * 14), jag(46 + Math.random() * 8, 50 + Math.random() * 8), jag(70 + Math.random() * 10, 62 + Math.random() * 12)] : [];

	const proceed = () => {
		if (!ready) return;
		audio.play('sfx.confirm');
		stateShellDerived.dismissOverlay();
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && proceed()} />

<button class="start" class:storm class:broadside onclick={proceed} aria-label="{props.overlay.name}: {props.overlay.spins} free spins. Press to continue">
	<Backdrop />
	{#if storm}
		<svg class="strikes" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
			{#each bolts as bolt, index}
				<polyline points={bolt} class="glow" style:animation-delay="{index * 90}ms" />
				<polyline points={bolt} class="core" style:animation-delay="{index * 90}ms" />
			{/each}
		</svg>
		<div class="flash" aria-hidden="true"></div>
	{/if}
	{#if broadside}
		{#each shots as shot}
			<i class="muzzle" aria-hidden="true" style:left="{shot.x}%" style:top="{shot.y}%" style:animation-delay="{shot.delay}ms"></i>
			{#each [0, 1, 2, 3] as k}
				<i
					class="smoke"
					aria-hidden="true"
					style:left="{shot.x}%"
					style:top="{shot.y}%"
					style:--dx="{(k - 1.5) * 4}vw"
					style:--dy="{-4 - k * 3}vh"
					style:animation-delay="{shot.delay + 60 + k * 50}ms"
				></i>
			{/each}
		{/each}
	{/if}
	<div class="box">
		{#if useLogo}
			<div class="logo"><LogoArt /></div>
		{:else if lettering}
			<img class="lettering" src={lettering} alt={props.overlay.name} draggable="false" />
		{:else}
			<h2 class="name">{props.overlay.name}</h2>
		{/if}
		{#if symbol && symbols}
			<div class="row">
				{#each Array(symbols) as _, index}
					<img src={symbol} alt="" draggable="false" style:animation-delay="{index * 110}ms" />
				{/each}
			</div>
		{/if}
		<p class="count"><b class="spins">{props.overlay.retrigger ? '+' : ''}{props.overlay.spins}</b> free spins</p>
		{#if props.overlay.line && !props.overlay.retrigger}<p class="line">{props.overlay.line}</p>{/if}
	</div>
	<span class="tap" class:ready>Press to continue</span>
</button>

<style>
	.start {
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
		/* one unit: a 100th of the content's width */
		--c: calc(min(64vw, 46vh, 520px) / 100);
	}

	.box {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
		width: calc(100 * var(--c));
		margin-top: -6vh;
	}

	.lettering {
		width: 100%;
		height: auto;
		filter: drop-shadow(0 calc(1 * var(--c)) calc(2 * var(--c)) rgba(0, 0, 0, 0.7));
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.logo {
		width: 78%;
		filter: drop-shadow(0 calc(1 * var(--c)) calc(2 * var(--c)) rgba(0, 0, 0, 0.7));
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.name {
		margin: 0;
		font: 400 calc(15 * var(--c)) / 1 'Titan One', sans-serif;
		text-transform: uppercase;
		text-align: center;
		color: #ffd21f;
		-webkit-text-stroke: calc(1.4 * var(--c)) #8a1206;
		paint-order: stroke fill;
		text-shadow: 0 calc(1 * var(--c)) 0 #8a1206, 0 calc(2 * var(--c)) calc(3 * var(--c)) rgba(0, 0, 0, 0.7);
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.row {
		display: flex;
		justify-content: center;
		margin-top: calc(7 * var(--c));
	}

	.row img {
		width: calc(31 * var(--c));
		height: auto;
		margin: 0 calc(-2.5 * var(--c));
		filter: drop-shadow(0 calc(1 * var(--c)) calc(2 * var(--c)) rgba(0, 0, 0, 0.6));
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.count {
		margin: calc(7 * var(--c)) 0 0;
		font: 400 calc(10 * var(--c)) / 1 'Titan One', sans-serif;
		text-transform: uppercase;
		-webkit-text-stroke: calc(1.3 * var(--c)) #241a36;
		paint-order: stroke fill;
		white-space: nowrap;
	}

	.count b {
		font-weight: 400;
		font-size: 1.3em;
		color: #ffa31f;
		-webkit-text-stroke-color: #6a1a05;
		margin-right: 0.12em;
	}

	.line {
		margin: calc(4 * var(--c)) 0 0;
		font: 400 calc(4.4 * var(--c)) / 1.3 'Titan One', sans-serif;
		text-align: center;
		color: #d9cfe6;
		-webkit-text-stroke: calc(0.8 * var(--c)) #1a0f2e;
		paint-order: stroke fill;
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

	/* ---------- the storm opening (game.bonusStart 'storm') ---------- */
	.storm { --c: calc(min(78vw, 64vh, 640px) / 100); }
	.storm .box {
		padding: calc(6 * var(--c)) calc(8 * var(--c)) calc(7 * var(--c));
		border-radius: calc(5 * var(--c));
		background: radial-gradient(ellipse at 50% 35%, rgba(60, 110, 190, 0.55), rgba(10, 16, 34, 0.88) 70%);
		box-shadow: 0 0 0 calc(0.8 * var(--c)) #2a1608, 0 0 0 calc(1.6 * var(--c)) #f2b53a, 0 0 calc(10 * var(--c)) rgba(90, 170, 255, 0.55), inset 0 0 calc(8 * var(--c)) rgba(120, 190, 255, 0.35);
		animation: land 520ms 380ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	.storm .count { font-size: calc(11 * var(--c)); }
	.storm .line { font-size: calc(4.8 * var(--c)); max-width: calc(84 * var(--c)); }
	.storm .tap { color: #ffe6a0; bottom: 4vh; }
	.strikes {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		pointer-events: none;
	}
	.strikes polyline { fill: none; stroke-linejoin: round; stroke-linecap: round; opacity: 0; animation: strike 900ms ease-out both; }
	.strikes .glow { stroke: #4f9dff; stroke-width: 2.2; filter: blur(1.2px); }
	.strikes .core { stroke: #ffffff; stroke-width: 0.6; }
	.flash {
		position: absolute;
		inset: 0;
		background: radial-gradient(ellipse at 50% 40%, #ffffff, #bfe0ff 40%, rgba(80, 150, 255, 0) 75%);
		pointer-events: none;
		animation: flash 700ms ease-out both;
	}
	@keyframes strike {
		0% { opacity: 0; }
		8% { opacity: 1; }
		22% { opacity: 0.25; }
		30% { opacity: 1; }
		100% { opacity: 0; }
	}
	@keyframes flash {
		0% { opacity: 0; }
		12% { opacity: 0.95; }
		100% { opacity: 0; }
	}
	/* ---------- the broadside opening (game.bonusStart 'broadside') ---------- */
	.broadside { --c: calc(min(78vw, 64vh, 640px) / 100); }
	.broadside .box {
		padding: calc(6 * var(--c)) calc(8 * var(--c)) calc(7 * var(--c));
		border-radius: calc(5 * var(--c));
		background: radial-gradient(ellipse at 50% 35%, rgba(120, 70, 30, 0.6), rgba(30, 14, 6, 0.9) 70%);
		box-shadow: 0 0 0 calc(0.8 * var(--c)) #2a1608, 0 0 0 calc(1.6 * var(--c)) #f2b53a, 0 0 calc(10 * var(--c)) rgba(255, 170, 60, 0.5), inset 0 0 calc(8 * var(--c)) rgba(255, 190, 90, 0.3);
		animation: land 520ms 520ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	.broadside .count { font-size: calc(11 * var(--c)); }
	.broadside .line { font-size: calc(4.8 * var(--c)); max-width: calc(84 * var(--c)); }
	.broadside .tap { color: #ffe6a0; bottom: 4vh; }
	.muzzle {
		position: absolute;
		width: 34vmin;
		height: 34vmin;
		translate: -50% -50%;
		border-radius: 50%;
		background: radial-gradient(circle, #fff8d8, rgba(255, 200, 90, 0.9) 18%, rgba(255, 120, 30, 0.5) 40%, rgba(255, 90, 20, 0) 70%);
		pointer-events: none;
		opacity: 0;
		animation: muzzle 480ms ease-out both;
	}
	.smoke {
		position: absolute;
		width: 18vmin;
		height: 18vmin;
		translate: -50% -50%;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(236, 232, 224, 0.85), rgba(205, 200, 190, 0.45) 55%, rgba(205, 200, 190, 0));
		pointer-events: none;
		opacity: 0;
		animation: smoke 1500ms ease-out both;
	}
	@keyframes muzzle {
		0% { opacity: 0; scale: 0.3; }
		15% { opacity: 1; scale: 1; }
		100% { opacity: 0; scale: 1.25; }
	}
	@keyframes smoke {
		0% { opacity: 0; scale: 0.4; }
		15% { opacity: 0.9; }
		100% { opacity: 0; scale: 2.4; translate: calc(-50% + var(--dx)) calc(-50% + var(--dy)); }
	}
	@keyframes land {
		from { transform: scale(0.5) translateY(4vh); opacity: 0; }
	}
</style>
