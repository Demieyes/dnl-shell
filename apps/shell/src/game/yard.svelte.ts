// Dice Yard's bonus (game.yard): hold and win with eggs. Each spin turns one reel of eggs after another; every egg that lands doubles the number on its
// nest (x2 up to x128). A wagon wheel may turn up with more spins, five golden eggs, or a doubling of every marked nest. When the spins
// are gone a coin rolls on every marked nest and is paid times its number, smallest first. What the maths sends: yardStart, yardSpin,
// yardWheel, yardCoins (maths/dice-yard/README.md). Drawn by shell/Yard.svelte; this file holds the state and the running order.
import { waitForTimeout } from 'utils-shared/wait';
import { recordBookEvent } from 'utils-book';
import { stateGame } from './stateGame.svelte';
import { game } from './gameConfig';

import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
import { audio } from '../shell/audio';
import { bookAmountToMultiple } from '../shell/format';
import type { BookEvent, BookEventOfType } from './typesBookEvent';

export type YardCell = {
	reel: number;
	/** counted from 0, without the padding row the maths counts */
	row: number;
	mult: number;
	/** 1 an egg has landed, 2 it has cracked */
	egg: 0 | 1 | 2;
	golden: boolean;
	/** goes up each time the number changes, so its pop plays again */
	hits: number;
	/** 0 no coin, 1 rolling, 2 showing its worth, 3 multiplied and paid */
	coin: 0 | 1 | 2 | 3;
	worth: number;
	win: number;
	/** what it pays jumps out of it (not for nests settled all at once) */
	pop: boolean;
};
export type YardPrize = 'spins' | 'eggs' | 'double';

/** the hens' run across the board, in board widths: where they start, where they end, and how late each row sets off (shares of the run) */
export const HEN_RUN = { from: 0.35, to: 1.55, lag: [0.04, 0.16, 0, 0.11] };
/** this many eggs in one spin give another spin */
const EGGS_FOR_MORE = 3;
const REELS = 5;
const ROWS = 4;
const nests = (): YardCell[] => Array.from({ length: REELS * ROWS }, (_, i) => ({ reel: Math.floor(i / ROWS), row: i % ROWS, mult: 0, egg: 0, golden: false, hits: 0, coin: 0, worth: 0, win: 0, pop: false }));

export const stateYard = $state({
	on: false,
	cells: nests(),
	/** the reel that is turning (one at a time), what is on it from the top down (its last four come to rest on the nests), and whether it slows down because an egg of
	 *  it stays (Dylan, 1 Jan 2027: "eggs being spinning in a single reel at a time and actually slow tease the eggs dropping in if they are actually going to land") */
	reel: null as null | { index: number; key: number; ms: number; slow: boolean; items: boolean[] },
	left: 0,
	/** the "+1 spin" flash on the sign */
	extra: 0,
	extraKey: 0,
	/** this spin brings the wagon wheel: a small one rolls along the board's lower rail as the reels turn, and becomes the big one. Only ever shown when it really comes
	 *  (Dylan, 1 Jan 2027: "there should be a indication so players can get excited"). `at`: how far it is, in reels; `ms`: how long it takes to get there */
	coming: null as null | { at: number; ms: number },
	wheel: null as null | { prize: YardPrize; key: number; shown: boolean; /** it rolled in along the rail */ rolled: boolean },
	/** Hen Stampede, over the reels in the main game: the flock on its run, then the golden hen; and what she multiplies the win by */
	run: null as null | { key: number; gold: boolean; ms: number },
	mult: 0,
	slam: 0,
	/** the build-ups: the last spin (and how many eggs short of another one it is), the nest whose coin is still rolling when all others are paid, the golden hen looking in */
	last: null as null | { need: number },
	focus: null as null | { reel: number; row: number },
	peek: false,
	/** the coins are rolling: the sign shows the total */
	paying: false,
	total: 0,
	/** Bumper Crop: the full board over the main game's reels, and the barrow that brings it (how long it takes to cross, 0 when it has gone) */
	crop: false,
	cart: 0,
});

const cell = (at: { reel: number; row: number }) => stateYard.cells[at.reel * ROWS + at.row - 1];
/** a wait that a press or Skip Bonus cuts short */
const beat = async (ms: number) => {
	// (by the clock, not by counting steps: on a slow phone each step takes longer than it asks for)
	const until = performance.now() + ms;
	while (performance.now() < until && !stateShell.hurry && !stateShell.skipping) await waitForTimeout(16);
};
const setLeft = (left: number) => {
	stateYard.left = left;
	if (stateShell.freeSpins) stateShell.freeSpins.total = Math.max(stateShell.freeSpins.total, stateShell.freeSpins.current + left);
};
const mark = (at: { reel: number; row: number; mult: number }) => {
	const nest = cell(at);
	if (nest.mult === at.mult) return;
	nest.mult = at.mult;
	nest.hits += 1;
};

/** He leans in while a wheel turns. (Asked again until he is free: a clip still playing would leave him standing there through all of it.) */
export const sweat = () => {
	const lean = () => stateShell.characterClip !== 'tease' && stateShellDerived.react('tease');
	lean();
	if (stateShell.characterClip !== 'tease') stateShell.clipRush = performance.now() + 500;
	const leaning = setInterval(lean, 250);
	return () => clearInterval(leaning);
};

/** The board of nests, with the eggs that started the bonus already on it (called as the scene changes). */
export const yardOpen = (start: BookEventOfType<'yardStart'>) => {
	Object.assign(stateYard, { on: true, cells: nests(), reel: null, coming: null, extra: 0, wheel: null, paying: false, total: 0, last: null, focus: null, crop: false, cart: 0 });
	for (const tile of start.tiles) mark(tile);
	stateYard.left = start.spins;
};
export const yardClose = () => {
	Object.assign(stateYard, { on: false, reel: null, coming: null, crop: false, cart: 0, focus: null });
};
/** Bumper Crop's board at once: every nest on the same number (a skipped or picked-up round). */
export const yardFill = (mult: number) => {
	Object.assign(stateYard, { on: true, crop: true, cart: 0, cells: nests(), reel: null, coming: null, extra: 0, wheel: null, paying: true, total: 0, last: null, focus: null, mult: 0 });
	for (const nest of stateYard.cells) nest.mult = mult;
};

/** The five reels turn one after the other. One with nothing for the nests runs through quickly; one with an egg that stays slows down, in every turbo, until the
 *  egg creeps into its nest. */
const turnReels = async (eggs: { reel: number; row: number; mult: number }[], last: boolean) => {
	for (let index = 0; index < REELS; index += 1) {
		if (stateShell.skipping) break;
		const landing = eggs.filter((egg) => egg.reel === index);
		const slow = landing.length > 0;
		const pace = stateShellDerived.pace();
		const ms = slow ? (last ? 2100 : 1500) * (stateShell.hurry ? pace : Math.max(0.75, pace)) : (last || stateYard.coming ? 620 : 430) * pace;
		const rest = Array.from({ length: ROWS }, (_, row) => landing.some((egg) => egg.row - 1 === row));
		stateYard.reel = { index, key: (stateYard.reel?.key ?? 0) + 1, ms, slow, items: [...rest, ...Array.from({ length: slow ? 10 : 5 }, (_, i) => i === 1 || Math.random() < 0.62)] };
		if (stateYard.coming) stateYard.coming = { at: index + 1, ms: slow ? ms + 150 * pace : ms * 0.72 };
		audio.fx('roll', 1 + 0.05 * index);
		await beat(slow ? ms : ms * 0.72);
		for (const egg of landing) {
			Object.assign(cell(egg), { egg: 1, golden: false });
			if (stateYard.last) stateYard.last.need = Math.max(0, stateYard.last.need - 1);
		}
		if (slow) {
			audio.fx('eggland');
			await beat(150 * pace);
		}
	}
	stateYard.reel = null;
};
/** Eggs on their nests crack, and each doubles its nest. `golden`: the wheel's five drop in first. */
const hatch = async (eggs: { reel: number; row: number; mult: number }[], golden: boolean) => {
	const pace = stateShellDerived.pace();
	for (const egg of golden ? eggs : []) {
		Object.assign(cell(egg), { egg: 1, golden });
		audio.fx('eggland');
		await beat(110 * pace);
	}
	await beat((golden ? 330 : 120) * pace);
	for (const egg of eggs) {
		cell(egg).egg = 2;
		mark(egg);
		audio.fx('crack');
		await beat(130 * pace);
	}
	const best = Math.max(0, ...eggs.map((egg) => egg.mult));
	stateShellDerived.cheer(Math.min(1, 0.1 * eggs.length + (best >= 64 ? 0.8 : best >= 16 ? 0.5 : best >= 8 ? 0.3 : 0)));
	if (eggs.length) stateShellDerived.react(eggs.length >= 4 || best >= 64 ? 'win' : 'smallwin');
	await beat(620 * pace);
	for (const egg of eggs) cell(egg).egg = 0;
};

export const yardHandlers = {
	yardStart: async (event: BookEventOfType<'yardStart'>) => {
		if (!stateYard.on) yardOpen(event);
		if (stateShell.skipping) return;
		stateShell.hurry = false;
		await beat(700);
	},
	yardSpin: async (event: BookEventOfType<'yardSpin'>, { bookEvents }: { bookEvents: BookEvent[] }) => {
		// the RGS is told which spin the player has reached, so a reload carries on from it
		recordBookEvent({ bookEvent: event });
		if (stateShell.freeSpins) stateShell.freeSpins.current += 1;
		if (stateShell.skipping) {
			event.eggs.forEach(mark);
			setLeft(event.spinsLeft);
			return;
		}
		// a press hurries only the spin it was made in
		stateShell.hurry = false;
		setLeft(event.spinsLeft - event.addedSpins);
		// the last spin: everything holds its breath, the nests roll longer and the eggs come one by one (3 of them give another spin)
		const last = event.spinsLeft - event.addedSpins === 0;
		const wheel = bookEvents[bookEvents.findIndex((each) => each.index === event.index) + 1]?.type === 'yardWheel';
		let calm = () => {};
		if (wheel) {
			stateYard.coming = { at: 0, ms: 0 };
			audio.fx('barrow');
		}
		if (last || wheel) {
			if (last) stateYard.last = { need: EGGS_FOR_MORE };
			const [hush, settle] = [audio.fxLoop('tease'), sweat()];
			calm = () => (hush?.(), settle(), stateShellDerived.endTeaseClip());
			await beat((last ? 750 : 420) * stateShellDerived.pace());
		}
		await turnReels(event.eggs, last);
		if (event.eggs.length) await hatch(event.eggs, false);
		calm();
		stateYard.last = null;
		if (event.addedSpins) {
			stateYard.extra = event.addedSpins;
			stateYard.extraKey += 1;
			setLeft(event.spinsLeft);
			audio.fx('extra');
			await beat(700 * stateShellDerived.pace());
		}
		await beat(140 * stateShellDerived.pace());
	},
	yardWheel: async (event: BookEventOfType<'yardWheel'>) => {
		recordBookEvent({ bookEvent: event });
		const rolled = Boolean(stateYard.coming);
		stateYard.coming = null;
		if (stateShell.skipping) {
			event.tiles.forEach(mark);
			setLeft(event.spinsLeft);
			return;
		}
		stateShell.hurry = false;
		stateYard.wheel = { prize: event.prize, key: (stateYard.wheel?.key ?? 0) + 1, shown: false, rolled };
		const settle = sweat();
		audio.fx('wheel');
		await beat(3300 * Math.max(0.5, stateShellDerived.pace()));
		settle();
		stateShellDerived.endTeaseClip();
		if (stateYard.wheel) stateYard.wheel.shown = true;
		audio.fx('extra');
		stateShellDerived.cheer(0.7);
		stateShellDerived.react('win');
		// the prize is always read, even when the wheel was hurried
		stateShell.hurry = false;
		await beat(1250);
		stateYard.wheel = null;
		await beat(260);
		if (event.prize === 'spins') {
			stateYard.extra = event.spinsLeft - stateYard.left;
			stateYard.extraKey += 1;
			await beat(500);
		} else if (event.prize === 'eggs') await hatch(event.tiles, true);
		else {
			event.tiles.forEach(mark);
			audio.fx('crack');
			await beat(850 * stateShellDerived.pace());
		}
		setLeft(event.spinsLeft);
	},
	yardHens: async (event: BookEventOfType<'yardHens'>) => {
		const turn = (at: { reel: number; row: number }) => {
			const symbol = stateGame.board[at.reel]?.reelState.symbols[at.row];
			if (!symbol || symbol.rawSymbol.name === 'W') return;
			symbol.rawSymbol = { name: 'W', wild: true };
			symbol.symbolState = 'land';
		};
		if (stateShell.skipping) return event.wilds.forEach(turn);
		stateShell.hurry = false;
		const pace = Math.max(0.55, stateShellDerived.pace());
		await beat(260 * pace);
		stateShell.hurry = false;
		const ms = 1700 * pace;
		stateYard.run = { key: (stateYard.run?.key ?? 0) + 1, gold: false, ms };
		const runs = stateYard.run.key;
		audio.play('sfx.transition');
		stateShellDerived.react('smallwin');
		// each cell turns as the first hen of its row runs over it (HEN_RUN: shell/Yard.svelte moves them by the same numbers)
		const due = event.wilds.map((at) => ({ at, when: ms * (HEN_RUN.lag[(at.row - 1) % 4] + (1 - 0.2) * ((HEN_RUN.from + (at.reel + 0.5) / REELS) / (HEN_RUN.from + HEN_RUN.to))) })).sort((a, b) => a.when - b.when);
		const began = performance.now();
		for (const { at, when } of due) {
			await beat(began + when - performance.now());
			turn(at);
			audio.fx('crack');
			stateShellDerived.cheer(0.1);
		}
		await beat(began + ms * 0.86 - performance.now());
		// she looks in from the side every time, and only sometimes comes
		stateShell.hurry = false;
		stateYard.run = null;
		stateYard.peek = true;
		const [hush, settle] = [audio.fxLoop('tease'), sweat()];
		await beat(1250 * pace);
		hush?.();
		settle();
		stateShellDerived.endTeaseClip();
		stateYard.peek = false;
		if (event.mult > 1) {
			// the golden hen is always seen
			stateShell.hurry = false;
			stateYard.run = { key: runs + 1, gold: true, ms: 1300 * pace };
			audio.fx('wheel', 1.5);
			await beat(620 * pace);
			stateYard.mult = event.mult;
			stateYard.slam += 1;
			audio.play('sfx.bonustrigger');
			stateShellDerived.cheer(0.5 + event.mult / 20);
			stateShellDerived.react('win');
			stateShell.hurry = false;
			await beat(1150);
		}
		stateYard.run = null;
		stateShell.hurry = false;
	},
	// Bumper Crop: the barrow tears across the reels and leaves a yard full of nests, whose numbers race up together to x64
	yardFull: async (event: BookEventOfType<'yardFull'>) => {
		if (stateShell.skipping) return yardFill(event.mult);
		stateShell.hurry = false;
		const pace = Math.max(0.55, stateShellDerived.pace());
		await beat(180 * pace);
		stateShell.hurry = false;
		const ms = 1150 * pace;
		yardFill(0);
		stateYard.cart = ms;
		audio.fx('barrow');
		audio.play('sfx.transition');
		stateShellDerived.react('smallwin');
		await beat(ms);
		stateYard.cart = 0;
		// (a press shortens the race, never the sight of the full board)
		const steps = Math.log2(event.mult);
		for (let step = 1; step <= steps; step += 1) {
			for (const nest of stateYard.cells) {
				nest.mult = 2 ** step;
				nest.hits += 1;
			}
			audio.fx('crack');
			stateShellDerived.cheer(0.08 * step);
			await beat((step === steps ? 0 : 210) * pace);
		}
		audio.play('sfx.bonustrigger');
		stateShellDerived.react('win');
		stateShell.hurry = false;
		await beat(620 * pace);
	},
	yardCoins: async (event: BookEventOfType<'yardCoins'>) => {
		recordBookEvent({ bookEvent: event });
		const settle = () => {
			for (const coin of event.coins) Object.assign(cell(coin), { coin: 3, worth: coin.coin, win: coin.win });
			// (never more than the round can pay)
			stateYard.total = Math.min(game.questionnaire.maxWin * 100, event.coins.reduce((sum, coin) => sum + coin.win, 0));
			stateShell.spinWin = stateYard.total;
		};
		stateYard.paying = true;
		if (stateShell.skipping) return settle();
		stateShell.hurry = false;
		for (const coin of event.coins) Object.assign(cell(coin), { coin: 1, worth: coin.coin });
		audio.fx('coins');
		await beat(1300 * stateShellDerived.pace());
		const count = event.coins.length;
		for (const [index, coin] of event.coins.entries()) {
			// the last three are the biggest: the roll slows down for them
			const last = count - index;
			const time = (last <= 3 ? [1150, 900, 720][last - 1] : Math.max(stateYard.crop ? 200 : 300, Math.min(560, 4200 / count))) * stateShellDerived.pace();
			const nest = cell(coin);
			// the last and biggest coin rolls on alone
			if (last === 1 && count > 1) {
				stateYard.focus = { reel: nest.reel, row: nest.row };
				const [hush, settle] = [audio.fxLoop('tease'), sweat()];
				await beat(1700 * stateShellDerived.pace());
				hush?.();
				settle();
				stateShellDerived.endTeaseClip();
				if (stateShell.skipping || stateShell.hurry) break;
			}
			nest.coin = 2;
			audio.fx('coinstop');
			await beat(time * 0.55);
			nest.coin = 3;
			nest.pop = true;
			nest.win = coin.win;
			nest.hits += 1;
			stateYard.total = Math.min(game.questionnaire.maxWin * 100, stateYard.total + coin.win);
			stateShell.spinWin = stateYard.total;
			audio.fx('coinpay');
			const worth = bookAmountToMultiple(coin.win);
			// (every Bumper Crop coin is paid times 64: he only jumps at the ones that are big for that)
			const big = stateYard.crop ? 16 : 5; // (a shower for every small coin hid the coins: Dec 2026)
			if (worth >= 4 * big || last <= 1) stateShellDerived.cheer(stateShellDerived.loudness(worth / (3 * big)));
			if (worth >= (stateYard.crop ? 160 : 10)) stateShellDerived.react(worth >= (stateYard.crop ? 1600 : 100) ? 'bigwin' : 'win');
			await beat(time * 0.45);
			if (stateShell.skipping) break;
			// one press pays out everything still rolling
			if (stateShell.hurry) break;
		}
		settle();
		stateYard.focus = null;
		await beat(stateShell.hurry ? 0 : 700);
		stateShell.hurry = false;
		if (!stateShell.skipping) await beat(350);
	},
};

/** A round picked up part-way through its bonus: the nests, the spins used and the spins left, from what was already played. */
export const yardResume = (played: BookEvent[]) => {
	const start = played.find((event): event is BookEventOfType<'yardStart'> => event.type === 'yardStart');
	if (!start) return;
	yardOpen(start);
	let used = 0;
	for (const event of played) {
		if (event.type === 'yardSpin') {
			used += 1;
			event.eggs.forEach(mark);
			stateYard.left = event.spinsLeft;
		} else if (event.type === 'yardWheel') {
			event.tiles.forEach(mark);
			stateYard.left = event.spinsLeft;
		}
	}
	stateShell.freeSpins = { current: used, total: used + stateYard.left, label: 'EGG SPINS' };
};
