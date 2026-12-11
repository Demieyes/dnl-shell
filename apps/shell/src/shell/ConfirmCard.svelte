<script lang="ts">
	// Step 1 of the bonus flow. The chosen card enlarged, with its terms.
	// Confirm arms the feature and closes: the player then presses spin to
	// start it, so nothing is ever bought by a single press.
	import { stateBet } from 'state-shared';

	import { features, getMode, maxWin } from '../game/gameConfig';
	import { assetUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, formatMultiple } from './format';
	import { audio } from './audio';
	import Panel from './Panel.svelte';
	import Rating from './Rating.svelte';

	const feature = $derived(features.find((item) => item.mode === stateShell.pendingMode));
	const mode = $derived(getMode(stateShell.pendingMode ?? ''));
	const cost = $derived(stateBet.betAmount * (feature?.cost ?? 1));
	const affordable = $derived(cost <= stateBet.balanceAmount);
	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));

	const back = () => {
		stateShell.pendingMode = null;
		stateShell.panel = 'features';
	};

	const confirm = () => {
		if (!feature) return;
		audio.play('sfx.confirm');
		stateShellDerived.arm(feature.mode);
		stateShell.pendingMode = null;
		stateShell.panel = null;
	};
</script>

{#if feature}
	{@const art = assetUrl(`card.feature.${feature.slot}`)}
	<Panel title={feature.name} onclose={back}>
		<div class="art" style:background-image={art ? `url("${art}")` : undefined}></div>

		<p class="line">{feature.line}</p>

		<dl>
			<div>
				<dt>Volatility</dt>
				<dd><Rating value={feature.rating} /></dd>
			</div>
			<div>
				<dt>{feature.kind === 'buy' ? 'Price' : 'Cost per spin'}</dt>
				<dd>{formatMoney(cost)} <small>({formatMultiple(feature.cost)} {social ? 'play' : 'bet'})</small></dd>
			</div>
			<div>
				<dt>RTP</dt>
				<dd>{(mode.rtp * 100).toFixed(2)}%</dd>
			</div>
			<div>
				<dt>Max win</dt>
				<dd>{formatMultiple(maxWin)}</dd>
			</div>
		</dl>

		<p class="how">
			{#if feature.kind === 'buy'}
				After you confirm, press spin to {social ? 'play' : 'buy'} it. It stays selected so you can {social ? 'play' : 'buy'} it again.
			{:else}
				After you confirm, every spin costs {formatMultiple(feature.cost)} until you turn it off.
			{/if}
		</p>

		<div class="actions">
			<button class="btn quiet" onclick={back}>Back</button>
			<button class="btn" disabled={!affordable} onclick={confirm}>Confirm</button>
		</div>
		{#if !affordable}<p class="short">Balance is lower than the price at this {social ? 'play amount' : 'bet'}.</p>{/if}
	</Panel>
{/if}

<style>
	.art {
		aspect-ratio: 16 / 9;
		border-radius: calc(10 * var(--u));
		background: color-mix(in srgb, var(--primary) 50%, #000) center / cover no-repeat;
		box-shadow: inset 0 0 0 calc(1.5 * var(--u)) color-mix(in srgb, var(--secondary) 50%, transparent);
	}

	.line {
		margin: calc(16 * var(--u)) 0;
		font-size: calc(25 * var(--u));
		line-height: 1.25;
	}

	dl {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: calc(12 * var(--u)) calc(24 * var(--u));
		margin: 0;
	}

	dt {
		font-size: calc(15 * var(--u));
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--muted);
	}

	dd {
		margin: calc(2 * var(--u)) 0 0;
		font-size: calc(25 * var(--u));
		font-weight: 700;
	}

	small {
		font-size: calc(18 * var(--u));
		font-weight: 500;
		color: var(--muted);
	}

	.how,
	.short {
		margin: calc(16 * var(--u)) 0 0;
		font-size: calc(19 * var(--u));
		color: var(--muted);
	}

	.short {
		color: #ff9b8a;
	}

	.actions {
		display: flex;
		justify-content: flex-end;
		gap: calc(12 * var(--u));
		margin-top: calc(18 * var(--u));
	}
</style>
