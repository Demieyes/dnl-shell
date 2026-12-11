<script lang="ts">
	// The features menu: up to six cards in a fixed three-by-two grid, every
	// card the same size. Choosing a card opens its confirm card; nothing is
	// bought or switched on from here.
	import { stateBet } from 'state-shared';

	import { features, BASE_MODE } from '../game/gameConfig';
	import { assetUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, formatMultiple } from './format';
	import { audio } from './audio';
	import Panel from './Panel.svelte';
	import Rating from './Rating.svelte';

	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));

	const choose = (mode: string) => {
		audio.play('sfx.click');
		if (stateShell.armedMode === mode) {
			// Pressing the active feature turns it off.
			stateShellDerived.arm(BASE_MODE);
			return;
		}
		stateShell.pendingMode = mode;
		stateShell.panel = 'confirm';
	};
</script>

<Panel title="Features" wide onclose={() => (stateShell.panel = null)}>
	<ul class="grid">
		{#each features as feature (feature.slot)}
			{@const active = stateShell.armedMode === feature.mode}
			{@const art = assetUrl(`card.feature.${feature.slot}`)}
			<li class="card" class:active>
				<div class="art" style:background-image={art ? `url("${art}")` : undefined}>
					<Rating value={feature.rating} />
				</div>
				<h3>{feature.name}</h3>
				<p>{feature.line}</p>
				<div class="foot">
					<div class="price">
						<strong>{formatMoney(stateBet.betAmount * feature.cost)}</strong>
						<span>{formatMultiple(feature.cost)} {feature.kind === 'buy' ? '' : 'per spin'}</span>
					</div>
					<button class="btn" class:quiet={active} onclick={() => choose(feature.mode)}>
						{#if active}Active{:else if feature.kind === 'buy'}{social ? 'Play' : 'Buy'}{:else}Activate{/if}
					</button>
				</div>
			</li>
		{/each}
	</ul>
</Panel>

<style>
	.grid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: calc(18 * var(--u));
		margin: 0;
		padding: 0;
		list-style: none;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .grid {
		grid-template-columns: repeat(2, 1fr);
	}

	.card {
		display: flex;
		flex-direction: column;
		padding: calc(12 * var(--u));
		border-radius: calc(12 * var(--u));
		background: linear-gradient(180deg, color-mix(in srgb, var(--primary) 38%, #0d0a10) 0%, #0d0a10 100%);
		box-shadow: inset 0 0 0 calc(1.5 * var(--u)) color-mix(in srgb, var(--secondary) 40%, transparent);
	}

	.card.active {
		box-shadow:
			inset 0 0 0 calc(2.5 * var(--u)) var(--secondary),
			0 0 calc(22 * var(--u)) color-mix(in srgb, var(--secondary) 45%, transparent);
	}

	.art {
		display: flex;
		align-items: flex-end;
		justify-content: flex-end;
		aspect-ratio: 16 / 9;
		padding: calc(10 * var(--u));
		border-radius: calc(8 * var(--u));
		background: color-mix(in srgb, var(--primary) 50%, #000) center / cover no-repeat;
	}

	h3 {
		margin: calc(12 * var(--u)) 0 calc(4 * var(--u));
		font-family: var(--display);
		font-weight: 700;
		font-size: calc(24 * var(--u));
		letter-spacing: 0.03em;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	p {
		/* large enough to read at arm's length: two lines at most */
		margin: 0;
		min-height: 2.5em;
		font-size: calc(20 * var(--u));
		line-height: 1.25;
		color: var(--text);
	}

	.foot {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: calc(10 * var(--u));
		margin-top: calc(12 * var(--u));
	}

	.price {
		display: flex;
		flex-direction: column;
		line-height: 1.1;
	}

	.price strong {
		font-size: calc(26 * var(--u));
		font-variant-numeric: tabular-nums;
	}

	.price span {
		font-size: calc(17 * var(--u));
		color: var(--muted);
	}
</style>
