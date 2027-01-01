<script lang="ts">
	// The info page, in Vampire Bride's order: headline numbers, how it plays, pays, how
	// ways (or lines) count, features, every mode with its cost and return, controls, and
	// the small print. Everything on it has a little life: each symbol moves its own way,
	// winning cells pulse in reel order, mode pictures drift. All numbers come from the
	// maths config, so the page cannot disagree with the maths files.
	import { stateBet } from 'state-shared';

	import { game, symbols, modes, maxWin, numReels, numRows, paylines, features } from '../game/gameConfig';
	import { assetUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, formatMultiple, socialText } from './format';

	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));
	const betWord = $derived(social ? 'play amount' : 'bet');
	const close = () => (stateShell.panel = null);

	const percent = (rtp: number) => `${(rtp * 100).toFixed(2)}%`;
	// A tumbling board pays for enough of a symbol anywhere on it: no ways, no lines.
	const anywhere = game.board?.kind === 'tumble';
	const ways = paylines.length || anywhere ? 0 : numRows ** numReels;
	const fewest = (rows: { kind: number | string }[]) => Math.min(...rows.map((row) => Number(row.kind)).filter(Number.isFinite));
	const figures = [
		anywhere
			? { value: `${fewest(symbols.find((symbol) => symbol.group !== 'special' && symbol.pays.length)?.pays ?? [{ kind: 8 }])}+`, label: 'Anywhere to win' }
			: ways
				? { value: ways.toLocaleString('en-US'), label: 'Ways to win' }
				: { value: String(paylines.length), label: 'Lines' },
		{ value: percent(modes[0].rtp), label: 'Return to player' },
		{ value: formatMultiple(maxWin), label: 'Max win' },
	];

	const paying = symbols.filter((symbol) => symbol.group !== 'special' && symbol.pays.length);
	// Counts that pay the same are shown as one row: 8-9, 10-11, 12-14, 15+.
	const payRows = (rows: { kind: number | string; pay: number }[]) => {
		if (!anywhere) return rows.map((row) => ({ label: String(row.kind), pay: row.pay }));
		const sorted = [...rows].sort((a, b) => Number(a.kind) - Number(b.kind));
		const groups: { from: number; to: number; pay: number }[] = [];
		for (const row of sorted) {
			const last = groups.at(-1);
			if (last && last.pay === row.pay && Number(row.kind) === last.to + 1) last.to = Number(row.kind);
			else groups.push({ from: Number(row.kind), to: Number(row.kind), pay: row.pay });
		}
		return groups
			.map((group, index) => ({
				label: index === groups.length - 1 ? `${group.from}+` : group.from === group.to ? `${group.from}` : `${group.from}-${group.to}`,
				pay: group.pay,
			}))
			.reverse();
	};
	const wild = symbols.find((symbol) => symbol.wild);
	const bonus = symbols.find((symbol) => symbol.bonus);
	const picture = (name: string) => assetUrl(`symbol.${name}`);

	// Three small boards showing how ways are counted, drawn with the game's own symbols.
	const star = paying[0]?.name;
	const filler = paying.slice(1).map((symbol) => symbol.name);
	const demo = (sum: string, caption: string, on: string[], wildAt?: string) => ({
		sum,
		caption,
		cells: Array.from({ length: numRows * numReels }, (_, index) => {
			const reel = index % numReels;
			const row = Math.floor(index / numReels);
			const cell = `${reel},${row}`;
			const hit = on.includes(cell);
			return {
				hit,
				delay: reel * 0.22,
				name: cell === wildAt && wild ? wild.name : hit ? star : filler[(row * numReels + reel * 3) % Math.max(filler.length, 1)],
			};
		}),
	});
	// Pay anywhere: a cluster scattered over the board, and what happens after it pays.
	const scattered = ['0,0', '2,1', '4,0', '6,2', '1,3', '3,2', '5,4', '0,4', '6,0'];
	const demos = anywhere
		? [
				demo(`${fewest(paying[0]?.pays ?? [{ kind: 8 }])} or more`, 'Enough of one symbol anywhere on the board pays. They do not need to touch.', scattered.slice(0, Math.min(9, fewest(paying[0]?.pays ?? [{ kind: 8 }])))),
				demo('Tumble', 'Winning symbols burst, the rest fall and new ones drop in. It keeps going while there are wins.', []),
			]
		: ways
		? [
				demo('1 way', 'One symbol on each of the first three reels.', ['0,1', '1,2', '2,0']),
				demo('2 × 1 × 2 = 4 ways', 'Count the matching symbols on each reel and multiply.', ['0,0', '0,2', '1,1', '2,1', '2,3']),
				...(wild ? [demo('Wild', 'A wild stands in for the symbol and completes the way.', ['0,1', '1,2', '2,1'], '1,2')] : []),
			]
		: [];

	const tiers = Object.entries(game.bonus.tiers ?? {}).map(([count, name]) => ({
		count: Number(count),
		name,
		line: game.bonus.tierLines?.[Number(count)],
	}));

	const cards = $derived(modes.map((mode) => ({
		key: mode.key,
		name: mode.feature?.name ?? 'Main game',
		line: mode.feature?.line ?? 'The standard game. Every bonus can land.',
		art: mode.feature ? (assetUrl(`card.deck.${mode.feature.slot}`) ?? assetUrl(`card.feature.${mode.feature.slot}`)) : undefined,
		lettering: mode.feature ? (assetUrl(`title.deck.${mode.feature.slot}`) ?? assetUrl(`title.feature.${mode.feature.slot}`)) : undefined,
		facts: [
			['Cost', `${formatMultiple(mode.cost)} ${social ? 'play' : 'bet'}`],
			['Return', percent(mode.rtp)],
			['Max win', formatMultiple(mode.maxWin)],
			// a mystery buy lists which bonus it gives and how often
			...(mode.feature?.chances ?? []).map(([name, value]) => [name, `${value.toFixed(1)}%`]),
		],
	})));

	const controls = $derived([
		['SPIN', 'Spin. Press again, or press space, to stop the reels early. It never changes the result.'],
		['FEATURES', 'Choose a feature, confirm it, then press spin. Nothing starts until you press spin. ' + (features.some((feature) => feature.kind === 'chance') ? 'A bonus or a special spin is played once, then the game goes back to a normal spin. ' + features.filter((feature) => feature.kind === 'chance').map((feature) => feature.name).join(', ') + '' + (features.filter((feature) => feature.kind === 'chance').length > 1 ? ' stay on until you switch them off.' : ' stays on until you switch it off.') : 'It is played once, then the game goes back to a normal spin.')],
		['− +', `Lower or raise the ${social ? 'play amount' : 'bet'}.`],
		['AUTO', 'Play a number of rounds in a row. Autoplay stops when a bonus is won.'],
		['TURBO', 'Press once for faster spins and twice for the fastest. A bonus that lands starts at normal speed, and win banners are never sped up.'],
		['SKIP', 'Shown during free spins. It asks first, and tells you if a big win is still to come so you can watch it.'],
		['MENU', 'This page, and sound.'],
	]);
	const tones = game.hud?.deck?.tones;
</script>

<svelte:window onkeydown={(event) => event.key === 'Escape' && close()} />

<section class="info" class:tinted={Boolean(tones)} style:--t0={tones?.[0]} style:--t1={tones?.[1]} role="dialog" aria-modal="true" aria-label="Game info" use:socialText={social}>
	<header>
		<h2>Info</h2>
		<button class="close" aria-label="Close" onclick={close}>
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
		</button>
	</header>

	<div class="scroll">
		<div class="pages">
			<section>
				<div class="figures">
					{#each figures as figure}
						<div class="figure"><span class="value">{figure.value}</span><span class="label">{figure.label}</span></div>
					{/each}
				</div>
				<div class="prose">
					<p><b>{game.title}</b> is played on {numReels} reels and {numRows} rows.</p>
				</div>
			</section>

			<section>
				<h3>Pays</h3>
				<p class="note">Shown at the current {betWord} of {formatMoney(stateBet.betAmount)}{ways ? ', for one way' : ''}.</p>
				<div class="pays">
					{#each paying as symbol, index}
						<div class="pay wood">
							<img
								class="move-{game.idle?.[symbol.name] ?? 'breathe'}"
								style:animation-delay="{-((index * 0.7) % 2.4)}s"
								src={picture(symbol.name)}
								alt={symbol.name}
								draggable="false"
							/>
							<dl>
								{#each payRows(symbol.pays) as row}
									<div><dt>{row.label}</dt><dd>{formatMoney(row.pay * stateBet.betAmount)}</dd></div>
								{/each}
							</dl>
						</div>
					{/each}
				</div>
			</section>

			{#if demos.length}
				<section>
					<h3>{anywhere ? 'Pays anywhere' : `${ways.toLocaleString('en-US')} ways`}</h3>
					<div class="demos">
						{#each demos as board}
							<figure class="wood">
								<div class="sum">{board.sum}</div>
								<div class="board" style:grid-template-columns="repeat({numReels}, 1fr)">
									{#each board.cells as cell}
										<div class="cell" class:on={cell.hit} style:--d="{cell.delay}s">
											{#if cell.name}<img src={picture(cell.name)} alt="" draggable="false" />{/if}
										</div>
									{/each}
								</div>
								<figcaption>{board.caption}</figcaption>
							</figure>
						{/each}
					</div>
				</section>
			{/if}

			<section>
				<h3>Features</h3>
				<div class="feats">
					{#if wild}
						<article class="feat wood">
							<img class="icon move-{game.idle?.[wild.name] ?? 'breathe'}" src={picture(wild.name)} alt="" draggable="false" />
							<div><h4>Wild</h4><p>Stands in for every symbol except the bonus symbol.</p></div>
						</article>
					{/if}
					{#if bonus}
						<article class="feat wood">
							<img class="icon move-{game.idle?.[bonus.name] ?? 'breathe'}" src={picture(bonus.name)} alt="" draggable="false" />
							<div>
								<h4>Bonus</h4>
								{#if tiers.length}
									{#each tiers as tier}<p><b>{tier.count}</b> start <b>{tier.name}</b>{tier.line ? `: ${tier.line}` : ''}.</p>{/each}
								{:else}
									<p>{game.bonus.triggerCount} or more start {game.bonus.name}.</p>
								{/if}
								<!-- Engine checks that the retrigger rule is stated, whichever way it goes -->
								<p>{game.bonus.retrigger ?? 'Free spins cannot be retriggered: no more free spins are added during the free spins.'}</p>
							</div>
						</article>
					{/if}
				</div>
				<ol class="rules">
					{#each game.rules as rule}<li>{rule}</li>{/each}
				</ol>
			</section>

			<section>
				<h3>Modes</h3>
				<p class="note">Every mode can reach the max win of {formatMultiple(maxWin)}.</p>
				<!-- the cap, said plainly: a capped round pays less than the paytable would (checked against the rules by Engine's reviewers) -->
				<p class="note">Wins are capped at {formatMultiple(maxWin)}: when a round's total win reaches it, the round pays {formatMultiple(maxWin)} and ends.</p>
				<div class="modes">
					{#each cards as card}
						<article class="mode wood">
							{#if card.art}
								<div class="banner">
									<img class="art" src={card.art} alt="" draggable="false" />
									<div class="fade"></div>
									{#if card.lettering}<img class="title" src={card.lettering} alt="" draggable="false" />{/if}
								</div>
							{/if}
							<div class="body">
								<h4>{card.name}</h4>
								<p>{card.line}</p>
								<dl>
									{#each card.facts as [label, value]}<div><dt>{label}</dt><dd>{value}</dd></div>{/each}
								</dl>
							</div>
						</article>
					{/each}
				</div>
			</section>

			<section>
				<h3>Controls</h3>
				<div class="controls">
					{#each controls as [key, text]}
						<div><span class="key">{key}</span><p>{text}</p></div>
					{/each}
				</div>
			</section>

			<section class="legal">
				<p>
					The result of every round is decided when the round starts. A round that is interrupted resumes
					where it stopped when the game is opened again.
				</p>
				<p>
					The return to player is a theoretical average over a very large number of rounds; a single
					session can differ widely from it. The reels shown are an illustration of the result.
				</p>
				<!-- Engine's general game disclaimer, word for word (required in every game's rules) -->
				<p>
					Malfunction voids all wins and plays. A consistent internet connection is required. In the event of a
					disconnection, reload the game to finish any uncompleted rounds. The expected return is calculated over
					many plays. The game display is not representative of any physical device and is for illustrative
					purposes only. Winnings are settled according to the amount received from the Remote Game Server and not
					from events within the web browser. TM and © 2026 Engine.
				</p>
				<p class="version">{game.title} · DNL Studios · v{game.version}</p>
			</section>
		</div>
	</div>
</section>

<style>
	.info {
		position: absolute;
		inset: 0;
		z-index: 60;
		display: flex;
		flex-direction: column;
		background: var(--t0, rgba(9, 7, 13, 0.96));
		color: #d9d3e2;
		font-family: 'Rubik', system-ui, sans-serif;
		animation: rise 240ms ease both;
		--accent: var(--secondary, #ffc531);
	}

	/* the page in the bonus menu's own colours (game.hud.deck.tones); it was the same black page in every game: harsh review, 31 Dec 2026 */
	.tinted { --card: color-mix(in srgb, var(--t1) 62%, var(--t0)); }
	.tinted h3 { color: var(--accent); }
	header {
		position: relative;
		flex: none;
		display: grid;
		place-items: center;
		height: clamp(52px, 9vh, 84px);
	}

	h2 {
		margin: 0;
		font: 400 clamp(20px, 3.4vh, 30px) / 1 'Titan One', sans-serif;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #fff;
	}

	.close {
		position: absolute;
		right: max(14px, calc(50% - 440px));
		top: 50%;
		width: 44px;
		height: 44px;
		margin-top: -22px;
		border: 0;
		border-radius: 50%;
		background: rgba(255, 255, 255, 0.1);
		cursor: pointer;
	}
	.close svg {
		width: 22px;
		height: 22px;
		fill: none;
		stroke: #fff;
		stroke-width: 2.6;
		stroke-linecap: round;
	}

	.scroll {
		flex: 1;
		overflow-y: auto;
		overscroll-behavior: contain;
		touch-action: pan-y;
		padding: 22px 16px 60px;
		-webkit-mask-image: linear-gradient(180deg, transparent 0, #000 22px, #000 calc(100% - 40px), transparent 100%);
		mask-image: linear-gradient(180deg, transparent 0, #000 22px, #000 calc(100% - 40px), transparent 100%);
	}

	.pages {
		display: flex;
		flex-direction: column;
		gap: 44px;
		width: min(880px, 100%);
		margin: 0 auto;
	}

	h3 {
		margin: 0 0 14px;
		font: 400 22px/28px 'Titan One', sans-serif;
		letter-spacing: 0.06em;
		text-align: center;
		text-transform: uppercase;
		color: #fff;
	}

	h4 {
		margin: 0 0 6px;
		font: 400 18px/1.2 'Titan One', sans-serif;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #fff;
	}

	p {
		margin: 0;
	}

	.note {
		margin: -6px 0 16px;
		text-align: center;
		color: #a9a2b6;
		font-size: 14px;
	}

	.prose {
		max-width: 640px;
		margin: 0 auto;
		text-align: center;
		font-size: 15px;
		line-height: 1.55;
	}
	b {
		color: #fff;
	}

	.figures {
		display: flex;
		justify-content: center;
		flex-wrap: wrap;
		gap: 14px 44px;
		margin-bottom: 22px;
	}
	.figure {
		display: grid;
		justify-items: center;
		gap: 4px;
	}
	.value {
		font: 400 34px/1 'Titan One', sans-serif;
		color: var(--accent);
		animation: float 3.6s ease-in-out infinite;
	}
	.figure:nth-child(2) .value {
		animation-delay: -1.2s;
	}
	.figure:nth-child(3) .value {
		animation-delay: -2.4s;
	}
	.label {
		font: 700 12px/1.2 'Rubik', system-ui, sans-serif;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: #a9a2b6;
	}

	.wood {
		background: var(--card, #111);
		border-radius: 10px;
	}

	.pays {
		display: grid;
		grid-template-columns: repeat(4, 1fr);
		gap: 12px;
	}
	.pay {
		display: grid;
		justify-items: center;
		gap: 8px;
		padding: 14px 10px 12px;
	}
	.pay img {
		width: 96px;
		height: 96px;
		object-fit: contain;
	}
	.pay dl {
		display: grid;
		gap: 5px;
		width: 100%;
		max-width: 150px;
		margin: 0;
	}
	.pay dl div {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 8px;
	}
	.pay dt {
		display: grid;
		place-items: center;
		min-width: 24px;
		padding: 0 5px;
		box-sizing: border-box;
		white-space: nowrap;
		height: 24px;
		border-radius: 12px;
		background: radial-gradient(circle at 35% 30%, #fff6c0, #ffc531 55%, #a8650a);
		color: #4a2a00;
		font: 900 12px/1 'Rubik', sans-serif;
		box-shadow: 0 0 0 1.5px #6b3d00;
	}
	.pay dd {
		margin: 0;
		color: #fff;
		font-size: 15px; /* (it took the shell's scaled size: 9 px on a phone, smaller than the coin beside it) */
		font-weight: 800;
		font-variant-numeric: tabular-nums;
	}

	.demos {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 14px;
	}
	figure {
		display: grid;
		justify-items: center;
		gap: 8px;
		margin: 0;
		padding: 14px 10px;
	}
	.sum {
		font: 400 18px/1 'Titan One', sans-serif;
		color: var(--accent);
	}
	.board {
		display: grid;
		gap: 3px;
		width: 100%;
		max-width: 190px;
	}
	.cell {
		aspect-ratio: 1;
		display: grid;
		place-items: center;
		border-radius: 4px;
		background: #1f1d24;
	}
	.cell img {
		width: 86%;
		height: 86%;
		object-fit: contain;
		opacity: 0.22;
	}
	.cell.on {
		background: #3a1114;
		animation: cell 1.8s ease-in-out infinite;
		animation-delay: var(--d, 0s);
	}
	.cell.on img {
		opacity: 1;
		animation: hit 1.8s ease-in-out infinite;
		animation-delay: var(--d, 0s);
	}
	figcaption {
		font-size: 13px;
		color: #a9a2b6;
		text-align: center;
	}

	.feats {
		display: grid;
		gap: 12px;
	}
	.feat {
		display: grid;
		grid-template-columns: 120px 1fr;
		gap: 18px;
		align-items: center;
		padding: 14px 18px 14px 14px;
		font-size: 14.5px;
		line-height: 1.5;
	}
	.feat .icon {
		width: 120px;
		height: 120px;
		object-fit: contain;
	}
	.rules {
		max-width: 680px;
		margin: 18px auto 0;
		padding-left: 22px;
		font-size: 14.5px;
		line-height: 1.55;
	}
	.rules li + li {
		margin-top: 6px;
	}

	.modes {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 14px;
	}
	.mode {
		display: flex;
		flex-direction: column;
		overflow: hidden;
	}
	.banner {
		position: relative;
		/* the card pictures are 640 x 400: the banner keeps that shape so nothing is cut off */
		aspect-ratio: 640 / 400;
		overflow: hidden;
	}
	.banner .art {
		display: block;
		width: 100%;
		height: 100%;
		object-fit: cover;
		animation: drift 10s ease-in-out infinite;
	}
	.fade {
		position: absolute;
		inset: 0;
		background: linear-gradient(180deg, transparent 62%, var(--card, #111) 100%);
	}
	.banner .title {
		position: absolute;
		left: 50%;
		bottom: 6px;
		max-width: 66%;
		max-height: 46%;
		object-fit: contain;
		transform: translateX(-50%);
		filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.67));
		animation: title 3.4s ease-in-out infinite;
	}
	.banner::after {
		content: '';
		position: absolute;
		top: 0;
		bottom: 0;
		left: 0;
		width: 28%;
		background: linear-gradient(90deg, rgba(255, 255, 255, 0), rgba(255, 255, 255, 0.18), rgba(255, 255, 255, 0));
		animation: shine 5.5s ease-in-out infinite;
		pointer-events: none;
	}
	.mode:nth-child(odd) .banner::after {
		animation-delay: -2.6s;
	}
	.body {
		display: grid;
		gap: 8px;
		padding: 12px 16px 16px;
		font-size: 14px;
		line-height: 1.5;
	}
	.body h4 {
		margin: 0;
		font-size: 17px;
	}
	.body dl {
		display: grid;
		gap: 6px;
		margin: 4px 0 0;
		font-size: 13.5px;
	}
	.body dl div {
		display: flex;
		align-items: baseline;
		gap: 6px;
	}
	.body dt {
		color: #a9a2b6;
	}
	.body dl div::before {
		content: '';
		order: 1;
		flex: 1;
		border-bottom: 1px dotted rgba(255, 255, 255, 0.3);
		transform: translateY(-3px);
	}
	.body dd {
		order: 2;
		margin: 0;
		color: #fff;
		font-weight: 800;
		font-variant-numeric: tabular-nums;
	}

	.controls {
		display: grid;
		gap: 10px;
		max-width: 640px;
		margin: 0 auto;
		font-size: 14.5px;
		line-height: 1.5;
	}
	.controls div {
		display: grid;
		grid-template-columns: 96px 1fr;
		gap: 16px;
		align-items: center;
	}
	.key {
		justify-self: end;
		display: grid;
		place-items: center;
		min-width: 42px;
		height: 38px;
		padding: 0 10px;
		border-radius: 8px;
		background: #fff;
		color: #111;
		font: 800 11px/1 'Rubik', sans-serif;
		letter-spacing: 0.08em;
		white-space: nowrap;
	}

	.legal {
		display: grid;
		gap: 10px;
		max-width: 680px;
		margin: 0 auto;
		text-align: center;
		font-size: 12.5px;
		line-height: 1.55;
		color: #a9a2b6;
	}
	.version {
		letter-spacing: 0.08em;
	}

	/* each symbol moves its own way, matching its movement on the reels */
	.move-tick {
		transform-origin: 50% 10%;
		animation: swing 2.2s ease-in-out infinite;
	}
	.move-tip {
		animation: tip 3.4s ease-in-out infinite;
	}
	.move-bob {
		animation: swirl 2.6s ease-in-out infinite;
	}
	.move-beat {
		animation: beat 1.9s ease-in-out infinite;
	}
	.move-flap {
		animation: flap 2.6s ease-in-out infinite;
	}
	.move-rock {
		transform-origin: 50% 90%;
		animation: swing 3.4s ease-in-out infinite;
	}
	.move-breathe {
		animation: gem 3s ease-in-out infinite;
	}

	@keyframes rise {
		from { opacity: 0; transform: translateY(12px); }
	}
	@keyframes float {
		0%, 100% { transform: translateY(0); }
		50% { transform: translateY(-5px); }
	}
	@keyframes swing {
		0%, 100% { transform: rotate(-7deg); }
		50% { transform: rotate(7deg); }
	}
	@keyframes tip {
		0%, 62%, 100% { transform: rotate(0) translateY(0); }
		76% { transform: rotate(-12deg) translateY(-7px); }
	}
	@keyframes swirl {
		0%, 100% { transform: rotate(-5deg); }
		50% { transform: rotate(5deg) translateY(-2px); }
	}
	@keyframes beat {
		0%, 40%, 100% { transform: scale(1); }
		12% { transform: scale(1.13); }
		26% { transform: scale(1.07); }
	}
	@keyframes flap {
		0%, 100% { transform: translateY(0) rotate(-3deg); }
		50% { transform: translateY(-7px) rotate(3deg); }
	}
	@keyframes gem {
		0%, 100% { transform: perspective(300px) rotateY(-18deg) scale(1); filter: brightness(1); }
		50% { transform: perspective(300px) rotateY(18deg) scale(1.05); filter: brightness(1.2); }
	}
	@keyframes hit {
		0%, 100% { transform: scale(1); }
		50% { transform: scale(1.16); }
	}
	@keyframes cell {
		0%, 100% { box-shadow: inset 0 0 0 1.5px var(--accent); }
		50% { box-shadow: inset 0 0 0 1.5px var(--accent), 0 0 10px rgba(255, 107, 102, 0.67); }
	}
	@keyframes drift {
		0%, 100% { transform: scale(1); }
		50% { transform: scale(1.04); }
	}
	@keyframes title {
		0%, 100% { transform: translate(-50%, 0); }
		50% { transform: translate(-50%, -5px); }
	}
	@keyframes shine {
		0%, 70% { transform: translateX(-140%) skewX(-18deg); }
		100% { transform: translateX(260%) skewX(-18deg); }
	}

	@media (max-width: 640px) {
		.pages { gap: 36px; }
		.value { font-size: 24px; }
		.figures { gap: 12px 26px; }
		.pays { grid-template-columns: repeat(2, 1fr); }
		.demos { grid-template-columns: 1fr; }
		.feat { grid-template-columns: 84px 1fr; }
		.feat .icon { width: 84px; height: 84px; }
		.modes { grid-template-columns: 1fr; }
	}

	@media (prefers-reduced-motion: reduce) {
		.info *, .info *::after { animation: none !important; }
	}
</style>
