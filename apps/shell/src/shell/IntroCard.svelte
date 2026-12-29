<script lang="ts">
	// The start screen, laid out as on the first Vampire Husband build: the scene blurred
	// and darkened behind; logo, max win, volatility, the special symbols, "press to
	// continue" and the DNL mark in the middle; a framed card for each of two features,
	// either side on wide screens and in a row underneath on upright ones.
	// The press is also the first user gesture, which is what lets the browser start the music.
	import LogoArt from './LogoArt.svelte';
	import { studioName } from 'virtual:dnl-assets';
	import { getContext } from '../game/context';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game, maxWin, symbolIds } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import PaintedNumber from './PaintedNumber.svelte';
	import { audio } from './audio';

	const context = getContext();
	const portrait = $derived(context.stateLayoutDerived.layoutType() === 'portrait' || context.stateLayoutDerived.layoutType() === 'tablet');
	const backdrop = $derived(assetUrl(portrait ? 'background.base.portrait' : 'background.base'));
	const logo = assetUrl('title.logo');
	const studio = assetUrl('title.studio');
	const frame = assetUrl('decor.cardframe');
	const plaqueArt = assetUrl('frame.plaque');
	const wild = assetUrl('symbol.W');
	const bonus = assetUrl(`symbol.${game.bonus.triggerSymbol}`);
	const topSymbol = assetUrl(`symbol.${symbolIds.find((id) => id.startsWith('H')) ?? 'H1'}`);
	const volatility = game.intro.volatility ?? 4;

	// a live card's multiplier climbs through its steps, holds at the top for three beats, then climbs again
	let tick = $state(0);
	const HOLD = 3;
	$effect(() => {
		const timer = setInterval(() => (tick += 1), 900);
		return () => clearInterval(timer);
	});

	const start = () => {
		audio.play('sfx.confirm');
		audio.music('music.base');
		stateShell.screen = 'game';
		// Picks up a round that was interrupted, if the RGS reported one.
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && start()} />

{#snippet callout(index: number)}
	{@const item = game.intro.callouts[index]}
	{@const lettering = item.featureSlot ? (assetUrl(`title.deck.${item.featureSlot}`) ?? assetUrl(`title.feature.${item.featureSlot}`)) : undefined}
	{@const picture = item.featureSlot ? (assetUrl(`card.deck.${item.featureSlot}`) ?? assetUrl(`card.feature.${item.featureSlot}`)) : assetUrl(`card.callout.${index + 1}`)}
	{@const bare = Boolean(item.video && fileUrl(item.video))}
	<div class="card" class:bare class:framed={Boolean(frame) && !bare} style:background-image={frame && !bare ? `url("${frame}")` : undefined}>
		{#if lettering}
			<img class="title" src={lettering} alt={item.title} draggable="false" />
		{:else}
			<h2>{item.title}</h2>
		{/if}
		{#if item.live}
			{@const live = item.live}
			{@const strip = live.strip ? game.life?.strips?.[live.strip] : undefined}
			{@const stripSrc = strip ? fileUrl(strip.src) : undefined}
			{@const step = live.count ? Math.min(tick % (live.count.length + HOLD), live.count.length - 1) : 0}
			{@const grow = live.count ? 0.78 + 0.2 * (step / (live.count.length - 1)) : 1}
			<div class="live" class:counting={Boolean(live.count)}>
				{#if strip && stripSrc}
					<span class="fire" style:--grow={grow} style:aspect-ratio={strip.size[0] / strip.size[1]}>
						<img src={stripSrc} alt="" draggable="false" style:width="{strip.frames * 100}%" style:--frames={strip.frames} style:animation-duration="{strip.frames / (strip.fps ?? 14)}s" />
					</span>
				{:else}
					<div class="disc" style:background-image={picture ? `url("${picture}")` : undefined}></div>
					{#if live.flame}<span class="burn" style:background-image="url({fileUrl(live.flame)})"></span>{/if}
				{/if}
				{#if live.symbol}
					<img class="piece" src={assetUrl(`symbol.${live.symbol}`)} alt="" draggable="false" />
					{#if live.tag}<b class="tag"><PaintedNumber text={live.tag} height="calc(var(--s) * 3.4)" /></b>{/if}
				{/if}
				{#if live.count}
					<div class="plaque" class:art={Boolean(plaqueArt)} style:background-image={plaqueArt ? `url("${plaqueArt}")` : undefined}>
						{#if live.label && !plaqueArt}<small>{live.label}</small>{/if}
						{#key step}
							<b class="count" class:top={step === live.count.length - 1}><PaintedNumber text={`x${live.count[step]}`} height="calc(var(--s) * 3.6)" /></b>
							{#each Array(6) as _, k}<i class="burst" style:--a="{k * 60 + 20}deg"></i>{/each}
						{/key}
					</div>
				{/if}
			</div>
		{:else if item.video && fileUrl(item.video)}
			<!-- a video card: the feature's own card art, moving, shown whole (never cropped into a circle) -->
			<video class="vid" src={fileUrl(item.video)} poster={picture} autoplay muted loop playsinline disablepictureinpicture></video>
		{:else if picture}<img class="pic" src={picture} alt="" draggable="false" />{/if}
		<p>{item.line}</p>
	</div>
{/snippet}

<button class="intro" class:portrait onclick={start} aria-label="{game.title}: press to continue">
	{#if backdrop}<div class="backdrop" style:background-image="url({backdrop})"></div>{/if}

	{#if !portrait}<div class="side l">{@render callout(0)}</div>{/if}

	<div class="mid">
		{#if logo}
			<div class="logo"><LogoArt /></div>
		{:else}
			<h1>{game.title}</h1>
		{/if}
		<div class="max"><span>MAX WIN</span><b>{maxWin.toLocaleString('en-US')}x</b></div>
		{#if topSymbol}
			<div class="vol" aria-label="Volatility {volatility} of 5" role="img">
				{#each Array(5) as _, index}<img class:off={index >= volatility} src={topSymbol} alt="" draggable="false" />{/each}
			</div>
		{/if}
		<div class="row">
			{#if wild}<i><img src={wild} alt="" draggable="false" /></i>{/if}
			{#if bonus}<img class="b" src={bonus} alt="" draggable="false" />{/if}
			{#if wild}<i><img src={wild} alt="" draggable="false" /></i>{/if}
		</div>
		{#if portrait}
			<div class="pair">{@render callout(0)}{@render callout(1)}</div>
		{/if}
		<div class="go press">PRESS TO CONTINUE</div>
		{#if studio}<img class="studio" src={studio} alt={studioName} draggable="false" />{/if}
	</div>

	{#if !portrait}<div class="side r">{@render callout(1)}</div>{/if}
</button>

<style>
	.intro {
		position: absolute;
		inset: 0;
		display: grid;
		grid-template-columns: auto auto auto;
		justify-content: center;
		align-items: center;
		column-gap: calc(var(--s) * 5);
		padding: 0;
		border: 0;
		color: #fff;
		text-align: center;
		font-family: 'Titan One', 'Rubik', sans-serif;
		background: #0a0716;
		overflow: hidden;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
		z-index: 40;
		--s: min(1vw, 1.78vh);
	}
	.intro.portrait {
		grid-template-columns: auto;
		--s: min(2.15vw, 1.02vh);
	}
	.intro > * {
		position: relative;
	}

	.backdrop {
		position: absolute;
		inset: -4%;
		background: center / cover no-repeat;
		filter: blur(calc(var(--s) * 1.1)) brightness(0.34) saturate(0.9);
	}

	.mid {
		display: grid;
		justify-items: center;
		width: calc(var(--s) * 36);
	}
	.portrait .mid {
		width: calc(var(--s) * 44);
	}

	.logo {
		width: calc(var(--s) * 33);
		max-width: 100%;
		filter: drop-shadow(0 6px 14px #000a);
	}
	h1 {
		margin: 0;
		font-size: calc(var(--s) * 6);
		font-weight: 400;
	}

	.max {
		margin-top: calc(var(--s) * 0.6);
		display: grid;
		gap: calc(var(--s) * 0.3);
	}
	.max span {
		font-size: calc(var(--s) * 1.9);
		letter-spacing: 0.06em;
		text-shadow: 0 2px 0 #000;
	}
	.max b {
		font-weight: 400;
		font-size: calc(var(--s) * 5);
		line-height: 1;
		color: #ffd21f;
		-webkit-text-stroke: calc(var(--s) * 0.16) #8a1206;
		paint-order: stroke fill;
		text-shadow: 0 calc(var(--s) * 0.4) 0 #8a1206, 0 0 calc(var(--s) * 2) #ffb30066;
	}

	.vol {
		display: flex;
		gap: calc(var(--s) * 0.3);
		margin-top: calc(var(--s) * 0.9);
	}
	.vol img {
		width: calc(var(--s) * 2.9);
		height: calc(var(--s) * 2.9);
	}
	.vol img.off {
		filter: brightness(0);
		opacity: 0.75;
	}

	.row {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: calc(var(--s) * 1);
		margin-top: calc(var(--s) * 1.6);
	}
	.row i {
		display: block;
		width: calc(var(--s) * 9);
		height: calc(var(--s) * 9);
		animation: bob 2.6s ease-in-out infinite;
	}
	.row i:last-child {
		animation-delay: -1.3s;
	}
	.row img {
		width: 100%;
		height: 100%;
		object-fit: contain;
		display: block;
	}
	.row .b {
		width: calc(var(--s) * 11.5);
		height: calc(var(--s) * 11.5);
		animation: pulse 2.2s ease-in-out infinite;
	}

	.pair {
		display: flex;
		justify-content: center;
		gap: calc(var(--s) * 1.6);
		margin-top: calc(var(--s) * 1.8);
	}

	.card {
		position: relative;
		width: calc(var(--s) * 25);
		aspect-ratio: 600 / 906;
		background: center / 100% 100% no-repeat;
		display: grid;
		grid-template-rows: auto 1fr auto;
		justify-items: center;
		align-items: center;
		padding: calc(var(--s) * 6.4) calc(var(--s) * 3.4) calc(var(--s) * 4.6);
		filter: drop-shadow(0 calc(var(--s) * 1) calc(var(--s) * 2) #000c);
	}
	/* a card without frame art: a hot coal of a card, a gold-to-red edge, firelight from below that breathes */
	.card:not(.framed) {
		background:
			radial-gradient(120% 60% at 50% 100%, rgba(255, 110, 20, 0.55), rgba(255, 70, 10, 0) 70%) padding-box,
			linear-gradient(#3a0d0a, #1a0606) padding-box,
			linear-gradient(165deg, #fff1a0, #ffb21e 30%, #ff5a14 65%, #a3160a) border-box;
		border: calc(var(--s) * 0.45) solid transparent;
		border-radius: calc(var(--s) * 2.2);
		padding: calc(var(--s) * 3);
		overflow: visible;
	}
	.card:not(.framed)::after {
		content: '';
		position: absolute;
		inset: calc(var(--s) * -0.45);
		border-radius: calc(var(--s) * 2.2);
		box-shadow: 0 0 calc(var(--s) * 2.4) calc(var(--s) * 0.3) rgba(255, 120, 20, 0.7);
		animation: heat 1.6s ease-in-out infinite alternate;
		pointer-events: none;
	}
	@keyframes heat {
		from { opacity: 0.35; }
		to { opacity: 1; }
	}
	.portrait .card {
		width: calc(var(--s) * 20.5);
		padding: calc(var(--s) * 5.2) calc(var(--s) * 2.8) calc(var(--s) * 3.8);
	}
	.card .title {
		width: 100%;
		height: calc(var(--s) * 8);
		object-fit: contain;
		animation: float 3.8s ease-in-out infinite;
	}
	.portrait .card h2 {
		font-size: calc(var(--s) * 2.1);
	}
	.portrait .live .fire {
		width: 92%;
	}
	.portrait .live .tag {
		scale: 0.72;
	}
	.portrait .card .title {
		height: calc(var(--s) * 6.4);
	}
	/* the title in the logo's fire colours, with the logo's dark edge */
	/* the card's name always reads in front of its live fire */
	.card h2,
	.card .title {
		position: relative;
		z-index: 3;
	}
	.card h2 {
		margin: 0;
		font-size: calc(var(--s) * 3.1);
		font-weight: 400;
		line-height: 1.05;
		text-align: center;
		text-transform: uppercase;
		background: linear-gradient(to bottom, #fff7b0 10%, #ffd21f 40%, #ff8a14 75%, #e8401a);
		-webkit-background-clip: text;
		background-clip: text;
		color: transparent;
		-webkit-text-stroke: calc(var(--s) * 0.22) #4a0e04;
		paint-order: stroke fill;
		filter: drop-shadow(0 calc(var(--s) * 0.35) 0 #4a0e04);
		animation: float 3.8s ease-in-out infinite;
	}
	/* a video card stands on its own, with no panel: title on one line at the same height on every card, the clip,
	   a clear gap, then the line */
	.card.bare {
		aspect-ratio: auto;
		background: none;
		border: 0;
		padding: 0;
		grid-template-rows: calc(var(--s) * 4.2) auto auto;
		align-content: start;
		row-gap: calc(var(--s) * 1.6);
		filter: drop-shadow(0 calc(var(--s) * 0.6) calc(var(--s) * 1.4) #000d);
	}
	.card.bare::after {
		display: none;
	}
	.card.bare h2 {
		white-space: nowrap;
		align-self: end;
	}
	.portrait .card.bare {
		padding: 0;
		grid-template-rows: calc(var(--s) * 3) auto auto;
		row-gap: calc(var(--s) * 1.3);
	}
	.portrait .card.bare h2 {
		font-size: calc(var(--s) * 2.3);
	}
	/* room for three lines on every card, so cards side by side (or either side of the logo) sit level */
	.card.bare p {
		align-self: start;
		min-height: 4.5em;
	}
	.card .pic {
		width: calc(var(--s) * 12.5);
		height: calc(var(--s) * 12.5);
		border-radius: 50%;
		object-fit: cover;
		box-shadow: 0 0 0 calc(var(--s) * 0.35) #e6a52a, 0 0 calc(var(--s) * 2) #000a;
	}
	.card .vid {
		width: 100%;
		aspect-ratio: 16 / 10;
		object-fit: contain;
		border-radius: calc(var(--s) * 0.8);
		box-shadow: 0 0 0 calc(var(--s) * 0.3) #e6a52a, 0 0 calc(var(--s) * 2) #000a;
		background: #000;
		pointer-events: none;
	}
	/* a live card: the circle holds moving game pieces that break out over its rim */
	.card .live {
		position: relative;
		width: calc(var(--s) * 12.5);
		height: calc(var(--s) * 12.5);
	}
	.portrait .card .live {
		width: calc(var(--s) * 10);
		height: calc(var(--s) * 10);
	}
	.live .disc {
		position: absolute;
		inset: 0;
		border-radius: 50%;
		background: radial-gradient(#5a1a0c, #1a0605 70%) center / cover;
		box-shadow: 0 0 0 calc(var(--s) * 0.35) #e6a52a, 0 0 calc(var(--s) * 2) #000a, inset 0 0 calc(var(--s) * 3) #000c;
		filter: brightness(0.7) saturate(1.2);
	}
	.live .burn {
		position: absolute;
		left: -12%;
		right: -12%;
		bottom: 4%;
		height: 66%;
		background-size: 600% 100%;
		background-repeat: no-repeat;
		animation: burn 0.54s steps(6) infinite;
		filter: drop-shadow(0 0 calc(var(--s) * 1.2) #ff6a00aa);
	}
	.live .piece {
		position: absolute;
		left: 17%;
		width: 66%;
		bottom: 14%;
		object-fit: contain;
		transform-origin: 50% 100%;
		animation: hop 1.8s ease-in-out infinite;
		filter: drop-shadow(0 calc(var(--s) * 0.6) calc(var(--s) * 0.6) #000a);
	}
	/* the fire strip: stands on the bottom of the scene, wider than it, and grows with the count */
	.live .fire {
		position: absolute;
		left: 50%;
		bottom: -2%;
		width: 92%;
		overflow: hidden;
		transform: translateX(-50%) scale(var(--grow));
		transform-origin: 50% 100%;
		transition: transform 380ms cubic-bezier(0.3, 1.6, 0.5, 1);
	}
	.live .fire img {
		position: absolute;
		left: 0;
		bottom: 0;
		height: 100%;
		max-width: none;
		animation: card-burn steps(var(--frames)) infinite;
	}
	@keyframes card-burn {
		from { transform: translateX(0); }
		to { transform: translateX(-100%); }
	}
	/* the board's fire plaque, in small */
	.live .plaque {
		position: absolute;
		left: 50%;
		top: 50%;
		transform: translate(-50%, -38%);
		min-width: 92%;
		padding: calc(var(--s) * 0.6) calc(var(--s) * 1.2) calc(var(--s) * 0.9);
		border-radius: calc(var(--s) * 1.4);
		background: rgba(28, 12, 8, 0.9);
		border: calc(var(--s) * 0.4) solid #ff8a1e;
		box-shadow: 0 0 calc(var(--s) * 1.8) rgba(255, 110, 20, 0.8);
		display: grid;
		justify-items: center;
	}
	/* the game's painted sign: the number sits in its window */
	.live .plaque.art {
		width: 118%;
		min-width: 0;
		aspect-ratio: 2;
		padding: 0;
		padding-top: 21%;
		border: 0;
		border-radius: 0;
		background: center / 100% 100% no-repeat;
		box-shadow: none;
		filter: drop-shadow(0 calc(var(--s) * 0.5) calc(var(--s) * 0.8) #000a);
		align-content: start;
	}
	.live .plaque small {
		font-size: calc(var(--s) * 1.25);
		letter-spacing: 0.18em;
		color: #ffd27a;
	}
	.live .plaque .count {
		display: block;
		animation: tickup 0.9s ease-out both;
	}
	.live .plaque .count.top {
		animation: tickup 0.9s ease-out both, shake 0.3s linear 0.25s 2;
	}
	.live .burst {
		position: absolute;
		left: 50%;
		top: 55%;
		width: calc(var(--s) * 0.9);
		aspect-ratio: 1;
		border-radius: 50%;
		background: radial-gradient(circle, #fff6c8, #ffb12e 50%, rgba(255, 90, 20, 0) 75%);
		animation: burst 0.7s ease-out both;
		pointer-events: none;
	}
	@keyframes burst {
		from { transform: translate(-50%, -50%) rotate(var(--a)) translateX(0) scale(1.2); opacity: 1; }
		to { transform: translate(-50%, -50%) rotate(var(--a)) translateX(calc(var(--s) * 7)) scale(0.2); opacity: 0; }
	}
	@keyframes shake {
		0%, 100% { translate: 0 0; }
		25% { translate: calc(var(--s) * -0.4) 0; }
		75% { translate: calc(var(--s) * 0.4) 0; }
	}
	.live .tag,
	.live > .count {
		position: absolute;
		left: 0;
		right: 0;
		text-align: center;
		font-family: 'Titan One', sans-serif;
		font-weight: 400;
		color: #ffb81f;
		-webkit-text-stroke: calc(var(--s) * 0.32) #5a1206;
		paint-order: stroke fill;
		text-shadow: 0 0 calc(var(--s) * 1.4) #ff5a00;
	}
	.live > .count {
		top: 40%;
		font-size: calc(var(--s) * 5.4);
		color: #fff4d6;
		-webkit-text-stroke: calc(var(--s) * 0.5) #4a0e04;
		line-height: 1;
		animation: tickup 0.9s ease-out both;
	}
	.live .tag {
		bottom: -6%;
		z-index: 2;
		font-size: calc(var(--s) * 2.6);
		color: #fff4d6;
		animation: float 2.4s ease-in-out infinite;
	}
	@keyframes burn {
		from { background-position: 0 0; }
		to { background-position: 120% 0; }
	}
	@keyframes hop {
		0%, 100% { transform: translateY(0) rotate(-4deg) scale(1); }
		40% { transform: translateY(-18%) rotate(5deg) scale(1.08, 0.96); }
		55% { transform: translateY(-20%) rotate(3deg) scale(0.97, 1.05); }
		80% { transform: translateY(0) rotate(-2deg) scale(1.08, 0.92); }
	}
	@keyframes tickup {
		0% { transform: scale(1.35); opacity: 1; }
		25% { transform: scale(0.92); opacity: 1; }
		40% { transform: scale(1.06); }
		60%, 100% { transform: scale(1); }
	}
	.portrait .card .pic {
		width: calc(var(--s) * 10);
		height: calc(var(--s) * 10);
	}
	.card p {
		margin: 0;
		font-size: calc(var(--s) * 1.55);
		line-height: 1.5;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		-webkit-text-stroke: calc(var(--s) * 0.2) #000;
		paint-order: stroke fill;
		text-wrap: balance;
	}
	.portrait .card p {
		font-size: calc(var(--s) * 1.35);
	}

	.go {
		margin-top: calc(var(--s) * 1.8);
		font-size: calc(var(--s) * 2.5);
		letter-spacing: 0.1em;
		text-shadow: 0 2px 6px #000;
		animation: go 1.3s ease-in-out infinite;
	}
	.studio {
		margin-top: calc(var(--s) * 1.6);
		height: calc(var(--s) * 5.2);
		opacity: 0.9;
	}

	@keyframes float {
		0%, 100% { transform: translateY(0); }
		50% { transform: translateY(calc(var(--s) * -0.5)); }
	}
	@keyframes bob {
		0%, 100% { transform: translateY(0) rotate(-2deg); }
		50% { transform: translateY(calc(var(--s) * -0.6)) rotate(2deg); }
	}
	@keyframes pulse {
		0%, 100% { transform: scale(1); }
		50% { transform: scale(1.06); }
	}
	@keyframes go {
		0%, 100% { opacity: 0.7; transform: scale(1); }
		50% { opacity: 1; transform: scale(1.04); }
	}
</style>
