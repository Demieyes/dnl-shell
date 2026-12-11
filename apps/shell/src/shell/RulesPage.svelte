<script lang="ts">
	// Rules page: headline numbers, short rules, paytable for high and low
	// symbols, RTP for every mode, general terms. All numbers come from the
	// maths config, so the page cannot disagree with the maths files.
	import { stateBet } from 'state-shared';

	import { game, symbols, modes, maxWin, numReels, numRows, paylines } from '../game/gameConfig';
	import { assetUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, formatMultiple } from './format';
	import Panel from './Panel.svelte';

	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));
	const baseRtp = modes[0].rtp;
	const groups = [
		{ title: 'High symbols', items: symbols.filter((symbol) => symbol.group === 'high') },
		{ title: 'Low symbols', items: symbols.filter((symbol) => symbol.group === 'low') },
	];
	const wild = symbols.find((symbol) => symbol.wild);
	const bonus = symbols.find((symbol) => symbol.bonus);
	const modeName = (key: string) =>
		modes.find((mode) => mode.key === key)?.feature?.name ?? 'Main game';
</script>

<Panel title="Rules" wide onclose={() => (stateShell.panel = null)}>
	<ul class="headline">
		<li><span class="label">Max win</span><strong>{formatMultiple(maxWin)}</strong></li>
		<li><span class="label">RTP</span><strong>{(baseRtp * 100).toFixed(2)}%</strong></li>
		<li><span class="label">Reels</span><strong>{numReels} x {numRows}</strong></li>
		{#if paylines.length}
			<li><span class="label">Lines</span><strong>{paylines.length}</strong></li>
		{/if}
	</ul>

	<h3>How to play</h3>
	<ol class="rules">
		{#each game.rules as rule}<li>{rule}</li>{/each}
	</ol>

	{#each groups as group}
		<h3>{group.title}</h3>
		<ul class="paytable">
			{#each group.items as symbol}
				<li>
					<img src={assetUrl(`symbol.${symbol.name}`)} alt={symbol.name} draggable="false" />
					<table>
						<tbody>
							{#each symbol.pays as row}
								<tr><th>{row.kind}</th><td>{formatMoney(row.pay * stateBet.betAmount)}</td></tr>
							{/each}
						</tbody>
					</table>
				</li>
			{/each}
		</ul>
	{/each}

	<h3>Special symbols</h3>
	<ul class="paytable">
		{#if wild}
			<li>
				<img src={assetUrl(`symbol.${wild.name}`)} alt="Wild" draggable="false" />
				<div>
					<strong>Wild</strong>
					{#if wild.pays.length}
						<table>
							<tbody>
								{#each wild.pays as row}
									<tr><th>{row.kind}</th><td>{formatMoney(row.pay * stateBet.betAmount)}</td></tr>
								{/each}
							</tbody>
						</table>
					{/if}
				</div>
			</li>
		{/if}
		{#if bonus}
			<li>
				<img src={assetUrl(`symbol.${bonus.name}`)} alt="Bonus" draggable="false" />
				<div>
					<strong>Bonus</strong>
					<p>{game.bonus.triggerCount} or more start {game.bonus.name}.</p>
				</div>
			</li>
		{/if}
	</ul>
	<p class="note">Pays are shown for the current {social ? 'play amount' : 'bet'} of {formatMoney(stateBet.betAmount)}.</p>

	<h3>RTP by mode</h3>
	<table class="modes">
		<thead>
			<tr><th>Mode</th><th>Cost</th><th>RTP</th><th>Max win</th></tr>
		</thead>
		<tbody>
			{#each modes as mode}
				<tr>
					<td>{modeName(mode.key)}</td>
					<td>{formatMultiple(mode.cost)}</td>
					<td>{(mode.rtp * 100).toFixed(2)}%</td>
					<td>{formatMultiple(mode.maxWin)}</td>
				</tr>
			{/each}
		</tbody>
	</table>

	<h3>General</h3>
	<p class="note">
		The result of every round is decided when the round starts. A round that is interrupted resumes
		where it stopped when the game is opened again. Malfunction voids all pays and plays. The
		theoretical return to player (RTP) is calculated over a very large number of rounds.
	</p>
</Panel>

<style>
	.headline {
		display: grid;
		grid-template-columns: repeat(4, 1fr);
		gap: calc(12 * var(--u));
		margin: 0;
		padding: 0;
		list-style: none;
	}

	.headline li {
		display: flex;
		flex-direction: column;
		padding: calc(12 * var(--u)) calc(16 * var(--u));
		border-radius: calc(10 * var(--u));
		background: rgba(255, 255, 255, 0.06);
	}

	.headline strong {
		font-size: calc(32 * var(--u));
		color: var(--secondary);
	}

	h3 {
		margin: calc(24 * var(--u)) 0 calc(10 * var(--u));
		font-family: var(--display);
		font-size: calc(22 * var(--u));
		letter-spacing: 0.05em;
		color: var(--secondary);
	}

	.rules {
		margin: 0;
		padding-left: 1.2em;
		font-size: calc(21 * var(--u));
		line-height: 1.4;
	}

	.paytable {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(calc(210 * var(--u)), 1fr));
		gap: calc(12 * var(--u));
		margin: 0;
		padding: 0;
		list-style: none;
	}

	.paytable li {
		display: flex;
		align-items: center;
		gap: calc(12 * var(--u));
		padding: calc(10 * var(--u));
		border-radius: calc(10 * var(--u));
		background: rgba(255, 255, 255, 0.06);
	}

	.paytable img {
		width: calc(84 * var(--u));
		height: calc(84 * var(--u));
		object-fit: contain;
	}

	.paytable p {
		margin: 0;
		font-size: calc(19 * var(--u));
	}

	table {
		border-collapse: collapse;
		font-size: calc(20 * var(--u));
		font-variant-numeric: tabular-nums;
	}

	.paytable th {
		padding-right: calc(12 * var(--u));
		font-weight: 700;
		color: var(--muted);
		text-align: left;
	}

	.modes {
		width: 100%;
	}

	.modes th,
	.modes td {
		padding: calc(8 * var(--u)) calc(10 * var(--u));
		text-align: left;
		border-bottom: calc(1 * var(--u)) solid rgba(255, 255, 255, 0.12);
	}

	.modes th {
		font-size: calc(15 * var(--u));
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--muted);
	}

	.note {
		margin: calc(10 * var(--u)) 0 0;
		font-size: calc(18 * var(--u));
		line-height: 1.4;
		color: var(--muted);
	}

	:global(.dnl[data-layout='portrait']) .headline {
		grid-template-columns: repeat(2, 1fr);
	}
</style>
