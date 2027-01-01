<script lang="ts">
	// The DNL Studios bet bar, as on Vampire Bride and Voodoo Doll.
	//
	// The layout is the one worked out for Vampire Husband, which was measured
	// from the Bride: every position below is in --k (wide screens, one unit of
	// a 1622 x 900 stage) or --pu (upright screens, one unit of a 375 x 640
	// stage). The layout and the buttons never change per game. A game may change
	// only its look: --cta (its primary palette colour), and game.hud (a skin such
	// as carved wood, and the buy bonus as its own big coin), added after the
	// final review against the top 10 Engine games (Dec 2026).
	import { stateBet, stateConfig, stateUrlDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { game, features, BASE_MODE } from '../game/gameConfig';
	import { assetUrl, fileUrl } from '../game/assets';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney } from './format';
	import { audio } from './audio';
	import { stateGame } from '../game/stateGame.svelte';

	const context = getContext();
	const mark = assetUrl('ui.mark');
	// the bonus button's mark is fetched as soon as the game loads, so the button never shows up empty
	if (mark && typeof Image !== 'undefined') new Image().src = mark;

	// ---- sizing -------------------------------------------------------------
	const size = $derived(context.stateLayoutDerived.canvasSizes());
	const land = $derived(size.width > size.height * 1.05);
	const k = $derived(Math.min(size.width / 1622, size.height / 900) * (land && size.height < 500 ? 1.5 : 1));
	// The buy coin stands in the gutter left of the bar. Where the bar fills the width (Stake's popout sizes)
	// there is no gutter: the coin then sits at the screen's left edge, just above the bar's left end.
	const barLeft = $derived(size.width / 2 - 507 * k);
	const coinTight = $derived(land && barLeft < 178 * k);
	// on the standard bar the coin then moves INTO the bar's left end (menu and balance shift right): above the bar it lay on the board
	const coinInBar = $derived(coinTight && Boolean(game.hud?.skipCoin));
	const pu = $derived(Math.min(size.width / 375, size.height / 640));

	// ---- state --------------------------------------------------------------
	const idle = $derived(context.stateXstateDerived.isIdle());
	const autoRunning = $derived(stateBet.autoSpinsCounter > 0);
	const inBonus = $derived(stateShell.freeSpins !== null);
	const busy = $derived(!idle || stateShell.overlay !== null);
	// the reels are moving (not the round's win show): the pirate wheel turns only then, so a hurried spin stops it
	const reelsMoving = $derived(stateGame.board.some((reel) => reel.reelState.motion !== 'stopped'));
	const lock = $derived(busy || autoRunning || stateShell.panel !== null);
	const armed = $derived(stateShellDerived.armedMode());
	const armedFeature = $derived(features.find((feature) => feature.mode === armed.key));
	const special = $derived(Boolean(armedFeature));
	// Everything but a chance feature is one priced round, started by hand each time.
	const handStarted = $derived(Boolean(armedFeature) && armedFeature?.kind !== 'chance');
	const jurisdiction = $derived(stateShellDerived.jurisdiction());
	const social = $derived(Boolean(jurisdiction.socialCasino));
	const hasFeatures = $derived(features.length > 0 && !jurisdiction.disabledBuyFeature);

	const betOptions = $derived(stateConfig.betAmountOptions);
	const betIndex = $derived(Math.max(0, betOptions.findIndex((value) => value >= stateBet.betAmount)));
	const betLevel = $derived(betOptions.length > 1 ? betIndex / (betOptions.length - 1) : 0);
	const betLabel = $derived.by(() => {
		// a bonus in parts names the part it is in (Cauldron Queen: BREWING, then POURING)
		if (inBonus) return stateShell.freeSpins?.label ?? 'FREE SPINS';
		if (armedFeature) return armedFeature.name.toUpperCase();
		return social ? 'PLAY' : 'BET';
	});
	const betValue = $derived(
		inBonus && stateShell.freeSpins
			? `${stateShell.freeSpins.current} / ${stateShell.freeSpins.total}`
			: formatMoney(stateShellDerived.spinCost()),
	);

	// ---- replay -------------------------------------------------------------
	// A replay link (replay=true) shows one past round: no betting, no balance, the bet and what the round
	// cost on show, and a Replay button that plays the same round again once it has finished.
	const replay = stateUrlDerived.replay();
	const replayBet = $derived(stateShell.replayBet);
	const replayCost = $derived(stateShellDerived.armedMode().cost);
	const replayAgain = () => {
		if (!replayBet || !idle || stateShell.overlay || stateShell.panel) return;
		click();
		stateShell.spinWin = 0;
		stateBet.winBookEventAmount = 0;
		// @ts-ignore the same round as the link gave it
		stateBet.betToResume = JSON.parse(JSON.stringify($state.snapshot(replayBet)));
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};

	// a finished replay keeps the round's total win on show
	const roundWin = $derived(inBonus || (replay && idle) ? stateBet.winBookEventAmount || stateShell.spinWin : stateShell.spinWin);

	// ---- pop-ups ------------------------------------------------------------
	let pop = $state<null | 'menu' | 'bet' | 'auto'>(null);
	const AUTO = [10, 25, 50, 100, 250, Infinity];
	let autoPick = $state(25);

	const click = () => audio.play('sfx.click');
	const toggle = (name: 'menu' | 'bet' | 'auto') => {
		click();
		pop = pop === name ? null : name;
	};

	// ---- actions ------------------------------------------------------------
	const setBet = (value: number) => {
		click();
		stateBet.betAmount = value;
	};
	const stepBet = (direction: 1 | -1) => {
		const next = betOptions[Math.max(0, Math.min(betOptions.length - 1, betIndex + direction))];
		if (next !== undefined) setBet(next);
	};

	const spin = () => {
		if (stateShell.panel || stateShell.overlay) return;
		pop = null;
		if (autoRunning) {
			stateBet.autoSpinsCounter = 0;
			return;
		}
		if (replay) {
			if (idle) replayAgain();
			else if (!jurisdiction.disabledSlamstop) {
				stateShell.hurry = true;
				context.eventEmitter.broadcast({ type: 'boardStop' });
			}
			return;
		}
		if (!idle) {
			// any press during a round stops the reels at once, teasing or not, and hurries what follows
			// (not where the jurisdiction forbids stopping the reels early)
			if (jurisdiction.disabledSlamstop) return;
			stateShell.hurry = true;
			context.eventEmitter.broadcast({ type: 'boardStop' });
			return;
		}
		if (!stateShellDerived.canAfford()) return;
		context.eventEmitter.broadcast({ type: 'bet' });
	};

	// The bonus button opens the menu; while a feature is on it switches the feature off.
	const bonus = () => {
		click();
		pop = null;
		if (special) stateShellDerived.arm(BASE_MODE);
		else stateShell.panel = 'features';
	};

	const auto = () => {
		if (autoRunning) {
			click();
			stateBet.autoSpinsCounter = 0;
			return;
		}
		toggle('auto');
	};

	const startAuto = () => {
		audio.play('sfx.confirm');
		pop = null;
		stateBet.autoSpinsLossLimitAmount = Infinity;
		stateBet.autoSpinsSingleWinLimitAmount = Infinity;
		stateBet.autoSpinsCounter = autoPick;
		context.eventEmitter.broadcast({ type: 'autoBet' });
	};

	const info = () => {
		click();
		pop = null;
		stateShell.panel = 'rules';
	};

	const setVolume = (value: number) => {
		stateShell.volume = value;
		stateShell.muted = value === 0;
		audio.setVolume(value / 100);
		audio.setMuted(stateShell.muted);
	};
	const toggleMute = () => {
		stateShell.muted = !stateShell.muted;
		audio.setMuted(stateShell.muted);
	};

	const onkeydown = (event: KeyboardEvent) => {
		if (event.key === 'Escape') pop = null;
		if (event.code !== 'Space' || event.repeat) return;
		if (jurisdiction.disabledSpacebar) return;
		event.preventDefault();
		// in a replay the space bar never starts anything: it only hurries the round on screen
		if (replay) {
			if (!idle && !jurisdiction.disabledSlamstop) spin();
			return;
		}
		spin();
	};

	const spinLabel = $derived.by(() => {
		if (replay) return idle ? 'Replay' : 'Stop';
		if (autoRunning) return 'Stop autoplay';
		if (!idle) return 'Stop';
		if (handStarted) return social ? 'Play' : 'Buy';
		return 'Spin';
	});
	const turboLabels = ['Turbo: off', 'Turbo: on', 'Super turbo: on'];

	// ---- clock --------------------------------------------------------------
	let clock = $state('');
	$effect(() => {
		const tick = () => (clock = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
		tick();
		const interval = setInterval(tick, 10_000);
		return () => clearInterval(interval);
	});

	const ICONS: Record<string, string[]> = {
		menu: ['M4 6.5h16', 'M4 12h16', 'M4 17.5h16'],
		soundOn: ['M4 9.5h3.5L12 5.5v13l-4.5-4H4z', 'M15.5 9a4 4 0 0 1 0 6', 'M18 6.5a7.5 7.5 0 0 1 0 11'],
		soundOff: ['M4 9.5h3.5L12 5.5v13l-4.5-4H4z', 'M16 9.5l5 5', 'M21 9.5l-5 5'],
		turbo: ['!M7.56 5.92 2.44 12.96h3.84l-.64 5.12 5.12-7.04H6.92z', '!M18.36 5.92 13.24 12.96h3.84l-.64 5.12 5.12-7.04h-3.84z'],
		autoplay: ['M17 4.5l3 3-3 3', 'M20 7.5H9a5 5 0 0 0-5 5', 'M7 19.5l-3-3 3-3', 'M4 16.5h11a5 5 0 0 0 5-5'],
		spin: ['M19.5 12a7.5 7.5 0 1 1-2.2-5.3', 'M19.8 4.2v4.3h-4.3'],
		minus: ['M5 12h14'],
		plus: ['M12 5v14', 'M5 12h14'],
		chevronUp: ['M6 15l6-6 6 6'],
		chevronDown: ['M6 9l6 6 6-6'],
		close: ['M6 6l12 12', 'M18 6 6 18'],
		info: ['#M13.7 6.2a1.7 1.7 0 1 1-3.4 0a1.7 1.7 0 1 1 3.4 0z', 'M10.2 10.4h1.9v8', 'M9.6 18.4h5'],
	};

	// game.hud.buyMark: the studio's mark struck into the buy coin (a white-on-clear picture, drawn struck in bronze), so every
	// DNL game's buy button reads as ours, the way the top games' coins carry their brand
	const coinMark = game.hud?.buyMark && !game.hud?.buyFace ? fileUrl(game.hud.buyMark) : undefined;
	// game.hud.buyFace: the whole coin face is the studio crest (a round picture with its own rim); the label sits on a
	// dark ribbon across its lower part and the game's skin draws the outer rim
	// game.hud.skipFace: the skip button is the game's own painted picture, word and all (Ribbit Ronin)
	const skipFace = game.hud?.skipFace ? fileUrl(game.hud.skipFace) : undefined;
	const coinFace = game.hud?.buyFace ? fileUrl(game.hud.buyFace) : undefined;
	// game.hud.wheel: a realistic ship's wheel picture round the spin button (Captain Squawk, Dec 2026)
	const wheelArt = game.hud?.wheel ? fileUrl(game.hud.wheel) : undefined;
</script>

{#snippet icon(name: string, width: number = 2)}
	<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
		{#each ICONS[name] as d}
			{#if d[0] === '!'}
				<path d={d.slice(1)} fill="currentColor" stroke="currentColor" stroke-width={width} stroke-linejoin="round" />
			{:else if d[0] === '#'}
				<path d={d.slice(1)} fill="currentColor" />
			{:else}
				<path {d} fill="none" stroke="currentColor" stroke-width={width} stroke-linecap="round" stroke-linejoin="round" />
			{/if}
		{/each}
	</svg>
{/snippet}

<svelte:window {onkeydown} />

<div
	class="hud"
	class:land
	class:port={!land}
	class:coin-tight={coinTight && !coinInBar}
	class:coin-in={coinInBar}
	class:replay
	style:--k="{k}px"
	style:--accent={game.hud?.accent}
	style:--coin-x="{Math.max(6 - barLeft, -172 * k)}px"
	style:--pu="{pu}px"
	style:--mark={mark ? `url("${mark}")` : 'none'}
>
	<div class="corner"><time>{clock}</time><b>&nbsp;&nbsp;{game.title.toUpperCase()}</b></div>
	<div class="studioTag">DNL STUDIOS</div>

	{#if pop}
		<button type="button" class="scrim-clear" aria-label="Close menu" onclick={() => (pop = null)}></button>
	{/if}

	<footer class="bar" class:wheelart={Boolean(wheelArt)} style:--wheel-art={wheelArt ? `url("${wheelArt}")` : undefined} style:--tone1={game.hud?.tone?.[0]} style:--tone2={game.hud?.tone?.[1]} style:--tone3={game.hud?.tone?.[2]} style:--tone4={game.hud?.tone?.[3]} class:viking={game.hud?.skin === 'viking'} class:pirate={game.hud?.skin === 'pirate'} class:snow={game.hud?.skin === 'snow'} class:witch={game.hud?.skin === 'witch'} class:clean={game.hud?.skin === 'clean'} class:away={stateShell.panel === 'features'}>
		<div class="rowbg r1"></div>
		<div class="rowbg r2"></div>
		<div class="spinbar"></div>

		<button type="button" class="ibtn menu" class:is-on={pop === 'menu'} aria-label="Menu" disabled={busy} onclick={() => toggle('menu')}>
			{@render icon('menu', 2.2)}
		</button>

		{#if game.hud?.skipCoin && stateShell.freeSpins && stateShell.scene === 'bonus'}
			<!-- game.hud.skipCoin (Dylan, Dec 2026: the skip button kept lying over the bar or the board): the buy coin
			     cannot be used during a bonus, so SKIP BONUS takes its place -->
			<button type="button" class="bonus-btn buy coin skip" class:painted={Boolean(skipFace)} style:--face={skipFace ? `url("${skipFace}")` : undefined} aria-label="Skip bonus" disabled={stateShell.overlay !== null || stateShell.skipping} onclick={() => { click(); stateShell.askSkip = true; }}>
				{#if skipFace}<span class="skipart"></span>{:else}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 5.5v13l8.5-6.5z M12 5.5v13l8.5-6.5z" /></svg><span class="coinlabel ribbon">SKIP BONUS</span>{/if}
			</button>
		{:else if hasFeatures && !replay}
			<button
				type="button"
				class="bonus-btn buy"
				class:coin={game.hud?.buyCoin}
				class:face={Boolean(coinFace)}
				style:--face={coinFace ? `url("${coinFace}")` : undefined}
				class:is-on={special}
				aria-label={special ? 'Switch the feature off' : 'Bonus menu'}
				disabled={busy || autoRunning || inBonus}
				onclick={bonus}
			>
				{#if special}<span class="x">{@render icon('close', 2.2)}</span>{:else if game.hud?.buyCoin}{#if coinMark}<span class="coinmark" style:--mark={`url("${coinMark}")`}></span>{/if}{#if coinFace}<span class="coinlabel ribbon">{social ? 'GET' : 'BUY'} BONUS</span>{:else}<span class="coinlabel" class:small={coinMark}>{social ? 'GET' : 'BUY'}<br />BONUS</span>{/if}{:else}<i></i>{/if}
			</button>
		{/if}

		{#if replay}
			<!-- the bet behind the round, and for a priced mode its multiplier: the round cost bet x multiplier -->
			<div class="amount pbox sBal replayTag"><span>REPLAY</span><strong>{replayCost > 1 ? `${formatMoney(stateBet.betAmount)} × ${replayCost}` : formatMoney(stateBet.betAmount)}</strong></div>
		{:else}
			<div class="amount pbox sBal"><span>BALANCE</span><strong>{formatMoney(stateBet.balanceAmount)}</strong></div>
		{/if}

		<div class="amount pbox sWin" class:is-shown={roundWin > 0 || !idle} class:is-win={roundWin > 0}>
			<span>{inBonus ? 'TOTAL WIN' : 'WIN'}</span><strong>{formatMoney(bookAmountToMoney(roundWin))}</strong>
		</div>

		<button
			type="button"
			class="amount pbox betBtn"
			aria-label="Choose {social ? 'play amount' : 'bet'}"
			style:--level={betLevel}
			disabled={lock || inBonus || replay}
			onclick={() => toggle('bet')}
		>
			<span class:is-mode={special || inBonus}>{betLabel}</span><strong>{betValue}</strong>
		</button>

		{#if !replay}
		<button type="button" class="cell betp" aria-label="Raise {social ? 'play amount' : 'bet'}" disabled={lock || inBonus || betIndex >= betOptions.length - 1} onclick={() => stepBet(1)}>
			<span class="chev">{@render icon('chevronUp', 2.6)}</span><span class="pplus">{@render icon('plus', 2.6)}</span>
		</button>
		<button type="button" class="cell betm" aria-label="Lower {social ? 'play amount' : 'bet'}" disabled={lock || inBonus || betIndex <= 0} onclick={() => stepBet(-1)}>
			<span class="chev">{@render icon('chevronDown', 2.6)}</span><span class="pmin">{@render icon('minus', 2.6)}</span>
		</button>
		{/if}

		{#if !jurisdiction.disabledAutoplay && !replay}
			<button
				type="button"
				class="cell ibtn auto"
				class:is-on={autoRunning}
				aria-label={autoRunning ? 'Stop autoplay' : 'Autoplay'}
				disabled={!autoRunning && (busy || inBonus || handStarted || stateShell.panel !== null)}
				onclick={auto}
			>
				{@render icon('autoplay', 2.2)}
			</button>
		{/if}

		{#if stateShellDerived.maxTurbo() > 0}
			<button
				type="button"
				class="cell ibtn turbo"
				class:is-on={stateShell.turbo === 1}
				class:is-super={stateShell.turbo === 2}
				aria-label={turboLabels[stateShell.turbo]}
				aria-pressed={stateShell.turbo > 0}
				onclick={() => {
					click();
					stateShellDerived.cycleTurbo();
				}}
			>
				{@render icon('turbo')}
			</button>
		{/if}

		<button
			type="button"
			class="spin"
			class:is-stop={!idle && !autoRunning}
			class:turning={reelsMoving}
			class:is-auto={autoRunning}
			class:is-armed={handStarted && idle && !autoRunning && !replay}
			class:is-replay={replay && idle}
			aria-label={spinLabel}
			disabled={stateShell.panel !== null || stateShell.overlay !== null || (replay && idle && !replayBet)}
			onclick={spin}
		>
			{#if autoRunning}
				<span class="cnt">{Number.isFinite(stateBet.autoSpinsCounter) ? stateBet.autoSpinsCounter : '∞'}</span>
			{:else}
				{@render icon('spin', 2.4)}
			{/if}
		</button>

		{#if pop === 'menu'}
			<nav class="pop menuPop">
				<button type="button" class="item" onclick={info}>{@render icon('info')}Info</button>
				<div class="vol">
					<button type="button" aria-label={stateShell.muted ? 'Unmute' : 'Mute'} onclick={toggleMute}>
						{@render icon(stateShell.muted ? 'soundOff' : 'soundOn')}
					</button>
					<input
						type="range"
						min="0"
						max="100"
						step="1"
						aria-label="Volume"
						value={stateShell.volume}
						style:--v="{stateShell.volume}%"
						oninput={(event) => setVolume(Number(event.currentTarget.value))}
					/>
				</div>
			</nav>
		{:else if pop === 'bet'}
			<section class="pop betPop">
				<div class="lbl">{social ? 'PLAY' : 'BET'}</div>
				<div class="grid">
					{#each betOptions as value}
						<button type="button" class="opt" class:is-selected={value === stateBet.betAmount} onclick={() => { setBet(value); pop = null; }}>
							{formatMoney(value)}
						</button>
					{/each}
				</div>
			</section>
		{:else if pop === 'auto'}
			<section class="pop autoPop">
				<div class="lbl">AUTOPLAY ROUNDS</div>
				<div class="grid">
					{#each AUTO as count}
						<button type="button" class="opt" class:is-selected={count === autoPick} onclick={() => { click(); autoPick = count; }}>
							{Number.isFinite(count) ? count : '∞'}
						</button>
					{/each}
				</div>
				<button type="button" class="cta" disabled={!stateShellDerived.canAfford()} onclick={startAuto}>START</button>
			</section>
		{/if}
	</footer>
</div>

<style>
	.hud {
		--ink: #0b0b0e;
		--bone: #fff;
		--dim: #d9d9d9;
		--panel: #111;
		--soft: rgba(17, 17, 17, 0.95);
		--cta: var(--primary);
		--accent: color-mix(in srgb, var(--primary) 58%, #fff);
		--signal: var(--accent);
		position: absolute;
		inset: 0;
		pointer-events: none;
		color: var(--bone);
		font-family: 'Titan One', 'Rubik Variable', ui-sans-serif, system-ui, sans-serif;
		font-size: 15px;
		letter-spacing: normal;
	}

	/* on phones the bar's buttons sit over the scene's busiest part (its foreground props): a soft dark
	   floor behind them keeps every button and number clear of the art */
	.hud.port::before {
		content: '';
		position: absolute;
		left: 0;
		right: 0;
		bottom: 0;
		height: 24%;
		background: linear-gradient(to bottom, rgba(8, 5, 12, 0), rgba(8, 5, 12, 0.55) 40%, rgba(8, 5, 12, 0.8));
		pointer-events: none;
	}

	.hud button {
		pointer-events: auto;
		font-family: inherit;
	}

	.hud button:focus:not(:focus-visible) {
		outline: none;
	}

	.hud :global(svg) {
		display: block;
	}

	.corner,
	.studioTag {
		position: absolute;
		top: min(10px, 2.6vh);
		/* the smallest pop-out is 225 px tall: the line shrinks with it */
		font-size: clamp(7px, 3.2vh, 11px);
		letter-spacing: 0.02em;
		color: var(--dim);
		text-shadow: 0 1px 2px rgba(0, 0, 0, 0.9), 0 0 6px rgba(0, 0, 0, 0.6);
		white-space: pre;
	}
	.corner { left: 12px; }
	.corner b { color: #fff; font-weight: 400; }
	.studioTag { right: 12px; color: #fff; }

	.scrim-clear {
		position: fixed;
		inset: 0;
		background: transparent;
		cursor: default;
	}

	.bar { position: absolute; pointer-events: auto; }
	.bar > * { position: absolute; box-sizing: border-box; }

	.amount { display: grid; min-width: 0; background: transparent; text-align: left; }
	.amount span { color: var(--dim); white-space: nowrap; }
	.amount strong { color: var(--bone); font-weight: 400; white-space: nowrap; font-variant-numeric: tabular-nums; }
	.amount.is-win strong,
	.amount span.is-mode { color: var(--accent); }
	.betBtn { color: inherit; }
	.betBtn:disabled { opacity: 1; }
	.sWin { opacity: 0; transition: opacity 0.2s; }
	.sWin.is-shown { opacity: 1; }

	.bonus-btn { display: grid; place-items: center; background: var(--cta); color: #fff; }
	.bonus-btn i {
		display: block;
		width: 74%;
		height: 74%;
		background: currentColor;
		-webkit-mask: var(--mark) center / contain no-repeat;
		mask: var(--mark) center / contain no-repeat;
	}
	.bonus-btn .x { display: block; width: 60%; height: 60%; }
	.bonus-btn .x :global(svg) { width: 100%; height: 100%; }
	.bonus-btn.is-on { background: var(--panel); box-shadow: inset 0 0 0 3px var(--accent); color: var(--accent); }

	.spin {
		display: grid;
		place-items: center;
		border-radius: 50%;
		background: var(--bone);
		color: var(--ink);
		box-shadow: 0 0 0 4px #111, 0 10px 26px rgba(0, 0, 0, 0.45);
		transition: background-color 0.2s, color 0.2s;
	}
	.spin:disabled { opacity: 1; }
	.spin :global(svg) { width: 68%; height: 68%; }
	.spin.is-stop :global(svg) { opacity: 0.3; }
	.spin .cnt {
		display: grid;
		place-items: center;
		width: 46%;
		height: 46%;
		border-radius: 9%;
		background: var(--ink);
		color: var(--bone);
		font-size: calc(var(--spinD) * 0.2);
		line-height: 1;
	}
	.spin.is-armed {
		box-shadow: 0 0 0 calc(var(--k) * 5) var(--cta), 0 0 calc(var(--k) * 26) color-mix(in srgb, var(--accent) 80%, transparent);
		animation: armed 1.1s ease-in-out infinite;
	}
	@keyframes armed {
		50% {
			box-shadow: 0 0 0 calc(var(--k) * 8) var(--accent), 0 0 calc(var(--k) * 40) var(--accent);
		}
	}

	.rowbg, .spinbar { pointer-events: none; }
	.cell, .ibtn { display: grid; place-items: center; }

	/* Each turbo level has its own colour. */
	.turbo :global(svg) { opacity: 0.4; }
	.turbo.is-on { background: #ffc531 !important; box-shadow: 0 0 calc(var(--k) * 10) #ffc53188 !important; color: #241300 !important; }
	.turbo.is-super { background: #e01216 !important; box-shadow: 0 0 calc(var(--k) * 12) #ff3b3bb0 !important; color: #fff !important; }
	.turbo.is-on :global(svg), .turbo.is-super :global(svg) { opacity: 1; }

	/* ---------- wide screens ---------- */
	.land .bar {
		left: 50%;
		bottom: calc(var(--k) * 14);
		width: calc(var(--k) * 1014);
		height: calc(var(--k) * 98);
		margin-left: calc(var(--k) * -507);
		--spinD: calc(var(--k) * 127);
	}
	/* the panel, with a round bite taken out where the spin button sits */
	.land .bar::before {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: calc(var(--k) * 18);
		background: var(--soft);
		-webkit-mask: radial-gradient(circle at calc(var(--k) * 889.5) calc(var(--k) * 49), transparent calc(var(--k) * 67.5), #000 calc(var(--k) * 68.5));
		mask: radial-gradient(circle at calc(var(--k) * 889.5) calc(var(--k) * 49), transparent calc(var(--k) * 67.5), #000 calc(var(--k) * 68.5));
	}
	.land .menu, .land .buy {
		top: calc(var(--k) * 19.5);
		width: calc(var(--k) * 59);
		height: calc(var(--k) * 59);
		border-radius: calc(var(--k) * 8.1);
	}
	.land .menu { left: calc(var(--k) * 18); background: #fff; color: #000; }
	.land .menu :global(svg) { width: 52%; height: 52%; }
	.land .menu.is-on { color: var(--signal); }
	.land .buy { left: calc(var(--k) * 85); }
	.land .sBal { left: calc(var(--k) * 161); top: calc(var(--k) * 29); width: calc(var(--k) * 198); gap: calc(var(--k) * 4); }
	.land .sWin { left: calc(var(--k) * 367.5); top: calc(var(--k) * 29); width: calc(var(--k) * 180); gap: calc(var(--k) * 4); }
	.land .amount span { font-size: calc(var(--k) * 14.4); line-height: 1.25; }
	.land .amount strong { font-size: calc(var(--k) * 18); line-height: 1; }
	.land .betBtn {
		right: calc(var(--k) * 260);
		top: calc(var(--k) * 29);
		min-width: calc(var(--k) * 96);
		padding: 0 0 calc(var(--k) * 10);
		text-align: right;
		gap: calc(var(--k) * 4);
		/* the line under the bet fills as the bet rises */
		background:
			linear-gradient(var(--cta), var(--cta)) left bottom / calc(100% * var(--level, 0)) max(2px, calc(var(--k) * 3)) no-repeat,
			linear-gradient(#ffffff24, #ffffff24) left bottom / 100% max(2px, calc(var(--k) * 3)) no-repeat;
	}
	.land .rowbg { left: calc(var(--k) * 771); width: calc(var(--k) * 237); height: calc(var(--k) * 41); border-radius: calc(var(--k) * 8.1); background: #fff; }
	.land .rowbg.r1 { top: calc(var(--k) * 6); }
	.land .rowbg.r2 { top: calc(var(--k) * 51); }
	.land .spinbar { display: none; }
	.land .cell { width: calc(var(--k) * 47); height: calc(var(--k) * 41); background: transparent; color: #000; border-radius: calc(var(--k) * 8.1); }
	.land .cell:active:not(:disabled) { background: #00000014; }
	/* lit, the button fills its whole end of the white row, up to the spin button (Dylan, Dec 2026) */
	.land .auto, .land .turbo { width: calc(var(--k) * 104) !important; padding-left: calc(var(--k) * 57); box-sizing: border-box; }
	.land .betp, .land .betm { left: calc(var(--k) * 771); }
	.land .auto, .land .turbo { left: calc(var(--k) * 904); }
	.land .betp, .land .auto { top: calc(var(--k) * 6); }
	.land .betm, .land .turbo { top: calc(var(--k) * 51); }
	.land .betp :global(svg), .land .betm :global(svg) { width: calc(var(--k) * 28); height: calc(var(--k) * 28); }
	.land .auto :global(svg), .land .turbo :global(svg) { width: calc(var(--k) * 26); height: calc(var(--k) * 26); }
	.land .betp :global(svg) { transform: translate(calc(var(--k) * 5.1), calc(var(--k) * -1.45)); }
	.land .betm :global(svg) { transform: translate(calc(var(--k) * 5.1), calc(var(--k) * 1.45)); }
	.land .auto :global(svg) { transform: translate(calc(var(--k) * -5.1), calc(var(--k) * -0.95)); }
	.land .turbo :global(svg) { transform: translate(calc(var(--k) * -4.55), calc(var(--k) * 0.95)); }
	.land .cell.auto.is-on { color: var(--signal); background: color-mix(in srgb, var(--cta) 14%, transparent); box-shadow: inset 0 0 0 2px var(--signal); }
	.land .cell:disabled { opacity: 1; }
	.land .cell:disabled :global(svg) { opacity: 0.3; }
	.land .menu:disabled { opacity: 1; }
	.land .spin { left: calc(var(--k) * 826); top: calc(var(--k) * -14.5); width: var(--spinD); height: var(--spinD); }
	.land .pmin, .land .pplus { display: none; }

	/* ---------- upright screens ---------- */
	.port .bar {
		left: 50%;
		bottom: calc(var(--pu) * 6 + env(safe-area-inset-bottom, 0px));
		width: calc(var(--pu) * 375);
		height: calc(var(--pu) * 115);
		margin-left: calc(var(--pu) * -187.5);
		--spinD: calc(var(--pu) * 78);
	}
	.port .rowbg { display: none; }
	.port .ibtn {
		width: calc(var(--pu) * 32);
		height: calc(var(--pu) * 32);
		border-radius: calc(var(--pu) * 5);
		background: #181818;
		box-shadow: inset 0 0 0 1px #333;
		color: var(--bone);
	}
	.port .ibtn :global(svg) { width: 56%; height: 56%; }
	.port .ibtn.is-on { background: color-mix(in srgb, var(--cta) 14%, #181818); box-shadow: inset 0 0 0 2px var(--signal); color: var(--signal); }
	.port .ibtn:disabled { opacity: 0.35; }
	.port .turbo.is-on, .port .turbo.is-super { border-radius: calc(var(--pu) * 6); }
	.port .menu { left: calc(var(--pu) * 9); top: calc(var(--pu) * 6); }
	.port .turbo { left: calc(var(--pu) * 9); top: calc(var(--pu) * 44); }
	.port .auto { left: calc(var(--pu) * 47); top: calc(var(--pu) * 25); }
	.port .spinbar { left: calc(var(--pu) * 103); top: calc(var(--pu) * 23); width: calc(var(--pu) * 169); height: calc(var(--pu) * 36); border-radius: calc(var(--pu) * 5.3); background: var(--soft); }
	.port .betm, .port .betp {
		top: calc(var(--pu) * 27.5);
		width: calc(var(--pu) * 32);
		height: calc(var(--pu) * 27);
		border-radius: calc(var(--pu) * 4.5);
		background: #181818;
		box-shadow: inset 0 0 0 1px #333;
		color: var(--bone);
	}
	.port .betm { left: calc(var(--pu) * 112); }
	.port .betp { left: calc(var(--pu) * 231); }
	.port .betm :global(svg), .port .betp :global(svg) { width: calc(var(--pu) * 13); height: calc(var(--pu) * 13); }
	.port .betm:disabled, .port .betp:disabled { opacity: 0.35; }
	.port .chev { display: none; }
	.port .spin { left: calc(var(--pu) * 148.5); top: calc(var(--pu) * 2); width: var(--spinD); height: var(--spinD); }
	.port .buy { left: calc(var(--pu) * 300); top: calc(var(--pu) * 7); width: calc(var(--pu) * 68); height: calc(var(--pu) * 68); border-radius: calc(var(--pu) * 9.3); }
	.port .bonus-btn i { width: 75%; height: 75%; }
	.port .pbox {
		top: calc(var(--pu) * 82);
		height: calc(var(--pu) * 33);
		min-width: calc(var(--pu) * 77);
		max-width: calc(var(--pu) * 115);
		padding: 0 calc(var(--pu) * 4);
		border-radius: calc(var(--pu) * 6);
		background: var(--soft);
		box-shadow: inset 0 0 0 1px #333;
		align-content: center;
		gap: calc(var(--pu) * 2);
	}
	.port .sBal { left: calc(var(--pu) * 7); }
	.port .betBtn { left: calc(var(--pu) * 187.5); transform: translateX(-50%); text-align: center; }
	.port .sWin { right: calc(var(--pu) * 7); text-align: right; }
	.port .amount span { font-size: max(8px, calc(var(--pu) * 7.125)); line-height: 1.2; }
	.port .amount strong { font-size: max(10px, calc(var(--pu) * 8.9)); line-height: 1.2; }

	/* ---------- pop-up menus ---------- */
	.pop {
		z-index: 5;
		display: grid;
		gap: 4px;
		padding: 8px;
		background: #17141a;
		border: 1px solid #ffffff1f;
		border-radius: 14px;
		min-width: 240px;
		box-shadow: 0 14px 36px rgba(0, 0, 0, 0.65);
		font-family: 'Rubik Variable', system-ui, sans-serif;
	}
	.pop .item {
		display: flex;
		align-items: center;
		gap: 14px;
		height: 46px;
		padding: 0 12px;
		border-radius: 9px;
		color: #fff;
		font: 700 15px/1 'Rubik Variable', system-ui, sans-serif;
		letter-spacing: 0.01em;
		text-align: left;
	}
	.pop .item :global(svg) { width: 20px; height: 20px; flex: none; }
	.pop .item:hover { background: #ffffff14; }
	.pop .lbl { padding: 8px 12px 4px; font: 700 11.5px/1 'Rubik Variable', system-ui, sans-serif; letter-spacing: 0.1em; color: #a9a5b2; }
	.pop .grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; padding: 0 4px 4px; max-height: 46vh; overflow-y: auto; }
	.pop .opt { height: 42px; border-radius: 8px; background: #ffffff14; color: #fff; font: 700 14px/1 'Rubik Variable', system-ui, sans-serif; }
	.pop .opt:hover { background: #ffffff24; }
	.pop .opt.is-selected { background: color-mix(in srgb, var(--cta) 16%, transparent); box-shadow: inset 0 0 0 2px var(--signal); color: var(--signal); }
	.pop .vol { display: flex; align-items: center; gap: 14px; height: 46px; padding: 0 12px; border-top: 1px solid #ffffff14; margin-top: 2px; }
	.pop .vol button { width: 20px; height: 20px; display: grid; place-items: center; color: #fff; flex: none; }
	.pop .vol :global(svg) { width: 20px; height: 20px; }
	.pop .vol input { flex: 1; min-width: 0; height: 22px; margin: 0; background: none; -webkit-appearance: none; appearance: none; cursor: pointer; pointer-events: auto; }
	.pop .vol input::-webkit-slider-runnable-track { height: 6px; border-radius: 3px; background: linear-gradient(90deg, var(--cta) var(--v, 100%), #ffffff2e var(--v, 100%)); }
	.pop .vol input::-webkit-slider-thumb { -webkit-appearance: none; width: 18px; height: 18px; margin-top: -6px; border-radius: 50%; background: #fff; box-shadow: 0 1px 4px #000a; }
	.pop .vol input::-moz-range-track { height: 6px; border-radius: 3px; background: #ffffff2e; }
	.pop .vol input::-moz-range-progress { height: 6px; border-radius: 3px; background: var(--cta); }
	.pop .vol input::-moz-range-thumb { width: 18px; height: 18px; border: 0; border-radius: 50%; background: #fff; box-shadow: 0 1px 4px #000a; }
	.pop .cta { height: 44px; border-radius: 8px; background: var(--cta); color: #fff; font-family: 'Titan One', sans-serif; font-size: 14px; margin: 2px 4px 4px; }
	.land .menuPop { left: 0; bottom: calc(100% + 8px); }
	.land .betPop { right: calc(var(--k) * 250); bottom: calc(100% + 20px); min-width: 300px; }
	.land .autoPop { right: 0; bottom: calc(100% + 26px); min-width: 250px; }
	.port .menuPop { left: calc(var(--pu) * 7); bottom: calc(100% + 8px); }
	.port .betPop { left: 50%; transform: translateX(-50%); bottom: calc(100% + 8px); min-width: min(320px, calc(100vw - 16px)); }
	.port .autoPop { left: calc(var(--pu) * 7); bottom: calc(100% + 8px); min-width: 250px; }

	/* ---------- a game's own skin (game.hud) ---------- */
	/* the buy bonus as its own big round coin, as every top game has it */
	.bonus-btn.coin {
		border-radius: 50% !important;
		background: radial-gradient(circle at 50% 38%, #fff0b8, #f6c04a 40%, #c47a12 72%, #6a3606);
		box-shadow: 0 0 0 calc(var(--u) * 3) #2a1608, 0 0 0 calc(var(--u) * 6) #f2b53a, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55);
		color: #3a1604;
		animation: coin-glow 2.6s ease-in-out infinite;
	}
	.bonus-btn.coin .coinlabel {
		font-family: var(--label, 'Germania One'), 'Titan One', sans-serif;
		font-size: calc(var(--u) * 30);
		line-height: 0.9;
		text-align: center;
		letter-spacing: 0.03em;
		color: #fff6da;
		-webkit-text-stroke: calc(var(--u) * 2.4) #4a1a02;
		paint-order: stroke fill;
		text-shadow: 0 calc(var(--u) * 2) 0 #4a1a02;
	}
	.bonus-btn.coin.is-on { animation: none; background: var(--panel); color: var(--accent); }
	.bonus-btn.coin:disabled { animation: none; filter: saturate(0.4) brightness(0.75); opacity: 1; }
	@keyframes coin-glow {
		50% { box-shadow: 0 0 0 calc(var(--u) * 3) #2a1608, 0 0 0 calc(var(--u) * 6) #ffd56a, 0 0 calc(var(--u) * 26) #ffb52e, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55); }
	}
	.land .bonus-btn.coin { --u: var(--k); left: calc(var(--k) * -172); top: calc(var(--k) * -58); width: calc(var(--k) * 150); height: calc(var(--k) * 150); }
	.land.coin-tight .bonus-btn.coin { left: var(--coin-x); top: calc(var(--k) * -166); }
	.land.coin-in .bonus-btn.coin { --u: calc(var(--k) * 0.74); left: max(var(--coin-x), calc(var(--k) * -20)); top: calc(var(--k) * -13); width: calc(var(--k) * 112); height: calc(var(--k) * 112); }
	.land.coin-in .bar .menu { left: calc(var(--k) * 118); }
	.land.coin-in .bar .sBal { left: calc(var(--k) * 194); width: calc(var(--k) * 168); }
	/* on a phone the coin takes the left end of the bar; menu, turbo and autoplay move to the right end */
	.port .bonus-btn.coin { --u: calc(var(--pu) * 0.5); border-radius: 50% !important; left: calc(var(--pu) * 8); }
	.port .bar:has(.coin) .menu { left: calc(var(--pu) * 334); }
	.port .bar:has(.coin) .turbo { left: calc(var(--pu) * 334); }
	.port .bar:has(.coin) .auto { left: calc(var(--pu) * 296); }

	/* SKIP BONUS in the coin's place: the game's colour inside the same gold rim */
	.bonus-btn.coin.skip { animation: none; background: radial-gradient(circle at 50% 30%, color-mix(in srgb, var(--cta) 70%, #ffc27a), var(--cta) 52%, color-mix(in srgb, var(--cta) 60%, #000)); }
	.bonus-btn.coin.skip svg { width: 62%; height: 62%; margin-top: -14%; fill: #fff; stroke: #2a0806; stroke-width: 1.6; stroke-linejoin: round; paint-order: stroke; }
	.bonus-btn.coin.skip:hover:not(:disabled) { filter: brightness(1.1); }
	/* game.hud.skipFace: the painted button, a little larger than the coin it stands for; it drops in, a glint of steel crosses it now
	   and then, and it dips under the finger */
	.bonus-btn.coin.skip.painted { background: none; box-shadow: none; overflow: visible; }
	.bonus-btn.coin.skip.painted:disabled { filter: saturate(0.6) brightness(0.7); }
	.skipart { position: absolute; inset: -9%; background: var(--face) center / contain no-repeat; filter: drop-shadow(0 calc(var(--u) * 5) calc(var(--u) * 5) rgba(0, 0, 0, 0.5)); transition: transform 110ms ease-out; animation: skip-in 420ms cubic-bezier(0.3, 1.7, 0.5, 1) both; }
	.skipart::after { content: ''; position: absolute; inset: 0; -webkit-mask: var(--face) center / contain no-repeat; mask: var(--face) center / contain no-repeat; background: linear-gradient(115deg, transparent 0 46%, rgba(255, 255, 255, 0.75) 46% 49%, transparent 49% 51%, rgba(255, 255, 255, 0.5) 51% 52%, transparent 52%) 130% 0 / 320% 100% no-repeat; animation: skip-glint 4.6s 1.2s linear infinite; }
	.skip.painted:hover:not(:disabled) .skipart { transform: scale(1.06); }
	.skip.painted:active:not(:disabled) .skipart { transform: scale(0.92) translateY(3%); }
	@keyframes skip-in { from { scale: 0.3; rotate: -40deg; opacity: 0; } }
	@keyframes skip-glint { 0% { background-position: 130% 0; } 12%, 100% { background-position: -30% 0; } }
	@media (prefers-reduced-motion: reduce) { .skipart, .skipart::after { animation: none; } }

	/* the studio mark struck into the coin, dark bronze with a light rim, the label tucked under it */
	.bonus-btn.coin:has(.coinmark) { flex-direction: column; gap: 0; }
	.bonus-btn.coin .coinmark {
		display: block;
		width: calc(var(--u) * 78);
		height: calc(var(--u) * 64);
		margin-top: calc(var(--u) * -6);
		/* struck in: a deep bronze fill with a light rim below it, so it reads on the gold coin */
		background: linear-gradient(180deg, #4a2306, #6e3a0c 55%, #3a1604);
		-webkit-mask: var(--mark) center / contain no-repeat;
		mask: var(--mark) center / contain no-repeat;
		filter: drop-shadow(0 calc(var(--u) * 1.5) 0 rgba(255, 244, 200, 0.85));
	}
	.bonus-btn.coin .coinlabel.small { font-size: calc(var(--u) * 21); }
	/* the crest as the coin face: the picture fills the coin, a soft shine sweeps across it now and then, and the
	   label rides a dark ribbon over its lower edge */
	.bonus-btn.coin.face { background: var(--face) center / 100% 100% no-repeat; overflow: visible; }
	.bonus-btn.coin.face::before {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: 50%;
		pointer-events: none;
		background: linear-gradient(115deg, transparent 35%, rgba(255, 250, 225, 0.55) 48%, transparent 60%) -150% 0 / 250% 100% no-repeat;
		animation: coin-shine 4.2s ease-in-out infinite;
	}
	@keyframes coin-shine { 0%, 55% { background-position: -150% 0; } 85%, 100% { background-position: 150% 0; } }
	.bonus-btn.coin .coinlabel.ribbon {
		position: absolute;
		left: -8%;
		right: -8%;
		bottom: 2%;
		padding: calc(var(--u) * 5) 0 calc(var(--u) * 4);
		font-size: calc(var(--u) * 19);
		line-height: 1;
		border-radius: calc(var(--u) * 8);
		background: linear-gradient(180deg, #2a1608, #130904);
		box-shadow: inset 0 0 0 calc(var(--u) * 2) #f2b53a, 0 calc(var(--u) * 3) calc(var(--u) * 6) rgba(0, 0, 0, 0.5);
	}
	.bonus-btn.coin.face.is-on { background: var(--panel); }
	.bonus-btn.coin.face.is-on::before { display: none; }

	/* a snowy game (game.hud.skin 'snow'): a frosted night-blue bar with a snow cap along its top edge, the spin
	   button and the buy coin in icy rims */
	.bar.snow {
		--soft: linear-gradient(180deg, rgba(40, 74, 128, 0.96), rgba(22, 44, 86, 0.97) 55%, rgba(12, 24, 52, 0.98));
		--dim: #d8ecff;
	}
	.land .bar.snow::before {
		background:
			radial-gradient(circle at 50% 0, rgba(255, 255, 255, 0.16), transparent 60%),
			linear-gradient(180deg, rgba(44, 80, 136, 0.96), rgba(24, 46, 90, 0.97) 55%, rgba(12, 24, 52, 0.98));
		box-shadow: inset 0 0 0 calc(var(--k) * 2) #0a1630, inset 0 0 0 calc(var(--k) * 5) #bfe4ff, inset 0 0 0 calc(var(--k) * 7) #0a1630;
	}
	/* the snow cap: soft white bumps sitting on the bar's top edge */
	.land .bar.snow::after {
		content: '';
		position: absolute;
		left: calc(var(--k) * 6);
		right: calc(var(--k) * 6);
		top: calc(var(--k) * -15);
		height: calc(var(--k) * 26);
		pointer-events: none;
		background:
			radial-gradient(ellipse calc(var(--k) * 30) calc(var(--k) * 15) at 50% 100%, #ffffff 90%, transparent 100%) 0 0 / calc(var(--k) * 52) 100% repeat-x,
			radial-gradient(ellipse calc(var(--k) * 22) calc(var(--k) * 11) at 50% 100%, #eaf6ff 90%, transparent 100%) calc(var(--k) * 26) calc(var(--k) * 4) / calc(var(--k) * 52) 100% repeat-x,
			linear-gradient(#ffffff, #dcefff) 0 100% / 100% 40% no-repeat;
		filter: drop-shadow(0 calc(var(--k) * 2) calc(var(--k) * 2) rgba(10, 24, 50, 0.45));
		/* the cap stops short of the spin button instead of lying over it (Dylan Dec 2026) */
		-webkit-mask: radial-gradient(circle at calc(var(--k) * 883.5) calc(var(--k) * 64), transparent calc(var(--k) * 74), #000 calc(var(--k) * 76));
		mask: radial-gradient(circle at calc(var(--k) * 883.5) calc(var(--k) * 64), transparent calc(var(--k) * 74), #000 calc(var(--k) * 76));
	}
	/* the spin button keeps a plain icy rim (the candy-cane stripes were taken off, Dylan Dec 2026) */
	.bar.snow .spin {
		box-shadow: 0 0 0 calc(var(--spinD) * 0.04) #bfe4ff, 0 0 0 calc(var(--spinD) * 0.075) #0a1630, 0 10px 26px rgba(0, 0, 0, 0.45);
	}
	.bar.snow .bonus-btn.coin {
		box-shadow: 0 0 0 calc(var(--u) * 3) #0a1630, 0 0 0 calc(var(--u) * 7) #bfe4ff, 0 0 0 calc(var(--u) * 9) #0a1630, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55);
		animation-name: coin-glow-ice;
	}
	@keyframes coin-glow-ice {
		50% { box-shadow: 0 0 0 calc(var(--u) * 3) #0a1630, 0 0 0 calc(var(--u) * 7) #ffffff, 0 0 0 calc(var(--u) * 9) #0a1630, 0 0 calc(var(--u) * 30) #9fdcff, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55); }
	}
	.port .bar.snow .ibtn, .port .bar.snow .betm, .port .bar.snow .betp { background: #1c3566; box-shadow: inset 0 0 0 1px #bfe4ff88; }

	/* carved wood with a gold trim instead of the plain dark panel */
	.bar.viking {
		--soft: linear-gradient(180deg, rgba(118, 70, 32, 0.97), rgba(70, 38, 14, 0.97) 55%, rgba(44, 22, 8, 0.97));
		--dim: #f1cf86;
	}
	.land .bar.viking::before {
		background:
			repeating-linear-gradient(90deg, rgba(0, 0, 0, 0.1) 0 2px, transparent 2px 26px),
			linear-gradient(180deg, rgba(118, 70, 32, 0.97), rgba(70, 38, 14, 0.97) 55%, rgba(44, 22, 8, 0.97));
		box-shadow: inset 0 0 0 calc(var(--k) * 3) #f2b53a, inset 0 0 0 calc(var(--k) * 6) #2a1608;
	}
	.bar.viking .spin { box-shadow: 0 0 0 calc(var(--spinD) * 0.035) #f2b53a, 0 0 0 calc(var(--spinD) * 0.07) #2a1608, 0 10px 26px rgba(0, 0, 0, 0.45); }
	.port .bar.viking .ibtn, .port .bar.viking .betm, .port .bar.viking .betp { background: #3b200d; box-shadow: inset 0 0 0 1px #f2b53a88; }
	/* a ship's deck: oak planks with nail heads, a rope edge, and the spin button set in a ship's wheel that turns
	   while the reels spin (game.hud.skin 'pirate'; drawn here, no art needed) */
	.bar.pirate {
		--soft: linear-gradient(180deg, rgba(132, 80, 38, 0.97), rgba(92, 52, 22, 0.97) 55%, rgba(58, 30, 11, 0.97));
		--dim: #f6d896;
	}
	.land .bar.pirate::before {
		background:
			radial-gradient(circle at 12px 50%, #2a1608 0 2.5px, transparent 3px) 0 0 / 180px 25% repeat,
			repeating-linear-gradient(180deg, transparent 0 calc(25% - 2px), rgba(30, 14, 4, 0.55) calc(25% - 2px) 25%),
			repeating-linear-gradient(90deg, transparent 0 178px, rgba(30, 14, 4, 0.45) 178px 180px),
			linear-gradient(180deg, rgba(140, 86, 40, 0.97), rgba(96, 54, 22, 0.97) 55%, rgba(60, 31, 11, 0.97));
		box-shadow:
			inset 0 0 0 calc(var(--k) * 2) #2a1608,
			inset 0 0 0 calc(var(--k) * 6) #c9964f,
			inset 0 0 0 calc(var(--k) * 8) #2a1608;
	}
	.bar.pirate .spin {
		overflow: visible;
		background: radial-gradient(circle at 50% 38%, #fff6dc, #f3e2b8 55%, #d9b97a);
		box-shadow: 0 0 0 calc(var(--spinD) * 0.04) #f2b53a, 0 0 0 calc(var(--spinD) * 0.08) #5a2f10, 0 0 0 calc(var(--spinD) * 0.1) #2a1608, 0 10px 26px rgba(0, 0, 0, 0.45);
	}
	/* the wheel round the button: eight spokes out from its rim, each ending in a gold handle */
	.bar.pirate .spin::before,
	.bar.pirate .spin:not(.is-replay)::after {
		content: '';
		position: absolute;
		border-radius: 50%;
		pointer-events: none;
		filter: drop-shadow(0 0 1px #1a0c04) drop-shadow(0 2px 2px rgba(0, 0, 0, 0.45));
	}
	.bar.pirate .spin::before {
		inset: -11%;
		background: repeating-conic-gradient(from 17.5deg, #8a4c1c 0 10deg, transparent 10deg 45deg);
		-webkit-mask: radial-gradient(circle closest-side, transparent 78%, #000 79%, #000 92%, transparent 93%);
		mask: radial-gradient(circle closest-side, transparent 78%, #000 79%, #000 92%, transparent 93%);
	}
	.bar.pirate .spin:not(.is-replay)::after {
		inset: -16%;
		background: repeating-conic-gradient(from 16.5deg, #f2b53a 0 12deg, transparent 12deg 45deg);
		-webkit-mask: radial-gradient(circle closest-side, transparent 82%, #000 83%, #000 98%, transparent 99%);
		mask: radial-gradient(circle closest-side, transparent 82%, #000 83%, #000 98%, transparent 99%);
	}
	.bar.pirate .spin.turning::before, .bar.pirate .spin.turning:not(.is-replay)::after { animation: wheel-turn 1.1s linear infinite; }
	/* game.hud.wheel: the wheel is a picture (oak, turned handles, brass), in layers inside the button: the wheel (it turns),
	   then the button's face over its hub, then the icon */
	.bar.pirate.wheelart .spin:not(.is-replay) {
		isolation: isolate;
		background: transparent;
		box-shadow: none;
	}
	.bar.pirate.wheelart .spin:not(.is-replay)::before {
		inset: -19%;
		/* turned an eighth of a spoke at rest, so no handle points straight down over the bet label on a phone */
		rotate: 22.5deg;
		background: var(--wheel-art) center / contain no-repeat;
		-webkit-mask: none;
		mask: none;
		border-radius: 0;
		z-index: 0;
		filter: drop-shadow(0 3px 4px rgba(0, 0, 0, 0.5));
	}
	.bar.pirate.wheelart .spin:not(.is-replay)::after {
		inset: 10%;
		z-index: 1;
		background: radial-gradient(circle at 50% 38%, #fff6dc, #f3e2b8 55%, #d9b97a);
		box-shadow: 0 0 0 calc(var(--spinD) * 0.035) #f2b53a, 0 0 0 calc(var(--spinD) * 0.06) #5a2f10, 0 6px 14px rgba(0, 0, 0, 0.45);
		-webkit-mask: none;
		mask: none;
		filter: none;
		animation: none;
	}
	.bar.pirate.wheelart .spin:not(.is-replay) > * { position: relative; z-index: 2; }
	/* the buttons and boxes beside it (all placed absolutely) sit over its handles */
	.bar.pirate.wheelart button:not(.spin) { z-index: 3; }
	@keyframes wheel-turn { to { transform: rotate(360deg); } }
	.port .bar.pirate .ibtn, .port .bar.pirate .betm, .port .bar.pirate .betp { background: #4a2810; box-shadow: inset 0 0 0 1px #c9964f; }
	/* a witch's shop (game.hud.skin 'witch', Cauldron Queen): plum wood with an emerald and gold trim, bubbles rising off
	   its top edge (kept clear of the spin button), and the spin button set in an iron cauldron rim whose brew glows and
	   bubbles while the reels spin; drawn here, no art needed */
	.bar.witch {
		--soft: linear-gradient(180deg, rgba(74, 34, 98, 0.97), rgba(46, 18, 66, 0.97) 55%, rgba(26, 8, 40, 0.98));
		--dim: #d9c6ff;
	}
	.land .bar.witch::before {
		background:
			radial-gradient(ellipse at 50% 0, rgba(124, 240, 164, 0.14), transparent 60%),
			repeating-linear-gradient(90deg, rgba(0, 0, 0, 0.12) 0 2px, transparent 2px 34px),
			linear-gradient(180deg, rgba(78, 36, 104, 0.97), rgba(48, 18, 70, 0.97) 55%, rgba(26, 8, 40, 0.98));
		box-shadow:
			inset 0 0 0 calc(var(--k) * 2) #14061f,
			inset 0 0 0 calc(var(--k) * 5) #e2b04a,
			inset 0 0 0 calc(var(--k) * 7) #14061f,
			inset 0 0 0 calc(var(--k) * 9) #3fbf7a,
			inset 0 0 calc(var(--k) * 18) rgba(63, 191, 122, 0.35);
	}
	/* bubbles drifting up off the top edge */
	.land .bar.witch::after {
		content: '';
		position: absolute;
		left: calc(var(--k) * 10);
		right: calc(var(--k) * 10);
		top: calc(var(--k) * -26);
		height: calc(var(--k) * 34);
		pointer-events: none;
		background:
			radial-gradient(circle at 50% 50%, rgba(170, 255, 200, 0.9) 0 18%, rgba(124, 240, 164, 0.35) 30%, transparent 42%) 0 0 / calc(var(--k) * 64) calc(var(--k) * 34) repeat-x,
			radial-gradient(circle at 50% 50%, rgba(214, 180, 255, 0.85) 0 14%, rgba(170, 120, 255, 0.3) 26%, transparent 38%) calc(var(--k) * 30) calc(var(--k) * 10) / calc(var(--k) * 92) calc(var(--k) * 34) repeat-x;
		animation: witch-bubbles 5s linear infinite;
		-webkit-mask: radial-gradient(circle at calc(var(--k) * 883.5) calc(var(--k) * 90), transparent calc(var(--k) * 80), #000 calc(var(--k) * 82));
		mask: radial-gradient(circle at calc(var(--k) * 883.5) calc(var(--k) * 90), transparent calc(var(--k) * 80), #000 calc(var(--k) * 82));
	}
	@keyframes witch-bubbles {
		0% { background-position: 0 calc(var(--k) * 20), calc(var(--k) * 30) calc(var(--k) * 24); opacity: 0; }
		20% { opacity: 1; }
		100% { background-position: calc(var(--k) * 64) calc(var(--k) * -10), calc(var(--k) * -62) calc(var(--k) * -6); opacity: 0; }
	}
	@media (prefers-reduced-motion: reduce) { .land .bar.witch::after { animation: none; opacity: 0.6; } }
	/* the cauldron rim round the spin button: dark iron, a gold band, and the brew's green glow inside */
	.bar.witch .spin {
		background: radial-gradient(circle at 50% 40%, #f4ecff, #ddd0f6 55%, #b9a6e2);
		box-shadow:
			0 0 0 calc(var(--spinD) * 0.035) #e2b04a,
			0 0 0 calc(var(--spinD) * 0.085) #24202a,
			0 0 0 calc(var(--spinD) * 0.1) #0c0a10,
			0 0 calc(var(--spinD) * 0.22) rgba(63, 191, 122, 0.45),
			0 10px 26px rgba(0, 0, 0, 0.45);
	}
	.bar.witch .spin.turning {
		animation: cauldron-brew 0.9s ease-in-out infinite;
	}
	@keyframes cauldron-brew {
		50% {
			box-shadow:
				0 0 0 calc(var(--spinD) * 0.035) #f6d06a,
				0 0 0 calc(var(--spinD) * 0.085) #24202a,
				0 0 0 calc(var(--spinD) * 0.1) #0c0a10,
				0 0 calc(var(--spinD) * 0.4) rgba(124, 240, 164, 0.8),
				0 10px 26px rgba(0, 0, 0, 0.45);
		}
	}
	.bar.witch .bonus-btn.coin {
		box-shadow: 0 0 0 calc(var(--u) * 3) #14061f, 0 0 0 calc(var(--u) * 7) #e2b04a, 0 0 0 calc(var(--u) * 9) #14061f, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55);
		animation-name: coin-glow-brew;
	}
	@keyframes coin-glow-brew {
		50% { box-shadow: 0 0 0 calc(var(--u) * 3) #14061f, 0 0 0 calc(var(--u) * 7) #f6d06a, 0 0 0 calc(var(--u) * 9) #14061f, 0 0 calc(var(--u) * 30) #7cf0a4, 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.55); }
	}
	.port .bar.witch .ibtn, .port .bar.witch .betm, .port .bar.witch .betp { background: #2e1244; box-shadow: inset 0 0 0 1px #3fbf7a99; }
	/* the bonus menu has its own balance and bet along the bottom: the bar steps aside for it (it printed through, Dec 2026) */
	.bar.away { visibility: hidden; }

	/* the clean bar (game.hud.skin 'clean', Dec 2026; Engine's reviewers: "poor bet UI bar"): one glass panel in the game's
	   own dark colour with a thin gold line; round buttons of one size; the bet between its own - and +; the spin button
	   closes the bar. Nothing hangs over anything. Colours from game.hud.tone: [panel, edge, button face, a win's figure if not the face's] */
	.bar.clean {
		--panelC: var(--tone1, #0b2230);
		--edge: var(--tone2, #f2c14e);
		--face: var(--tone3, #ffd66b);
		--soft: color-mix(in srgb, var(--panelC) 92%, transparent);
		--dim: color-mix(in srgb, var(--edge) 72%, #fff);
	}
	.land .bar.clean::before {
		border-radius: calc(var(--k) * 49);
		background: linear-gradient(180deg, color-mix(in srgb, var(--panelC) 80%, #fff 8%), var(--panelC) 45%, color-mix(in srgb, var(--panelC) 70%, #000));
		box-shadow: inset 0 0 0 calc(var(--k) * 2.5) var(--edge), inset 0 calc(var(--k) * 5) calc(var(--k) * 10) rgba(255, 255, 255, 0.12);
		opacity: 0.96;
		-webkit-mask: none;
		mask: none;
	}
	.land .bar.clean .rowbg { display: none; }
	.land .bar.clean .menu, .land .bar.clean .cell {
		top: calc(var(--k) * 23);
		width: calc(var(--k) * 52) !important;
		height: calc(var(--k) * 52);
		padding: 0;
		border-radius: 50%;
		background: rgba(255, 255, 255, 0.09);
		box-shadow: inset 0 0 0 calc(var(--k) * 1.8) color-mix(in srgb, var(--edge) 62%, transparent);
		color: #fff;
		transition: background-color 0.15s, scale 0.12s;
	}
	.land .bar.clean .menu:hover:not(:disabled), .land .bar.clean .cell:hover:not(:disabled) { background: rgba(255, 255, 255, 0.2); }
	.land .bar.clean .menu:active:not(:disabled), .land .bar.clean .cell:active:not(:disabled) { scale: 0.93; }
	.land .bar.clean .menu :global(svg), .land .bar.clean .cell :global(svg) { width: calc(var(--k) * 27); height: calc(var(--k) * 27); transform: none; }
	.land .bar.clean .menu { left: calc(var(--k) * 24); }
	.land .bar.clean .sBal { left: calc(var(--k) * 98); top: calc(var(--k) * 26); width: calc(var(--k) * 190); }
	.land .bar.clean .sWin { left: calc(var(--k) * 296); top: calc(var(--k) * 26); width: calc(var(--k) * 190); }
	.land .bar.clean .sWin.is-win strong { color: var(--tone4, var(--face)); }
	.land .bar.clean .amount strong { font-size: calc(var(--k) * 22); }
	.land .bar.clean .amount span { font-size: calc(var(--k) * 13); letter-spacing: 0.08em; }
	.land .bar.clean .betm { left: calc(var(--k) * 498); }
	.land .bar.clean .betBtn { left: calc(var(--k) * 552); right: auto; top: calc(var(--k) * 26); width: calc(var(--k) * 124); min-width: 0; text-align: center; padding: 0; background: none; }
	.land .bar.clean .betp { left: calc(var(--k) * 678); }
	.land .bar.clean .betp .chev, .land .bar.clean .betm .chev { display: none; }
	.land .bar.clean .betp .pplus, .land .bar.clean .betm .pmin { display: block; }
	.land .bar.clean .auto { left: calc(var(--k) * 752); }
	.land .bar.clean .turbo { left: calc(var(--k) * 813); }
	.land .bar.clean .cell.auto.is-on { background: color-mix(in srgb, var(--edge) 35%, transparent); color: #fff; box-shadow: inset 0 0 0 calc(var(--k) * 2.5) var(--edge); }
	.land .bar.clean .spin { left: calc(var(--k) * 880); top: calc(var(--k) * -17); width: calc(var(--k) * 132); height: calc(var(--k) * 132); }
	.land .bar.clean ~ .pop, .land .bar.clean .betPop { right: auto; left: calc(var(--k) * 480); }
	.bar.clean .spin {
		background: radial-gradient(circle at 50% 24%, #fff 0, color-mix(in srgb, var(--face) 55%, #fff) 26%, var(--face) 62%, color-mix(in srgb, var(--face) 72%, #6a3000) 100%);
		color: color-mix(in srgb, var(--panelC) 80%, #000);
		box-shadow:
			inset 0 calc(var(--spinD) * -0.05) calc(var(--spinD) * 0.09) rgba(90, 40, 0, 0.35),
			0 0 0 calc(var(--spinD) * 0.045) var(--panelC),
			0 0 0 calc(var(--spinD) * 0.066) var(--edge),
			0 calc(var(--spinD) * 0.06) calc(var(--spinD) * 0.16) rgba(0, 0, 0, 0.5);
		transition: scale 0.12s, filter 0.15s;
	}
	.bar.clean .spin:hover:not(:disabled) { filter: brightness(1.07); }
	.bar.clean .spin:active:not(:disabled) { scale: 0.94; }
	.bar.clean .spin :global(svg) { width: 58%; height: 58%; filter: drop-shadow(0 1px 0 rgba(255, 255, 255, 0.45)); }
	.bar.clean .spin.turning :global(svg) { animation: clean-turn 0.7s linear infinite; opacity: 0.75; }
	@keyframes clean-turn { to { rotate: 360deg; } }
	.bar.clean .bonus-btn.coin {
		box-shadow: 0 0 0 calc(var(--u) * 4) var(--panelC), 0 0 0 calc(var(--u) * 7) var(--edge), 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.5);
		animation: clean-coin 2.6s ease-in-out infinite;
	}
	@keyframes clean-coin { 50% { box-shadow: 0 0 0 calc(var(--u) * 4) var(--panelC), 0 0 0 calc(var(--u) * 7) #fff1bf, 0 0 calc(var(--u) * 26) var(--edge), 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0, 0, 0, 0.5); } }
	.bar.clean .bonus-btn.coin .coinlabel.ribbon { background: linear-gradient(180deg, var(--panelC), color-mix(in srgb, var(--panelC) 60%, #000)); box-shadow: inset 0 0 0 calc(var(--u) * 2) var(--edge), 0 calc(var(--u) * 3) calc(var(--u) * 6) rgba(0, 0, 0, 0.5); }
	/* upright: the same round buttons, and one strip under them for balance, bet and win */
	.port .bar.clean .spinbar { display: none; }
	.port .bar.clean .ibtn, .port .bar.clean .betm, .port .bar.clean .betp {
		width: calc(var(--pu) * 34);
		height: calc(var(--pu) * 34);
		border-radius: 50%;
		background: var(--soft);
		box-shadow: inset 0 0 0 calc(var(--pu) * 1.3) color-mix(in srgb, var(--edge) 70%, transparent), 0 2px 6px rgba(0, 0, 0, 0.35);
	}
	.port .bar.clean .turbo.is-on, .port .bar.clean .turbo.is-super { border-radius: 50%; }
	.port .bar.clean .betm, .port .bar.clean .betp { top: calc(var(--pu) * 24); }
	.port .bar.clean .betm { left: calc(var(--pu) * 102); }
	.port .bar.clean .betp { left: calc(var(--pu) * 239); }
	.port .bar.clean .betm :global(svg), .port .bar.clean .betp :global(svg) { width: calc(var(--pu) * 17); height: calc(var(--pu) * 17); }
	.port .bar.clean:has(.coin) .auto { left: calc(var(--pu) * 288); top: calc(var(--pu) * 24); }
	.port .bar.clean:has(.coin) .menu { left: calc(var(--pu) * 332); top: calc(var(--pu) * 2); }
	.port .bar.clean:has(.coin) .turbo { left: calc(var(--pu) * 332); top: calc(var(--pu) * 42); }
	.port .bar.clean .rowbg.r1 {
		display: block;
		left: calc(var(--pu) * 7);
		top: calc(var(--pu) * 84);
		width: calc(var(--pu) * 361);
		height: calc(var(--pu) * 31);
		border-radius: calc(var(--pu) * 16);
		background: var(--soft);
		box-shadow: inset 0 0 0 calc(var(--pu) * 1.2) color-mix(in srgb, var(--edge) 70%, transparent);
	}
	.port .bar.clean .pbox { background: none; box-shadow: none; top: calc(var(--pu) * 83.5); }
	.port .bar.clean .sBal { left: calc(var(--pu) * 20); }
	.port .bar.clean .sWin { right: calc(var(--pu) * 20); }
	.port .bar.clean .sWin.is-win strong { color: var(--tone4, var(--face)); }
	/* replay: the spin button replays the round, and says so */
	.spin.is-replay::after {
		content: 'REPLAY';
		position: absolute;
		left: 50%;
		bottom: 14%;
		transform: translateX(-50%);
		font-family: 'Titan One', sans-serif;
		font-size: 0.62em;
		letter-spacing: 0.06em;
		color: currentColor;
	}
	.replayTag span { color: var(--accent); }
</style>
