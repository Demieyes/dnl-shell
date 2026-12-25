<script lang="ts">
	// The DNL bonus menu. The same nine cards, in the same order and at the
	// same prices, in every game (manifest/ladder.js); a game supplies the
	// names, the art and the maths.
	//
	// A card shows the feature's art, volatility, name, odds and price. Its
	// button opens the confirm card. Confirm arms the feature and closes the
	// menu; the player then presses spin. Nothing is bought from this screen.
	// The dock under the cards keeps the balance and the bet in reach, because
	// every price here moves with the bet.
	import { stateBet, stateConfig } from 'state-shared';

	import { game } from '../game/gameConfig';
	import { getContext } from '../game/context';
	import {
		features,
		emptyLadderSlots,
		getMode,
		getModeStats,
		BASE_MODE,
		type Feature,
	} from '../game/gameConfig';
	import { assetUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, socialText } from './format';
	import { audio } from './audio';

	const context = getContext();
	const size = $derived(context.stateLayoutDerived.canvasSizes());
	const land = $derived(size.width > size.height * 1.05);
	// one unit of a 1622 x 900 stage on wide screens, of a 375 x 640 stage on upright ones
	// upright: sized so all nine cards, the close button and the bar fit on short phones too (390 x 664 included)
	const unit = $derived(land ? Math.min(size.width / 1622, size.height / 900) : Math.min(size.width / 375, size.height / 700));

	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));
	const pending = $derived(features.find((feature) => feature.mode === stateShell.pendingMode));

	const betOptions = $derived(stateConfig.betAmountOptions);
	const betIndex = $derived(Math.max(0, betOptions.findIndex((value) => value >= stateBet.betAmount)));
	const stepBet = (direction: 1 | -1) => {
		const next = betOptions[Math.max(0, Math.min(betOptions.length - 1, betIndex + direction))];
		if (next === undefined) return;
		audio.play('sfx.click');
		stateBet.betAmount = next;
	};

	const oneIn = (value: number | null | undefined) => {
		if (!value || value < 1.05) return null;
		if (value >= 1_000_000) return `1 in ${(value / 1_000_000).toFixed(1).replace(/\.0$/, '')}m`;
		if (value >= 1000) return `1 in ${(value / 1000).toFixed(1).replace(/\.0$/, '')}k`;
		return `1 in ${Math.round(value)}`;
	};
	const percent = (value: number) => `${(value * 100).toFixed(value < 0.1 ? 1 : 0)}%`;
	const statRows = (modeKey: string) => {
		const stats = getModeStats(modeKey);
		if (!stats) return [];
		return [
			['Profit chance', percent(stats.profitChance)],
			['Any bonus', oneIn(stats.anyBonusOneIn)],
			['Max win', oneIn(stats.maxWinOneIn)],
		].filter((row): row is [string, string] => Boolean(row[1]));
	};
	const baseStats = statRows(BASE_MODE);
	// a mystery buy's odds, rounded to whole percent for the cards
	// one decimal, as the maths gives them, so the three add up to 100%
	const chanceRows = (feature: Feature) => (feature.chances ?? []).map(([name, value]) => [name, `${value.toFixed(1)}%`] as [string, string]);

	const price = (feature: Feature) => stateBet.betAmount * feature.cost;
	const buttonLabel = (feature: Feature) => {
		if (stateShell.armedMode === feature.mode) return 'ACTIVE';
		if (feature.kind === 'buy') return social ? 'PLAY' : 'BUY';
		return 'ACTIVATE';
	};

	const close = () => {
		audio.play('sfx.click');
		if (pending) stateShell.pendingMode = null;
		else stateShell.panel = null;
	};

	const choose = (feature: Feature) => {
		audio.play('sfx.click');
		if (stateShell.armedMode === feature.mode) {
			// pressing the active feature switches it off
			stateShellDerived.arm(BASE_MODE);
			return;
		}
		stateShell.pendingMode = feature.mode;
	};

	const confirm = () => {
		if (!pending || price(pending) > stateBet.balanceAmount) return;
		audio.play('sfx.confirm');
		stateShellDerived.arm(pending.mode);
		stateShell.pendingMode = null;
		stateShell.panel = null;
	};
</script>

{#snippet bolts(rating: number)}
	<span class="bolts" role="img" aria-label="Volatility {rating} of 5">
		{#each [1, 2, 3, 4, 5] as bolt}
			<svg viewBox="0 0 24 24" class:on={bolt <= rating} aria-hidden="true"><path d="M14.500 1.500 4 13.500h6L8.500 22.500 20 9.500h-6.500z" /></svg>
		{/each}
	</span>
{/snippet}

{#snippet art(slot: number)}
	{@const url = assetUrl(`card.feature.${slot}`)}
	<div class="art" class:up={game.hud?.menuArt === 'top'} style:background-image={url ? `url("${url}")` : undefined}></div>
{/snippet}

<svelte:window onkeydown={(event) => event.key === 'Escape' && close()} />

<div class="dlg" class:land class:port={!land} style:--f="{unit}px" role="dialog" aria-modal="true" aria-label="Bonus menu" use:socialText={social}>
	<div class="backdrop" role="presentation" onclick={close}></div>

	<button type="button" class="close" aria-label={pending ? 'Back' : 'Close'} onclick={close}>
		<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19" /></svg>
	</button>

	{#if pending}
		{@const stats = statRows(pending.mode)}
		<section class="confirm card">
			{@render art(pending.slot)}
			<div class="body">
				{@render bolts(pending.rating)}
				<h3>{pending.name}</h3>
				<p class="line">{pending.line}</p>
				{#if pending.chances}
					<p class="inline chances">
						{#each chanceRows(pending) as [label, value]}<span>{label} <b>{value}</b></span>{/each}
					</p>
				{/if}
				{#if stats.length}
					<p class="inline">
						{#each stats as [label, value]}<span>{label} <b>{value}</b></span>{/each}
					</p>
				{/if}
				<strong class="price">{formatMoney(price(pending))}</strong>
				<button type="button" class="go gold" disabled={price(pending) > stateBet.balanceAmount} onclick={confirm}>CONFIRM</button>
				{#if price(pending) > stateBet.balanceAmount}
					<p class="short">Balance is lower than the price at this {social ? 'play amount' : 'bet'}.</p>
				{/if}
			</div>
		</section>
	{:else}
		<ul class="cards">
			{#each features as feature (feature.slot)}
				{@const active = stateShell.armedMode === feature.mode}
				{@const stats = statRows(feature.mode)}
				<li class="card" class:active>
					{@render art(feature.slot)}
					<div class="body">
						{@render bolts(feature.rating)}
						<h3 class:long={feature.name.length > 15}>{feature.name}</h3>
						{#if stats.length || feature.chances}
							<dl>
								{#each [...chanceRows(feature), ...stats] as [label, value]}<div><dt>{label}</dt><dd>{value}</dd></div>{/each}
							</dl>
						{/if}
						<strong class="price">{formatMoney(price(feature))}</strong>
						<button type="button" class="go" class:gold={feature.kind === 'buy'} class:on={active} aria-label="{buttonLabel(feature)} {feature.name}" onclick={() => choose(feature)}>
							{buttonLabel(feature)}
						</button>
					</div>
				</li>
			{/each}
			{#if import.meta.env.DEV}
				{#each emptyLadderSlots as empty (empty.slot)}
					<li class="card empty">
						<div class="art"></div>
						<div class="body">
							<h3>Slot {empty.slot}</h3>
							<p class="line">{empty.role}. Not in this game's maths.</p>
							<strong class="price">{formatMoney(stateBet.betAmount * empty.cost)}</strong>
						</div>
					</li>
				{/each}
			{/if}
		</ul>

		<footer class="dock">
			{#if baseStats.length}
				<p class="base">
					<em>BASE SPINS</em>
					{#each baseStats as [label, value]}<span>{label} <b>{value}</b></span>{/each}
				</p>
			{/if}
			<div class="wallet">
				<div class="amount"><span>BALANCE</span><strong>{formatMoney(stateBet.balanceAmount)}</strong></div>
				<button type="button" class="step" aria-label="Lower {social ? 'play amount' : 'bet'}" disabled={betIndex <= 0} onclick={() => stepBet(-1)}>
					<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9l7 7 7-7" /></svg>
				</button>
				<div class="amount"><span>{social ? 'PLAY' : 'BET'}</span><strong>{formatMoney(stateBet.betAmount)}</strong></div>
				<button type="button" class="step" aria-label="Raise {social ? 'play amount' : 'bet'}" disabled={betIndex >= betOptions.length - 1} onclick={() => stepBet(1)}>
					<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg>
				</button>
			</div>
		</footer>
	{/if}
</div>

<style>
	.dlg {
		--cta: var(--primary);
		--gold: #ffd23f;
		position: absolute;
		inset: 0;
		display: flex;
		flex-direction: column;
		color: #fff;
		font-family: 'Titan One', 'Rubik Variable', ui-sans-serif, system-ui, sans-serif;
		font-size: calc(var(--f) * 14);
		letter-spacing: normal;
	}

	.backdrop {
		position: absolute;
		inset: 0;
		background: #0000008c;
		backdrop-filter: blur(10px);
		-webkit-backdrop-filter: blur(10px);
		animation: dnl-fade 150ms ease-out both;
	}

	.close {
		position: absolute;
		z-index: 2;
		display: grid;
		place-items: center;
		border-radius: 18%;
		background: #1b1b1fe6;
		color: #fff;
	}
	.close svg { width: 62%; height: 62%; fill: none; stroke: currentColor; stroke-width: 3.4; stroke-linecap: round; }

	/* ---------- cards ---------- */
	.cards {
		position: relative;
		flex: 1;
		min-height: 0;
		margin: 0;
		list-style: none;
		overflow-y: auto;
		overscroll-behavior: contain;
	}

	.card {
		display: flex;
		flex-direction: column;
		border-radius: calc(var(--r) * 1);
		background: #fff;
		color: #111;
		overflow: hidden;
		box-shadow: 0 calc(var(--f) * 6) calc(var(--f) * 18) #0009;
	}
	.card.active { box-shadow: 0 0 0 calc(var(--f) * 3) var(--gold), 0 calc(var(--f) * 6) calc(var(--f) * 18) #0009; }

	.art {
		flex: none;
		aspect-ratio: 16 / 9;
		/* centred: card art shows the mode's mechanic in the middle (Vampire Husband's mechanic cards, Dec 2026) */
		background: color-mix(in srgb, var(--primary) 55%, #000) center / cover no-repeat;
	}

	.body {
		position: relative;
		display: flex;
		flex: 1;
		flex-direction: column;
		align-items: center;
		margin-top: calc(var(--r) * -1);
		padding: calc(var(--p) * 0.8) var(--p) var(--p);
		border-radius: calc(var(--r) * 1) calc(var(--r) * 1) 0 0;
		background: #fff;
		text-align: center;
	}

	.bolts { display: inline-flex; gap: calc(var(--t) * 0.1); }
	.bolts svg { width: calc(var(--t) * 1.25); height: calc(var(--t) * 1.25); fill: #1b1b1f; }
	.bolts svg.on { fill: var(--gold); stroke: #b8860b; stroke-width: 0.8; }

	h3 {
		margin: calc(var(--t) * 0.15) 0 calc(var(--t) * 0.45);
		max-width: 100%;
		font-weight: 400;
		font-size: calc(var(--t) * 1.25);
		line-height: 1.1;
		text-transform: uppercase;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	/* a long name gets smaller letters, never "..." */
	h3.long { letter-spacing: -0.02em; scale: 0.8 1; max-width: 125%; width: 125%; }

	dl {
		width: 100%;
		margin: 0;
		padding: calc(var(--t) * 0.35) calc(var(--t) * 0.6);
		border-radius: calc(var(--t) * 0.4);
		background: #f0f0f2;
		font-family: 'Rubik Variable', system-ui, sans-serif;
		font-size: calc(var(--t) * 0.82);
		line-height: 1.25;
	}
	dl div { display: flex; justify-content: space-between; gap: 1em; }
	dt { color: #55555e; font-weight: 500; }
	dd { margin: 0; font-weight: 800; font-variant-numeric: tabular-nums; }

	.line {
		margin: 0 0 calc(var(--t) * 0.5);
		font-family: 'Rubik Variable', system-ui, sans-serif;
		font-size: calc(var(--t) * 0.86);
		font-weight: 500;
		line-height: 1.35;
		color: #3a3a42;
	}

	.inline {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 0 1.1em;
		margin: 0;
		font-family: 'Rubik Variable', system-ui, sans-serif;
		font-size: calc(var(--t) * 0.8);
		color: #3a3a42;
	}
	.inline b { font-weight: 800; color: #111; }

	.price {
		margin-top: auto;
		padding-top: calc(var(--t) * 0.45);
		font-weight: 400;
		font-size: calc(var(--t) * 1.75);
		line-height: 1.15;
		font-variant-numeric: tabular-nums;
	}

	.go {
		width: 100%;
		margin-top: calc(var(--t) * 0.35);
		height: calc(var(--t) * 2.5);
		border-radius: calc(var(--t) * 0.5);
		background: var(--cta);
		color: #fff;
		font-size: calc(var(--t) * 1.15);
		letter-spacing: 0.02em;
		box-shadow: inset 0 calc(var(--t) * -0.22) 0 #00000033;
		transition: filter 120ms ease, transform 80ms ease;
	}
	.go.gold { background: var(--gold); color: #3a2206; text-shadow: 0 1px 0 #fff3b8; } /* white on yellow could not be read (final review, Dec 2026) */
	.go.on { background: #1b1b1f; color: var(--gold); }
	.go:not(:disabled):hover { filter: brightness(1.07); }
	.go:not(:disabled):active { transform: translateY(1px); }

	.short { margin: calc(var(--t) * 0.5) 0 0; font: 600 calc(var(--t) * 0.8) / 1.3 'Rubik Variable', system-ui, sans-serif; color: #c40b0d; }

	.card.empty { background: #ffffff1f; color: #fff; box-shadow: inset 0 0 0 2px #ffffff40; }
	.card.empty .art { background: #ffffff14; }
	.card.empty .body { background: transparent; }
	.card.empty .line { color: #d9d9d9; }

	/* ---------- confirm ---------- */
	.confirm { position: relative; margin: auto; animation: dnl-rise 200ms ease both; }

	/* ---------- dock ---------- */
	.dock {
		position: relative;
		flex: none;
		background: #0b0b0ef2;
		text-align: center;
	}
	.base {
		display: flex;
		justify-content: center;
		align-items: baseline;
		gap: 1.1em;
		margin: 0;
		font-family: 'Rubik Variable', system-ui, sans-serif;
		font-weight: 500;
		color: #d9d9d9;
	}
	.base em { font: 400 1em 'Titan One', sans-serif; letter-spacing: 0.08em; color: #a9a5b2; }
	.base b { color: #fff; font-weight: 800; }
	.wallet { display: flex; justify-content: center; align-items: center; }
	.amount { display: grid; line-height: 1.1; }
	.amount span { color: var(--gold); }
	.amount strong { font-weight: 400; font-variant-numeric: tabular-nums; white-space: nowrap; }
	.step { display: grid; place-items: center; color: #fff; }
	.step svg { width: 100%; height: 100%; fill: none; stroke: currentColor; stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; }
	.step:disabled { opacity: 0.3; }

	/* ---------- wide screens: every card visible at once ---------- */
	.land { --t: calc(var(--f) * 15); --r: calc(var(--f) * 16); --p: calc(var(--f) * 12); }
	.land .close { top: calc(var(--f) * 14); right: calc(var(--f) * 13); width: calc(var(--f) * 59); height: calc(var(--f) * 59); }
	.land .cards {
		display: grid;
		grid-template-columns: repeat(5, calc(var(--f) * 262));
		grid-auto-rows: max-content;
		justify-content: center;
		align-content: center;
		gap: calc(var(--f) * 18);
		padding: calc(var(--f) * 18) calc(var(--f) * 80);
	}
	.land .art { aspect-ratio: 16 / 7; }
	.land .confirm { width: calc(var(--f) * 520); --t: calc(var(--f) * 20); }
	/* the confirm card shows its whole picture (16:10), lettering at the bottom included */
	.land .confirm .art { aspect-ratio: 16 / 10; }
	.land .dock { display: flex; justify-content: center; align-items: center; gap: calc(var(--f) * 60); padding: calc(var(--f) * 14) 0; font-size: calc(var(--f) * 15); }
	.land .wallet { gap: calc(var(--f) * 26); }
	.land .amount span { font-size: calc(var(--f) * 15); }
	.land .amount strong { font-size: calc(var(--f) * 26); }
	.land .step { width: calc(var(--f) * 44); height: calc(var(--f) * 44); }

	/* ---------- upright screens: every card on one screen, three across (no scrolling) ---------- */
	.port { --t: calc(var(--f) * 14.5); --r: calc(var(--f) * 16); --p: calc(var(--f) * 10); }
	.port .close { top: calc(var(--f) * 10); right: calc(var(--f) * 12); width: calc(var(--f) * 50); height: calc(var(--f) * 50); }
	.port .cards {
		display: grid;
		grid-template-columns: repeat(3, calc(var(--f) * 116));
		grid-auto-rows: max-content;
		/* safe: when the cards are taller than the room they start below the close button instead of running under it
		   and under the bar (Vampire Husband on a phone, Dec 2026) */
		align-content: safe center;
		justify-content: center;
		gap: calc(var(--f) * 7);
		padding: calc(var(--f) * 66) 0 calc(var(--f) * 10);
		overflow: hidden;
	}
	.port .card { --t: calc(var(--f) * 9); --r: calc(var(--f) * 10); --p: calc(var(--f) * 5); }
	.port .card .art { aspect-ratio: 16 / 8; }
	.port .card h3 { margin: calc(var(--t) * 0.1) 0 calc(var(--t) * 0.3); font-size: calc(var(--t) * 1.12); }
	.port .card dl { padding: calc(var(--t) * 0.25) calc(var(--t) * 0.35); font-size: calc(var(--t) * 0.84); line-height: 1.2; }
	.port .card dl div { gap: 0.4em; }
	.port .card .price { padding-top: calc(var(--t) * 0.3); font-size: calc(var(--t) * 1.5); }
	.port .card .go { height: calc(var(--t) * 2.3); font-size: calc(var(--t) * 1.05); }
	.port .confirm { width: calc(var(--f) * 335); --t: calc(var(--f) * 15.5); }
	.port .confirm .art { aspect-ratio: 16 / 10; }
	/* pictures lettered along their foot: the small cards show the part above the lettering, not half of it */
	.art.up { background-position: top; }
	.port .card .art.up { aspect-ratio: 16 / 7.4; }
	.port .dock { padding: calc(var(--f) * 10) 0 calc(var(--f) * 12 + env(safe-area-inset-bottom, 0px)); font-size: calc(var(--f) * 10.5); }
	.port .wallet { gap: calc(var(--f) * 22); margin-top: calc(var(--f) * 6); }
	.port .amount span { font-size: calc(var(--f) * 12); }
	.port .amount strong { font-size: calc(var(--f) * 20); }
	.port .step { width: calc(var(--f) * 38); height: calc(var(--f) * 38); }
</style>
