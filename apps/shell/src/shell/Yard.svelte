<script lang="ts">
	// Dice Yard's bonus board (game.yard; the running order is game/yard.svelte.ts): twenty nests over the reels, the sign with the
	// spins left, the wagon wheel. Only pictures that are moved, turned and scaled, so it runs smoothly on a phone.
	import { fileUrl } from '../game/assets';
	import { stateYard, yardClose, HEN_RUN, type YardCell, type YardPrize } from '../game/yard.svelte';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { bookAmountToMoney, formatMoney } from './format';
	import PaintedNumber from './PaintedNumber.svelte';

	const { rect, portrait }: { portrait: boolean; rect: { left: number; top: number; width: number; height: number } } = $props();
	const art = (name: string) => fileUrl(`yard/${name}.webp`);
	const [tiles, egg, golden, coin, wheel, sign, shells, prizes, hens, goldhen, cart] = ['tiles', 'egg', 'golden', 'coins', 'wheel', 'sign', 'shells', 'prizes', 'hens', 'goldhen', 'cart'].map(art);
	const size = $derived(rect.width / 5);
	// bronze, silver or gold by what the coin is worth (DiceDad, Dec 2026); a rolling one flickers through all three. Bumper Crop's coins are smaller, being paid times 64
	const metal = (worth: number) => (worth <= (stateYard.crop ? 20 : 100) ? 0 : worth <= (stateYard.crop ? 200 : 400) ? 1 : 2);
	const METALS = ['#d6813f', '#d3dced', '#ffd21e'];
	const money = (amount: number) => formatMoney(bookAmountToMoney(amount));
	// a long amount is written smaller, so it stays inside its nest
	const fit = (text: string, most: number, wide: number) => `${Math.min(most, wide / (text.length * 0.6)) * size}px`;
	// the wheel's eight fields, clockwise from the top (source/tools/make_art.py FIELDS)
	const FIELDS: YardPrize[] = ['spins', 'eggs', 'spins', 'double', 'eggs', 'spins', 'eggs', 'double'];
	const turn = $derived.by(() => {
		if (!stateYard.wheel) return 0;
		const fields = FIELDS.flatMap((prize, i) => (prize === stateYard.wheel!.prize ? [i] : []));
		return 1800 - (fields[stateYard.wheel.key % fields.length] * 45 + 22.5) + (Math.random() - 0.5) * 24;
	});
	// Hen Stampede: three hens to a row, the first one turns the cells (game/yard.svelte.ts)
	const flock = Array.from({ length: 12 }, (_, i) => ({ row: i % 4, back: Math.floor(i / 4) * 0.27 + (i % 3) * 0.03, size: 1.12 + ((i * 5) % 4) * 0.07, lag: -((i * 71) % 260), hop: 210 + ((i * 17) % 70) }));
	// the golden hen's number stays up until the next spin
	let spun = stateShell.spins;
	$effect(() => {
		if (stateShell.spins === spun) return;
		spun = stateShell.spins;
		stateYard.mult = 0;
		if (stateYard.crop) yardClose();
	});
	const duck = (_: Element) => ({ duration: 200, css: (t: number) => `translate: ${(t - 1) * 60}% 0` });
	const slow = $derived(Math.max(0.5, stateShellDerived.pace()));
	const SHARDS = [[-0.52, -0.5, -200], [0.5, -0.58, 160], [-0.3, -0.75, 90], [0.36, -0.3, -120]];

	// a press (or Skip Bonus) finishes whatever is moving here at once
	let root = $state<HTMLElement>();
	$effect(() => {
		if (!stateShell.hurry && !stateShell.skipping) return;
		for (const each of root?.getAnimations({ subtree: true }) ?? []) if (each.effect?.getComputedTiming().iterations !== Infinity) each.finish();
	});
</script>

<!-- A paid nest keeps its sum on show: the number of the nest and, under it, what its coin was worth. What it paid never stands there: "x64" over
     "$32.00" read as 32 times 64 (DiceDad, 29 Dec 2026). That jumps out of the nest as an amount of its own, on its way to the total. -->
{#snippet paid(nest: YardCell)}
	<i class="rim" style:border-color={METALS[metal(nest.worth)]}></i>
	<span class="value"><PaintedNumber text={money(nest.worth)} height={fit(money(nest.worth), 0.33, 0.98)} /></span>
{/snippet}

{#if stateYard.on || stateYard.run || stateYard.mult || stateYard.peek}
	<div class="yard" bind:this={root} style:left="{rect.left}px" style:top="{rect.top}px" style:width="{rect.width}px" style:height="{rect.height}px" style:--s="{size}px" style:--slow={slow} style:--p={stateShellDerived.pace()} aria-hidden="true">
		{#if stateYard.run}
			{#key stateYard.run.key}
				{#if stateYard.run.gold}
					<div class="hen big" style:--ms="{stateYard.run.ms}ms" style:--from={-HEN_RUN.from * 5 - 1} style:--to={HEN_RUN.to * 5} style:--d="0ms" style:--w="calc(var(--s) * 2.7)" style:top="26%"><i style:animation-duration="250ms"><b style:background-image="url({goldhen})"></b></i></div>
				{:else}
					{#each flock as hen}
						<div class="hen" style:--ms="{stateYard.run.ms * 0.8}ms" style:--from={-HEN_RUN.from * 5 - 0.6 - hen.back * 5} style:--to={HEN_RUN.to * 5 - 0.6 - hen.back * 5} style:--d="{stateYard.run.ms * HEN_RUN.lag[hen.row]}ms" style:--w="calc(var(--s) * {hen.size})" style:top="{hen.row * 25 - 3}%"><i style:animation-duration="{hen.hop}ms" style:animation-delay="{hen.lag}ms"><b style:background-image="url({hens})" style:animation-delay="{hen.lag}ms"></b></i></div>
					{/each}
				{/if}
			{/key}
		{/if}
		{#if stateYard.peek}<div class="peek" out:duck><b style:background-image="url({goldhen})"></b></div>{/if}
		{#if stateYard.mult}{#key stateYard.slam}<span class="times" class:portrait><PaintedNumber text="x{stateYard.mult}" height="{size * 1.5}px" /></span>{/key}{/if}
		{#if stateYard.on}
		<div class="bed" class:sown={stateYard.cart > 0} style:--ms="{stateYard.cart}ms">
			{#each stateYard.cells as nest (`${nest.reel}:${nest.row}`)}
				{@const level = nest.mult ? Math.log2(nest.mult) : 0}
				<div class="nest" style:left="{nest.reel * 20}%" style:top="{nest.row * 25}%" class:paid={nest.coin === 3}>
					{#key nest.hits}<i class="tile" class:pop={nest.hits > 0} style:background-image="url({tiles})" style:background-position="{(level / 7) * 100}% {nest.coin === 3 ? 100 : 0}%"></i>{/key}
				</div>
			{/each}
			{#each stateYard.cells as nest (`${nest.reel}:${nest.row}`)}
				<div class="nest top" style:left="{nest.reel * 20}%" style:top="{nest.row * 25}%">
					{#if nest.egg === 1}<img class="egg" class:dropped={nest.golden} src={nest.golden ? golden : egg} alt="" />{/if}
					{#if nest.egg === 2}{#each SHARDS as [x, y, r], i}<i class="shard" style:background-image="url({shells})" style:background-position="{i * 33.333}% {nest.golden ? 100 : 0}%" style:--x="{x * size}px" style:--y="{y * size}px" style:--r="{r}deg"></i>{/each}{/if}
					{#if nest.coin === 1 || nest.coin === 2}
						<i class="coin" class:rolling={nest.coin === 1} style:background-image="url({coin})" style:background-position="{metal(nest.worth) * 50}% 0" style:--d="{((nest.reel * 7 + nest.row * 3) % 6) * -230}ms"></i>
					{/if}
					{#if nest.coin === 2}<span class="worth"><PaintedNumber text={money(nest.worth)} height={fit(money(nest.worth), 0.3, 0.86)} /></span>{/if}
					{#if nest.coin === 3}{@render paid(nest)}{/if}
				</div>
			{/each}
			{#if stateYard.reel}
				{@const turning = stateYard.reel}
				<i class="lane" class:slow={turning.slow} style:left="{turning.index * 20}%"></i>
				{#key turning.key}
					<div class="turn" class:slow={turning.slow} style:left="{turning.index * 20}%" style:height="{turning.items.length * 25}%" style:--ms="{turning.ms}ms">
						{#each turning.items as there}<span style:height="{100 / turning.items.length}%">{#if there}<img class="egg" src={egg} alt="" />{/if}</span>{/each}
					</div>
				{/key}
			{/if}
		</div>

		{#if stateYard.cart}<div class="cart" style:--ms="{stateYard.cart}ms"><img src={cart} alt="" /></div>{/if}
		<!-- (over all the nests, so no neighbour covers one) -->
		{#each stateYard.cells as nest (`${nest.reel}:${nest.row}`)}
			{#if nest.coin === 3 && nest.pop}{@const text = `+${money(nest.win)}`}<span class="pays" class:big={stateYard.focus?.reel === nest.reel && stateYard.focus?.row === nest.row} style:left="{nest.reel * 20 + 10}%" style:top="{nest.row * 25 + 12.5}%"><PaintedNumber {text} height={fit(text, 0.4, 1.68)} /></span>{/if}
		{/each}

		<div class="sign" class:portrait>
			<img src={sign} alt="" />
			<div class="words">
				{#if stateYard.paying}<b>TOTAL</b><PaintedNumber text={money(stateYard.total)} height={fit(money(stateYard.total), portrait ? 0.5 : 0.28, portrait ? 2 : 1.25)} />
				{:else}<b>SPINS LEFT</b>{#key stateYard.left}<span class="left"><PaintedNumber text={String(stateYard.left)} height="{size * (portrait ? 0.54 : 0.29)}px" /></span>{/key}{/if}
			</div>
			{#if stateYard.extra}{#key stateYard.extraKey}<span class="extra"><PaintedNumber text="+{stateYard.extra}" height="{size * 0.62}px" /></span>{/key}{/if}
		</div>

		{#if stateYard.coming}
			{@const { at, ms } = stateYard.coming}
			<i class="rumble"></i>
			<div class="small" style:transform="translateX({(at ? at - 0.5 : -0.75) * size}px)" style:transition-duration="{ms}ms"><div class="bump"><img src={wheel} alt="" style:transform="rotate({at * 155}deg)" style:transition-duration="{ms}ms" /></div></div>
		{/if}
		{#if stateYard.last}
			<i class="thump"></i>
			{#key stateYard.last.need}<span class="call">{stateYard.last.need === 3 ? 'LAST SPIN!' : stateYard.last.need ? `${stateYard.last.need} MORE!` : 'YES!'}</span>{/key}
		{/if}
		{#if stateYard.focus}
			{@const nest = stateYard.cells[stateYard.focus.reel * 4 + stateYard.focus.row]}
			<div class="shade light"></div>
			<div class="nest star" style:left="{nest.reel * 20}%" style:top="{nest.row * 25}%">
				<i class="tile" style:background-image="url({tiles})" style:background-position="{(Math.log2(nest.mult || 1) / 7) * 100}% {nest.coin === 3 ? 100 : 0}%"></i>
				{#if nest.coin < 3}<i class="coin" class:rolling={nest.coin === 1} style:background-image="url({coin})" style:background-position="{metal(nest.worth) * 50}% 0"></i>{/if}
				{#if nest.coin === 2}<span class="worth"><PaintedNumber text={money(nest.worth)} height={fit(money(nest.worth), 0.3, 0.86)} /></span>{/if}
				{#if nest.coin === 3}{@render paid(nest)}{/if}
				<i class="thump"></i>
			</div>
		{/if}

		{#if stateYard.wheel}
			<div class="shade"></div>
			<div class="wheelbox" class:shown={stateYard.wheel.shown} class:rolled={stateYard.wheel.rolled}>
				<img class="wheel" src={wheel} alt="" style:--turn="{turn}deg" />
				<svg class="peg" viewBox="0 0 40 44"><path d="M4 4 H36 L20 40 Z" /></svg>
			</div>
			{#if stateYard.wheel.shown}<i class="prize" style:background-image="url({prizes})" style:background-position="0 {['spins', 'eggs', 'double'].indexOf(stateYard.wheel.prize) * 50}%"></i>{/if}
		{/if}
		{/if}
	</div>
{/if}

<style>
	.yard { position: absolute; pointer-events: none; }
	.bed { position: absolute; inset: 0; overflow: hidden; background: #2a1312; border-radius: calc(var(--s) * 0.06); }
	/* Bumper Crop: the board comes out from behind the barrow (both cross in the same time) */
	.bed.sown { animation: sow var(--ms) linear both; }
	@keyframes sow { from { clip-path: inset(0 100% 0 0); } 14% { clip-path: inset(0 100% 0 0); } 86% { clip-path: inset(0 0 0 0); } to { clip-path: inset(0 0 0 0); } }
	.cart { position: absolute; left: 0; bottom: calc(var(--s) * -0.1); width: calc(var(--s) * 4.1); animation: cart var(--ms) linear both; will-change: transform; }
	.cart img { width: 100%; animation: hop 130ms ease-in-out infinite alternate; }
	@keyframes cart { from { transform: translateX(calc(var(--s) * -3.1)); } to { transform: translateX(calc(var(--s) * 5.9)); } }
	.nest { position: absolute; width: 20%; height: 25%; }
	i, img { display: block; }
	.tile { position: absolute; inset: 1.5%; background-size: 800% 200%; }
	.pop { animation: pop calc(520ms * var(--p)) cubic-bezier(0.3, 1.7, 0.5, 1) both; }
	@keyframes pop { 0% { transform: scale(0.55); } 100% { transform: scale(1); } }
	/* one reel of eggs at a time: straight through, or slower and slower until its eggs sit in their nests */
	.lane { position: absolute; top: 0; bottom: 0; width: 20%; background: rgba(26, 8, 8, 0.45); }
	.lane.slow { box-sizing: border-box; border: calc(var(--s) * 0.045) solid #ffce18; border-radius: calc(var(--s) * 0.1); background: rgba(255, 190, 40, 0.16); animation: lane 300ms 400ms ease-in-out infinite alternate both; }
	@keyframes lane { from { opacity: 0.45; } to { opacity: 1; } }
	.turn { position: absolute; top: 0; width: 20%; will-change: transform; animation: through var(--ms) linear both; }
	.turn span { display: block; position: relative; }
	@keyframes through { from { transform: translateY(-100%); } to { transform: translateY(0); } }
	.turn.slow { animation-name: creep; }
	/* (fast, then braking, then the last nest's height at a crawl) */
	@keyframes creep { 0% { transform: translateY(-100%); } 35% { transform: translateY(-30%); animation-timing-function: cubic-bezier(0.3, 0.7, 0.6, 0.86); } 60% { transform: translateY(-9%); animation-timing-function: cubic-bezier(0.4, 0.5, 0.6, 1); } 93% { transform: translateY(0.5%); animation-timing-function: ease-in-out; } 100% { transform: translateY(0); } }
	.egg { position: absolute; left: 14%; top: 12%; width: 72%; height: 76%; object-fit: contain; transform-origin: 50% 100%; }
	.egg.dropped { animation: drop calc(360ms * var(--p)) both; }
	@keyframes drop { 0% { transform: translateY(-330%); animation-timing-function: cubic-bezier(0.5, 0, 0.9, 0.6); } 62% { transform: translateY(0) scale(1.18, 0.78); } 80% { transform: translateY(-9%) scale(0.95, 1.06); } 100% { transform: none; } }
	.shard { position: absolute; left: 30%; top: 30%; width: 40%; aspect-ratio: 1; background-size: 400% 200%; animation: fly calc(620ms * var(--p)) cubic-bezier(0.2, 0.6, 0.5, 1) both; }
	@keyframes fly { 0% { transform: none; opacity: 1; } 55% { transform: translate(var(--x), var(--y)) rotate(calc(var(--r) * 0.6)); opacity: 1; } 100% { transform: translate(calc(var(--x) * 1.35), calc(var(--s) * 0.35)) rotate(var(--r)); opacity: 0; } }
	.coin { position: absolute; left: 9%; top: 9%; width: 82%; height: 82%; background-size: 300% 100%; }
	.coin.rolling { animation: coinin calc(420ms * var(--p)) both, spin 460ms var(--d, 0ms) linear infinite, metals 690ms calc(var(--d, 0ms) - 115ms) step-end infinite; }
	/* (the colour changes while the coin is edge-on) */
	@keyframes metals { 0% { background-position: 0 0; } 33.333% { background-position: 50% 0; } 66.667% { background-position: 100% 0; } }
	.coin:not(.rolling) { animation: stop calc(300ms * var(--p)) cubic-bezier(0.3, 1.8, 0.5, 1) both; }
	@keyframes coinin { from { translate: 0 -300%; } to { translate: 0 0; } }
	@keyframes spin { 0%, 100% { transform: scaleX(1); } 25% { transform: scaleX(0.12); } 50% { transform: scaleX(-1); } 75% { transform: scaleX(-0.12); } }
	@keyframes stop { from { transform: scale(1.25); } to { transform: none; } }
	/* what kind of coin it was stays on its nest */
	.rim { position: absolute; inset: 5%; box-sizing: border-box; border: calc(var(--s) * 0.05) solid; border-radius: calc(var(--s) * 0.09); }
	.worth { position: absolute; left: -10%; right: -10%; top: 50%; transform: translateY(-50%); display: grid; place-items: center; }
	.worth { left: 6%; right: 6%; top: 81%; height: 32%; background: #2a1005; border: calc(var(--s) * 0.025) solid #120a08; border-radius: calc(var(--s) * 0.1); }
	.value { position: absolute; left: 3%; right: 3%; top: 70%; transform: translateY(-50%); display: flex; align-items: center; justify-content: center; gap: calc(var(--s) * 0.02); }
	.pays { position: absolute; z-index: 3; translate: -50% -50%; padding: calc(var(--s) * 0.05) calc(var(--s) * 0.08); background: #2a1005; border: calc(var(--s) * 0.035) solid #ffce18; outline: calc(var(--s) * 0.02) solid #120a08; border-radius: calc(var(--s) * 0.14); white-space: nowrap; animation: pays 1050ms both; }
	.pays.big { animation-duration: 1500ms; }
	@keyframes pays { 0% { transform: scale(0.3); opacity: 0; } 14% { transform: scale(1.25); opacity: 1; } 24%, 66% { transform: scale(1); opacity: 1; } 100% { transform: translateY(calc(var(--s) * -0.4)) scale(0.6); opacity: 0; } }
	.sign { position: absolute; left: 50%; top: calc(var(--s) * -0.71); width: calc(var(--s) * 1.5); height: calc(var(--s) * 0.74); margin-left: calc(var(--s) * -0.75); transform-origin: 50% -30%; animation: sway 3.4s ease-in-out infinite alternate; }
	/* upright, the logo stands over the board: the sign hangs under it, on the side away from him */
	.sign.portrait { left: 2%; top: calc(100% + var(--s) * 0.2); width: calc(var(--s) * 2.5); height: calc(var(--s) * 1.35); margin-left: 0; }
	.sign.portrait .words b { font-size: calc(var(--s) * 0.24); }
	.sign > img { position: absolute; inset: 0; width: 100%; height: 100%; }
	@keyframes sway { from { transform: rotate(-1.4deg); } to { transform: rotate(1.4deg); } }
	.words { position: absolute; inset: 40% 4% 5%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
	.words b { font: 400 calc(var(--s) * 0.135) / 1 'Titan One', sans-serif; letter-spacing: 0.04em; color: #fff2e0; -webkit-text-stroke: calc(var(--s) * 0.045) #2a1005; paint-order: stroke fill; }
	.left { display: block; animation: pop calc(320ms * var(--p)) cubic-bezier(0.3, 1.7, 0.5, 1) both; }
	.extra { position: absolute; left: 100%; top: 26%; animation: extra 1500ms both; }
	@keyframes extra { 0% { transform: scale(0.2); opacity: 0; } 16% { transform: scale(1.2); opacity: 1; } 26%, 70% { transform: none; opacity: 1; } 100% { transform: translate(-60%, -10%) scale(0.3); opacity: 0; } }
	.shade { position: absolute; inset: 0; background: #1a0808; opacity: 0.72; border-radius: calc(var(--s) * 0.06); }
	.wheelbox { position: absolute; left: 50%; top: 50%; width: calc(var(--s) * 3.7); height: calc(var(--s) * 3.7); margin: calc(var(--s) * -1.85) 0 0 calc(var(--s) * -1.85); animation: wheelin 420ms cubic-bezier(0.3, 1.5, 0.5, 1) both; }
	/* the small wheel on the rail: it waits at the left, goes along with the reels, and jumps up big from the right end */
	.small { position: absolute; z-index: 2; left: calc(var(--s) * -0.45); top: calc(100% - var(--s) * 0.42); width: calc(var(--s) * 0.9); height: calc(var(--s) * 0.9); transition: transform 0ms linear; animation: rollin 420ms ease-out both; }
	.small img { display: block; width: 100%; height: 100%; transition: transform 0ms linear; filter: drop-shadow(0 0 calc(var(--s) * 0.09) #ffce18); }
	.bump { animation: bump 170ms ease-in-out infinite alternate; }
	@keyframes rollin { from { translate: -160% 0; } }
	@keyframes bump { to { translate: 0 -5%; } }
	.rumble { position: absolute; inset: 0; box-sizing: border-box; border: calc(var(--s) * 0.06) solid #ffce18; border-radius: calc(var(--s) * 0.1); animation: lane 260ms ease-in-out infinite alternate; }
	.wheelbox.rolled { animation: wheelup 620ms cubic-bezier(0.3, 1.25, 0.5, 1) both; }
	@keyframes wheelup { 0% { transform: translate(calc(var(--s) * 2), calc(var(--s) * 2.03)) scale(0.243) rotate(-120deg); } 30% { transform: translate(calc(var(--s) * 1.7), calc(var(--s) * 0.4)) scale(0.4) rotate(-60deg); } 100% { transform: none; } }
	@keyframes wheelin { from { transform: translateX(-220%) rotate(-200deg); } to { transform: none; } }
	.wheel { width: 100%; height: 100%; animation: wheel calc(2750ms * var(--slow)) calc(420ms * var(--slow)) cubic-bezier(0.2, 0.55, 0.12, 1) both; }
	@keyframes wheel { from { transform: rotate(0); } to { transform: rotate(var(--turn)); } }
	.peg { position: absolute; left: 44%; top: -4%; width: 12%; fill: #ffce18; stroke: #120a08; stroke-width: 5; stroke-linejoin: round; }
	.prize { position: absolute; left: 50%; top: 50%; width: calc(var(--s) * 4.2); height: calc(var(--s) * 1.47); margin: calc(var(--s) * -0.735) 0 0 calc(var(--s) * -2.1); background-size: 100% 300%; animation: prize 420ms cubic-bezier(0.3, 1.8, 0.5, 1) both; }
	@keyframes prize { from { transform: scale(0.2) rotate(-14deg); } to { transform: rotate(-3deg); } }
	/* the build-ups: the last spin, the last coin, the golden hen looking in */
	.thump { position: absolute; inset: 0; box-sizing: border-box; border: calc(var(--s) * 0.07) solid #ffce18; outline: calc(var(--s) * 0.025) solid #120a08; border-radius: calc(var(--s) * 0.12); animation: thump 280ms cubic-bezier(0.3, 0, 0.4, 1) infinite alternate; }
	@keyframes thump { from { transform: scale(0.985); } to { transform: scale(1.02); } }
	.call { position: absolute; left: 50%; top: 50%; translate: -50% -50%; white-space: nowrap; font: 400 calc(var(--s) * 0.78) / 1 'Titan One', sans-serif; color: #ffce18; -webkit-text-stroke: calc(var(--s) * 0.17) #120a08; paint-order: stroke fill; animation: call 900ms both; }
	@keyframes call { 0% { transform: scale(2.2) rotate(-8deg); opacity: 0; } 18% { transform: scale(0.92) rotate(-3deg); opacity: 1; } 28%, 72% { transform: rotate(-3deg); opacity: 1; } 100% { transform: rotate(-3deg) scale(0.7); opacity: 0; } }
	.shade.light { opacity: 0.62; }
	.star { animation: star 1700ms cubic-bezier(0.3, 0, 0.3, 1) both; }
	@keyframes star { from { transform: none; } to { transform: scale(1.45); } }
	.peek { position: absolute; left: calc(var(--s) * -1.75); top: 24%; width: calc(var(--s) * 2.7); height: calc(var(--s) * 2.7); animation: peek 1250ms both; }
	.peek b { position: absolute; inset: 0; background-size: 400% 100%; background-position: 66.667% 0; animation: thump 170ms infinite alternate; }
	@keyframes peek { 0% { transform: translateX(-60%); } 22% { transform: translateX(4%); } 32%, 46% { transform: none; } 56%, 66% { transform: translateX(-30%); } 78%, 100% { transform: translateX(6%); } }
	/* Hen Stampede */
	.hen { position: absolute; left: 0; width: var(--w); height: var(--w); animation: dash var(--ms) var(--d) linear both; will-change: transform; }
	@keyframes dash { from { transform: translateX(calc(var(--from) * var(--s))); } to { transform: translateX(calc(var(--to) * var(--s))); } }
	.hen i { position: absolute; inset: 0; animation: hop ease-in-out infinite alternate; }
	.hen b { position: absolute; inset: 0; background-size: 400% 100%; animation: legs 240ms steps(1) infinite; }
	@keyframes hop { from { transform: translateY(6%) rotate(3deg); } to { transform: translateY(-9%) rotate(-5deg); } }
	@keyframes legs { 0% { background-position: 0 0; } 25% { background-position: 33.333% 0; } 50% { background-position: 66.667% 0; } 75% { background-position: 100% 0; } }
	/* it slams into the middle, then hangs on the frame's top beam while the win is shown */
	.times { position: absolute; left: 50%; top: 50%; display: grid; place-items: center; translate: -50% -50%; animation: times 1150ms both; }
	@keyframes times { 0% { transform: scale(3) rotate(-14deg); opacity: 0; } 22% { transform: scale(0.85) rotate(4deg); opacity: 1; } 34% { transform: scale(1.12); } 44%, 72% { transform: none; } 100% { transform: translateY(calc(var(--s) * -2.35)) scale(0.46); } }
	@media (prefers-reduced-motion: reduce) { .sign { animation: none; } }
</style>
