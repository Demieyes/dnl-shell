<script lang="ts">
	// The bonus menu as a deck (game.hud.deck; Dylan, Dec 2026): one big card at a time, its neighbours grey beside it,
	// BONUS and SPINS on two tabs, the bet and one REVIEW button under it. Review opens a check sheet with the price in
	// plain rows; its Confirm arms the option exactly as the card grid (FeaturesMenu) does. Nothing is paid for here.
	import { stateBet, stateConfig } from 'state-shared';

	import { getContext } from '../game/context';
	import { game, features, getModeStats, BASE_MODE, type Feature } from '../game/gameConfig';
	import { assetUrl, fileUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, socialText } from './format';
	import { audio } from './audio';

	const context = getContext();
	const size = $derived(context.stateLayoutDerived.canvasSizes());
	const land = $derived(size.width > size.height * 1.05);
	const unit = $derived(land ? Math.min(size.width / 1010, size.height / 690) : Math.min(size.width / 390, size.height / 610));
	const deck = game.hud!.deck!;
	const crest = game.hud?.buyFace ? fileUrl(game.hud.buyFace) : undefined;
	const social = $derived(Boolean(stateShellDerived.jurisdiction().socialCasino));

	/** slots 7 to 9 of the ladder start a bonus straight away (9 is often a mystery one) */
	/** only an enhancer stays on; everything else is one round (game/utils.ts, playBet) */
	const staysOn = (feature: Feature) => feature.kind === 'chance';
	const isBonus = (feature: Feature) => feature.kind === 'buy' || feature.slot >= 7;

	// ---- what is on show ----------------------------------------------------
	const groups = [
		{ id: 'bonus', label: 'BONUS', items: features.filter((feature) => isBonus(feature)) },
		{ id: 'spins', label: 'SPINS', items: features.filter((feature) => !isBonus(feature)) },
	].filter((group) => group.items.length);
	let tab = $state(0);
	let at = $state(0);
	const items = $derived(groups[tab].items);
	const shown = $derived(items[at]);
	/** where a card stands: 0 in the middle, 1 to its right, -1 to its left, else out of sight */
	const place = (index: number) => {
		const n = items.length;
		if (n === 2) return index - at;
		const d = (index - at + n) % n;
		return d === 0 ? 0 : d === 1 ? 1 : d === n - 1 ? -1 : 2;
	};
	const click = () => audio.play('sfx.click');
	const go = (by: number) => {
		if (items.length < 2) return;
		click();
		at = (at + by + items.length) % items.length;
	};
	const turnTo = (index: number) => {
		click();
		tab = index;
		at = 0;
	};

	// a drag across the cards turns them
	let from: number | null = null;
	let dragged = false;
	const down = (event: PointerEvent) => { from = event.clientX; dragged = false; };
	const up = (event: PointerEvent) => {
		if (from === null) return;
		const by = event.clientX - from;
		from = null;
		if (Math.abs(by) < 36) return;
		dragged = true;
		go(by < 0 ? 1 : -1);
	};
	const tapCard = (feature: Feature, index: number) => {
		if (dragged) { dragged = false; return; }
		if (index === at) review(feature);
		else { click(); at = index; }
	};

	// ---- the bet and the price ----------------------------------------------
	const betOptions = $derived(stateConfig.betAmountOptions);
	const betIndex = $derived(Math.max(0, betOptions.findIndex((value) => value >= stateBet.betAmount)));
	const stepBet = (by: 1 | -1) => {
		const next = betOptions[betIndex + by];
		if (next === undefined) return;
		click();
		stateBet.betAmount = next;
	};
	const price = (feature: Feature) => stateBet.betAmount * feature.cost;
	const isOn = (feature: Feature) => stateShell.armedMode === feature.mode;
	const oneIn = (value: number | null | undefined) =>
		!value || value < 1.05 ? null : value >= 1e6 ? `1 in ${+(value / 1e6).toFixed(1)}m` : value >= 1000 ? `1 in ${+(value / 1000).toFixed(1)}k` : `1 in ${Math.round(value)}`;
	const facts = (feature: Feature) => {
		const stats = getModeStats(feature.mode);
		const rows: [string, string | null][] = (feature.chances ?? []).map(([name, value]) => [name, `${value.toFixed(1)}%`]);
		if (stats) rows.push(['Profit chance', `${(stats.profitChance * 100).toFixed(stats.profitChance < 0.1 ? 1 : 0)}%`], ['Any bonus', oneIn(stats.anyBonusOneIn)], ['Max win', oneIn(stats.maxWinOneIn)]);
		return rows.filter((row): row is [string, string] => Boolean(row[1]));
	};

	// ---- review and confirm -------------------------------------------------
	const pending = $derived(features.find((feature) => feature.mode === stateShell.pendingMode));
	const short = $derived(Boolean(pending) && price(pending!) > stateBet.balanceAmount);
	const review = (feature: Feature) => {
		click();
		if (isOn(feature)) stateShellDerived.arm(BASE_MODE);
		else stateShell.pendingMode = feature.mode;
	};
	const close = () => {
		click();
		if (pending) stateShell.pendingMode = null;
		else stateShell.panel = null;
	};
	const confirm = () => {
		if (!pending || short) return;
		audio.play('sfx.confirm');
		stateShellDerived.arm(pending.mode);
		stateShell.pendingMode = null;
		stateShell.panel = null;
	};
	const onkeydown = (event: KeyboardEvent) => {
		if (event.key === 'Escape') close();
		else if (!pending && event.key === 'ArrowRight') go(1);
		else if (!pending && event.key === 'ArrowLeft') go(-1);
	};

	const frameArt = fileUrl('ui/deck-frame.webp');
	const picture = (feature: Feature) => assetUrl(`card.deck.${feature.slot}`) ?? assetUrl(`card.feature.${feature.slot}`);
	const lettering = (feature: Feature) => assetUrl(`title.deck.${feature.slot}`) ?? assetUrl(`title.feature.${feature.slot}`);
	const t = deck.tones;
</script>

<svelte:window {onkeydown} />

{#snippet cross()}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 5.5l13 13M18.5 5.5l-13 13" /></svg>{/snippet}
{#snippet line(d: string)}<svg viewBox="0 0 24 24" aria-hidden="true"><path {d} /></svg>{/snippet}

<div class="dlg" class:land class:port={!land} style:--f="{unit}px" style:--frame={frameArt ? `url("${frameArt}")` : undefined} style:--panel={t?.[0]} style:--raised={t?.[1]} style:--hot={t?.[2]} style:--small={t?.[3]} style:--fa={deck.frame?.[0]} style:--fb={deck.frame?.[1]} style:--fc={deck.frame?.[2]} role="dialog" aria-modal="true" aria-label="Bonus menu" use:socialText={social}>
	<div class="backdrop" role="presentation" onclick={close}></div>

	{#if pending}
		<section class="panel sheet" class:framed={Boolean(frameArt)}>
			<header>
				<h2>{isBonus(pending) ? 'Play this bonus?' : staysOn(pending) ? 'Turn this on?' : 'Play this spin?'}</h2>
				<button type="button" class="close" aria-label="Back" onclick={close}>{@render cross()}</button>
			</header>
			<div class="ticket">
				<div class="thumb" style:background-image={`url("${picture(pending)}")`}></div>
				<div class="what">
					<strong class:long={pending.name.length > 11}>{pending.name}</strong>
					{#if pending.tag}<b>{pending.tag}</b>{/if}
					<em>{staysOn(pending) ? 'Stays on until you switch it off' : isBonus(pending) ? 'Starts when you press spin' : 'One spin, when you press spin'}</em>
				</div>
			</div>
			<p class="line">{pending.line}</p>
			<p class="facts">{#each facts(pending) as [label, value]}<span>{label} <b>{value}</b></span>{/each}</p>
			<dl>
				<div><dt>{social ? 'PLAY' : 'BET'}</dt><dd>{formatMoney(stateBet.betAmount)}</dd></div>
				<div class="main"><dt>{staysOn(pending) ? 'EACH SPIN' : 'PRICE'} <i>{pending.cost}x</i></dt><dd class="price">{formatMoney(price(pending))}</dd></div>
				<div><dt>CHARGED NOW</dt><dd>{formatMoney(0)}</dd></div>
			</dl>
			{#if short}<p class="low">Balance is lower than the price at this {social ? 'play amount' : 'bet'}.</p>{/if}
			<footer>
				<button type="button" class="no" onclick={close}>CANCEL</button>
				<button type="button" class="go" disabled={short} onclick={confirm}>CONFIRM</button>
			</footer>
		</section>
	{:else}
		<section class="panel menu" class:framed={Boolean(frameArt)}>
			<header>
				{#if crest}<img class="crest" src={crest} alt="" />{/if}
				<h2 class="title"><span>{deck.title[0]}</span><span>{deck.title[1]}</span></h2>
				<div class="money"><span>BALANCE</span><strong>{formatMoney(stateBet.balanceAmount)}</strong></div>
				<button type="button" class="close" aria-label="Close" onclick={close}>{@render cross()}</button>
			</header>
			{#if groups.length > 1}
				<div class="tabs" role="tablist">
					{#each groups as group, index (group.id)}
						<button type="button" role="tab" aria-selected={index === tab} class:on={index === tab} onclick={() => turnTo(index)}><span>{group.label}</span></button>
					{/each}
				</div>
			{/if}

			<div class="stage" role="presentation" onpointerdown={down} onpointerup={up} onpointercancel={() => (from = null)}>
				{#each items as feature, index (feature.slot)}
					{@const where = place(index)}
					<button type="button" class="face" class:card={where === 0} data-at={where} class:lit={isOn(feature)} aria-label="{where === 0 ? 'Review' : 'Show'} {feature.name}" tabindex={Math.abs(where) > 1 ? -1 : 0} onclick={() => tapCard(feature, index)}>
						<span class="pic" style:background-image={`url("${picture(feature)}")`}></span>
						<span class="label"><b>{feature.name}</b><i>{formatMoney(price(feature))}</i></span>
						{#if lettering(feature)}<img class="name" class:big={Boolean(assetUrl(`title.deck.${feature.slot}`))} src={lettering(feature)} alt="" draggable="false" />{:else}<span class="name text">{feature.name}</span>{/if}
						<span class="tag"><span>{#if feature.tag}{feature.tag} <em>/</em> {/if}{feature.cost}X {social ? 'PLAY' : 'BET'}</span></span>
					</button>
				{/each}
				{#if items.length > 1}
					<button type="button" class="arrow prev" aria-label="Previous" onclick={() => go(-1)}>{@render line('M15 5l-7 7 7 7')}</button>
					<button type="button" class="arrow next" aria-label="Next" onclick={() => go(1)}>{@render line('M9 5l7 7-7 7')}</button>
				{/if}
			</div>
			<div class="dots" aria-hidden="true">{#each items as _, index}<i class:on={index === at}></i>{/each}</div>

			<footer class="dock">
				<div class="bet">
					<button type="button" class="step" aria-label="Lower {social ? 'play amount' : 'bet'}" disabled={betIndex <= 0} onclick={() => stepBet(-1)}>{@render line('M5 12h14')}</button>
					<div><span>{social ? 'PLAY' : 'BET'}</span><strong>{formatMoney(stateBet.betAmount)}</strong></div>
					<button type="button" class="step" aria-label="Raise {social ? 'play amount' : 'bet'}" disabled={betIndex >= betOptions.length - 1} onclick={() => stepBet(1)}>{@render line('M12 5v14M5 12h14')}</button>
				</div>
				<button type="button" class="go wide" aria-label="{isOn(shown) ? 'ACTIVE' : isBonus(shown) ? (social ? 'PLAY' : 'BUY') : 'ACTIVATE'} {shown.name}" onclick={() => review(shown)}>
					<span>{isOn(shown) ? 'SWITCH OFF' : 'REVIEW'}</span><b>{formatMoney(price(shown))}</b>{@render line('M9 5l7 7-7 7')}
				</button>
			</footer>
		</section>
	{/if}
</div>

<style>
	.dlg {
		--p: var(--panel, #1a0b0b);
		--r: var(--raised, #3a1614);
		--h: var(--hot, var(--primary));
		--s: var(--small, #ffb45c);
		--cream: #fff3df;
		/* flat colours only, two tones with a hard edge: fades read as cheap (Engine: "gradient fills", Dec 27 2026) */
		--wood: linear-gradient(180deg, var(--fa, #f3a23c) 0 58%, var(--fb, #d9801f) 58%);
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		color: #fff;
		font-family: 'Titan One', 'Rubik Variable', system-ui, sans-serif;
		font-weight: 400;
		letter-spacing: normal;
	}
	.backdrop { position: absolute; inset: 0; background: #0000008c; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); animation: dnl-fade 150ms ease-out both; }
	button { font-family: inherit; letter-spacing: inherit; }
	button:focus:not(:focus-visible) { outline: none; }
	h2, p, dl, dd { margin: 0; font-weight: 400; }
	b, strong { font-weight: 400; }
	i, em { font-style: normal; }
	svg { display: block; fill: none; stroke: currentColor; stroke-width: 3.6; stroke-linecap: round; stroke-linejoin: round; }

	.panel {
		position: relative;
		box-sizing: border-box;
		border-radius: calc(var(--f) * 26);
		border: calc(var(--f) * 3) solid color-mix(in srgb, var(--h) 45%, var(--p));
		background:
			repeating-linear-gradient(180deg, transparent 0 calc(var(--f) * 58), color-mix(in srgb, var(--p) 55%, #000) calc(var(--f) * 58) calc(var(--f) * 61)),
			repeating-linear-gradient(180deg, color-mix(in srgb, var(--r) 62%, var(--p)) 0 calc(var(--f) * 61), color-mix(in srgb, var(--r) 42%, var(--p)) calc(var(--f) * 61) calc(var(--f) * 122));
		box-shadow: 0 calc(var(--f) * 12) calc(var(--f) * 40) #000a;
		animation: dnl-rise 200ms ease both;
	}
	/* a panel in the board's frame has quiet planks: a dark line between them ran through the prices (harsh review, 29 Dec 2026) */
	.framed { background: repeating-linear-gradient(180deg, color-mix(in srgb, var(--r) 56%, var(--p)) 0 calc(var(--f) * 61), color-mix(in srgb, var(--r) 46%, var(--p)) calc(var(--f) * 61) calc(var(--f) * 122)); }
	/* ui/deck-frame.webp: the game board's own frame round the panel, a nine-slice with 150 px corners of 400 */
	.framed { border-color: transparent; background-clip: padding-box; border-radius: calc(var(--f) * 8); }
	.framed::before { content: ''; position: absolute; z-index: 5; inset: calc(var(--t) * -0.52); border: var(--t) solid transparent; border-image: var(--frame) 150 stretch; pointer-events: none; --t: calc(var(--f) * 46); }
	.port .framed::before { --t: calc(var(--f) * 30); }
	.close { display: grid; place-items: center; flex: none; width: calc(var(--f) * 44); height: calc(var(--f) * 44); border-radius: calc(var(--f) * 12); background: var(--r); color: #fff; }
	.close svg { width: 62%; height: 62%; }
	.go, .no { display: grid; place-items: center; border-radius: calc(var(--f) * 14); color: #fff; font-size: calc(var(--f) * 20); letter-spacing: 0.02em; }
	.go { background: var(--h); border: calc(var(--f) * 2.5) solid #2a0503; box-shadow: inset 0 calc(var(--f) * -6) 0 #00000040, inset 0 calc(var(--f) * 3) 0 #ffffff40; text-shadow: 0 calc(var(--f) * 2) 0 #0000004d; }
	.no { background: var(--r); }
	.go:not(:disabled):hover { filter: brightness(1.08); }
	.go:not(:disabled):active { transform: translateY(1px); }
	.go:disabled { filter: grayscale(0.8); opacity: 0.6; }

	/* ---------- the deck ---------- */
	.menu { display: flex; flex-direction: column; }
	.menu header { display: flex; align-items: center; gap: calc(var(--f) * 8); }
	.crest { width: calc(var(--f) * 42); height: calc(var(--f) * 42); }
	.title { display: grid; font-size: calc(var(--f) * 16); line-height: 1.02; text-transform: uppercase; white-space: nowrap; }
	.title span + span { color: var(--s); }
	.money { margin-left: auto; display: grid; text-align: right; line-height: 1.1; }
	.money span, .bet span { color: var(--s); font-size: calc(var(--f) * 11.5); letter-spacing: 0.04em; }
	.money strong { font-size: calc(var(--f) * 17); font-variant-numeric: tabular-nums; }
	.menu .close { margin-left: calc(var(--f) * 6); }

	.tabs { display: flex; height: calc(var(--f) * 43); padding: 0 calc(var(--f) * 5); }
	.tabs button { flex: 1; background: var(--r); color: color-mix(in srgb, var(--s) 60%, #fff); font-size: calc(var(--f) * 18); transform: skewX(-9deg); }
	.tabs button:first-child { border-radius: calc(var(--f) * 14) 0 0 calc(var(--f) * 10); }
	.tabs button:last-child { border-radius: 0 calc(var(--f) * 10) calc(var(--f) * 14) 0; }
	.tabs button.on { background: var(--h); color: #fff; }

	.stage { position: relative; flex: 1; min-height: 0; touch-action: pan-y; }
	.face {
		position: absolute;
		left: 50%;
		top: 50%;
		width: var(--w);
		aspect-ratio: 0.93;
		margin: calc(var(--w) * -0.537) 0 0 calc(var(--w) * -0.5);
		border-radius: calc(var(--w) * 0.075);
		/* the frame: the game board's timber with a dark line either side and a bolt in each corner */
		background: var(--wood);
		box-shadow: inset 0 0 0 calc(var(--w) * 0.009) #3a0d05, inset 0 calc(var(--w) * 0.016) 0 calc(var(--w) * 0.006) color-mix(in srgb, var(--fa, #f3a23c) 55%, #fff);
		transition: transform 260ms cubic-bezier(0.25, 0.9, 0.3, 1.08), opacity 200ms, filter 200ms;
	}
	.face::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: inherit;
		pointer-events: none;
		--bolt: radial-gradient(circle at 42% 38%, #e4e7ee 0 20%, #8d93a2 45%, #3a0d05 52% 68%, transparent 71%);
		background: var(--bolt) 1.6% 1.5%, var(--bolt) 98.4% 1.5%, var(--bolt) 1.6% 98.5%, var(--bolt) 98.4% 98.5%;
		background-size: calc(var(--w) * 0.05) calc(var(--w) * 0.05);
		background-repeat: no-repeat;
	}
	.pic { position: absolute; inset: calc(var(--w) * 0.062); border-radius: calc(var(--w) * 0.035); background: var(--h) center / cover no-repeat; box-shadow: 0 0 0 calc(var(--w) * 0.009) #3a0d05; }
	.face[data-at='0'] { z-index: 2; transform: rotate(-2deg); }
	.face[data-at='1'] { transform: translateX(var(--off)) rotate(5deg) scale(0.86); }
	.face[data-at='-1'] { transform: translateX(calc(var(--off) * -1)) rotate(-5deg) scale(0.86); }
	.face[data-at='2'] { opacity: 0; pointer-events: none; transform: scale(0.7); }
	.face:not([data-at='0']) { background: #6d6059; }
	.face:not([data-at='0']) .pic { filter: grayscale(1) brightness(0.5); }
	.face:not([data-at='0']) .name, .face:not([data-at='0']) .tag { opacity: 0; }
	.name { position: absolute; left: -7%; bottom: 8%; width: 114%; height: 30%; object-fit: contain; filter: drop-shadow(0 calc(var(--w) * 0.012) 0 #2a0503); transition: opacity 160ms; }
	.name.big { height: 38%; bottom: 6.5%; }
	.name.text { display: grid; place-items: center; font-size: calc(var(--w) * 0.13); -webkit-text-stroke: calc(var(--w) * 0.02) #2a0503; paint-order: stroke fill; }
	.tag { position: absolute; left: 0; right: 0; bottom: calc(var(--w) * -0.03); display: grid; justify-content: center; transition: opacity 160ms; }
	.tag > span { padding: calc(var(--w) * 0.022) calc(var(--w) * 0.055); background: var(--cream); color: #2b0a06; font-size: calc(var(--w) * 0.05); line-height: 1.15; white-space: nowrap; text-transform: uppercase; clip-path: polygon(3% 0, 100% 0, 97% 100%, 0 100%); }
	.tag em { color: var(--h); margin: 0 0.35em 0 0.2em; }
	.label { position: absolute; left: 11%; right: 11%; bottom: 13%; display: grid; font-size: calc(var(--w) * 0.075); line-height: 1.08; text-transform: uppercase; color: #fff; text-shadow: 0 2px 5px #000; opacity: 0; }
	.label i { color: #ffd31a; }
	.face[data-at='1'] .label { opacity: 1; text-align: right; justify-items: end; padding-left: 38%; }
	.face[data-at='-1'] .label { opacity: 1; text-align: left; justify-items: start; padding-right: 38%; }
	.face.lit { box-shadow: 0 0 0 calc(var(--f) * 4) #ffd31a; }

	.arrow { position: absolute; z-index: 3; top: 50%; display: grid; place-items: center; width: calc(var(--f) * 44); height: calc(var(--f) * 44); margin-top: calc(var(--f) * -22); border-radius: calc(var(--f) * 11); background: var(--cream); color: #2b0a06; box-shadow: 0 calc(var(--f) * 3) 0 #00000059; }
	.arrow svg { width: 56%; height: 56%; }
	.arrow:active { transform: translateY(1px); }
	.dots { display: flex; justify-content: center; gap: calc(var(--f) * 8); }
	.dots i { width: calc(var(--f) * 28); height: calc(var(--f) * 6); border-radius: 9px; background: var(--r); }
	.dots i.on { background: var(--h); }

	.dock { display: flex; }
	.bet { display: flex; align-items: center; justify-content: space-between; border-radius: calc(var(--f) * 14); background: var(--r); }
	.bet > div { display: grid; text-align: center; line-height: 1.12; }
	.bet strong { font-size: calc(var(--f) * 20); font-variant-numeric: tabular-nums; }
	.step { display: grid; place-items: center; width: calc(var(--f) * 58); height: 100%; min-height: calc(var(--f) * 46); color: var(--s); }
	.step svg { width: calc(var(--f) * 24); height: calc(var(--f) * 24); }
	.step:disabled { opacity: 0.3; }
	.go.wide { display: flex; align-items: center; gap: calc(var(--f) * 14); padding: 0 calc(var(--f) * 18); }
	.go.wide b { margin-left: auto; font-size: calc(var(--f) * 22); font-variant-numeric: tabular-nums; }
	.go.wide svg { width: calc(var(--f) * 24); height: calc(var(--f) * 24); }

	/* wide: heading, tabs and balance on one line, the bet and Review side by side */
	.land .menu { width: calc(var(--f) * 960); height: calc(var(--f) * 645); padding: calc(var(--f) * 22) calc(var(--f) * 28); --w: calc(var(--f) * 372); --off: calc(var(--f) * 292); }
	.land .tabs { position: absolute; top: calc(var(--f) * 24); left: 50%; width: calc(var(--f) * 300); margin-left: calc(var(--f) * -150); }
	.land .stage { margin: calc(var(--f) * 4) calc(var(--f) * -10) 0; }
	.land .arrow.prev { left: calc(var(--f) * 4); }
	.land .arrow.next { right: calc(var(--f) * 4); }
	.land .dots { margin: calc(var(--f) * 12) 0 calc(var(--f) * 14); }
	.land .dock { justify-content: center; gap: calc(var(--f) * 14); height: calc(var(--f) * 68); }
	.land .bet { width: calc(var(--f) * 280); }
	.land .go.wide { width: calc(var(--f) * 400); }

	/* upright: everything in one column */
	.port .menu { width: calc(var(--f) * 374); height: calc(var(--f) * 594); padding: calc(var(--f) * 13) calc(var(--f) * 13) calc(var(--f) * 14); overflow: hidden; --w: calc(var(--f) * 266); --off: calc(var(--f) * 226); }
	.port .tabs { margin-top: calc(var(--f) * 11); }
	.port .stage { margin: 0 calc(var(--f) * -13); }
	.port .arrow.prev { left: calc(var(--f) * 8); }
	.port .arrow.next { right: calc(var(--f) * 8); }
	.port .dots { margin: calc(var(--f) * 4) 0 calc(var(--f) * 11); }
	.port .dock { flex-direction: column; gap: calc(var(--f) * 9); }
	.port .bet { height: calc(var(--f) * 48); }
	.port .go.wide { height: calc(var(--f) * 56); }

	/* ---------- the check sheet ---------- */
	.sheet { display: flex; flex-direction: column; width: calc(var(--f) * 586); padding: calc(var(--f) * 24); }
	.port .sheet { width: calc(var(--f) * 358); padding: calc(var(--f) * 18); }
	.sheet header { display: flex; align-items: center; justify-content: space-between; }
	.sheet h2 { font-size: calc(var(--f) * 27); text-transform: uppercase; }
	.port .sheet h2 { font-size: calc(var(--f) * 22); }
	.ticket { display: flex; height: calc(var(--f) * 146); margin: calc(var(--f) * 14) 0; border-radius: calc(var(--f) * 18); overflow: hidden; background: var(--cream); color: #2b0a06; }
	.port .ticket { height: calc(var(--f) * 122); }
	.thumb { flex: none; width: 34%; background: center / cover no-repeat; clip-path: polygon(0 0, 100% 0, 88% 100%, 0 100%); }
	.port .thumb { width: 41%; }
	.what { display: grid; align-content: center; gap: calc(var(--f) * 4); min-width: 0; padding: 0 calc(var(--f) * 12) 0 calc(var(--f) * 6); text-transform: uppercase; line-height: 1.12; }
	.what strong { font-size: calc(var(--f) * 27); }
	.port .what strong { font-size: calc(var(--f) * 23); }
	.port .what strong.long { font-size: calc(var(--f) * 19); }
	.what b { font-size: calc(var(--f) * 15.5); }
	.what em { font: 800 calc(var(--f) * 13.5) / 1.2 'Rubik Variable', system-ui, sans-serif; color: color-mix(in srgb, var(--h) 82%, #000); }
	.line { font: 600 calc(var(--f) * 16.5) / 1.35 'Rubik Variable', system-ui, sans-serif; color: var(--cream); }
	.port .line { font-size: calc(var(--f) * 14.5); }
	.facts { display: flex; flex-wrap: wrap; gap: calc(var(--f) * 7); padding: calc(var(--f) * 12) 0; font: 600 calc(var(--f) * 14) / 1 'Rubik Variable', system-ui, sans-serif; color: color-mix(in srgb, var(--s) 65%, #fff); }
	.facts span { padding: calc(var(--f) * 7) calc(var(--f) * 10); border-radius: 99px; background: var(--r); }
	.facts b { padding-left: 0.3em; font-weight: 800; color: #fff; }
	dl { border: solid color-mix(in srgb, var(--s) 32%, transparent); border-width: 1px 0; padding: calc(var(--f) * 9) 0; }
	dl div { display: flex; align-items: center; justify-content: space-between; min-height: calc(var(--f) * 30); }
	dt { color: var(--s); font-size: calc(var(--f) * 14.5); letter-spacing: 0.02em; }
	dt i { margin-left: 0.4em; padding: 0.2em 0.5em; border-radius: calc(var(--f) * 5); background: var(--r); color: #fff; }
	dd { font-size: calc(var(--f) * 19); font-variant-numeric: tabular-nums; }
	dd.price { font-size: calc(var(--f) * 25); color: #ffd31a; }
	.low { padding-top: calc(var(--f) * 9); font: 700 calc(var(--f) * 14) / 1.3 'Rubik Variable', system-ui, sans-serif; color: #ff9d8a; }
	.sheet footer { display: grid; grid-template-columns: 1fr 2.1fr; gap: calc(var(--f) * 12); height: calc(var(--f) * 62); margin-top: calc(var(--f) * 14); }
	.port .sheet footer { height: calc(var(--f) * 52); }
	.port .no, .port .sheet .go { font-size: calc(var(--f) * 17); }
</style>
