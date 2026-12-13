<script lang="ts">
	// The start screen, laid out as on the first Vampire Husband build: the scene blurred
	// and darkened behind; logo, max win, volatility, the special symbols, "press to
	// continue" and the DNL mark in the middle; a framed card for each of two features,
	// either side on wide screens and in a row underneath on upright ones.
	// The press is also the first user gesture, which is what lets the browser start the music.
	import { getContext } from '../game/context';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game, maxWin, symbolIds } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { audio } from './audio';

	const context = getContext();
	const portrait = $derived(context.stateLayoutDerived.layoutType() === 'portrait' || context.stateLayoutDerived.layoutType() === 'tablet');
	const backdrop = $derived(assetUrl(portrait ? 'background.base.portrait' : 'background.base'));
	const logo = assetUrl('title.logo');
	const studio = assetUrl('title.studio');
	const frame = assetUrl('decor.cardframe');
	const wild = assetUrl('symbol.W');
	const bonus = assetUrl(`symbol.${game.bonus.triggerSymbol}`);
	const topSymbol = assetUrl(`symbol.${symbolIds.find((id) => id.startsWith('H')) ?? 'H1'}`);
	const volatility = game.intro.volatility ?? 4;

	// a live card's multiplier ticks through its steps
	let tick = $state(0);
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
	{@const lettering = item.featureSlot ? assetUrl(`title.feature.${item.featureSlot}`) : undefined}
	{@const picture = item.featureSlot ? assetUrl(`card.feature.${item.featureSlot}`) : assetUrl(`card.callout.${index + 1}`)}
	<div class="card" class:framed={Boolean(frame)} style:background-image={frame ? `url("${frame}")` : undefined}>
		{#if lettering}
			<img class="title" src={lettering} alt={item.title} draggable="false" />
		{:else}
			<h2>{item.title}</h2>
		{/if}
		{#if item.live}
			{@const live = item.live}
			<div class="live">
				<div class="disc" style:background-image={picture ? `url("${picture}")` : undefined}></div>
				{#if live.flame}<span class="burn" style:background-image="url({fileUrl(live.flame)})"></span>{/if}
				{#if live.symbol}
					<img class="piece" src={assetUrl(`symbol.${live.symbol}`)} alt="" draggable="false" />
					{#if live.tag}<b class="tag">{live.tag}</b>{/if}
				{/if}
				{#if live.count}
					{#key tick}<b class="count">x{live.count[tick % live.count.length]}</b>{/key}
				{/if}
			</div>
		{:else if picture}<img class="pic" src={picture} alt="" draggable="false" />{/if}
		<p>{item.line}</p>
	</div>
{/snippet}

<button class="intro" class:portrait onclick={start} aria-label="{game.title}: press to continue">
	{#if backdrop}<div class="backdrop" style:background-image="url({backdrop})"></div>{/if}

	{#if !portrait}<div class="side l">{@render callout(0)}</div>{/if}

	<div class="mid">
		{#if logo}
			<img class="logo" src={logo} alt={game.title} draggable="false" />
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
		{#if studio}<img class="studio" src={studio} alt="DNL Studios" draggable="false" />{/if}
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
		height: calc(var(--s) * 16.5);
		max-width: 100%;
		object-fit: contain;
		filter: drop-shadow(0 6px 14px #000a);
		animation: float 4.6s ease-in-out infinite;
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
	.card:not(.framed) {
		background: #4a0d1c;
		border: calc(var(--s) * 0.5) solid #e6a52a;
		border-radius: calc(var(--s) * 2);
		padding: calc(var(--s) * 3);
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
	.portrait .card .title {
		height: calc(var(--s) * 6.4);
	}
	.card h2 {
		margin: 0;
		font-size: calc(var(--s) * 2.6);
		font-weight: 400;
		color: #ffd21f;
	}
	.card .pic {
		width: calc(var(--s) * 12.5);
		height: calc(var(--s) * 12.5);
		border-radius: 50%;
		object-fit: cover;
		box-shadow: 0 0 0 calc(var(--s) * 0.35) #e6a52a, 0 0 calc(var(--s) * 2) #000a;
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
		left: -4%;
		width: 108%;
		bottom: 2%;
		object-fit: contain;
		transform-origin: 50% 100%;
		animation: hop 1.8s ease-in-out infinite;
		filter: drop-shadow(0 calc(var(--s) * 0.6) calc(var(--s) * 0.6) #000a);
	}
	.live .tag,
	.live .count {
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
	.live .count {
		top: 40%;
		font-size: calc(var(--s) * 5.4);
		color: #fff4d6;
		-webkit-text-stroke: calc(var(--s) * 0.5) #4a0e04;
		line-height: 1;
		animation: tickup 0.9s ease-out both;
	}
	.live .tag {
		bottom: -12%;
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
		0% { transform: translateY(-50%) scale(1.8); opacity: 0; }
		25% { transform: translateY(-50%) scale(0.92); opacity: 1; }
		40% { transform: translateY(-50%) scale(1.06); }
		60%, 100% { transform: translateY(-50%) scale(1); }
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
