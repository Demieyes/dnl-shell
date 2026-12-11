<script lang="ts">
	// Intro card: logo, max win figure, two feature callouts with one line
	// each, press to continue, DNL logo. The press is also the first user
	// gesture, which is what lets the browser start the music.
	import { getContext } from '../game/context';
	import { assetUrl } from '../game/assets';
	import { game, maxWin } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import { formatMultiple } from './format';
	import { audio } from './audio';

	const context = getContext();
	const logo = assetUrl('title.logo');
	const studio = assetUrl('title.studio');

	const start = () => {
		audio.play('sfx.confirm');
		audio.music('music.base');
		stateShell.screen = 'game';
		// Picks up a round that was interrupted, if the RGS reported one.
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && start()} />

<button class="scrim intro" onclick={start} aria-label="{game.title}: press to continue">
	<div class="inner">
		{#if logo}
			<img class="logo" src={logo} alt={game.title} draggable="false" />
		{:else}
			<h1 class="display">{game.title}</h1>
		{/if}

		<p class="max">
			<span class="label">Max win</span>
			<strong class="display">{formatMultiple(maxWin)}</strong>
		</p>

		<ul class="callouts">
			{#each game.intro.callouts as callout, index}
				{@const art = assetUrl(`card.callout.${index + 1}`)}
				<li class="plate">
					<div class="art" style:background-image={art ? `url("${art}")` : undefined}></div>
					<h2>{callout.title}</h2>
					<p>{callout.line}</p>
				</li>
			{/each}
		</ul>

		<span class="press">Press to continue</span>

		{#if studio}<img class="studio" src={studio} alt="DNL Studios" draggable="false" />{/if}
	</div>
</button>

<style>
	.intro {
		width: 100%;
		height: 100%;
		background: rgba(5, 3, 7, 0.82);
	}

	.inner {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: calc(14 * var(--u));
		animation: dnl-rise 380ms ease both;
	}

	.logo {
		width: calc(520 * var(--u));
		max-width: 80vw;
		height: auto;
	}

	h1 {
		margin: 0;
		font-size: calc(80 * var(--u));
	}

	.max {
		display: flex;
		flex-direction: column;
		align-items: center;
		margin: 0;
	}

	.max strong {
		font-size: calc(84 * var(--u));
		line-height: 1;
	}

	.callouts {
		display: flex;
		gap: calc(22 * var(--u));
		margin: calc(8 * var(--u)) 0;
		padding: 0;
		list-style: none;
	}

	.callouts li {
		width: calc(360 * var(--u));
		padding: calc(12 * var(--u));
		text-align: left;
	}

	.art {
		aspect-ratio: 16 / 10;
		border-radius: calc(8 * var(--u));
		background: color-mix(in srgb, var(--primary) 50%, #000) center / cover no-repeat;
	}

	h2 {
		margin: calc(12 * var(--u)) 0 calc(2 * var(--u));
		font-family: var(--display);
		font-size: calc(24 * var(--u));
		color: var(--secondary);
	}

	.callouts p {
		margin: 0;
		font-size: calc(21 * var(--u));
		line-height: 1.25;
		color: var(--text);
	}

	.studio {
		width: calc(150 * var(--u));
		height: auto;
		margin-top: calc(4 * var(--u));
		opacity: 0.9;
	}

	:global(.dnl[data-layout='portrait']) .callouts {
		flex-direction: column;
	}

	:global(.dnl[data-layout='portrait']) .callouts li {
		display: grid;
		grid-template-columns: calc(170 * var(--u)) 1fr;
		column-gap: calc(16 * var(--u));
		width: min(calc(520 * var(--u)), 92vw);
		align-items: center;
	}

	:global(.dnl[data-layout='portrait']) .art {
		grid-row: 1 / span 2;
	}

	:global(.dnl[data-layout='portrait']) h2 {
		align-self: end;
		margin-top: 0;
	}

	:global(.dnl[data-layout='portrait']) .callouts p {
		align-self: start;
	}
</style>
