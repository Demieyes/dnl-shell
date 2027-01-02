<script lang="ts">
	// The opening title screen (game.titleScreen), in place of the feature-card intro: the game's
	// own scene full-bleed, the living logo top-centre, the character standing on the right facing
	// in, a themed loading bar that fills to 100 %, then "tap to continue". One screen, nothing to
	// read, straight into the game. Written for DNL Studios (Dec 2026).
	import { onMount } from 'svelte';

	import { getContext } from '../game/context';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game, maxWin } from '../game/gameConfig';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { stateUrlDerived, stateBet } from 'state-shared';
	import { features } from '../game/gameConfig';
	import { formatMoney, socialText } from './format';

	// A replay's start screen says what is being replayed: the mode, the base bet and its multiplier,
	// and what the round cost (Engine's Start Replay requirements).
	const replay = stateUrlDerived.replay();
	const replayMode = stateShellDerived.armedMode();
	const replayName = (features.find((feature) => feature.mode === replayMode.key)?.name ?? 'Base game').toUpperCase();
	// Engine's review (Dec 2026): the replay opens on a panel like their example, every figure in view: the mode, the base
	// bet, the cost multiplier, what the round cost, the payout multiplier and the win. The multipliers come from the
	// replay data the RGS returned (/bet/replay: payoutMultiplier, costMultiplier).
	// @ts-ignore the replay response carries the round's multipliers
	const replayData = stateBet.betToResume as { payoutMultiplier?: number; costMultiplier?: number } | null;
	const replayCost = Number(replayData?.costMultiplier) || replayMode.cost || 1;
	const replayPayout = Number(replayData?.payoutMultiplier) || 0;
	const replayModeLabel = replayMode.key.toUpperCase() === 'BASE' ? 'BASE' : replayName;
	const social = Boolean(stateShellDerived.jurisdiction().socialCasino);
	const times = (value: number) => `${value.toLocaleString('en-US', { maximumFractionDigits: 2 })}x`;
	import { stateRoad } from '../game/road.svelte';
	import SceneLife from './SceneLife.svelte';
	import { audio } from './audio';
	import LogoArt from './LogoArt.svelte';
	import RigFigure from './RigFigure.svelte';
	import { noAlphaVideo, openLater } from './preload';

	const context = getContext();
	const portrait = $derived(context.stateLayoutDerived.layoutType() === 'portrait');
	const scene = $derived(assetUrl(portrait ? 'background.base.portrait' : 'background.base') ?? assetUrl('background.base'));
	// iPhones and Safari draw a see-through clip in a solid box: there he is a moving picture, as beside the board
	// (a road game's clips are the trucker alone: the title shows the whole truck)
	const picture = noAlphaVideo && !game.road ? fileUrl('character/idle.webp') : undefined;
	const idle = game.road ? undefined : assetUrl('character.idle');
	const poster = assetUrl('character.poster');
	// titleScreen.caps 'symbol:<id>': one of the game's own round symbols at each end of the loading bar
	const capArt = game.titleScreen?.caps?.startsWith('symbol:') ? assetUrl(`symbol.${game.titleScreen.caps.slice(7)}`) : undefined;

	// The art is already in by now: the bar still runs up, so the screen reads as loading the game.
	let percent = $state(0);
	const done = $derived(percent >= 100);
	onMount(() => {
		openLater(); // everything the first spin does not need
		const startAt = performance.now();
		let frame = 0;
		const tick = (now: number) => {
			const t = Math.min(1, (now - startAt) / 1400);
			percent = Math.round(100 * (1 - (1 - t) ** 2));
			if (t < 1) frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});

	// The way out (game.titleScreen.exit 'sail'): a ship crosses the screen left to right and the title screen is
	// cut away along its main mast, so the board is already there behind it; nothing snaps.
	// the two feature films, looping in small framed cards (game.titleScreen.films)
	const films = game.titleScreen?.films
		? (game.intro?.callouts ?? []).flatMap((callout, index) => {
				const src = callout.video ? fileUrl(callout.video) : undefined;
				// the card's still stands in until the film plays (and stays, where a phone will not play it)
				return src ? [{ src, title: callout.title, poster: fileUrl(`cards/callout-${index + 1}.jpg`) }] : [];
			})
		: [];
	// game.titleScreen.signs: the labels are things from the game's world, not outlined pills (Dylan, 28 Dec 2026: "generic")
	const signs = game.titleScreen?.signs;
	const exit = game.titleScreen?.exit;
	const ship = exit?.style === 'sail' ? fileUrl('decor/ship.png') : undefined;
	let root: HTMLElement | undefined = $state();
	// the ship's own width to height, read from the picture once it has loaded
	let shipAspect = 1400 / 1500;
	if (ship) {
		const probe = new Image();
		probe.onload = () => probe.naturalHeight && (shipAspect = probe.naturalWidth / probe.naturalHeight);
		probe.src = ship;
	}
	let shipX = $state(0);
	let seam = $state(0);
	let shipW = $state(0);
	const sail = () => {
		const box = root!.getBoundingClientRect();
		shipW = box.height * 1.05 * shipAspect;
		const mast = exit?.mastAt ?? 0.536;
		const ms = exit?.ms ?? 1500;
		const startAt = performance.now();
		const tick = (now: number) => {
			const t = Math.min(1, (now - startAt) / ms);
			const e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
			shipX = -shipW + e * (box.width + shipW);
			seam = Math.max(0, shipX + mast * shipW);
			if (t < 1) requestAnimationFrame(tick);
			else stateShell.sailing = false;
		};
		seam = 0;
		shipX = -shipW;
		stateShell.sailing = true;
		requestAnimationFrame(tick);
	};

	const start = () => {
		if (!done || stateShell.sailing || driving) return;
		if (ship && root) sail();
		audio.play('sfx.confirm');
		audio.music('music.base');
		// Gear Jammer: the truck on the title comes straight at the player and the game is there as its lamps clear (harsh
		// review, 26 Dec 2026: it was a hard cut, and the truck turned up a moment late)
		const cab = game.road && !replay && !matchMedia('(prefers-reduced-motion: reduce)').matches && root?.querySelector('.hero')?.getBoundingClientRect();
		if (cab) {
			stateRoad.cab = { left: cab.left, top: cab.top, width: cab.width, height: cab.height };
			driving = true;
			void stateShellDerived.wipe(enter, true);
		} else if ((game.wipe?.doors || game.wipe?.curtains) && !replay && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
			// Ribbit Ronin: the doors shut over the title and he cuts them open on the game
			driving = true;
			void stateShellDerived.wipe(enter);
		} else enter();
	};
	/** the title's truck is on its way at the player */
	let driving = $state(false);
	const enter = () => {
		if (game.entrance?.style) stateShell.entering = true;
		stateShell.screen = 'game';
		// Picks up a round that was interrupted, if the RGS reported one.
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && start()} />

<button
	class:replaying={replay}
	bind:this={root}
	class="title intro"
	class:portrait
	class:leaving={stateShell.sailing}
	style:clip-path={stateShell.sailing ? `inset(0 0 0 ${seam}px)` : undefined}
	onclick={start} aria-label="{game.title}: {replay ? 'play the replay' : 'tap to continue'}">
	{#if scene && game.sceneLife?.title}
		<!-- the still picture and the moving one over it share one slow drift, so they always lie exactly on each other -->
		<div class="living"><img class="scene" src={scene} alt="" draggable="false" /><SceneLife src={scene} {portrait} title /></div>
	{:else if scene}<img class="scene" src={scene} alt="" draggable="false" />{/if}
	<div class="shade"></div>

	<div class="tlogo" style:--lwide={game.titleScreen?.logoWide}><LogoArt /></div>
	{#if game.titleScreen?.maxWin !== false}
		{#if signs}
			<div class="sign" style:--drop={signs.drop ?? 0}><img src={fileUrl(signs.max)} alt="Win up to {maxWin.toLocaleString('en-US')}x" draggable="false" /></div>
		{:else}
			<div class="max">WIN UP TO <b>{maxWin.toLocaleString('en-US')}x</b></div>
		{/if}
	{/if}

	{#if idle || poster}
		<div class="hero" class:rigged={Boolean(game.character?.rig)} class:left={game.character?.side === 'left'} class:gutter={Boolean(game.character?.fitGutter)} class:cropped={game.character?.cropped} class:truck={Boolean(game.road)} class:driving class:flip={Boolean(game.character?.flip)}>
			{#if portrait && game.titleScreen?.stand}<img class="stand" src={fileUrl(game.titleScreen.stand)} alt="" draggable="false" />{/if}
			{#if game.character?.rig}
				<RigFigure clips={['idle', 'idle3', 'idle', 'M1']} />
			{:else if picture}
				<img src={picture} alt="" draggable="false" />
			{:else if idle}
				<video src={idle} {poster} autoplay muted playsinline loop></video>
			{:else}
				<img src={poster} alt="" draggable="false" />
			{/if}
		</div>
	{/if}

	{#if films.length}
		<div class="films" class:column={game.titleScreen?.filmsColumn}>
			{#each films as film, i}
				<figure class="film" class:carved={Boolean(signs)}>
					<div class="screen">
					{#if signs}<i class="wood" style:border-image-source="url({fileUrl('ui/deck-frame.webp')})"></i>{/if}
					<!-- (the film is fetched once the game itself is in: until then its still stands there) -->
					<video src={percent >= 100 ? film.src : undefined} poster={film.poster} autoplay muted loop playsinline disablepictureinpicture preload="auto"></video>
					</div>
					{#if signs?.films[i]}<img class="tag" class:second={i % 2 === 1} src={fileUrl(signs.films[i])} alt={film.title} draggable="false" />{:else}<figcaption>{film.title}</figcaption>{/if}
				</figure>
			{/each}
		</div>
	{/if}

	<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={percent}>
		<span class="cap left" class:bubble={game.titleScreen?.caps === 'bubble'} style:background={capArt ? `center / 100% no-repeat url("${capArt}")` : undefined} style:box-shadow={capArt ? 'none' : undefined}></span>
		<div class="track">
			<div class="fill" style:width="{percent}%"></div>
			<span class="pct">{percent}%</span>
		</div>
		<span class="cap right" class:bubble={game.titleScreen?.caps === 'bubble'} style:background={capArt ? `center / 100% no-repeat url("${capArt}")` : undefined} style:box-shadow={capArt ? 'none' : undefined}></span>
	</div>
	{#if replay}
		<div class="replayCard" use:socialText={social}>
			<span class="pill">REPLAY</span>
			<h2>Bet Replay</h2>
			<dl>
				<div class="row"><dt>Mode</dt><dd class="gold">{replayModeLabel}</dd></div>
				<div class="rule"></div>
				<div class="row"><dt>Base Bet</dt><dd class="gold">{formatMoney(stateBet.betAmount)}</dd></div>
				<div class="row"><dt>Cost Multiplier</dt><dd class="gold">{times(replayCost)}</dd></div>
				<div class="row box"><dt>Total Bet Cost</dt><dd class="gold big">{formatMoney(stateBet.betAmount * replayCost)}</dd></div>
				<div class="rule"></div>
				<div class="row"><dt>Payout Multiplier</dt><dd class="green">{times(replayPayout)}</dd></div>
				<div class="row box"><dt>Total Win</dt><dd class="green big">{formatMoney(stateBet.betAmount * replayPayout)}</dd></div>
			</dl>
			<span class="startReplay" class:on={done}>{done ? '▶ Start Replay' : 'Loading…'}</span>
			<p class="note">This is a replay of a previous bet round. No bets will be placed.</p>
		</div>
	{:else}
		<span class="tap" class:on={done}>TAP TO CONTINUE</span>
	{/if}
</button>
{#if stateShell.sailing && ship}
	<div class="sea" aria-hidden="true">
		<div class="ship" style:width="{shipW}px" style:transform="translateX({shipX}px)">
			<img src={ship} alt="" draggable="false" />
		</div>
	</div>
{/if}

<style>
	/* the replay panel (Engine's example): a navy card with a gold rim, centred over the scene, sized to fit Popout S */
	.replayCard {
		/* never wider than the screen: it ran off both sides of every phone (DNL, Dec 2026) */
		--r: min(1.12vh, 1.44vw);
		box-sizing: border-box;
		position: absolute;
		left: 50%;
		top: 50%;
		transform: translate(-50%, -50%);
		z-index: 5;
		width: calc(64 * var(--r));
		padding: calc(3 * var(--r)) calc(5 * var(--r)) calc(2.4 * var(--r));
		border-radius: calc(2.4 * var(--r));
		background: rgba(22, 26, 52, 0.96);
		box-shadow: inset 0 0 0 calc(0.35 * var(--r)) #c9a43a, 0 calc(1 * var(--r)) calc(4 * var(--r)) rgba(0, 0, 0, 0.6);
		font-family: system-ui, 'Segoe UI', Roboto, sans-serif;
		text-align: center;
		cursor: pointer;
	}
	.pill {
		display: inline-block;
		padding: calc(0.5 * var(--r)) calc(2.6 * var(--r));
		border-radius: 999px;
		background: #ffd21f;
		color: #1a1406;
		font-weight: 800;
		font-size: calc(2.2 * var(--r));
		letter-spacing: 0.18em;
	}
	.replayCard h2 { margin: calc(1 * var(--r)) 0 calc(1.6 * var(--r)); font-size: calc(4.6 * var(--r)); font-weight: 800; color: #fff; }
	.replayCard dl { margin: 0; padding: calc(1.2 * var(--r)) calc(2.2 * var(--r)); border-radius: calc(1.6 * var(--r)); background: rgba(10, 13, 32, 0.85); }
	.replayCard .row { display: flex; justify-content: space-between; align-items: center; padding: calc(0.9 * var(--r)) calc(1 * var(--r)); font-size: calc(2.5 * var(--r)); }
	.replayCard .row.box { margin: calc(0.4 * var(--r)) 0; border-radius: calc(1 * var(--r)); background: rgba(70, 64, 40, 0.55); }
	.replayCard dt { color: #b6bccd; }
	.replayCard dd { margin: 0; font-weight: 800; }
	.replayCard .gold { color: #ffd21f; }
	.replayCard .green { color: #46d36b; }
	.replayCard .big { font-size: calc(3.1 * var(--r)); }
	.replayCard .rule { height: 1px; margin: calc(0.8 * var(--r)) 0; background: rgba(255, 255, 255, 0.14); }
	.startReplay {
		display: block;
		margin: calc(2 * var(--r)) 0 calc(1 * var(--r));
		padding: calc(1.5 * var(--r));
		border-radius: calc(1.6 * var(--r));
		background: rgba(255, 210, 31, 0.35);
		color: #1a1406;
		font-weight: 800;
		font-size: calc(3.2 * var(--r));
		transition: background 200ms;
	}
	.startReplay.on { background: linear-gradient(90deg, #ffd21f, #ffa20a); }
	.replayCard .note { margin: 0; font-size: calc(1.8 * var(--r)); color: #8f96ab; }
	/* the replay panel takes the middle of the screen: the title, max-win badge and loading bar step aside */
	.title.replaying .tlogo, .title.replaying .max, .title.replaying .sign, .title.replaying .bar, .title.replaying .films { display: none; }


	.leaving { pointer-events: none; }
	.films {
		position: absolute;
		left: 2.5vw;
		top: 30vh;
		width: min(20vw, 27vh);
		display: grid;
		gap: 7vh;
		animation: rise 800ms 450ms cubic-bezier(0.2, 0.9, 0.3, 1) both;
	}
	.portrait .films { left: 4vw; right: 4vw; top: 22.5vh; width: auto; grid-template-columns: 1fr 1fr; gap: 4vw; }
	/* game.titleScreen.filmsColumn: on a phone the two films stand in a column at the left, below the win line, so
	   they never cover the character's face (Dylan, Vampire Husband, Dec 2026) */
	.portrait .films.column { left: 3vw; right: auto; top: 31vh; width: min(31vw, 20vh); grid-template-columns: 1fr; gap: 3vh; }
	.portrait:has(.films.column) .hero { right: -13vw; }
	/* in the column each film's label takes its own room below it, so the next film never covers it (Dylan, Dec 2026) */
	.portrait .films.column .film figcaption { position: relative; top: auto; left: auto; transform: none; display: block; width: fit-content; margin: 1.2vmin auto 0; }
	.portrait .films.column { gap: 2.2vh; }
	.film { position: relative; margin: 0; }
	/* too short a window for them (a small pop-out): the title screen keeps to logo, hero and bar */
	@media (max-height: 360px) { .films { display: none; } }
	.film video {
		display: block;
		background: #1a0c04;
		width: 100%;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		border-radius: 0.8vmin;
		box-shadow: 0 0 0 0.35vmin #f2b53a, 0 0 0 0.8vmin #4a2810, 0 0 0 1vmin #1a0c04, 0 1vmin 2.4vmin rgba(0, 0, 0, 0.5);
	}
	.film video::-webkit-media-controls,
	.film video::-webkit-media-controls-start-playback-button,
	.film video::-webkit-media-controls-overlay-play-button { display: none !important; -webkit-appearance: none; }
	.film figcaption {
		position: absolute;
		left: 50%;
		top: calc(100% + 1.4vmin);
		transform: translateX(-50%);
		padding: 0.25em 0.9em;
		border-radius: 1em;
		background: #2a1608;
		border: 0.3vmin solid #f2b53a;
		color: #ffe9a8;
		font-family: var(--words, 'Titan One'), sans-serif;
		font-size: max(8px, 1.9vmin);
		letter-spacing: 0.05em;
		white-space: nowrap;
		text-transform: uppercase;
	}
	.sea { position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 60; }
	.ship { position: absolute; left: 0; bottom: -3%; height: 105%; will-change: transform; }
	.ship img { width: 100%; height: 100%; display: block; transform-origin: 50% 88%; animation: dnl-ship-roll 1.1s ease-in-out infinite alternate; filter: drop-shadow(0 0.6vh 1.2vh rgba(0, 0, 0, 0.35)); }
	@keyframes dnl-ship-roll { from { transform: rotate(-1.6deg) translateY(0); } to { transform: rotate(1.4deg) translateY(-1.2%); } }
	.title {
		position: absolute;
		inset: 0;
		padding: 0;
		border: 0;
		overflow: hidden;
		background: #0a0d18;
		color: #fff;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
		font-family: var(--label, 'Germania One'), var(--words, 'Titan One'), sans-serif;
		/* one unit: a 100th of the screen's short side */
		--t: min(1vh, 1.78vw);
	}
	.portrait { --t: min(0.56vh, 1vw); }

	.scene {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		animation: drift 24s ease-in-out infinite alternate;
	}
	.living { position: absolute; inset: 0; animation: drift 24s ease-in-out infinite alternate; }
	.living .scene { animation: none; }
	@keyframes drift {
		from { transform: scale(1.04) translateX(-0.6%); }
		to { transform: scale(1.08) translateX(0.6%); }
	}
	/* darker at the foot so the bar and the words read */
	.shade {
		position: absolute;
		inset: 0;
		background: linear-gradient(to bottom, rgba(6, 8, 20, 0.15), rgba(6, 8, 20, 0) 35%, rgba(6, 8, 20, 0) 62%, rgba(6, 8, 20, 0.6));
	}

	.tlogo {
		position: absolute;
		left: 50%;
		top: 3vh;
		width: calc(var(--lwide, 66) * var(--t));
		transform: translateX(-50%);
		filter: drop-shadow(0 calc(1 * var(--t)) calc(2 * var(--t)) rgba(0, 0, 0, 0.6));
		animation: pop 700ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	.max {
		position: absolute;
		left: 50%;
		top: calc(3vh + 36 * var(--t));
		transform: translateX(-50%);
		padding: calc(0.8 * var(--t)) calc(3 * var(--t));
		border-radius: 999px;
		background: rgba(20, 10, 4, 0.72);
		box-shadow: 0 0 0 calc(0.35 * var(--t)) #f2b53a;
		font-size: calc(3.4 * var(--t));
		letter-spacing: 0.04em;
		white-space: nowrap;
		animation: pop 700ms 150ms cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}
	/* a board on two ropes: it hangs from behind the logo and swings a little */
	.sign { position: absolute; left: 50%; top: calc(3vh + (35.6 + var(--drop, 0)) * var(--t)); width: calc(48 * var(--t)); margin-left: calc(-24 * var(--t)); animation: pop 700ms 150ms cubic-bezier(0.34, 1.56, 0.64, 1) both; }
	.sign img { display: block; width: 100%; height: auto; transform-origin: 50% -30%; animation: swing 4.6s ease-in-out infinite; filter: drop-shadow(0 calc(0.8 * var(--t)) calc(1 * var(--t)) rgba(10, 2, 14, 0.55)); }
	.tlogo { z-index: 1; }
	@keyframes swing { 0%, 100% { transform: rotate(-1.1deg); } 50% { transform: rotate(1.1deg); } }
	/* the films in the game board's own carved frame, their names on torn potion labels tied under it */
	.screen { position: relative; }
	.film.carved video { border-radius: 0; box-shadow: none; }
	.wood { position: absolute; z-index: 1; inset: calc(var(--w) * -0.62); --w: 2.7vmin; border: var(--w) solid transparent; border-image-slice: 150; border-image-width: 1.75; pointer-events: none; }
	.film.carved { filter: drop-shadow(0 0.9vmin 1.4vmin rgba(10, 2, 14, 0.6)); }
	.tag { position: relative; z-index: 0; display: block; width: 88%; margin: 0.2vmin auto 0; transform-origin: 50% 0; animation: swing 3.9s ease-in-out infinite; }
	.tag.second { animation-duration: 4.4s; animation-delay: -1.7s; }
	.films:has(.carved) { gap: 2.6vh; top: 23vh; left: 3vw; }
	.portrait .films.column:has(.carved) { gap: 1.4vh; top: max(31vh, calc(3vh + 59 * var(--t))); }
	.portrait .carved .wood { --w: 2.4vmin; }
	@media (prefers-reduced-motion: reduce) { .sign img, .tag { animation: none; } }
	.max b { font-weight: 400; color: #ffd24a; }

	/* the character stands on the right, feet below the bottom edge, facing in */
	.hero {
		position: absolute;
		right: 2vw;
		bottom: -14vh;
		height: 104vh;
		aspect-ratio: 900 / 1400;
		animation: rise 800ms 200ms cubic-bezier(0.2, 0.9, 0.3, 1) both;
	}
	/* a character who lives on the left of the board stands on the left here too, facing the films (studio rule: he
	   looks into the game); one cut off at the legs melts into the grass on a phone instead of ending in a line */
	.hero.left { right: auto; left: 0; }
	/* on a squarer screen she leaves the logo and the sign clear */
	.title:not(.portrait) .hero.gutter { height: min(104vh, 74vw); }
	.title:has(.hero.left) .films { left: auto; right: 2.5vw; }
	.portrait .hero.left { right: auto; left: -8vw; }
	.portrait:has(.hero.left) .films.column { left: auto; right: 3vw; }
	.portrait .hero.cropped { bottom: 8vh; mask-image: linear-gradient(#000 86%, transparent 99%); }
	.title.portrait:has(.hero.rigged) .films.column { top: max(35vh, calc(3vh + 70 * var(--t))); }
	/* (the live rig fills its box to the hat: on a phone she is kept below the sign) */
	.title.portrait .hero.rigged { height: 50vh; bottom: 13vh; left: -14vw; }
	.hero.flip { scale: -1 1; }
	.hero video,
	.hero img {
		position: absolute;
		inset: auto 0 0 0;
		width: 100%;
		height: auto;
	}
	.hero .stand { left: 50%; width: 92%; bottom: -5.5%; translate: -50% 0; }
	.portrait .hero { right: -10vw; bottom: 14vh; height: 60vh; }

	.bar {
		position: absolute;
		left: 50%;
		bottom: calc(14 * var(--t));
		display: flex;
		align-items: center;
		width: calc(64 * var(--t));
		transform: translateX(-50%);
	}
	.portrait .bar { width: calc(84 * var(--t)); bottom: calc(17 * var(--t)); }
	.track {
		position: relative;
		flex: 1;
		height: calc(5.2 * var(--t));
		border-radius: calc(1 * var(--t));
		overflow: hidden;
		background: linear-gradient(180deg, #2a1608, #4a2a12);
		box-shadow: inset 0 0 0 calc(0.45 * var(--t)) #f2b53a, inset 0 0 0 calc(0.9 * var(--t)) #2a1608, 0 calc(0.6 * var(--t)) calc(1.6 * var(--t)) rgba(0, 0, 0, 0.6);
	}
	.fill {
		position: absolute;
		inset: calc(0.9 * var(--t)) auto calc(0.9 * var(--t)) calc(0.9 * var(--t));
		max-width: calc(100% - 1.8 * var(--t));
		border-radius: calc(0.5 * var(--t));
		background:
			repeating-linear-gradient(115deg, rgba(255, 255, 255, 0.38) 0 calc(0.8 * var(--t)), transparent calc(0.8 * var(--t)) calc(3.8 * var(--t))),
			linear-gradient(180deg, #ffe58a, #f6b52e 55%, #c97c10);
		background-size: calc(7.6 * var(--t)) 100%, 100% 100%;
		animation: run 0.9s linear infinite;
	}
	@keyframes run {
		to { background-position: calc(7.6 * var(--t)) 0, 0 0; }
	}
	.pct {
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		font-size: calc(3.4 * var(--t));
		-webkit-text-stroke: calc(0.5 * var(--t)) #2a1608;
		paint-order: stroke fill;
	}
	/* round iron caps with a gold boss at each end, like the frame's shields */
	.cap {
		flex: none;
		width: calc(8 * var(--t));
		height: calc(8 * var(--t));
		margin: 0 calc(-2 * var(--t));
		border-radius: 50%;
		z-index: 1;
		background: radial-gradient(circle, #fff3c0 0 14%, #f2b53a 15% 26%, #8a4a12 27% 32%, #e7e2d6 33% 52%, #c0281e 53% 70%, #e7e2d6 71% 84%, #5a3418 85%);
		box-shadow: 0 0 0 calc(0.4 * var(--t)) #2a1608, 0 calc(0.5 * var(--t)) calc(1.2 * var(--t)) rgba(0, 0, 0, 0.6);
	}
	.cap.bubble { background: radial-gradient(circle at 34% 28%, #fff 0 9%, transparent 16%), radial-gradient(circle at 66% 72%, rgba(255, 255, 255, 0.55) 0 5%, transparent 14%), radial-gradient(circle at 42% 38%, #ffb3ea 0, #ff4fc0 45%, #a3127e 78%, #ff8fdc 92%, #6d0a55 100%); }

	.tap {
		position: absolute;
		left: 0;
		right: 0;
		bottom: calc(5 * var(--t));
		font-size: calc(5 * var(--t));
		letter-spacing: 0.04em;
		text-align: center;
		-webkit-text-stroke: calc(0.7 * var(--t)) #1a0c04;
		paint-order: stroke fill;
		text-shadow: 0 calc(0.5 * var(--t)) 0 #1a0c04;
		opacity: 0;
		transition: opacity 300ms;
	}
	.portrait .tap { bottom: calc(8 * var(--t)); }
	.tap.on {
		opacity: 1;
		animation: pulse 1.5s ease-in-out infinite;
	}

	@keyframes pop {
		from { transform: translateX(-50%) scale(0.6); opacity: 0; }
	}
	@keyframes rise {
		from { transform: translateY(12vh); opacity: 0; }
	}
	@keyframes pulse {
		50% { transform: scale(1.06); }
	}
	/* Gear Jammer: the truck stands on the road straight below the logo on every screen, between it and the bar
	   (Dylan, 25 Dec 2026); the poster is 900 x 1600 with
	   the truck and him in its 14..860 by 804..1454, which is all this box shows */
	.title:has(.hero.truck) { --lw: calc(56 * var(--t)); --bar: calc(21 * var(--t)); }
	.title:has(.hero.truck) .tlogo { width: var(--lw); top: 2vh; }
	.title:has(.hero.truck) .max { top: calc(2vh + 0.545 * var(--lw)); z-index: 2; }
	.title .hero.truck, .title.portrait .hero.truck {
		--top: calc(2vh + 0.7 * var(--lw));
		--h: min(calc(100vh - var(--top) - var(--bar)), 93vw * 650 / 846);
		left: 50%; right: auto; top: calc(var(--top) + (100vh - var(--top) - var(--bar) - var(--h)) * 0.55); bottom: auto;
		height: var(--h); width: calc(var(--h) * 846 / 650); aspect-ratio: auto; transform: translateX(-46%);
	}
	/* its two films (filmed from the game itself): one on each side of the truck, or in a row over it on an upright screen */
	.title:not(.portrait):has(.hero.truck) .films { left: 3vw; right: 3vw; top: auto; bottom: calc(25 * var(--t)); width: auto; grid-template-columns: repeat(2, min(27vw, 46vh)); justify-content: space-between; gap: 0; }
	.title.portrait:has(.hero.truck) { --film: min(44vw, 24vh); }
	.title.portrait:has(.hero.truck):has(.films) .hero.truck { --top: calc(2vh + 0.7 * var(--lw) + var(--film) * 0.625 + 6.5vh); }
	.title.portrait:has(.hero.truck) .films { left: 50%; right: auto; translate: -50% 0; top: calc(2vh + 0.7 * var(--lw)); width: max-content; grid-template-columns: repeat(2, var(--film)); gap: 4vw; }
	.title:has(.hero.truck) .film figcaption { font-size: max(8px, 2.1vmin); letter-spacing: 0.02em; }
	.title .hero.truck { animation-name: arrive; }
	.title .hero.truck.driving { visibility: hidden; }
	@keyframes arrive { from { opacity: 0; scale: 0.7; } }
	.title .hero.truck img { inset: auto; position: absolute; left: -1.65%; top: -123.7%; width: 106.4%; height: 246.2%; max-width: none; }
	.title.portrait:has(.hero.truck) { --lw: calc(88 * var(--t)); --bar: calc(25 * var(--t)); }
	.title.portrait .hero.truck { transform: translateX(-50%); }
	.title:not(.portrait):has(.hero.truck) .bar { bottom: calc(10.5 * var(--t)); }
</style>
