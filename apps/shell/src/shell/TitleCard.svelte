<script lang="ts">
	import Blast from './Blast.svelte';
	// Step 2 of the bonus flow: the start card, laid out as Vampire Bride's. Over the
	// blurred scene: the bonus's title lettering, the trigger symbols that landed, the
	// number of free spins, and "press to continue". A won bonus waits here; it never
	// starts itself.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { audio } from './audio';
	import Backdrop from './Backdrop.svelte';
	import Squeegee from './Squeegee.svelte';
	import LogoArt from './LogoArt.svelte';

	type Props = { overlay: Extract<Overlay, { type: 'title' }> };
	const props: Props = $props();

	// game.bonusStart 'sauce' (a hot sauce game): sauce floods up over the screen and drains, the card lands on a red plank with
	// sauce running over its top edge, the pots hop and the title sways while it waits
	const sauce = game.bonusStart?.style === 'sauce';
	// the drips along the plank's top edge, in a 100 x 20 box
	const drips = [5, 9, 6, 13, 7, 5, 11, 6, 8, 14, 6].map((len, i) => ({ x: i * 9.1, len }));
	const run = `M -1 0 H 101 V 4 ${[...drips].reverse().map(({ x, len }) => `H ${x + 7.4} q -1.1 0 -1.1 1.4 V ${len} a 2.6 2.6 0 0 1 -5.2 0 V 5.4 q 0 -1.4 -1.1 -1.4`).join(' ')} H -1 Z`;
	const slot = $derived(props.overlay.featureSlot);
	// a tier's own lettering wins over the lettering of the feature it borrows its slot from
	const lettering = $derived(
		(props.overlay.lettering ? assetUrl(props.overlay.lettering) : undefined) ??
			(slot ? (assetUrl(`title.deck.${slot}`) ?? assetUrl(`title.feature.${slot}`)) : undefined),
	);
	// the bonus named after the game shows the game's own (living) logo instead of plain lettering
	// game.bonus.looks: this bonus's own big title, in its colours, over its own light
	const look = $derived(props.overlay.retrigger ? undefined : game.bonus.looks?.[Math.min(props.overlay.symbols ?? 0, 5)]);
	const useLogo = $derived(props.overlay.name.trim().toLowerCase() === game.title.trim().toLowerCase() && Boolean(assetUrl('title.logo')));
	const symbol = assetUrl(`symbol.${game.bonus.triggerSymbol}`);
	const symbols = $derived(props.overlay.retrigger ? 0 : Math.min(props.overlay.symbols ?? 3, sauce ? 6 : 5));

	// (the number of free spins stands large above it: the line does not say it again, and never breaks inside one of its parts)
	const lineParts = $derived((props.overlay.line ?? '').split(' · ').filter((part) => !/^\d+ free spins$/i.test(part)));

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
	// (28 Dec 2026, Dylan: on a phone the explosion was "just randomly in the middle of the screen": no shots without a cannon to fire them)
	const shots = broadside && game.fx?.blast ? [16, 50, 84].map((x, i) => ({ x: x + (Math.random() - 0.5) * 6, y: 38 + Math.random() * 24, delay: i * 170 })) : [];
	// game.bonusStart 'blizzard' (a snow game): a gust of snow sweeps the screen and three snowballs splat, then the
	// card lands in an icy panel; snow keeps falling, the presents keep hopping and the title keeps swaying while it waits
	const blizzard = game.bonusStart?.style === 'blizzard';
	const flakes = blizzard
		? Array.from({ length: 46 }, () => ({ x: Math.random() * 100, size: 0.5 + Math.random() * 1.3, dur: 3 + Math.random() * 4, delay: -Math.random() * 7, drift: (Math.random() - 0.3) * 12 }))
		: [];
	const streaks = blizzard ? Array.from({ length: 14 }, () => ({ y: Math.random() * 100, w: 20 + Math.random() * 40, delay: Math.random() * 380 })) : [];
	const splats = blizzard ? [{ x: 14 + Math.random() * 10, y: 22 + Math.random() * 14 }, { x: 76 + Math.random() * 10, y: 18 + Math.random() * 14 }, { x: 20 + Math.random() * 60, y: 72 + Math.random() * 10 }] : [];
	const bolts = storm ? [jag(18 + Math.random() * 10, 30 + Math.random() * 14), jag(46 + Math.random() * 8, 50 + Math.random() * 8), jag(70 + Math.random() * 10, 62 + Math.random() * 12)] : [];

	const proceed = () => {
		if (!ready) return;
		ready = false;
		audio.play('sfx.confirm');
		stateShellDerived.dismissOverlay();
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && proceed()} />

<Squeegee>
<button class="start" class:still={Boolean(game.foam || game.slash)} class:cast={Boolean(game.cardScene)} class:leftcast={game.cardScene?.left} class:road={Boolean(game.road)} class:storm class:broadside class:blizzard class:sauce style:--drip={game.bonusStart?.drip} onclick={proceed} aria-label="{props.overlay.name}: {props.overlay.spins} {props.overlay.spinsLabel ?? 'free spins'}. Press to continue">
	<Backdrop figure="start" bonus />
	{#if look}<div class="wash" style:background={look.light} aria-hidden="true"></div>{/if}
	{#if storm}
		<svg class="strikes" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
			{#each bolts as bolt, index}
				<polyline points={bolt} class="glow" style:animation-delay="{index * 90}ms" />
				<polyline points={bolt} class="core" style:animation-delay="{index * 90}ms" />
			{/each}
		</svg>
		<div class="flash" aria-hidden="true"></div>
	{/if}
	{#if broadside && game.fx?.blast}
		<!-- game.fx.blast: a filmed fireball and powder smoke for each cannon (Captain Squawk, Dec 2026) -->
		{#each shots as shot, index}
			<Blast x={shot.x - 8} y={shot.y} delay={shot.delay} size={46} flip={index === 2} />
		{/each}
	{:else if broadside}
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
	{#if blizzard}
		<div class="gust" aria-hidden="true">
			{#each streaks as streak}
				<i style:top="{streak.y}%" style:width="{streak.w}vw" style:animation-delay="{streak.delay}ms"></i>
			{/each}
		</div>
		{#each splats as splat, index}
			<i class="splat" aria-hidden="true" style:left="{splat.x}%" style:top="{splat.y}%" style:animation-delay="{120 + index * 140}ms"></i>
		{/each}
		<div class="snow" aria-hidden="true">
			{#each flakes as flake}
				<i style:left="{flake.x}%" style:width="{flake.size}vmin" style:height="{flake.size}vmin" style:--drift="{flake.drift}vw" style:animation-duration="{flake.dur}s" style:animation-delay="{flake.delay}s"></i>
			{/each}
		</div>
	{/if}
	{#if look}
		<div class="big" style:--col={look.color} style:--acc={look.accent}>
			<span class="tag">{look.tag}</span>
			<div class="slam"><b class="num">{props.overlay.spins}</b><span class="spinsword">{props.overlay.spinsLabel ?? 'free spins'}</span></div>
			{#if props.overlay.lettering && lettering && !game.bonus.boldTitles}<img class="carved" src={lettering} alt={props.overlay.name} draggable="false" />{:else}<div class="words">{#each props.overlay.name.split(' ') as word, index}<b style:animation-delay="{260 + index * 130}ms">{word}</b>{/each}</div>{/if}
			{#if symbol && symbols}<div class="row">{#each Array(symbols) as _, index}<img src={symbol} alt="" draggable="false" style:animation-delay="{620 + index * 110}ms" />{/each}</div>{/if}
			{#if look.opens}<span class="opens">{look.opens}</span>{/if}
		</div>
	{:else}
	<!-- (a game with a crossing of its own needs no flood here: for a moment it was one flat red screen) -->
	{#if sauce && !game.wipe?.tide && !game.foam}
		<div class="flood" aria-hidden="true">
			<svg viewBox="0 0 100 20" preserveAspectRatio="none"><path d="M 0 20 V 9 q 5 -9 11 -2 t 12 0 t 13 -1 t 12 1 t 13 -1 t 12 1 t 13 -1 t 14 2 V 20 Z" /></svg>
		</div>
	{/if}
	<div class="box" class:roomy={Boolean(game.slash)} class:bold={game.noGlow} style:--n={symbols || 1}>
		{#if game.foam}
			<!-- the game's own painted foam lies over the card's top edge -->
			<div class="suds" aria-hidden="true">{#each [2, 1, 3, 2, 1] as n, i}<img src={fileUrl(`decor/foam-${n}.png`)} alt="" draggable="false" style:--i={i} />{/each}</div>
		{:else if sauce}<svg class="run" viewBox="0 0 100 20" aria-hidden="true"><path d={run} class="edge" /><path d={run} />{#each drips as { x, len }}<circle cx={x + 4} cy={len - 0.6} r="0.7" class="glint" />{/each}</svg>{/if}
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
		<p class="count"><b class="spins">{props.overlay.retrigger ? '+' : ''}{props.overlay.spins}</b> {props.overlay.spinsLabel ?? 'free spins'}</p>
		{#if props.overlay.line && !props.overlay.retrigger}<p class="line">{#each lineParts as part}<span>{part}</span>{' '}{/each}</p>{/if}
	</div>
	{/if}
	<span class="tap" class:ready>Press to continue</span>
</button>
</Squeegee>

<style>
	.wash { position: absolute; inset: 0; animation: fade 420ms ease both; }
	.big { position: relative; --g: min(2.1vw, 1.75vh); display: grid; justify-items: center; margin-top: -5vh; font-family: var(--words, 'Titan One'), sans-serif; text-transform: uppercase; transform: rotate(-3deg); }
	.big b { font-weight: 400; }
	.tag, .opens { font-size: calc(var(--g) * 1.9); letter-spacing: 0.03em; color: #1c0d05; background: #ffe08a; border: calc(var(--g) * 0.22) solid #1c0d05; padding: 0.25em 0.7em; transform: rotate(-2deg); animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both; }
	.opens { margin-top: calc(var(--g) * 1.3); background: #fff; transform: rotate(1.5deg); animation-delay: 1000ms; }
	.slam { display: flex; align-items: center; gap: calc(var(--g) * 1.2); animation: slam 520ms 120ms cubic-bezier(0.2, 1.6, 0.4, 1) both; }
	.num, .spinsword, .words b { color: #fff; -webkit-text-stroke: calc(var(--g) * 1.1) #1c0d05; paint-order: stroke fill; text-shadow: 0 calc(var(--g) * 0.7) 0 #1c0d05, 0 calc(var(--g) * 1) calc(var(--g) * 2) rgba(0, 0, 0, 0.6); line-height: 0.95; }
	.num { font-size: calc(var(--g) * 15); color: var(--acc); }
	.spinsword { font-size: calc(var(--g) * 6.4); max-width: 4.2em; text-align: left; }
	.words { display: flex; flex-wrap: wrap; justify-content: center; gap: 0 calc(var(--g) * 1.4); max-width: calc(var(--g) * 46); margin-top: calc(var(--g) * -0.6); font-size: calc(var(--g) * 7.4); }
	@media (max-height: 300px) { .opens { display: none; } }
	@media (orientation: landscape) { .words { max-width: calc(var(--g) * 66); } }
	.words b { color: var(--col); animation: slam 460ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	/* the bonus's own carved title, slammed on like the words were */
	.carved { width: calc(var(--g) * 46); height: calc(var(--g) * 18); object-fit: contain; margin-top: calc(var(--g) * -1); animation: slam 520ms 260ms cubic-bezier(0.2, 1.7, 0.4, 1) both; }
	@media (orientation: landscape) { .carved { height: calc(var(--g) * 15); margin: calc(var(--g) * -0.6) 0; } }
	.big .row { margin-top: calc(var(--g) * 1); }
	.big .row img { width: calc(var(--g) * 7.4); margin: 0 calc(var(--g) * -0.3); }
	@keyframes slam { 0% { transform: scale(2.4) rotate(-8deg); opacity: 0; } 100% { transform: none; opacity: 1; } }

	/* game.cardScene: she stands on the right (below, on a phone), so the words make room for her */
	@media (orientation: landscape) { .cast .big, .cast .box, .cast .tap { translate: -11vw 0; } }
	/* Gear Jammer: the truck is wide, so the words keep to the left half; on a phone the line to press is in the middle below it */
	@media (orientation: landscape) { .road .big, .road .box, .road .tap { translate: -24vw 0; } .road .box { max-width: 46vw; --c: calc(min(44vw, 60vh, 560px) / 100); } }
	@media (orientation: portrait) { .start.road .tap { left: 0; right: 0; width: auto; } }
	@media (orientation: portrait) { .cast .big { --g: min(1.85vw, 1.6vh); } .cast .big, .cast .box { margin-top: -30vh; } .cast .opens { max-width: 82vw; box-sizing: border-box; text-align: center; text-wrap: balance; } .cast .tap { left: 5vw; right: auto; width: 38vw; bottom: 7vh; line-height: 1.3; z-index: 2; } }
	.line span { display: block; }
	.suds { position: absolute; left: -7%; right: -7%; top: calc(-13 * var(--c)); height: calc(20 * var(--c)); z-index: 1; display: flex; justify-content: space-between; }
	.suds img { width: 26%; height: auto; align-self: flex-start; margin: 0 -3%; translate: 0 calc(var(--i) * var(--i) * 0.4% - var(--i) * 2%); animation: puff 620ms calc(120ms + var(--i) * 70ms) cubic-bezier(0.3, 1.7, 0.4, 1) both, heave 3.2s calc(700ms + var(--i) * -430ms) ease-in-out infinite alternate; }
	@keyframes puff { from { transform: scale(0) rotate(-20deg); } }
	@keyframes heave { to { transform: translateY(4%) scale(1.05, 0.97); } }
	@media (orientation: portrait) { .cast.leftcast .box { align-self: start; margin-top: 8vh; --c: calc(min(70vw, 36vh, 480px) / 100); } }
	/* game.cardScene.left: she stands on the left (below the words, on a phone, with the line to press under her) */
	@media (orientation: landscape) { .cast.leftcast .big, .cast.leftcast .box, .cast.leftcast .tap { translate: 13vw 0; } }
	@media (orientation: portrait) { .cast.leftcast .tap { left: 0; right: 0; width: auto; bottom: 3.5vh; } }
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

	/* Ribbit Ronin: the painted name at its full size, and air between the signs */
	.roomy .lettering { width: min(150%, 84vw); }
	.roomy .row { gap: calc(3 * var(--c)); }

	/* game.noGlow: big painted name, big numbers, and the two lines large enough to read on a phone */
	.bold { --c: calc(min(84vw, 62vh, 680px) / 100); }
	.bold .lettering { width: min(118%, 92vw); margin: calc(-18 * var(--c)) 0 calc(-17 * var(--c)); } /* (the name lies in the middle of a tall picture) */
	.bold .row { margin-top: calc(4 * var(--c)); }
	.bold .row img { width: calc(25 * var(--c)); margin: 0 calc(-0.5 * var(--c)); }
	.bold .count { font-size: calc(13 * var(--c)); margin-top: calc(4 * var(--c)); -webkit-text-stroke: calc(2 * var(--c)) #0c0810; color: #fff; }
	.bold .count b { color: #ffd23e; -webkit-text-stroke-color: #0c0810; }
	.bold .line { font-size: calc(6.6 * var(--c)); color: #fff3d6; -webkit-text-stroke: calc(1.6 * var(--c)) #0c0810; text-wrap: balance; }

	.logo {
		width: 78%;
		filter: drop-shadow(0 calc(1 * var(--c)) calc(2 * var(--c)) rgba(0, 0, 0, 0.7));
		animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	.name {
		margin: 0;
		font: 400 calc(15 * var(--c)) / 1 var(--words, 'Titan One'), sans-serif;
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
		font: 400 calc(10 * var(--c)) / 1 var(--words, 'Titan One'), sans-serif;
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
		font: 400 calc(4.4 * var(--c)) / 1.3 var(--words, 'Titan One'), sans-serif;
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
	/* ---------- the blizzard opening (game.bonusStart 'blizzard') ---------- */
	.blizzard { --c: calc(min(78vw, 64vh, 640px) / 100); }
	.blizzard .box {
		padding: calc(6 * var(--c)) calc(8 * var(--c)) calc(7 * var(--c));
		border-radius: calc(5 * var(--c));
		background: radial-gradient(ellipse at 50% 30%, rgba(120, 190, 255, 0.55), rgba(12, 34, 78, 0.9) 70%);
		box-shadow: 0 0 0 calc(0.8 * var(--c)) #f4fbff, 0 0 0 calc(1.8 * var(--c)) #c8202e, 0 0 0 calc(2.4 * var(--c)) #f3c64a,
			0 0 calc(12 * var(--c)) rgba(170, 220, 255, 0.6), inset 0 0 calc(9 * var(--c)) rgba(200, 235, 255, 0.4);
		animation: land 520ms 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	/* frost along the panel's top edge */
	.blizzard .box::before {
		content: '';
		position: absolute;
		left: 4%;
		right: 4%;
		top: calc(-1.6 * var(--c));
		height: calc(4 * var(--c));
		border-radius: calc(3 * var(--c));
		background: radial-gradient(circle at 10% 60%, #fff 30%, transparent 32%) 0 0 / calc(7 * var(--c)) 100%,
			linear-gradient(#ffffff, #dff0ff);
		filter: drop-shadow(0 calc(0.4 * var(--c)) calc(0.6 * var(--c)) rgba(40, 80, 140, 0.5));
	}
	.blizzard .count { font-size: calc(11 * var(--c)); }
	.blizzard .line { font-size: calc(4.8 * var(--c)); max-width: calc(84 * var(--c)); }
	.blizzard .tap { color: #e6f4ff; bottom: 4vh; }
	/* while the card waits: the title sways, the presents hop in turn, the count breathes */
	.blizzard .lettering,
	.blizzard .logo,
	.blizzard .name { animation: pop 420ms 520ms cubic-bezier(0.34, 1.56, 0.64, 1) both, sway 3.2s 1s ease-in-out infinite; transform-origin: 50% 80%; }
	.blizzard .row img { animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both, hop 1.6s ease-in-out infinite; transform-origin: 50% 100%; }
	.blizzard .row img:nth-child(2) { animation-delay: 110ms, 1.3s; }
	.blizzard .row img:nth-child(3) { animation-delay: 220ms, 1.6s; }
	.blizzard .row img:nth-child(4) { animation-delay: 330ms, 1.9s; }
	.blizzard .row img:nth-child(5) { animation-delay: 440ms, 2.2s; }
	.blizzard .row img:nth-child(1) { animation-delay: 0ms, 1s; }
	.blizzard .spins { display: inline-block; animation: breathe 1.4s ease-in-out infinite; }
	@keyframes sway {
		0%, 100% { rotate: -2deg; }
		50% { rotate: 2deg; }
	}
	@keyframes hop {
		0%, 70%, 100% { translate: 0 0; rotate: 0deg; scale: 1 1; }
		76% { scale: 1.08 0.9; }
		84% { translate: 0 calc(-6 * var(--c)); rotate: -6deg; scale: 0.95 1.06; }
		92% { translate: 0 0; rotate: 4deg; scale: 1.06 0.94; }
	}
	@keyframes breathe {
		0%, 100% { scale: 1; }
		50% { scale: 1.12; }
	}
	/* the gust that sweeps the screen as the card opens */
	.gust { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
	.gust i {
		position: absolute;
		left: -60vw;
		height: 0.9vh;
		border-radius: 1vh;
		background: linear-gradient(90deg, rgba(255, 255, 255, 0), rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0));
		animation: gust 900ms ease-out both;
	}
	@keyframes gust {
		from { translate: 0 0; opacity: 0; }
		20% { opacity: 1; }
		to { translate: 180vw -6vh; opacity: 0; }
	}
	/* snowballs splat on the glass, slide and fade */
	.splat {
		position: absolute;
		width: 16vmin;
		height: 16vmin;
		translate: -50% -50%;
		border-radius: 46% 54% 50% 50%;
		background: radial-gradient(circle at 42% 40%, #ffffff 40%, #eef6ff 60%, rgba(220, 236, 255, 0) 72%);
		filter: drop-shadow(0 0.5vh 0.8vh rgba(30, 60, 110, 0.4));
		pointer-events: none;
		opacity: 0;
		animation: splat 2.4s ease-out both;
	}
	@keyframes splat {
		0% { opacity: 1; scale: 0.3; }
		8% { opacity: 1; scale: 1.15 0.9; }
		16% { scale: 1; }
		70% { opacity: 1; translate: -50% -46%; }
		100% { opacity: 0; translate: -50% -38%; }
	}
	/* snow that keeps falling over the card */
	.snow { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
	.snow i {
		position: absolute;
		top: -4vh;
		border-radius: 50%;
		background: radial-gradient(circle, #ffffff 40%, rgba(255, 255, 255, 0) 72%);
		animation: fall linear infinite;
	}
	@keyframes fall {
		to { translate: var(--drift) 110vh; }
	}
	/* ---------- the sauce opening (game.bonusStart 'sauce') ---------- */
	.sauce { --c: calc(min(80vw, 66vh, 640px) / 100); }
	.sauce .box {
		padding: calc(13 * var(--c)) calc(7 * var(--c)) calc(7 * var(--c));
		border-radius: calc(4.5 * var(--c));
		background: repeating-linear-gradient(0deg, rgba(20, 4, 24, 0) 0 calc(15 * var(--c)), rgba(20, 4, 24, 0.55) calc(15 * var(--c)) calc(15.7 * var(--c))), linear-gradient(#54204f, #2c0d30);
		box-shadow: inset 0 0 0 calc(0.7 * var(--c)) #1c0720, inset 0 calc(1.5 * var(--c)) 0 calc(0.7 * var(--c)) rgba(210, 130, 200, 0.3), 0 0 0 calc(1.6 * var(--c)) #ffc933, 0 0 0 calc(2.6 * var(--c)) #2a0806, 0 calc(2 * var(--c)) calc(8 * var(--c)) rgba(0, 0, 0, 0.55);
		animation: land 520ms 460ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	.run { position: absolute; left: calc(-2 * var(--c)); top: calc(-2.4 * var(--c)); width: calc(100% + 4 * var(--c)); overflow: visible; }
	/* game.bonusStart.drip: what runs over the plank in another game's colour (Bad Ink: pink ink) */
	.run path { fill: var(--drip, #ff4a1c); }
	.run .edge { stroke: #2a0806; stroke-width: 1.6; stroke-linejoin: round; }
	.run .glint { fill: #ffd9b8; }
	.sauce .row { margin-top: calc(3 * var(--c)); }
	.sauce .row img { width: calc(min(27, 104 / var(--n)) * var(--c)); margin: 0 calc(-1 * var(--c)); }
	.sauce .count { font-size: calc(11.5 * var(--c)); margin-top: calc(5 * var(--c)); -webkit-text-stroke-color: #2a0806; }
	.sauce .count b { color: #ffd43a; -webkit-text-stroke-color: #2a0806; }
	.sauce .line { font-size: calc(4.9 * var(--c)); max-width: calc(88 * var(--c)); color: #fff0d8; -webkit-text-stroke-color: #2a0806; text-wrap: balance; }
	.sauce .tap { color: #fff3dc; -webkit-text-stroke: 0.3em #2a0806; paint-order: stroke fill; bottom: 4vh; }
	.sauce .lettering { animation: pop 420ms 560ms cubic-bezier(0.34, 1.56, 0.64, 1) both, sway 3.2s 1s ease-in-out infinite; transform-origin: 50% 80%; }
	.sauce .row img { animation: pop 420ms cubic-bezier(0.34, 1.56, 0.64, 1) both, hop 1.8s ease-in-out infinite; transform-origin: 50% 100%; }
	.sauce .row img:nth-child(1) { animation-delay: 700ms, 1.3s; }
	.sauce .row img:nth-child(2) { animation-delay: 780ms, 1.6s; }
	.sauce .row img:nth-child(3) { animation-delay: 860ms, 1.9s; }
	.sauce .row img:nth-child(4) { animation-delay: 940ms, 2.2s; }
	.sauce .row img:nth-child(5) { animation-delay: 1020ms, 2.5s; }
	.sauce .row img:nth-child(6) { animation-delay: 1100ms, 2.8s; }
	.sauce .spins { display: inline-block; animation: breathe 1.4s ease-in-out infinite; }
	.flood { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(#e2300f, #b3140c); animation: flood 1050ms both; }
	.flood svg { position: absolute; left: 0; bottom: calc(100% - 1px); width: 100%; height: 14vh; }
	.flood path { fill: #e2300f; }
	@keyframes flood {
		0% { transform: translateY(116vh); animation-timing-function: cubic-bezier(0.2, 0.7, 0.4, 1); }
		42% { transform: translateY(2vh); }
		52% { transform: translateY(2vh); animation-timing-function: cubic-bezier(0.6, 0, 0.8, 0.5); }
		100% { transform: translateY(118vh); }
	}
	@media (prefers-reduced-motion: reduce) { .flood { display: none; } }
	@keyframes land {
		from { transform: scale(0.5) translateY(4vh); opacity: 0; }
	}
	.still { animation: none; } /* (the squeegee brings it in: no fade) */
</style>
