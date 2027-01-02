<script lang="ts">
	// Step 4 of the bonus flow, and any large win in the main game. The amount
	// counts up and the banner climbs through the tiers as it passes each
	// threshold; gold sparkles twinkle over the lightly dimmed board. One press finishes
	// the count, a second moves on. Turbo does not shorten a banner.
	import { onMount } from 'svelte';

	import { assetUrl } from '../game/assets';
	import Bolts from './Bolts.svelte';
	import type { WinTier } from '../game/gameTypes';
	import { stateShell, stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney, bookAmountToMultiple } from './format';
	import { audio } from './audio';
	import PaintedNumber from './PaintedNumber.svelte';
	import WinShow from './WinShow.svelte';
	import WashShow from './WashShow.svelte';
	import { ready } from './preload';
	import { game } from '../game/gameConfig';

	type Props = { overlay: Extract<Overlay, { type: 'banner' }> };


	const props: Props = $props();

	const COUNT_MS: Record<WinTier, number> = {
		nice: 2200,
		amazing: 3200,
		epic: 4400,
		mega: 5600,
		insane: 7000,
		max: 8500,
	};
	// a routine bonus win counts and clears quickly so the bonus keeps moving
	const HOLD_MS = props.overlay.quick ? 900 : props.overlay.tier === 'max' && game.winShow ? 6000 : props.overlay.tier === 'max' && game.road ? 4600 : 1600;
	// game.winShow: the max win builds in the dark first and then goes off; its title and its count start there
	const isMax = props.overlay.tier === 'max';
	const HIT_MS = game.winShow && isMax ? 1250 : 0;
	let hit = $state(HIT_MS === 0);
	const multiple = Math.round(bookAmountToMultiple(props.overlay.amount));

	let counted = $state(0);
	let done = $state(false);
	let frame = 0;
	let holdTimeout: ReturnType<typeof setTimeout> | undefined;

	const target = props.overlay.amount;
	const duration = props.overlay.quick ? 1200 : COUNT_MS[props.overlay.tier];
	const tier = $derived(
		done || ((game.winShow || game.washShow) && isMax) ? props.overlay.tier : (stateShellDerived.tierForMultiple(bookAmountToMultiple(counted) / (props.overlay.per ?? 1)) ?? 'nice'),
	);
	// The lettering of every tier is loaded and decoded before it is needed, and a new tier's lettering
	// replaces the last one only once it is ready, so the title never blinks out as the win climbs.
	const TIERS: WinTier[] = ['nice', 'amazing', 'epic', 'mega', 'insane', 'max'];
	for (const name of TIERS) ready(assetUrl(`banner.${name}`));
	let lettering = $state<string | undefined>(undefined);
	let shownTier = $state<WinTier>('nice');
	$effect(() => {
		const want = tier;
		const url = assetUrl(`banner.${want}`);
		if (!url) {
			lettering = undefined;
			shownTier = want;
			return;
		}
		ready(url).then(() => {
			if (tier === want) {
				lettering = url;
				shownTier = want;
			}
		});
	});

	// gold sparkles twinkle around the lettering; the board stays visible behind
	const pieces = Array.from({ length: 26 }, (_, index) => ({
		left: 6 + ((index * 37) % 88),
		top: 14 + ((index * 53) % 66),
		delay: (index * 173) % 2200,
		life: 1100 + ((index * 311) % 1100),
		size: 18 + ((index * 29) % 34),
	}));

	// from Epic up, gold coins are thrown up from behind the lettering
	const coins = Array.from({ length: 24 }, (_, index) => ({
		x: ((index * 47) % 100) - 50,
		up: 30 + ((index * 31) % 34),
		delay: (index * 137) % 1800,
		life: 1500 + ((index * 211) % 900),
		size: 30 + ((index * 23) % 26),
	}));
	const rich = $derived(['epic', 'mega', 'insane', 'max'].includes(tier));

	// game.winToss: the game's own things are thrown up from the first tier on, more of them at each one; no rays, no sparkles
	const tossed = game.winToss?.map((id) => assetUrl(`symbol.${id}`)).filter(Boolean) ?? [];
	const thrown = $derived(tossed.length ? coins.slice(0, { nice: 6, amazing: 10, epic: 14, mega: 18, insane: 22, max: 24 }[tier]) : coins);

	// board.winFx 'snow' (vfx/big-win): a blizzard blows across behind the lettering, heavier from Epic up, and
	// presents and snowballs are thrown up in place of the gold coins, from the first tier
	const snowy = game.board?.winFx === 'snow';
	const flakes = Array.from({ length: 44 }, (_, index) => ({
		top: -20 + ((index * 41) % 110),
		delay: -((index * 157) % 3000),
		life: 1500 + ((index * 233) % 1500),
		size: 10 + ((index * 17) % 26),
		heavy: index >= 22,
	}));

	// the count-up: a loop in the music's key and tempo while the amount climbs, and a landing when it is done
	let stopCount: (() => void) | undefined;
	const finish = () => {
		if (done) return;
		cancelAnimationFrame(frame);
		if (stopCount) {
			stopCount();
			stopCount = undefined;
			audio.fx('countupEnd');
		}
		counted = target;
		done = true;
		audio.fx('cheer'); // the character's own cheer as the total lands, if the game has one
		// (in free spins that build, the smallest banner goes sooner: the next spin is what they wait for)
		holdTimeout = setTimeout(() => stateShellDerived.dismissOverlay(), stateShell.cutMeter && props.overlay.tier === 'nice' ? Math.min(900, HOLD_MS) : HOLD_MS);
	};

	const press = () => {
		if (!hit) return; // the build-up of a max win is over in a moment
		if (!done) return finish();
		clearTimeout(holdTimeout);
		stateShellDerived.dismissOverlay();
	};

	onMount(() => {
		const startedAt = performance.now() + HIT_MS;
		const go = setTimeout(() => ((hit = true), audio.fx(`tier-${props.overlay.tier}`) || audio.play(['insane', 'max'].includes(props.overlay.tier) ? 'stinger.maxwin' : 'stinger.bigwin')), HIT_MS);
		let nextTap = 0;
		stopCount = audio.fxLoop('countup');
		const tick = (now: number) => {
			const progress = Math.max(0, Math.min(1, (now - startedAt) / duration));
			// ease-out: fast at first, slowing into the total
			counted = target * (1 - Math.pow(1 - progress, 2.2));
			// the count-up sound: the win sound tapped quickly, climbing in pitch as the amount climbs;
			// the count ends without a sound of its own
			const elapsed = now - startedAt;
			if (!stopCount && progress > 0 && progress < 1 && elapsed >= nextTap) {
				if (!audio.fx('tick', 0.9 + 0.6 * progress, 0.6)) audio.tap('sfx.win', 0.9 + 0.9 * progress, 0.5);
				nextTap = elapsed + 150 - 80 * progress;
			}
			if (progress >= 1) finish();
			else frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);

		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(holdTimeout);
			clearTimeout(go);
			stopCount?.();
			audio.hush(); // its long fanfare never rings on into the next spin
		};
	});
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && press()} />

<button class="scrim banner" class:plain={tossed.length > 0} class:lit={game.polish?.litCharacter && game.character.side === 'right'} class:road={Boolean(game.road)} data-tier={tier} onclick={press} aria-label="Win {formatMoney(bookAmountToMoney(target))}">
	{#if game.winShow}
		<WinShow tier={shownTier} max={isMax} {done} hit={HIT_MS} />
	{:else if game.washShow}
		<WashShow tier={shownTier} {done} />
	{:else}
	{#if !tossed.length}
	<div class="confetti" aria-hidden="true">
		{#each pieces as piece}
			<i
				style:left="{piece.left}%"
				style:top="{piece.top}%"
				style:width="calc({piece.size} * var(--u))"
				style:animation-delay="{piece.delay}ms"
				style:animation-duration="{piece.life}ms"
			></i>
		{/each}
	</div>

	<div class="rays" aria-hidden="true"></div>
	{/if}
	{#if snowy}
		<div class="blizzard" class:rich aria-hidden="true">
			{#each flakes as flake}
				<i
					class:heavy={flake.heavy}
					style:top="{flake.top}%"
					style:width="calc({flake.size} * var(--u))"
					style:animation-delay="{flake.delay}ms"
					style:animation-duration="{flake.life}ms"
				></i>
			{/each}
		</div>
	{/if}
	{#if rich || snowy || tossed.length}
		<div class="coins" class:snow={snowy} class:things={tossed.length > 0} aria-hidden="true">
			{#each thrown as coin, index}
				<i
					style:background-image={tossed.length ? `url("${tossed[index % tossed.length]}")` : undefined}
					style:--n={(index * 5) % 7}
					style:--r="{(index * 67) % 360}deg"
					style:--spin="{index % 2 ? 200 : -240}deg"
					style:--x="{coin.x}vw"
					style:--up="-{coin.up}vh"
					style:width="calc({coin.size} * var(--u))"
					style:animation-delay="{coin.delay}ms"
					style:animation-duration="{tossed.length ? 2300 + ((index * 211) % 1500) : coin.life}ms"
				></i>
			{/each}
		</div>
	{/if}

	{/if}

	{#if game.road && isMax && done}<div class="blast" aria-hidden="true"></div>{/if}
	<div class="inner" class:show={Boolean(game.winShow || game.washShow)} class:max={isMax && !game.washShow} class:wash={Boolean(game.washShow)} class:beside={game.washShow && ['insane', 'max'].includes(shownTier)} class:under={isMax && game.winShow?.raised} class:waiting={!hit}>
		{#key `${shownTier}${hit}`}
			{#if lettering}
				<span class="lettering"><img src={lettering} alt={shownTier} draggable="false" />{#if game.winShow || game.washShow}<i class="gleam" style:--art="url({lettering})"></i>{/if}<Bolts asset="banner.{shownTier}" /></span>
			{:else}
				<h2 class="display">{shownTier === 'max' ? 'Max win' : shownTier}</h2>
			{/if}
		{/key}
		<strong class="amount" class:done><PaintedNumber text={formatMoney(bookAmountToMoney(counted))} height={tossed.length ? 'calc(var(--board-height) * 0.2)' : game.washShow ? `min(calc(158 * var(--u)), ${(148 / formatMoney(bookAmountToMoney(target)).length).toFixed(1)}vw)` : 'calc(96 * var(--u))'} /></strong>
		{#if (game.winShow || game.washShow || game.road) && isMax}<strong class="times" class:done><PaintedNumber text="{multiple.toLocaleString('en-US')}x" height="calc({game.washShow ? 112 : 70} * var(--u))" /></strong>{/if}
	</div>
</button>

<style>
	/* under the control bar, which stays lit as in Vampire Bride */
	.banner {
		z-index: 4;
		width: 100%;
		height: 100%;
		background: radial-gradient(ellipse at center, rgba(5, 3, 7, 0.34) 0%, rgba(5, 3, 7, 0.6) 80%);
	}

	/* polish.litCharacter: only the board goes dark, so his big move is seen in full light (Hot Mess breathes fire here) */
	@media (orientation: landscape) { .banner.lit { background: linear-gradient(90deg, rgba(5, 3, 7, 0.55) 0%, rgba(5, 3, 7, 0.55) 62%, rgba(5, 3, 7, 0) 80%); } }
	@media (orientation: portrait) { .banner.lit { background: radial-gradient(ellipse 46% 24% at 84% 78%, rgba(5, 3, 7, 0) 0%, rgba(5, 3, 7, 0) 55%, rgba(5, 3, 7, 0.55) 100%); } }

	/* Gear Jammer: the truck is flat out while the money counts, so it stays in the light and only the board dims */
	.banner.road { background: linear-gradient(rgba(5, 3, 7, 0.5) 0%, rgba(5, 3, 7, 0.55) 46%, rgba(5, 3, 7, 0.12) 64%, rgba(5, 3, 7, 0) 80%); }
	@media (orientation: landscape) { .banner.road { background: linear-gradient(90deg, rgba(5, 3, 7, 0.55), rgba(5, 3, 7, 0.5) 50%, rgba(5, 3, 7, 0.08) 72%); } .banner.road .inner, .banner.road .rays { translate: -37vh -5.5vh; } }
	/* upright: on the board as well, never over the truck or his face */
	@media (orientation: portrait) { .banner.road .inner { translate: 0 -35vh; } .banner.road .rays { translate: 0 -16vh; } }
	/* the title stays on the board and the money stays off the control bar */
	.banner.road .lettering { width: calc(790 * var(--u)); }
	.banner.road .inner.max { margin-top: 0; }
	/* the max win lands: a white-hot flash off the board, then a gold ring rolling out of it */
	.blast { position: absolute; inset: 0; pointer-events: none; background: radial-gradient(circle at calc(50% - 37vh) 46%, #fff 0, rgba(255, 226, 120, 0.9) 22%, rgba(255, 150, 20, 0) 62%); animation: blast 900ms ease-out both; }
	:global(.dnl[data-layout='portrait']) .blast { background: radial-gradient(circle at 50% 34%, #fff 0, rgba(255, 226, 120, 0.9) 22%, rgba(255, 150, 20, 0) 62%); }
	@keyframes blast { 0% { opacity: 0; } 9% { opacity: 1; } 100% { opacity: 0; } }

	/* slow turning beams of light behind the lettering, as in Vampire Bride */
	.rays {
		position: absolute;
		left: 50%;
		top: 50%;
		width: 150vmax;
		aspect-ratio: 1;
		margin: -75vmax 0 0 -75vmax;
		background: repeating-conic-gradient(rgba(255, 236, 190, 0.2) 0deg 9deg, rgba(255, 236, 190, 0) 9deg 30deg);
		-webkit-mask-image: radial-gradient(circle, #000 0%, rgba(0, 0, 0, 0.5) 18%, transparent 42%);
		mask-image: radial-gradient(circle, #000 0%, rgba(0, 0, 0, 0.5) 18%, transparent 42%);
		mix-blend-mode: screen;
		animation: turn 26s linear infinite;
		pointer-events: none;
	}

	.coins {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.coins i {
		position: absolute;
		left: 50%;
		top: 52%;
		aspect-ratio: 1;
		border-radius: 50%;
		background: radial-gradient(circle at 35% 30%, #fff3b0 0 12%, #ffc21f 40%, #d97a06 78%, #8a4a02 100%);
		box-shadow: inset 0 0 0 calc(3 * var(--u)) rgba(255, 226, 120, 0.9);
		opacity: 0;
		animation: toss cubic-bezier(0.2, 0.7, 0.4, 1) infinite both;
	}

	/* game.winToss: they come down over the whole screen behind the title, turning as they fall */
	.coins.things i { left: calc(50% + var(--x) * 1.02); top: 0; width: auto !important; height: calc(3vh + 4vmin + var(--n) * 0.8vmin); border-radius: 0; background: center / contain no-repeat; box-shadow: none; opacity: 1; animation: shower linear infinite both; }
	@keyframes shower { from { transform: translate3d(-50%, -18vh, 0) rotate(var(--r)); } to { transform: translate3d(-50%, 112vh, 0) rotate(calc(var(--r) + var(--spin))); } }
	/* only the board goes dark: its frame, the scene and she stay in full light */
	.banner.plain { background: none; }
	.banner.plain::before { content: ''; position: absolute; left: var(--board-left); top: var(--board-top); width: var(--board-width); height: var(--board-height); background: rgba(4, 6, 8, 0.7); }
	.banner.plain .inner { position: absolute; left: calc(var(--board-left) + var(--board-width) / 2); top: calc(var(--board-top) + var(--board-height) / 2); translate: -50% -50%; filter: none; width: max-content; margin: 0; }
	/* the max win's own drop (made for the big show) never applies here: on a phone it pushed the sign onto the spin button */
	.banner.plain .inner.max, :global(.dnl[data-layout='portrait']) .banner.plain .inner.max { margin: 0; }
	.banner.plain .lettering, .banner.plain .lettering img { width: calc(var(--board-width) * 1.06); height: auto; }
	.banner.plain .amount { margin-top: calc(var(--board-height) * -0.05); }

	/* the blizzard: flakes blown across from the left, faster and thicker from Epic up; it builds in over the slam */
	.blizzard {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
		animation: build 800ms ease-out both;
	}
	.blizzard i {
		position: absolute;
		left: 0;
		aspect-ratio: 1;
		border-radius: 50%;
		background: radial-gradient(circle, #fff 0 35%, rgba(230, 244, 255, 0.85) 55%, rgba(230, 244, 255, 0) 72%);
		animation: blow linear infinite both;
	}
	.blizzard i.heavy {
		display: none;
	}
	.blizzard.rich i.heavy {
		display: block;
	}
	@keyframes build {
		from { opacity: 0; }
		to { opacity: 1; }
	}
	@keyframes blow {
		from { transform: translate3d(-10vw, 0, 0) rotate(0deg); }
		to { transform: translate3d(110vw, 34vh, 0) rotate(360deg); }
	}
	/* presents (a red box with a gold ribbon) and snowballs in place of the coins */
	.coins.snow i {
		border-radius: 50%;
		background: radial-gradient(circle at 35% 30%, #ffffff, #e9f3fc 50%, #a7c4e0);
		box-shadow: inset calc(-3 * var(--u)) calc(-4 * var(--u)) calc(6 * var(--u)) rgba(70, 110, 160, 0.35);
	}
	.coins.snow i:nth-child(even) {
		border-radius: 12%;
		background:
			linear-gradient(90deg, transparent 42%, #f3c64a 42% 58%, transparent 58%),
			linear-gradient(0deg, transparent 42%, #f3c64a 42% 58%, transparent 58%),
			linear-gradient(160deg, #e8383d, #a8141b);
		box-shadow: inset 0 0 0 calc(2 * var(--u)) rgba(255, 255, 255, 0.25);
	}
	@media (prefers-reduced-motion: reduce) {
		.blizzard,
		.coins {
			display: none;
		}
	}

	@keyframes turn {
		to { transform: rotate(360deg); }
	}
	@keyframes toss {
		0% { opacity: 0; transform: translate3d(0, 0, 0) scale(0.4) rotateY(0deg); }
		12% { opacity: 1; }
		55% { transform: translate3d(calc(var(--x) * 0.7), var(--up), 0) scale(1) rotateY(540deg); }
		100% { opacity: 0; transform: translate3d(var(--x), 40vh, 0) scale(1) rotateY(1080deg); }
	}

	.inner {
		position: relative;
		filter: drop-shadow(0 calc(10 * var(--u)) calc(26 * var(--u)) rgba(0, 0, 0, 0.75));
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.lettering,
	h2 {
		animation: slam 420ms cubic-bezier(0.2, 1.4, 0.4, 1) both;
	}

	.lettering {
		position: relative;
		display: block;
		width: calc(820 * var(--u));
		max-width: 92vw;
	}
	.lettering img {
		display: block;
		width: 100%;
		height: auto;
	}

	/* game.winShow: the title rocks like a sign in the wind and light runs over its letters */
	.show .lettering { animation: slam 480ms cubic-bezier(0.2, 1.5, 0.4, 1) both, rock 2.6s 480ms ease-in-out infinite; }
	.gleam {
		position: absolute;
		inset: 0;
		background: linear-gradient(105deg, transparent 44%, rgba(255, 250, 215, 0.62) 50%, transparent 56%) 130% 0 / 260% 100% no-repeat;
		-webkit-mask: var(--art) center / 100% 100% no-repeat;
		mask: var(--art) center / 100% 100% no-repeat;
		animation: gleam 1.9s 300ms ease-in-out infinite;
	}
	@keyframes gleam { 0% { background-position: 130% 0; } 60%, 100% { background-position: -40% 0; } }
	@keyframes rock { 0%, 100% { transform: rotate(-1.4deg) scale(1); } 50% { transform: rotate(1.4deg) scale(1.035); } }
	.waiting { visibility: hidden; }
	/* the max win: the title across his belt, the amount under it */
	.inner.max { margin-top: 44vh; }
	.max .lettering { width: calc(900 * var(--u)); }
	:global(.dnl[data-layout='portrait']) .inner.max { margin-top: 34vh; }
	.inner.max.under { margin-top: 45vh; }
	.under .lettering { width: calc(720 * var(--u)); }
	:global(.dnl[data-layout='portrait']) .inner.max.under { margin-top: 36vh; }
	.max .amount { animation: throb 700ms ease-in-out infinite alternate; }
	.times { opacity: 0; line-height: 1.1; }
	.times.done { opacity: 1; animation: slam 420ms cubic-bezier(0.2, 1.5, 0.4, 1) both; }
	@keyframes throb { to { transform: scale(1.06); } }

	/* game.washShow: the amount reads from across the room; from the fifth tier on she stands on the left (below, upright) */
	.wash { translate: 0 -3vh; z-index: 1; transition: translate 420ms cubic-bezier(0.2, 1.2, 0.4, 1); }
	@media (orientation: landscape) { .wash.beside { translate: 13vw -3vh; } }
	:global(.dnl[data-layout='portrait']) .wash.beside { translate: 0 -25vh; }

	h2 {
		margin: 0;
		font-size: calc(120 * var(--u));
		line-height: 1.1;
	}

	.amount {
		font-size: calc(104 * var(--u));
		line-height: 1.1;
		font-variant-numeric: tabular-nums;
	}

	.amount.done {
		animation: land 360ms ease;
	}

	.confetti {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.confetti i {
		position: absolute;
		aspect-ratio: 1;
		background: radial-gradient(circle, #fff 0 8%, #ffe9a6 14%, rgba(255, 214, 110, 0) 60%);
		clip-path: polygon(50% 0, 58% 42%, 100% 50%, 58% 58%, 50% 100%, 42% 58%, 0 50%, 42% 42%);
		opacity: 0;
		animation: twinkle ease-in-out infinite both;
	}

	@keyframes twinkle {
		0%,
		100% {
			opacity: 0;
			transform: scale(0.2) rotate(0deg);
		}
		50% {
			opacity: 1;
			transform: scale(1) rotate(45deg);
		}
	}

	@keyframes slam {
		from {
			opacity: 0;
			transform: scale(1.7);
		}
		to {
			opacity: 1;
			transform: none;
		}
	}

	@keyframes land {
		40% {
			transform: scale(1.12);
		}
	}
</style>
