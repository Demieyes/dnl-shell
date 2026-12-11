<script lang="ts">
	// DNL's compact control bar: menu, features, balance, win, bet with down and
	// up, spin, autoplay, turbo. One bar under the reels on wide screens; two
	// rows at the bottom on upright ones.
	import { stateBet, stateConfig } from 'state-shared';

	import { getContext } from '../game/context';
	import { features, BASE_MODE } from '../game/gameConfig';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney } from './format';
	import { audio } from './audio';

	const context = getContext();

	const idle = $derived(context.stateXstateDerived.isIdle());
	const autoRunning = $derived(stateBet.autoSpinsCounter > 0);
	const inBonus = $derived(stateShell.freeSpins !== null);
	const busy = $derived(!idle || stateShell.overlay !== null);
	const armed = $derived(stateShellDerived.armedMode());
	const armedFeature = $derived(armed.feature);
	const jurisdiction = $derived(stateShellDerived.jurisdiction());
	const social = $derived(Boolean(jurisdiction.socialCasino));

	const betOptions = $derived(stateConfig.betAmountOptions);
	const betIndex = $derived(betOptions.findIndex((value) => value >= stateBet.betAmount));
	const stepBet = (direction: 1 | -1) => {
		const next = betOptions[Math.max(0, Math.min(betOptions.length - 1, betIndex + direction))];
		if (next !== undefined) stateBet.betAmount = next;
		audio.play('sfx.click');
	};

	const winAmount = $derived(
		inBonus ? bookAmountToMoney(stateBet.winBookEventAmount) : bookAmountToMoney(stateShell.spinWin),
	);

	const spin = () => {
		if (stateShell.panel || stateShell.overlay) return;
		if (autoRunning) {
			// A press during autoplay ends autoplay after the current spin.
			stateBet.autoSpinsCounter = 0;
			return;
		}
		if (!idle) {
			if (stateShell.canStop) context.eventEmitter.broadcast({ type: 'boardStop' });
			return;
		}
		if (!stateShellDerived.canAfford()) return;
		context.eventEmitter.broadcast({ type: 'bet' });
	};

	const open = (panel: 'menu' | 'features' | 'autoplay') => {
		audio.play('sfx.click');
		stateShell.panel = panel;
	};

	const disarm = () => {
		audio.play('sfx.click');
		stateShellDerived.arm(BASE_MODE);
	};

	const onkeydown = (event: KeyboardEvent) => {
		if (event.code !== 'Space' || event.repeat) return;
		if (jurisdiction.disabledSpacebar) return;
		event.preventDefault();
		spin();
	};

	const spinLabel = $derived.by(() => {
		if (autoRunning) return Number.isFinite(stateBet.autoSpinsCounter) ? `${stateBet.autoSpinsCounter}` : '∞';
		if (!idle) return stateShell.canStop ? 'Stop' : '';
		if (armedFeature?.kind === 'buy') return social ? 'Play' : 'Buy';
		return 'Spin';
	});

	const turboNames = ['Turbo off', 'Turbo', 'Super turbo'];
</script>

<svelte:window {onkeydown} />

<div class="bar plate" class:bonus={inBonus}>
	<div class="group left">
		<button class="icon" aria-label="Menu" disabled={busy} onclick={() => open('menu')}>
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" /></svg>
		</button>
		{#if features.length && !jurisdiction.disabledBuyFeature}
			<button class="features" aria-label="Features" disabled={busy || inBonus || autoRunning} onclick={() => open('features')}>
				<svg viewBox="0 0 24 24" aria-hidden="true">
					<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6L3.300 9.300l6.100-.7z" />
				</svg>
				<span>Features</span>
			</button>
		{/if}
	</div>

	<div class="readout balance">
		<span class="label">Balance</span>
		<span class="value">{formatMoney(stateBet.balanceAmount)}</span>
	</div>

	<div class="readout win">
		<span class="label">{inBonus ? 'Total win' : 'Win'}</span>
		<span class="value" class:lit={winAmount > 0}>{formatMoney(winAmount)}</span>
	</div>

	{#if inBonus && stateShell.freeSpins}
		<div class="readout spins">
			<span class="label">Free spins</span>
			<span class="value">{stateShell.freeSpins.current} / {stateShell.freeSpins.total}</span>
		</div>
	{:else if armedFeature}
		<div class="readout armed">
			<span class="label">{armedFeature.name}</span>
			<span class="value">{formatMoney(stateShellDerived.spinCost())}</span>
			<button class="clear" aria-label="Turn off {armedFeature.name}" disabled={busy || autoRunning} onclick={disarm}>
				<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
			</button>
		</div>
	{:else}
		<div class="readout bet">
			<button class="step" aria-label="Lower {social ? 'play amount' : 'bet'}" disabled={busy || autoRunning || betIndex <= 0} onclick={() => stepBet(-1)}>
				<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" /></svg>
			</button>
			<div class="stack">
				<span class="label">{social ? 'Play' : 'Bet'}</span>
				<span class="value">{formatMoney(stateBet.betAmount)}</span>
			</div>
			<button class="step" aria-label="Raise {social ? 'play amount' : 'bet'}" disabled={busy || autoRunning || betIndex >= betOptions.length - 1} onclick={() => stepBet(1)}>
				<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6" /></svg>
			</button>
		</div>
	{/if}

	<button
		class="spin"
		class:stop={!idle && stateShell.canStop}
		aria-label={spinLabel || 'Spinning'}
		disabled={stateShell.panel !== null || stateShell.overlay !== null || (idle && !autoRunning && !stateShellDerived.canAfford())}
		onclick={spin}
	>
		{#if idle && !autoRunning && armedFeature?.kind !== 'buy'}
			<svg viewBox="0 0 48 48" aria-hidden="true">
				<path d="M38 24a14 14 0 11-4.600-10.400" />
				<path d="M36 6v9h-9" />
			</svg>
		{:else}
			<span>{spinLabel}</span>
		{/if}
	</button>

	<div class="group tools">
		{#if !jurisdiction.disabledAutoplay}
			<button
				class="icon"
				class:on={autoRunning}
				aria-label={autoRunning ? 'Stop autoplay' : 'Autoplay'}
				disabled={(!autoRunning && busy) || inBonus || armedFeature?.kind === 'buy'}
				onclick={() => (autoRunning ? (stateBet.autoSpinsCounter = 0) : open('autoplay'))}
			>
				<svg viewBox="0 0 24 24" aria-hidden="true">
					<path d="M4 12a8 8 0 0113.700-5.700L20 8.500M20 4v4.500h-4.500M20 12a8 8 0 01-13.700 5.700L4 15.500M4 20v-4.500h4.500" />
				</svg>
			</button>
		{/if}

		{#if stateShellDerived.maxTurbo() > 0}
			<button
				class="icon turbo"
				data-level={stateShell.turbo}
				aria-label={turboNames[stateShell.turbo]}
				onclick={() => {
					audio.play('sfx.click');
					stateShellDerived.cycleTurbo();
				}}
			>
				<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2L5 13.500h6L10 22l8-11.500h-6z" /></svg>
				{#if stateShell.turbo === 2}<i>2</i>{/if}
			</button>
		{/if}
	</div>
</div>

<style>
	.bar {
		position: absolute;
		left: calc(var(--board-left) + var(--board-width) / 2);
		top: calc(var(--board-top) + var(--board-height) + 92 * var(--u));
		transform: translateX(-50%);
		width: calc(1010 * var(--u));
		height: calc(92 * var(--u));
		display: flex;
		align-items: center;
		gap: calc(14 * var(--u));
		padding: 0 calc(16 * var(--u));
	}

	.group {
		display: flex;
		align-items: center;
		gap: calc(10 * var(--u));
	}


	svg {
		width: calc(26 * var(--u));
		height: calc(26 * var(--u));
		fill: none;
		stroke: currentColor;
		stroke-width: 2.2;
		stroke-linecap: round;
		stroke-linejoin: round;
	}

	.icon,
	.step,
	.clear {
		display: grid;
		place-items: center;
		width: calc(52 * var(--u));
		height: calc(52 * var(--u));
		border-radius: 50%;
		color: var(--text);
		background: color-mix(in srgb, var(--primary) 55%, #000);
		box-shadow: inset 0 0 0 calc(1.5 * var(--u)) color-mix(in srgb, var(--secondary) 55%, transparent);
		transition: filter 120ms ease, transform 80ms ease;
	}

	.icon:not(:disabled):hover,
	.step:not(:disabled):hover,
	.features:not(:disabled):hover {
		filter: brightness(1.25);
	}

	.icon:not(:disabled):active,
	.step:not(:disabled):active {
		transform: scale(0.94);
	}

	.icon.on {
		color: #1b1005;
		background: var(--secondary);
	}

	.step,
	.clear {
		width: calc(40 * var(--u));
		height: calc(40 * var(--u));
	}

	.features {
		display: flex;
		align-items: center;
		gap: calc(8 * var(--u));
		height: calc(52 * var(--u));
		padding: 0 calc(18 * var(--u)) 0 calc(14 * var(--u));
		border-radius: calc(26 * var(--u));
		font-weight: 700;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: #1b1005;
		background: linear-gradient(180deg, #fff1c2 0%, var(--secondary) 55%, #8a6220 100%);
		transition: filter 120ms ease;
	}

	.features svg {
		fill: currentColor;
		stroke: none;
	}

	.readout {
		display: flex;
		flex-direction: column;
		justify-content: center;
		min-width: calc(128 * var(--u));
		line-height: 1.1;
	}

	.readout.bet,
	.readout.armed {
		flex-direction: row;
		align-items: center;
		gap: calc(8 * var(--u));
	}

	.readout.armed {
		display: grid;
		grid-template-columns: 1fr auto;
		column-gap: calc(10 * var(--u));
	}

	.readout.armed .label {
		color: var(--secondary);
	}

	.readout.armed .clear {
		grid-column: 2;
		grid-row: 1 / span 2;
	}

	.stack {
		display: flex;
		flex-direction: column;
		align-items: center;
		min-width: calc(104 * var(--u));
	}

	.value {
		font-size: calc(27 * var(--u));
		font-weight: 700;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}

	.value.lit {
		color: var(--secondary);
	}

	.spin {
		display: grid;
		place-items: center;
		width: calc(112 * var(--u));
		height: calc(112 * var(--u));
		margin: 0 calc(4 * var(--u)) 0 auto;
		border-radius: 50%;
		color: #1b1005;
		font-weight: 700;
		font-size: calc(24 * var(--u));
		letter-spacing: 0.08em;
		text-transform: uppercase;
		background: radial-gradient(circle at 50% 28%, #fff6d8 0%, var(--secondary) 52%, #7a5418 100%);
		box-shadow:
			0 0 0 calc(4 * var(--u)) var(--ink),
			0 0 0 calc(6 * var(--u)) color-mix(in srgb, var(--secondary) 80%, transparent),
			0 calc(8 * var(--u)) calc(18 * var(--u)) rgba(0, 0, 0, 0.7);
		transition: transform 90ms ease, filter 120ms ease;
	}

	.spin svg {
		width: calc(56 * var(--u));
		height: calc(56 * var(--u));
		stroke-width: 4;
	}

	.spin:not(:disabled):hover {
		filter: brightness(1.08);
	}

	.spin:not(:disabled):active {
		transform: scale(0.95);
	}

	.spin.stop {
		color: var(--text);
		background: radial-gradient(circle at 50% 28%, color-mix(in srgb, var(--primary) 70%, #fff) 0%, var(--primary) 55%, color-mix(in srgb, var(--primary) 50%, #000) 100%);
	}

	.spin:disabled {
		opacity: 0.75;
	}

	/* Each turbo level has its own colour so the level reads at a glance. */
	.turbo {
		position: relative;
	}

	.turbo svg {
		fill: currentColor;
		stroke: none;
	}

	.turbo[data-level='0'] {
		color: var(--muted);
	}

	.turbo[data-level='1'] {
		color: #1b1005;
		background: var(--secondary);
	}

	.turbo[data-level='2'] {
		color: #fff;
		background: #e2452f;
		box-shadow: 0 0 calc(14 * var(--u)) #e2452f;
	}

	.turbo i {
		position: absolute;
		right: calc(6 * var(--u));
		bottom: calc(3 * var(--u));
		font-style: normal;
		font-weight: 700;
		font-size: calc(16 * var(--u));
	}

	/* Upright screens: readouts on top, controls underneath, pinned to the bottom. */
	:global(.dnl[data-layout='portrait']) .bar,
	:global(.dnl[data-layout='tablet']) .bar {
		left: 50%;
		top: auto;
		bottom: calc(26 * var(--u));
		width: calc(100% - 24 * var(--u));
		max-width: calc(860 * var(--u));
		height: auto;
		display: grid;
		grid-template-columns: 1fr auto 1fr;
		grid-template-areas:
			'balance win bet'
			'left spin tools';
		row-gap: calc(18 * var(--u));
		padding: calc(18 * var(--u));
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .left {
		grid-area: left;
	}

	/* no room for the word beside the spin button on a phone */
	:global(.dnl[data-layout='portrait']) .features span {
		display: none;
	}

	:global(.dnl[data-layout='portrait']) .features {
		width: calc(52 * var(--u));
		padding: 0;
		justify-content: center;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .balance {
		grid-area: balance;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .win {
		grid-area: win;
		align-items: center;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) :is(.bet, .armed, .spins) {
		grid-area: bet;
		justify-self: end;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .spins {
		align-items: flex-end;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .tools {
		grid-area: tools;
		justify-self: end;
	}

	:global(.dnl:is([data-layout='portrait'], [data-layout='tablet'])) .spin {
		grid-area: spin;
		width: calc(150 * var(--u));
		height: calc(150 * var(--u));
		margin: 0 calc(20 * var(--u));
	}
</style>
