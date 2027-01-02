// What the shell does for each event in a book. This is where the DNL bonus
// flow lives: title card, scene change, win banners, summary card.
import { MOVE_HIT, moveStep } from '../shell/moveFx';
import { ZAP_REACH_MS } from '../components/ZapBolt.svelte';
import type { RawSymbol } from './gameConfig';
import _ from 'lodash';

// The slow-spin plan (same shape as the maths gives): a reel spins on once `from` bonus symbols are down on the
// reels before it, each one a step longer than the last.
const slowSpinFrom = (board: RawSymbol[][], from: number) => {
	let landed = 0;
	let step = 0;
	return board.map((reel) => {
		const value = landed >= from ? ++step : 0;
		landed += reel.slice(1, -1).filter((symbol) => symbol?.scatter).length;
		return value;
	});
};

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet } from 'state-shared';
import { sequence } from 'utils-shared/sequence';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { playBookEvent } from './utils';
import { stateGame, stateGameDerived, planLandingSounds, endTease } from './stateGame.svelte';
import { game, features, numRows, paddingReels, spinPadding, symbols } from './gameConfig';
import { tumbleBoard, stateTumble } from './stateTumble.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import { stateShell, stateShellDerived, moveClock, sprayClock, characterFilm, type MoveClip } from '../shell/stateShell.svelte';
import { bookAmountToMultiple } from '../shell/format';
import { audio } from '../shell/audio';
import { stateRoad } from './road.svelte';
import { potionFx, fxPalette } from './snowFx';
import { washFx, type Jet } from './washFx';
import { slashFx, slashLine } from './slashFx';
import { toastFx } from './toastFx';
import { getSymbolX } from './utils';
import { SYMBOL_SIZE } from './constants';
/** Cauldron Queen: where a cell's middle is on the board, its row counting the padding row as the reels do */
const cellAt = (cell: { reel: number; row: number }): [number, number] => [getSymbolX(cell.reel), (cell.row - 0.5) * SYMBOL_SIZE];
const potionsOn = () => game.board?.winFx === 'potion' || game.board?.winFx === 'straw' || game.board?.winFx === 'ink';
if (game.board?.winFx === 'ink') fxPalette(0xff2f92, 0x9a3cff);
if (game.board?.winFx === 'straw') fxPalette(0xf2c25a, 0xd9762e);
const numRowsShown = numRows;
let moveKey = 0;
/** this spin starts a bonus */
let bonusSpin = false;
/** what spins in under a held wild: Cauldron Queen's empty cell, or a plain low symbol in a game without one */
const UNDER_HELD = symbols.some((symbol) => symbol.name === 'X') ? 'X' : (symbols.filter((symbol) => symbol.group === 'low').at(-1)?.name ?? 'L5');

const animateSymbols = (positions: Position[], amount?: number) =>
	game.board?.kind === 'tumble'
		? tumbleBoard.flash(positions)
		: eventEmitter.broadcastAsync({ type: 'boardWithAnimateSymbols', symbolPositions: positions, amount });

// Where the walking wilds stood on the last spin of this bonus.
let lastBats: { reel: number; row: number; multiplier: number }[] = [];
/** A tap made while the walking bats flew, kept for the spin that follows. */
let hurryFromBats = false;
// the index of the last thunder event, so a main-game reveal without one clears the Thunder multiplier
let lastThunderIndex = -2;

/** Puts a wild back on show and clears the flight layer once the board has the bats itself. */
const landBats = () => {
	stateGame.flyingBats = [];
};

const tumbling = game.board?.kind === 'tumble';
/** the scatter template's multiplier bombs (game.board.bombs) */
const bombs = Boolean(game.board?.bombs);

// Goat of Valhalla: the wilds the goat zaps onto the board this spin, struck in once its reels stop.
// reveals played so far in this round (reset by playBet)
let revealsThisRound = 0;
export const newRound = () => {
	revealsThisRound = 0;
};
/** Gear Jammer: the Big Rigs' numbers added up, for the reveal that follows */
let rigTotal = 0;
/** Gear Jammer: the refill that follows is the horn's, not a win's */
let hornBlown = false;
/** wins in a row in this spin: the 4th sets him dancing (character.extras 'dance') */
let streak = 0;
/** reel games: winning spins in a row (the 4th sets him dancing), and whether this spin has won */
let spinStreak = 0;
let spinWon = false;
let pendingZap: { reel: number; row: number; multiplier: number }[] = [];
// what lands in a zapped cell before the goat burns it away: an ordinary paying symbol
/** In a game whose free spins have no bonus symbols, the ones that started the bonus are gone from the board once the
 *  bonus scene opens, so none is ever seen in it (Dylan, Dec 2026). */
const clearBonusSymbols = () => {
	if (game.board?.hitch) {
		// (each on a different low symbol, the ones least seen first, so the swap never looks like a win)
		const seen = (name: string) => stateTumble.cells.filter((cell) => cell.symbol.name === name).length;
		for (const cell of stateTumble.cells) if (cell.symbol.name === game.bonus.triggerSymbol) cell.symbol = { name: [...lowSymbols].sort((a, b) => seen(a) - seen(b))[0] };
		return;
	}
	if (tumbling || paddingReels.freegame.some((reel) => reel.some((symbol) => symbol.name === game.bonus.triggerSymbol))) return;
	for (const reel of stateGame.board)
		reel.reelState.symbols.forEach((symbol, row) => {
			if (symbol.rawSymbol.name !== game.bonus.triggerSymbol) return;
			const below = reel.reelState.symbols[row - 1]?.rawSymbol.name;
			symbol.rawSymbol = { name: lowSymbols.find((name) => name !== below) ?? lowSymbols[0] };
			symbol.symbolState = 'static';
		});
};
const lowSymbols = symbols.filter((symbol) => symbol.group === 'low').map((symbol) => symbol.name);
const DECOYS = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5'];

/** The goat strikes each zapped cell with lightning, one after another: the symbol that landed there is
 *  burnt to a crisp and the wild takes its place. */
const strikeZap = async (wilds: { reel: number; row: number; multiplier: number; raw: RawSymbol }[]) => {
	stateShellDerived.react('win');
	const pace = stateShellDerived.pace();
	for (const [order, wild] of wilds.entries()) {
		const id = `zap:${Date.now()}:${order}`;
		stateGame.zapBolts = [...stateGame.zapBolts, { id, reel: wild.reel, row: wild.row }];
		audio.play('sfx.wildland');
		await waitForTimeout(90 * pace);
		const reelSymbol = stateGame.board[wild.reel]?.reelState.symbols[wild.row];
		if (reelSymbol) reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, crisp: true };
		await waitForTimeout(300 * pace);
		if (reelSymbol) {
			reelSymbol.rawSymbol = wild.raw;
			reelSymbol.symbolState = 'land';
		}
		await waitForTimeout(200 * pace);
	}
	await waitForTimeout(300 * pace);
	stateGame.zapBolts = [];
};
// what the last winInfo lit, so the tumble that follows knows what to burst
let lastWinPositions: Position[] = [];

// Captain Squawk: parrots that have landed in this bonus (every few lift the grab a level), and
// the coins that landed on this spin, shown once their reel stops.
let parrotsSeen = 0;
let startLevel = 0;
let pendingCoins: { reel: number; row: number; prize: number }[] = [];
const grabLevel = () => (game.grab ? Math.min(startLevel + Math.floor(parrotsSeen / game.grab.perLevel), game.grab.levels.length - 1) : 0);
const showGrab = () => {
	if (!game.grab) return;
	const level = grabLevel();
	stateGame.grab = { level, seen: level >= game.grab.levels.length - 1 ? game.grab.perLevel : parrotsSeen % game.grab.perLevel };
};
const holdAll = (board: RawSymbol[][]) => {
	// a parrot that lands on a held coin stands over it: the coin is still held, just not drawn
	const under = (coin: { reel: number; row: number }) => board[coin.reel]?.[coin.row]?.name === 'P';
	stateGame.heldCoins = [
		...stateGame.heldCoins.map((coin) => ({ ...coin, isNew: false, hidden: under(coin) })),
		...pendingCoins.map((coin) => ({ id: `coin:${coin.reel}:${coin.row}`, ...coin, isNew: false, hidden: under(coin) })),
	];
	pendingCoins = [];
};

const armedPurchase = () =>
	features.find((feature) => feature.mode === stateShell.armedMode && feature.kind !== 'chance');
const armedFeatureSlot = () => armedPurchase()?.slot;

/** Full Service: one reel's wash from the first drop to its number, at normal speed (Dylan, 31 Dec 2026: 1.15 s was too fast to enjoy) */
const WASH_MS = 1900;
/** Full Service: where the water leaves her washer and which way it points, in board units, read off her picture on this screen
 *  (game.nozzle: the tip in each moment of her spraying clip). Her picture is as wide as its box and stands on its bottom edge. */
let nozzleSeen: { frame: number; jet: Jet } | undefined;
let nozzleBox: { at: number; css: { left: number; top: number; width: number }; origin: DOMRect; box: DOMRect } | undefined;
/** (measured once a frame for however many jets, and the page's own layout only a few times a second: asking it on every frame for every
 *  jet made the page lay itself out again and again, which was part of the stutter with three reels under water) */
const nozzleAt = (): Jet => {
	const frame = document.timeline?.currentTime as number;
	if (nozzleSeen && frame && nozzleSeen.frame === frame) return nozzleSeen.jet;
	const jet = findNozzle();
	nozzleSeen = { frame, jet };
	return jet;
};
const findNozzle = (): Jet => {
	const cols = stateGame.board.length;
	const beside: Jet = { x: (game.character?.side === 'left' ? -0.7 : cols + 0.7) * SYMBOL_SIZE, y: 2.1 * SYMBOL_SIZE, dx: game.character?.side === 'left' ? 0.8 : -0.8, dy: -0.6 };
	const root = document.querySelector<HTMLElement>('.dnl');
	if (root && (!nozzleBox || performance.now() - nozzleBox.at > 400)) {
		const figure = document.querySelector('.character')?.getBoundingClientRect();
		const css = getComputedStyle(root);
		const px = (name: string) => parseFloat(css.getPropertyValue(`--board-${name}`));
		if (figure) nozzleBox = { at: performance.now(), css: { left: px('left'), top: px('top'), width: px('width') }, origin: root.getBoundingClientRect(), box: figure };
	}
	const box = nozzleBox?.box;
	const [track, canvas] = [game.nozzle, game.character?.canvas];
	if (!root || !box?.width || !track || !canvas) return beside;
	const px = (name: 'left' | 'top' | 'width') => nozzleBox!.css[name];
	const { origin } = nozzleBox!;
	const at = Math.max(0, (sprayClock.now?.() ?? 0) - (track.from ?? track.hold[0])) / track.step;
	const [a, b] = [track.tips[Math.min(track.tips.length - 1, Math.floor(at))], track.tips[Math.min(track.tips.length - 1, Math.floor(at) + 1)]];
	const [fx, fy, dx, dy] = a.map((value, i) => value + (b[i] - value) * (at % 1));
	const tall = (box.width * canvas[1]) / canvas[0];
	const unit = (cols * SYMBOL_SIZE) / px('width');
	const spot = { x: (box.left + fx * box.width - origin.left - px('left')) * unit, y: (box.bottom - (1 - fy) * tall - origin.top - px('top')) * unit, dx, dy };
	return Object.values(spot).every(Number.isFinite) ? spot : beside;
};

/** her glass, in the board's own units (Seven Dead Husbands) */
const glassSpot = () => {
	const root = document.querySelector<HTMLElement>('.dnl');
	const at = characterFilm.glass?.();
	if (!root || !at) return { x: -0.4 * SYMBOL_SIZE, y: 1.6 * SYMBOL_SIZE };
	const css = getComputedStyle(root);
	const px = (name: string) => parseFloat(css.getPropertyValue(`--board-${name}`));
	const box = root.getBoundingClientRect();
	const unit = (stateGame.board.length * SYMBOL_SIZE) / px('width');
	return { x: (at.x - box.left - px('left')) * unit, y: (at.y - box.top - px('top')) * unit };
};

/** Cauldron Queen: true while a Brewing spin is revealed */
let brewing = false;
/** Cauldron Queen: the potions kept for the Pouring spins */
let pourPotions: { reel: number; row: number; multiplier: number; who?: number }[] = [];
/** Seven Dead Husbands: who is where on the board about to be shown */
let whoAt = new Map<string, number>();
const holdPotions = (potions: { reel: number; row: number; multiplier: number; who?: number }[]) =>
	(stateGame.heldPotions = potions.map((potion) => ({ id: `potion:${potion.reel}:${potion.row}`, ...potion })));

export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		// In a bonus the RGS is told which spin the player has reached, so a reload resumes there.
		if (checkIsMultipleRevealEvents({ bookEvents })) recordBookEvent({ bookEvent });

		stateGame.gameType = bookEvent.gameType;
		stateShell.spinWin = 0;
		for (const [at, who] of whoAt) { const [reel, row] = at.split(':').map(Number); const cell = bookEvent.board[reel]?.[row] as RawSymbol | undefined; if (cell?.name === 'W') cell.who = who; }
		whoAt = new Map();
		// game.polish.spinZoom: the board pushes in as each spin's symbols arrive (free spins too)
		// ... but never on a spin with one of his moves, and its tease does not push in either (Dylan, Dec 2026)
		const after = bookEvents.slice(bookEvents.indexOf(bookEvent) + 1);
		const next = after.findIndex((event) => event.type === 'reveal');
		stateShell.moveSpin = (next < 0 ? after : after.slice(0, next)).some((event) => event.type === 'move');
		const coming = next < 0 ? [] : after.slice(next + 1);
		const second = coming.findIndex((event) => event.type === 'reveal');
		stateShell.moveNext = (second < 0 ? coming : coming.slice(0, second)).some((event) => event.type === 'move');
		stateShell.special = Boolean(game.character?.handOver) && (stateShell.moveSpin || armedPurchase()?.kind === 'spin');
		if (game.polish?.spinZoom && !stateShell.skipping && !stateShell.moveSpin) stateShell.spinPulse += 1;
		if (bookEvent.gameType === 'basegame') lastBats = [];
		// Bad Ink: a new round starts with nothing covered (the meter goes; a bonus or a special spin puts it back)
		if (bookEvent.gameType === 'basegame') stateShell.cover = null;
		// (she makes her way back to her standing pose while the reels turn, if this spin has something for her to do)
const own = next < 0 ? after : after.slice(0, next);
		bonusSpin = own.some((event) => event.type === 'freeSpinTrigger');
		const washing = own.some((event) => event.type === 'pressureWash' && event.washes.length > 0);
		if (game.character?.calm) stateShell.idleRush = bonusSpin || washing || own.some((event) => event.type === 'slash');
		stateShell.slashing = false;
		if (game.slash) {
			slashFx.clear();
			stateGame.cutMulti = null;
		}
		stateShell.spraying = false;
		stateShell.sprayDue = washing && !bonusSpin && !stateShell.skipping;
		if (game.wash) {
			washFx.clear(!stateShell.skipping);
			stateGame.washed = [];
			if (bookEvent.gameType === 'basegame') stateShell.gauge = null;
		}
		if (bookEvent.gameType === 'basegame' && lastThunderIndex !== bookEvent.index - 1) stateGame.thunderMult = null;
		if (!tumbling) {
			if (!spinWon) spinStreak = 0;
			spinWon = false;
		}
		if (tumbling) {
			streak = 0;
			lastWinPositions = [];
			// the fire starts again at 1x on every main-game spin; in the bonus it carries over
			if (bookEvent.gameType === 'basegame') tumbleBoard.setMult(bombs ? 0 : 1, true);
			// a bomb game's sign holds the bomb total, so it is only up in free spins
			if (bombs) stateTumble.plaque = bookEvent.gameType === 'freegame';
			// Gear Jammer: the Big Rig's number, if it is on this board (in the bonus it carries over)
			if (rigTotal) tumbleBoard.setMult(rigTotal, true);
			rigTotal = 0;
			if (stateShell.skipping) return tumbleBoard.settle(bookEvent.board);
			stateShell.canStop = !stateShellDerived.jurisdiction().disabledSlamstop;
			await tumbleBoard.drop(bookEvent.board);
			stateShell.canStop = false;
			// a press hurries only the motion it lands in: the next connection plays at its own pace
			// (Gear Jammer: the horn, the hook and the chains belong to the same spin, so there it lasts until something wins)
			if (!game.board?.hitch) stateShell.hurry = false;
			return;
		}
		if (stateShell.skipping) {
			pendingZap = [];
			stateGame.heldPotions = [];
			stateGameDerived.enhancedBoard.settle(bookEvent.board);
			landBats();
			if (game.grab && bookEvent.gameType === 'freegame') {
				holdAll(bookEvent.board as RawSymbol[][]);
				parrotsSeen += bookEvent.board.flat().filter((symbol) => symbol?.name === 'P').length;
				showGrab();
			}
			return;
		}
		// A press belongs to the spin it was made in. Only the first reveal of a round may be hurried by a press
		// that came before it (the spin button pressed twice); every later one (free spins, the next spin of a
		// round) starts at its own pace.
		// (a tap made while the walking bats flew belongs to this spin: it was made after the last one ended)
		if (revealsThisRound++ > 0 && !hurryFromBats) stateShell.hurry = false;
		hurryFromBats = false;
		stateShell.canStop = !stateShellDerived.jurisdiction().disabledSlamstop;
		// a zapped cell lands with an ordinary symbol; the goat burns it away into the wild afterwards
		const zap = pendingZap.flatMap((wild) => {
			const cell = bookEvent.board[wild.reel]?.[wild.row];
			if (!cell) return [];
			const below = bookEvent.board[wild.reel]?.[wild.row - 1]?.name;
			const choices = DECOYS.filter((name) => name !== below);
			bookEvent.board[wild.reel][wild.row] = { name: choices[Math.floor(Math.random() * choices.length)] };
			return [{ ...wild, raw: cell as RawSymbol }];
		});
		pendingZap = [];
		// in a bought mode that needs more bonus symbols, the slow spin waits until that many are down
		const teaseAt = game.tease?.teaseAt?.[stateBet.activeBetModeKey.toLowerCase()];
		if (teaseAt && bookEvent.gameType === 'basegame') bookEvent.anticipation = slowSpinFrom(bookEvent.board, teaseAt);
		planLandingSounds(bookEvent.board, bookEvent.anticipation);
		// Cauldron Queen: kept potions stand still over the spinning reels during Pouring
		if (!brewing && pourPotions.length && bookEvent.gameType === 'freegame') holdPotions(pourPotions);
		// the cells under them spin in empty, so no second potion slides past the still one
		const kept = stateGame.heldPotions.map(({ reel, row, multiplier, who }) => ({ reel, row, multiplier, who }));
		const spinBoard = kept.length ? bookEvent.board.map((reel) => reel.map((symbol) => ({ ...symbol }))) : bookEvent.board;
		for (const potion of kept) if (spinBoard[potion.reel]?.[potion.row]) spinBoard[potion.reel][potion.row] = { name: UNDER_HELD };
		const spinning = stateGameDerived.enhancedBoard.spin({
			revealEvent: kept.length ? { ...bookEvent, board: spinBoard } : bookEvent,
			// Cauldron Queen's Brewing shelf spins in empty
			paddingBoard: brewing ? paddingReels[bookEvent.gameType].map((reel) => reel.map(() => ({ name: 'X' }))) : spinPadding(bookEvent.gameType),
		});
		// a press that came before the result did stops these reels as soon as they can stop
		if (stateShell.hurry) stateGameDerived.enhancedBoard.stop();
		await spinning;
		// nothing won, no move and no bonus on this spin: the symbols that landed still answer it (Symbol.svelte)
		if (!stateShell.skipping && !(next < 0 ? after : after.slice(0, next)).some((event) => ['winInfo', 'move', 'freeSpinTrigger'].includes(event.type))) stateGame.settled += 1;
		for (const potion of kept) {
			const reelSymbol = stateGame.board[potion.reel]?.reelState.symbols[potion.row];
			if (reelSymbol) reelSymbol.rawSymbol = { name: 'W', wild: true, multiplier: potion.multiplier, who: potion.who };
		}
		stateGame.heldPotions = [];
		// Cauldron Queen: potions that land on a main-game or Pouring spin splash in (kept ones are already there)
		if (potionsOn() && !brewing) {
			const keptAt = new Set(kept.map((potion) => `${potion.reel}:${potion.row}`));
			let n = 0;
			bookEvent.board.forEach((reel, reelIndex) =>
				reel.forEach((symbol, row) => {
					if (symbol?.name === 'W' && row > 0 && row <= numRowsShown && !keptAt.has(`${reelIndex}:${row}`)) potionFx.splash(...cellAt({ reel: reelIndex, row }), SYMBOL_SIZE, 90 * n++);
				}),
			);
		}
		stateShell.canStop = false;
		endTease();
		landBats();
		if (game.grab && bookEvent.gameType === 'freegame') {
			holdAll(bookEvent.board as RawSymbol[][]);
			parrotsSeen += bookEvent.board.flat().filter((symbol) => symbol?.name === 'P').length;
		}
		if (zap.length) await strikeZap(zap);
		// a one-spin feature on turbo, or stopped by hand: its board is seen before its win (Dylan, Dec 2026)
		if (game.character?.handOver && armedPurchase()?.kind === 'spin' && !stateShell.skipping) {
			if (stateShell.turbo > 0 || stateShell.hurry) await waitForTimeout(420);
			stateShell.hurry = false;
		}
	},
	goatZap: async (bookEvent: BookEventOfType<'goatZap'>) => {
		// The reveal that follows already has the wilds on its board; it keeps them hidden until the goat strikes.
		if (stateShell.skipping) return;
		pendingZap = bookEvent.wilds;
	},
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		if (tumbling) {
			if (game.board?.hitch) stateShell.hurry = false;
			hornBlown = false;
			lastWinPositions = _.uniqBy(bookEvent.wins.flatMap((win) => win.positions), (position) => `${position.reel}:${position.row}`);
			if (stateShell.skipping) return;
			audio.play('sfx.win');
			// game.polish.smallWin: his short small-win clip on every win; a win big enough for a banner still gets the full one
			// board.calmWin: he sits out the wins under 1x the bet, most of them
			streak += 1;
			const extras = game.character?.extras ?? [];
			if (streak === 4 && extras.includes('dance')) stateShellDerived.react('dance');
			else if (!game.board?.calmWin || bookEvent.totalWin >= 100) {
				// (with a small-win clip of his own, his full win is for the wins that get the full effects)
				const small = game.polish?.smallWin && !(extras.includes('smallwin') && bookEvent.totalWin >= (game.character?.fullWinFrom ?? game.board?.calmWin?.below ?? Infinity));
				stateShellDerived.react(small ? 'smallwin' : 'win');
			}
			await tumbleBoard.win(lastWinPositions, bookEvent.totalWin);
			return;
		}
		if (stateShell.skipping) return;
		// a few cents on the spin that starts a bonus do not hold the bonus up (they still count: Ribbit Ronin, 1 Jan 2027)
		if (bonusSpin && game.slash && bookEvent.totalWin < 500) return;
		if (stateShell.cutMeter && stateShell.cutMeter.value > 1) stateShell.cutMeter.beat += 1;
		// a reel game with a small-win clip of his own: it plays from 1x the bet, his full win from character.fullWinFrom,
		// and four winning spins in a row make him dance (a banner's own reaction, in setWin, still goes first)
		const moves = game.character?.extras ?? [];
		if (!spinWon) spinStreak += 1;
		spinWon = true;
		if (spinStreak === 4 && moves.includes('dance')) {
			spinStreak = 0;
			stateShellDerived.react('dance');
		} else if (moves.includes('smallwin') && bookEvent.totalWin >= 100) stateShellDerived.react(bookEvent.totalWin >= (game.character?.fullWinFrom ?? 500) ? 'win' : 'smallwin');
		// One or two wins are shown one after the other. More than that (usual on a ways game
		// with wilds) are shown together, so a spin never takes many seconds to pay.
		// (The Cut: under 5x they go together too, or two cent wins held the board for almost four seconds)
		if (bookEvent.wins.length <= 2 && !(game.slash && bookEvent.totalWin < 500)) {
			await sequence(bookEvent.wins, async (win) => {
				// (game.audio.oneWin: one win sound a spin, with the first of them; the round does not close with another)
				if (!game.audio?.oneWin || win === bookEvent.wins[0]) audio.play('sfx.win');
				await animateSymbols(win.positions, win.win);
			});
			return;
		}
		const all = _.uniqBy(bookEvent.wins.flatMap((win) => win.positions), (position) => `${position.reel}:${position.row}`);
		audio.play('sfx.win');
		await animateSymbols(all, bookEvent.totalWin);
	},
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		if (stateShell.skipping) return;
		if (!game.board?.calmWin?.blast && !game.board?.winBlast) audio.fx('pop'); // (an explosion plays it as the first one goes off)
		await tumbleBoard.burst(bookEvent.explodingSymbols);
		await tumbleBoard.tumble(bookEvent.newSymbols);
		// a press during a connection finishes that connection (its win, burst and refill), not the whole round
		if (!hornBlown) stateShell.hurry = false;
		hornBlown = false;
	},
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		stateShell.spinWin = bookEvent.amount;
	},
	updateGlobalMult: async (bookEvent: BookEventOfType<'updateGlobalMult'>) => {
		await tumbleBoard.setMult(bookEvent.globalMult);
	},
	bombBlast: async (bookEvent: BookEventOfType<'bombBlast'>) => {
		stateShell.spinWin = bookEvent.to;
		if (!stateShell.skipping && game.character?.extras?.includes('boom')) stateShellDerived.react('boom');
		const inBonus = stateGame.gameType === 'freegame';
		// `keep: false`: a bonus whose bombs count for their own spin only (Hot Mess), so nothing goes on the total sign
		await tumbleBoard.blast(bookEvent.bombs, bookEvent.from, bookEvent.to, inBonus && bookEvent.keep !== false ? bookEvent.total : null);
	},
	bombTotal: async (bookEvent: BookEventOfType<'bombTotal'>) => {
		// the bonus starts with a bomb total already on the sign (the bigger bonuses)
		stateTumble.plaque = true;
		await tumbleBoard.setMult(bookEvent.total, stateShell.skipping);
	},
	superScatter: async (bookEvent: BookEventOfType<'superScatter'>) => {
		// the super bonus symbols light up and pay their prize before the free spins are announced
		stateShell.spinWin = bookEvent.amount;
		if (stateShell.skipping) return;
		audio.play('sfx.bonustrigger');
		stateShellDerived.react('bigwin');
		await tumbleBoard.superFlash(bookEvent.positions);
		const tier = stateShellDerived.tierForMultiple(bookAmountToMultiple(bookEvent.amount)) ?? 'nice';
		await stateShellDerived.present({ type: 'banner', tier, amount: bookEvent.amount, per: 1 });
	},
	fireBoost: async (bookEvent: BookEventOfType<'fireBoost'>) => {
		if (stateShell.skipping) return tumbleBoard.setMult(bookEvent.globalMult, true);
		await tumbleBoard.boost(bookEvent.cans, bookEvent.globalMult);
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		stateShell.spinWin = bookEvent.amount;
		if (stateShell.skipping) return;
		const multiple = bookAmountToMultiple(bookEvent.amount);
		// A banner only for a win that reaches a tier (Nice Win starts at its normal size), in
		// every mode. A single bought spin is only celebrated from twice the price paid; the
		// spins inside a bonus go by the tiers alone.
		// On an enhancer (a mode where every spin costs more, like Storm Hunt) the tiers go by what the spin cost:
		// a $1 bet at 20x is a $20 spin, so Nice Win starts where it would on a $20 spin (its bonus spins too).
		const inBonus = stateGame.gameType === 'freegame';
		const price = inBonus ? 0 : (armedPurchase()?.cost ?? 0);
		const enhancer = features.find((feature) => feature.mode === stateShell.armedMode && feature.kind === 'chance');
		const per = enhancer?.cost ?? 1;
		const tier = multiple >= price * 2 ? stateShellDerived.tierForMultiple(multiple / per) : null;
		if (tier) {
			stateShellDerived.react(['nice', 'amazing'].includes(tier) ? 'win' : 'bigwin'); // (calm: 'win' is her nod)
			await stateShellDerived.present({ type: 'banner', tier, amount: bookEvent.amount, per });
		} else {
			if (!(bonusSpin && game.slash && bookEvent.amount < 500)) await waitForTimeout(450 * (stateShell.special ? 1 : stateShellDerived.pace()));
		}
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
		if (game.board?.hitch) stateShell.hurry = false;
	},
	wincap: async (bookEvent: BookEventOfType<'wincap'>) => {
		// The round hit the max win. The maths sends this INSTEAD of a setWin (never both), so the banner is raised here:
		// it was left to setWin until Dec 2026, and no max win was ever celebrated. Shown even if the player is skipping.
		stateShell.spinWin = bookEvent.amount;
		stateShell.hurry = false;
		if (game.road) await tumbleBoard.hush();
		stateShellDerived.react(game.character.extras?.includes('max') ? 'max' : 'bigwin');
		await stateShellDerived.present({ type: 'banner', tier: 'max', amount: bookEvent.amount, per: 1 });
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		stateGame.spots = [];
		lastBats = [];
		if (game.grab) {
			parrotsSeen = 0;
			startLevel = game.grab.startLevel[Math.min(Math.max(bookEvent.positions.length, 3), 5)] ?? 0;
			stateGame.heldCoins = [];
			pendingCoins = [];
		}
		stateShell.skipping = false;
		// Every bonus, spun in or bought, starts at normal speed; one that lands during play
		// also ends autoplay.
		stateShellDerived.setTurbo(0);
		if (!armedFeatureSlot()) stateBet.autoSpinsCounter = 0;
		audio.play('sfx.bonustrigger');
		stateShellDerived.react('bonus');
		stateShell.zoom = true;
		await animateSymbols(bookEvent.positions);
		// a press on the way in (the reels were stopped by hand) shortens the pause too
		await waitForTimeout(350 * (stateShell.hurry ? 0.12 : 1));
		stateShell.zoom = false;
		await stateShellDerived.present({
			type: 'title',
			name: game.bonus.tiers?.[bookEvent.positions.length] ?? game.bonus.name,
			spins: game.bonus.tierSpins?.[bookEvent.positions.length] ?? bookEvent.totalFs,
			spinsLabel: game.bonus.spinsLabel,
			retrigger: false,
			// The card shows the bonus that was won, which for a mystery buy is the reveal.
			featureSlot: game.bonus.tierSlots?.[bookEvent.positions.length] ?? armedFeatureSlot(),
			line: game.bonus.tierLines?.[bookEvent.positions.length],
			symbols: bookEvent.positions.length,
			lettering: `title.tier.${bookEvent.positions.length}`,
		});
		stateShell.hurry = false;
		await stateShellDerived.wipe(() => {
			stateGame.gameType = 'freegame';
			// the free spins start their own multiplier: what the trigger spin built up is not carried in
			if (tumbling) tumbleBoard.setMult(bombs ? 0 : 1, true);
			if (bombs) stateTumble.plaque = true;
			stateShell.bonusTier = Math.min(bookEvent.positions.length, 5);
			stateShellDerived.setScene('bonus');
			clearBonusSymbols();
			stateShell.freeSpins = { current: 0, total: bookEvent.totalFs };
			if (game.slash?.meter) stateShell.cutMeter = { value: 1, add: 0, key: 0, beat: 0 };
			showGrab();
		});
		await waitForTimeout(300);
	},
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		audio.play('sfx.bonustrigger');
		await animateSymbols(bookEvent.positions);
		const added = bookEvent.totalFs - (stateShell.freeSpins?.total ?? 0);
		await stateShellDerived.present({
			type: 'title',
			name: game.bonus.name,
			spins: added > 0 ? added : bookEvent.totalFs,
			retrigger: true,
		});
		if (stateShell.freeSpins) stateShell.freeSpins.total = bookEvent.totalFs;
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>, { bookEvents }: BookEventContext) => {
		// each free spin plays at its own pace until the player presses again
		stateShell.hurry = false;
		// some games' maths counts its free spins from 0 and some from 1: the first one always shows as 1 (Dec 2026: 2 / 8 on the first)
		const first = bookEvents.find((event): event is BookEventOfType<'updateFreeSpin'> => event.type === 'updateFreeSpin')?.amount ?? 0;
		stateShell.freeSpins = { current: bookEvent.amount - Math.min(1, first) + 1, total: bookEvent.total, label: stateShell.freeSpins?.label };
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		if (game.wash) {
			washFx.clear();
			stateGame.washed = [];
		}
		pourPotions = [];
		stateGame.heldPotions = [];
		stateGame.spots = [];
		stateShell.skipping = false;
		lastBats = [];
		landBats();
		// a bonus that paid little (under 30x the bet) lets him down
		if (bookAmountToMultiple(bookEvent.amount) < 30) stateShellDerived.react('letdown');
		else if ((game.character?.extras as string[] | undefined)?.includes('saymore')) stateShellDerived.react('saymore');
		// The game does not return on its own: the summary waits for the player.
		// what the round paid: a win on the spin that started the bonus counts too, and freeSpinEnd leaves it out (26 Dec 2026)
		const paid = Math.max(bookEvent.amount, stateBet.winBookEventAmount || 0);
		await stateShellDerived.present({ type: 'summary', amount: paid });
		await stateShellDerived.wipe(() => {
			stateGame.gameType = 'basegame';
			stateShell.freeSpins = null;
			stateShell.cutMeter = null;
			// back in the main game the WIN box holds what the whole bonus paid, not its last spin (26 Dec 2026)
			stateShell.spinWin = paid;
			// the main game's fire multiplier starts again at x1: the bonus's never carries over
			if (tumbling) tumbleBoard.setMult(bombs ? 0 : 1, true);
			if (bombs) stateTumble.plaque = false;
			stateGame.thunderMult = null;
			stateGame.heldCoins = [];
			stateGame.grab = null;
			stateShellDerived.setScene('base');
			stateShell.bonusTier = null;
			stateShell.power = null;
		});
		await waitForTimeout(300);
	},
	coinsHeld: async (bookEvent: BookEventOfType<'coinsHeld'>) => {
		// Captain Squawk: the coins already held stay on their cells over the spinning reels; the ones
		// that land on this spin come in with the reels and are held from then on.
		const held = bookEvent.coins.filter((coin) => !coin.isNew);
		stateGame.heldCoins = held.map((coin) => ({ id: `coin:${coin.reel}:${coin.row}`, ...coin, isNew: false }));
		pendingCoins = bookEvent.coins.filter((coin) => coin.isNew);
		// coins placed at the start of the bonus (none held yet) drop in before the first spin
		if (!held.length && pendingCoins.length && !stateShell.skipping) {
			stateGame.heldCoins = pendingCoins.map((coin) => ({ id: `coin:${coin.reel}:${coin.row}`, ...coin, isNew: true }));
			pendingCoins = [];
			audio.play('sfx.wildland');
			// a tap as the coins drop in belongs to the spin that follows (it was forgotten, and that spin ran its full length)
			stateShell.hurry = false;
			for (let waited = 0; waited < 520 * stateShellDerived.pace() && !stateShell.hurry; waited += 40) await waitForTimeout(40);
			hurryFromBats = stateShell.hurry;
		}
	},
	squawkGrab: async (bookEvent: BookEventOfType<'squawkGrab'>) => {
		// Captain Squawk: each parrot in turn grabs every coin on the board; the coins fly into him and
		// what he took pops up over him. In the free spins his grab may level up as he does.
		if (stateShell.skipping) {
			showGrab();
			return;
		}
		stateShellDerived.react(game.character.extras?.includes('grab') ? 'grab' : 'win');
		// a tap during the grab finishes it at once (Dylan, Dec 2026: one tap stops a bonus spin; the grab ignored it)
		const wait = async (ms: number) => {
			for (let waited = 0; waited < ms && !stateShell.hurry; waited += 40) await waitForTimeout(40);
		};
		// every coin on show flashes its glint before it flies
		stateGame.coinShine += 1;
		await wait(450 * stateShellDerived.pace());
		for (const [index, parrot] of bookEvent.parrots.entries()) {
			const to = { reel: parrot.reel, row: parrot.row };
			stateGame.coinFlights = bookEvent.coins.map((coin, i) => ({
				id: `fly:${bookEvent.index}:${index}:${i}`,
				from: { reel: coin.reel, row: coin.row },
				to,
				delay: i * 55,
			}));
			// he bursts out for his grab, over the neighbours and the frame (his win clip, on the layer the winners play on)
			const grabber = stateGame.board[parrot.reel]?.reelState.symbols[parrot.row];
			if (grabber && !stateShell.skipping) {
				grabber.oncomplete = () => (grabber.symbolState = 'postWinStatic');
				grabber.symbolState = 'win';
			}
			audio.play('sfx.bonusland');
			await wait((380 + bookEvent.coins.length * 55) * stateShellDerived.pace());
			stateGame.coinFlights = [];
			audio.play('sfx.win');
			stateGame.grabPop = { id: `pop:${bookEvent.index}:${index}`, reel: parrot.reel, row: parrot.row, amount: parrot.amount, multiplier: parrot.multiplier };
			await wait((index === bookEvent.parrots.length - 1 ? 1150 : 800) * stateShellDerived.pace());
			if (grabber?.symbolState === 'win') grabber.symbolState = 'postWinStatic';
		}
		stateGame.grabPop = null;
		if (stateGame.gameType === 'freegame') showGrab();
	},
	batSwarm: async (bookEvent: BookEventOfType<'batSwarm'>) => {
		// The reveal that follows already has every bat on its board. Here the bats from the
		// last spin lift off their cells and fly one reel left (or away, from reel 2), then
		// hold their new cells over the spinning reels until the board lands under them.
		const previous = lastBats;
		lastBats = bookEvent.bats;
		if (stateShell.skipping || !previous.length) return;
		for (const bat of previous) {
			const reelSymbol = stateGame.board[bat.reel]?.reelState.symbols[bat.row];
			if (reelSymbol) reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, hidden: true };
		}
		stateGame.flyingBats = previous.map((bat) => ({
			id: `${bookEvent.index}:${bat.reel}:${bat.row}`,
			from: { reel: bat.reel, row: bat.row },
			to: bat.reel > 1 ? { reel: bat.reel - 1, row: bat.row } : null,
			multiplier: bat.reel > 1 ? bat.multiplier + 1 : bat.multiplier,
		}));
		audio.play('sfx.transition');
		// a tap while they fly finishes the flight at once and stops the spin that follows (Dylan, Dec 2026: the
		// tap was lost here, so a bonus spin took a second tap to stop)
		const flight = 520 * stateShellDerived.pace();
		for (let waited = 0; waited < flight && !stateShell.hurry; waited += 40) await waitForTimeout(40);
		hurryFromBats = stateShell.hurry;
		// Bats that left are done; the rest stay up until the reels stop.
		stateGame.flyingBats = stateGame.flyingBats.filter((bat) => bat.to);
	},
	bite: async (bookEvent: BookEventOfType<'bite'>) => {
		// The reveal that follows already has every zombie on its board. Here the zombies from
		// the last spin keep their cells over the spinning reels, and each new one lunges out of
		// the zombie that bit it (or rises where it stands, at the start of the bonus).
		const previous = lastBats;
		lastBats = bookEvent.zombies;
		if (stateShell.skipping) return;
		for (const zombie of previous) {
			const reelSymbol = stateGame.board[zombie.reel]?.reelState.symbols[zombie.row];
			if (reelSymbol) reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, hidden: true };
		}
		stateGame.flyingBats = bookEvent.zombies.map((zombie) => ({
			id: `${bookEvent.index}:${zombie.reel}:${zombie.row}`,
			from: zombie.from ?? { reel: zombie.reel, row: zombie.row },
			to: { reel: zombie.reel, row: zombie.row },
			multiplier: zombie.multiplier,
			still: !zombie.from,
			steady: true,
		}));
		if (bookEvent.zombies.some((zombie) => zombie.isNew)) {
			audio.play('sfx.wildland');
			await waitForTimeout(520 * stateShellDerived.pace());
		}
	},
	thunder: async (bookEvent: BookEventOfType<'thunder'>) => {
		// The reveal that follows already has every hammer on its board as a wild. Here the hammers
		// from the last spin hold their cells over the spinning reels with their new charge, and new
		// ones strike down where they land. The Thunder multiplier is all the charges added together.
		lastThunderIndex = bookEvent.index;
		lastBats = bookEvent.hammers;
		const total = bookEvent.hammers.reduce((sum, hammer) => sum + hammer.multiplier, 0);
		if (stateShell.skipping) {
			stateGame.thunderMult = total;
			return;
		}
		const zapped = bookEvent.hammers.filter((hammer) => hammer.zapped);
		const toBat = (hammer: (typeof bookEvent.hammers)[number]) => ({
			// one id per cell: a hammer that stays keeps its picture and only its number changes, with no second copy flashing
			id: `thunder:${hammer.reel}:${hammer.row}`,
			from: { reel: hammer.reel, row: hammer.row },
			to: { reel: hammer.reel, row: hammer.row },
			multiplier: hammer.multiplier,
			still: !hammer.isNew,
			steady: true,
		});
		if (zapped.length) {
			// the goat zaps in an extra hammer: his lightning comes down first, and the hammer, its number
			// and the new Thunder total only appear as it strikes
			const others = bookEvent.hammers.filter((hammer) => !hammer.zapped);
			stateGame.thunderMult = others.length ? others.reduce((sum, hammer) => sum + hammer.multiplier, 0) : stateGame.thunderMult;
			stateGame.flyingBats = others.map(toBat);
			stateShellDerived.react('win');
			stateGame.zapBolts = zapped.map((hammer) => ({ id: `zap:${bookEvent.index}:${hammer.reel}:${hammer.row}`, reel: hammer.reel, row: hammer.row }));
			await waitForTimeout(ZAP_REACH_MS * stateShellDerived.pace());
			setTimeout(() => (stateGame.zapBolts = []), 700 * stateShellDerived.pace());
		}
		stateGame.thunderMult = total;
		stateGame.flyingBats = bookEvent.hammers.map(toBat);
		if (bookEvent.hammers.some((hammer) => hammer.isNew)) {
			audio.play('sfx.wildland');
			await waitForTimeout(520 * stateShellDerived.pace());
		}
	},
	finalWin: async () => {
		// The balance is updated from the RGS when the round ends. A paid round under the banner size
		// (10x) closes with a short sound: a modest one under the bet, a bright one over it.
		const multiple = bookAmountToMultiple(stateBet.winBookEventAmount ?? 0);
		if (!game.audio?.oneWin && !stateShell.skipping && multiple > 0 && multiple < 10) audio.fx(multiple < 1 ? 'winlow' : 'winover');
	},
	stickyWilds: async (bookEvent: BookEventOfType<'stickyWilds'>) => {
		// Wicker Husband: the wilds already stuck stand still over the next spin's reels; new ones land with it
		whoAt = new Map(bookEvent.wilds.flatMap((wild) => (wild.who ? [[`${wild.reel}:${wild.row}`, wild.who] as const] : [])));
		if (bookEvent.family) {
			// Seven Dead Husbands: the seventh is seated, and every multiplier on the board doubles in front of you, one after another
			whoAt = new Map();
			if (!stateShell.skipping) { stateShellDerived.react('bigwin'); audio.fx('family'); stateShell.sign = game.familySign; await waitForTimeout(650 * stateShellDerived.pace()); }
			let doubled = 0;
			for (const wild of [...bookEvent.wilds].sort((a, b) => a.reel - b.reel || a.row - b.row)) {
				const reelSymbol = stateGame.board[wild.reel]?.reelState.symbols[wild.row];
				if (reelSymbol) { reelSymbol.rawSymbol = { name: 'W', wild: true, multiplier: wild.multiplier, who: wild.who }; if (!stateShell.skipping) { reelSymbol.symbolState = 'land'; audio.fx('multtick', 1 + 0.05 * doubled++); } }
				if (!stateShell.skipping) await waitForTimeout(170 * stateShellDerived.pace());
			}
			if (!stateShell.skipping) await waitForTimeout(900 * stateShellDerived.pace());
			stateShell.sign = undefined;
			return;
		}
		pourPotions = bookEvent.wilds.filter((wild) => !wild.isNew).map(({ reel, row, multiplier, who }) => ({ reel, row, multiplier, who }));
	},
	spots: async (bookEvent: BookEventOfType<'spots'>) => {
		// Cauldron Queen: the wilds of this spin leave their multipliers in their spots (components/SpotMark.svelte)
		stateGame.spots = bookEvent.spots;
	},
	slash: async (bookEvent: BookEventOfType<'slash'>) => {
		// Ribbit Ronin: he swings once, and the cuts cross the board from his side one after another. What a line runs through falls in two
		// and comes back as the spin's one symbol; then the spin pays. (The reveal before it showed the board as it landed.)
		const cellOf = (cell: Position) => stateGame.board[cell.reel]?.reelState.symbols[cell.row];
		const raw = { name: bookEvent.symbol } as RawSymbol;
		const multiAt = new Map((bookEvent.multis ?? []).map((m) => [`${m.reel}:${m.row}`, m.multiplier]));
		const turn = (cell: Position, popIn = false, golden = true) => {
			const reelSymbol = cellOf(cell);
			if (!reelSymbol) return;
			// (a golden cut's multipliers come with the golden cut, not with a plain one that crosses the same cell first)
			const multiplier = golden ? multiAt.get(`${cell.reel}:${cell.row}`) : undefined;
			const now = (multiplier ? { ...raw, multiplier, gold: true } : raw) as RawSymbol;
			reelSymbol.rawSymbol = { ...now, popIn };
			// (once: the symbol is drawn afresh as it wins, and must not pop up again there)
			if (popIn) setTimeout(() => { if (reelSymbol.rawSymbol.popIn) reelSymbol.rawSymbol = { ...now }; }, 200);
			reelSymbol.symbolState = 'static';
		};
		const all = bookEvent.cuts.flatMap((cut) => cut.cells);
		const grown = bookEvent.bonus ?? 0;
		const hang = (add: number) => { if (grown) stateShell.cutMeter = { value: grown, add, key: bookEvent.index + 1, beat: 0 }; };
		if (stateShell.skipping) {
			hang(0);
			return void all.forEach((cell) => turn(cell));
		}
		const pace = Math.max(0.55, stateShellDerived.pace());
		stateShell.slashing = true;
		stateShellDerived.react('slash');
		// the blade is where he strikes, read off his own film; a clock only where there is no film
		const hit = game.slash?.hit ?? 450;
		audio.fx('draw', Math.min(1.5, 1 / pace));
		const until = performance.now() + hit * pace + (characterFilm.on ? 450 : 0);
		while (performance.now() < until && !stateShell.skipping && !(characterFilm.on && (sprayClock.now?.() ?? 0) * 1000 >= hit)) await waitForTimeout(12);
		const CUT = 430 * pace; // one line, from his side to gone
		const FALL = 430 * pace; // one symbol, from cut to empty
		const done = new Set<string>();
		const coming: Promise<void>[] = [];
		const last = bookEvent.cuts.length - 1;
		for (const [n, cut] of bookEvent.cuts.entries()) {
			if (stateShell.skipping) break;
			const line = slashLine(cut.left, cut.right, stateGame.board.length);
			const golden = Boolean(cut.gold);
			if (golden && n) await waitForTimeout(240 * pace); // the last one is held back a beat
			if (golden && stateShell.skipping) break;
			slashFx.cut(line, golden ? CUT * 1.35 : CUT, golden);
			if (!(golden && audio.fx('goldslash')) && !audio.fx('slash', 0.94 + 0.05 * n)) audio.play('sfx.wildland', 0.94 + 0.05 * n);
			for (const cell of cut.cells) {
				const id = `${cell.reel}:${cell.row}`;
				if (done.has(id) && !(golden && multiAt.has(id))) continue;
				done.add(id);
				coming.push((async () => {
					// each one as the line gets to it, from his side
					await waitForTimeout(CUT * 0.3 * (1 - (cell.reel + 0.5) / stateGame.board.length));
					const reelSymbol = cellOf(cell);
					if (!reelSymbol || stateShell.skipping) return;
					if (slashFx.ready()) {
						slashFx.split(reelSymbol.rawSymbol.name, ...cellAt(cell), line, FALL);
						reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, sliced: true };
						await waitForTimeout(FALL * 0.82);
					}
					turn(cell, true, golden);
				})());
			}
			if (n < last) await waitForTimeout(210 * pace);
		}
		setTimeout(() => (stateShell.slashing = false), 260 * pace);
		await Promise.all(coming);
		if (stateShell.skipping) all.forEach((cell) => turn(cell));
		stateShell.slashing = false;
		audio.fx('turn');
		await waitForTimeout(300 * pace); // the new board is seen before it pays
		// the golden cut's multipliers, one after the other from the left, each multiplying what is there
		const multis = [...(bookEvent.multis ?? [])].sort((a, b) => a.reel - b.reel);
		let total = 1;
		for (const [n, multi] of multis.entries()) {
			if (stateShell.skipping) break;
			total *= multi.multiplier;
			const last = n === multis.length - 1;
			stateGame.cutMulti = { total, last };
			audio.fx('multi', 1 + 0.12 * n);
			await waitForTimeout((last ? 850 : 380) * Math.max(0.6, pace));
		}
		stateGame.cutMulti = null;
		// in the free spins it flies to the sign and is added to what hangs there, and that is what the spin pays by
		if (grown && multis.length) {
			hang(stateShell.skipping ? 0 : total);
			if (!stateShell.skipping) await waitForTimeout(760 * Math.max(0.6, pace));
		}
	},
	pressureWash: async (bookEvent: BookEventOfType<'pressureWash'>) => {
		// Full Service: she hoses each reel a washer landed on, left to right (game/washFx.ts); its cells turn wild under the foam, and
		// only then does the spin pay. In the free spins every wash moves the gauge on (shell/GaugeMeter.svelte).
		const gauge = game.wash?.gauge ?? [];
		const perStep = game.wash?.perStep ?? 1;
		const show = (level: number) => {
			if (!bookEvent.gauge) return;
			const least = gauge[Math.min(Math.floor(level / perStep), gauge.length - 1)];
			if (stateShell.gauge && least > stateShell.gauge.least && !stateShell.skipping) audio.fx('gauge');
			stateShell.gauge = { least, level };
		};
		const turn = (wash: (typeof bookEvent.washes)[number]) => {
			for (const [row, symbol] of (stateGame.board[wash.reel]?.reelState.symbols ?? []).entries())
				if (row > 0 && row <= numRowsShown) symbol.rawSymbol = { name: 'W', wild: true };
		};
		if (stateShell.skipping || bookEvent.start) {
			bookEvent.washes.forEach(turn);
			show(bookEvent.level);
			if (bookEvent.start && !stateShell.skipping) await waitForTimeout(650 * stateShellDerived.pace());
			return;
		}
		const pace = stateShellDerived.pace();
		// A bonus is landing on the same spin (or was bought): that moment is the bonus's, so the washers do it without her. The foam comes
		// down the reel by itself and she stays free to celebrate (Dylan, 31 Dec 2026: "don't have her spray the reel at the same time").
		const alone = bonusSpin;
		if (!alone) {
			if (stateShell.sprayDue || !stateShell.spraying) {
				stateShell.sprayDue = false;
				stateShell.spraying = true;
				stateShellDerived.react(game.wash?.clip ?? 'win');
			}
			// the water starts when her washer is up, read off her own clip; a clock only where there is no such clip
			const up = (game.nozzle?.from ?? game.nozzle?.hold[0] ?? 0.1) * 1000;
			const until = performance.now() + up * Math.max(0.5, stateShellDerived.pace()) + (characterFilm.on ? 400 : 0);
			while (performance.now() < until && !stateShell.skipping && !(characterFilm.on && (sprayClock.now?.() ?? 0) * 1000 >= up)) await waitForTimeout(16);
		}
		// one jet for every reel, all at once (Dylan, 31 Dec 2026), each a moment after the last so the foam lands one, two, three
		if (!alone && !audio.fx('spray', Math.min(1.6, 1 / Math.max(0.6, pace)))) audio.play('sfx.wildland', 0.8);
		const last = bookEvent.washes.length - 1;
		await Promise.all(bookEvent.washes.map(async (wash, n) => {
			await waitForTimeout(n * 170 * pace);
			const washed = washFx.wash(wash.reel, wash.multiplier, WASH_MS * pace * (alone ? 0.7 : 1), alone ? undefined : nozzleAt);
			await waitForTimeout(WASH_MS * 0.53 * pace * (alone ? 0.7 : 1));
			turn(wash);
			audio.fx('foam', 0.92 + 0.08 * n);
			setTimeout(() => audio.fx('mult', Math.min(1.5, 1 + 0.07 * Math.log2(wash.multiplier) + 0.06 * n)), 260 * pace);
			if (washFx.up(wash.reel)) stateGame.washed = [...stateGame.washed, wash.reel];
			// (the gauge at its last step stays there however many washes follow)
			show(Math.max(0, bookEvent.level - (last - n)));
			if (n === last) stateShell.spraying = false;
			await washed;
		}));
		stateShell.spraying = false;
		await waitForTimeout(160 * stateShellDerived.pace());
	},
	coverUp: async (bookEvent: BookEventOfType<'coverUp'>) => {
		// Bad Ink's Cover-Up (shell/CoverMeter.svelte). The maths lands covered colours as wild ink already, so this event has two
		// jobs: keep the meter (which colours are covered, which is next, the multiplier), and, on the spin a needle lands, ink over
		// the bottles of the colour it adds: he lunges at the board, each bottle is splashed and turns wild (the tiger on reel 1),
		// left to right, and only then does the spin pay.
		const was = stateShell.cover;
		const grew = Boolean(was) && bookEvent.multiplier > (was?.multiplier ?? 1);
		stateShell.cover = { covered: bookEvent.covered, fresh: bookEvent.new, multiplier: bookEvent.multiplier, grew, key: bookEvent.index + 1 };
		const turn = (change: (typeof bookEvent.changes)[number]) => {
			const reelSymbol = stateGame.board[change.reel]?.reelState.symbols[change.row];
			if (reelSymbol) reelSymbol.rawSymbol = change.symbol === 'W' ? { name: 'W', wild: true, multiplier: 1 } : { name: change.symbol };
			return reelSymbol;
		};
		if (stateShell.skipping) return void bookEvent.changes.forEach(turn);
		const pace = stateShellDerived.pace();
		if (bookEvent.start) return void (await waitForTimeout(650 * pace));
		if (bookEvent.new.length || grew) {
			stateShellDerived.react(game.coverUp?.clip ?? 'win');
			if (!audio.fx('needle')) audio.play('sfx.bonusland', 0.7);
			await waitForTimeout(420 * pace);
		}
		const cells = [...bookEvent.changes].sort((a, b) => a.reel - b.reel || a.row - b.row);
		// (a board full of one colour is not a slow march: the gap shrinks so the whole cover takes about a second)
		const gap = Math.max(35, Math.min(120, 1100 / Math.max(1, cells.length))) * pace;
		for (const [n, change] of cells.entries()) {
			const reelSymbol = turn(change);
			if (!reelSymbol) continue;
			potionFx.splash(...cellAt(change), SYMBOL_SIZE);
			reelSymbol.symbolState = 'land';
			if (n % 2 === 0) audio.play('sfx.wildland', 0.7);
			await waitForTimeout(gap);
		}
		if (cells.length || grew) await waitForTimeout(380 * pace);
	},
	power: async (bookEvent: BookEventOfType<'power'>) => {
		// Cauldron Queen: her next spell is a step stronger (shell/PowerMeter.svelte)
		stateShell.power = { now: bookEvent.power, was: bookEvent.was, key: bookEvent.index + 1 };
		if (bookEvent.power > bookEvent.was && !stateShell.skipping) await waitForTimeout(stateShell.turbo ? 200 : 420);
	},
	move: async (bookEvent: BookEventOfType<'move'>) => {
		// The character's named move, played as a small scene: the symbol flares and the name card slams in
		// as he winds up, then the move lands on the board cell by cell. The camera stays still.
		const cellOf = (cell: { reel: number; row: number }) => stateGame.board[cell.reel]?.reelState.symbols[cell.row];
		const turn = (cell: { reel: number; row: number }, raw: RawSymbol, lively = true) => {
			const reelSymbol = cellOf(cell);
			if (!reelSymbol) return;
			reelSymbol.rawSymbol = raw;
			if (lively) reelSymbol.symbolState = 'land';
		};
		const wildOf = (wild: { multiplier: number; who?: number }) => ({ name: 'W', wild: true, multiplier: wild.multiplier, who: wild.who }) as RawSymbol;
		if (stateShell.skipping) {
			for (const change of bookEvent.changes) turn(change, { name: change.name } as RawSymbol, false);
			for (const wild of bookEvent.wilds) turn(wild, wildOf(wild), false);
			return;
		}
		// On turbo, or after a press, only the reels go faster: the board settles, is seen for a moment, and then he does his
		// move at its own speed and the win follows it (Dylan, Dec 2026: at speed it was over before you saw it).
		// A press once the move has landed shortens what is left of it.
		const own = Boolean(game.character?.handOver);
		const quick = own ? (stateShell.turbo ? 0.85 : 1) : Math.max(0.35, stateShellDerived.pace());
		if (own) {
			const rushed = stateShell.turbo > 0 || stateShell.hurry;
			stateShell.hurry = false;
			if (rushed) await waitForTimeout(320);
			stateShell.hurry = false;
		}
		let landed = !own;
		const wait = async (ms: number) => {
			for (let left = ms * quick; left > 0 && !(stateShell.hurry && landed) && !stateShell.skipping; left -= 50) await waitForTimeout(Math.min(50, left));
		};
		// the effect runs across from his side, down the reel, or everywhere at once: the cells follow it
		const rising = game.moves?.[bookEvent.move]?.effect === 'goo'; // it fills the reel from the bottom
		const order = [...bookEvent.changes.map((change) => ({ ...change, raw: { name: change.name } as RawSymbol })), ...bookEvent.wilds.map((wild) => ({ ...wild, raw: wildOf(wild) }))].sort((a, b) =>
			(b.reel - a.reel) * (game.character?.side === 'left' ? -1 : 1) || (rising ? b.row - a.row : a.row - b.row),
		);
		const poison = game.moves?.[bookEvent.move]?.effect === 'toast';
		const cells = order.map(({ reel, row }) => ({ reel, row }));
		const scene = { id: bookEvent.move, power: bookEvent.power, key: ++moveKey, from: bookEvent.from, cells };
		const from = cellOf(bookEvent.from);
		if (from && !poison) from.symbolState = 'land';
		// a game with a sound for each move (game.audio.fx, by the move's symbol) stays quiet until the move lands
		const ownSound = Boolean(game.audio?.fx?.[bookEvent.move]);
		if (!ownSound) audio.play('sfx.bonusland');
		// he finishes what he is doing first, so one clip runs into the next
		if (game.character?.handOver) {
			await stateShellDerived.clipFree(1700 * quick);
			// the same move again before its clip is over (a hurried spin): it starts afresh
			if (stateShell.characterClip === bookEvent.move) {
				stateShell.characterClip = 'idle';
				await waitForTimeout(40);
			}
		}
		if (!poison) stateShell.move = { ...scene, phase: 'name' };
		await wait(260); // he is already winding up while the name lands
		if (!poison) stateShell.move = { ...scene, phase: 'wind' };
		const { windMs } = game.moves?.[bookEvent.move] ?? {};
		stateShellDerived.react(windMs ? (bookEvent.move as MoveClip) : 'bigwin');
		if (windMs) {
			// until his clip reaches the hit; a clip that never starts is not waited for longer than half a second more
			const limit = performance.now() + windMs * quick + 500;
			const start = performance.now();
			while (!(stateShell.hurry && landed) && !stateShell.skipping && performance.now() < limit) {
				const at = moveClock.id === bookEvent.move ? moveClock.now?.() : undefined;
				if (at === undefined ? performance.now() - start >= windMs * quick && performance.now() - start > 200 : at >= windMs - 20) break;
				await waitForTimeout(16);
			}
		} else await wait(850);
		stateShell.hurry = own ? false : stateShell.hurry;
		landed = true;
		if (poison) {
			// a drop for each, one after the other; it breaks, the symbol wilts, and the husband is there in its place
			audio.fx(bookEvent.move);
			await Promise.all(order.map(async (cell, i) => {
				await wait(150 * i);
				const reelSymbol = cellOf(cell);
				const glass = glassSpot();
				const [x, y] = cellAt(cell);
				if (stateShell.skipping) return turn(cell, cell.raw, false);
				await toastFx.throw(glass, { x, y }, SYMBOL_SIZE, 430 * quick);
				if (stateShell.skipping) return turn(cell, cell.raw, false);
				toastFx.splash({ x, y }, SYMBOL_SIZE, quick);
				if (reelSymbol) reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, wilt: true };
				await wait(240);
				if (!audio.fx('husband')) audio.play('sfx.wildland');
				turn(cell, { ...cell.raw, popIn: true });
			}));
			await wait(520);
			if (own) stateShell.hurry = false;
			return;
		}
		stateShell.move = { ...scene, phase: 'hit' };
		if (!audio.fx(bookEvent.move)) audio.play('sfx.wildland');
		await wait(MOVE_HIT.lead);
		const step = moveStep(order.length);
		for (const cell of order) {
			turn(cell, cell.raw);
			if (potionsOn() && cell.raw.name === 'W') potionFx.splash(...cellAt(cell), SYMBOL_SIZE);
			await wait(step);
		}
		await wait(MOVE_HIT.hold);
		stateShell.move = null;
		// the win that follows is shown in full too
		if (own) stateShell.hurry = false;
	},
	cauldronSync: async (bookEvent: BookEventOfType<'cauldronSync'>) => {
		// Cauldron Queen: the Cauldron bubbles and every potion on the board takes the highest multiplier
		const set = () => {
			for (const potion of bookEvent.potions) {
				const reelSymbol = stateGame.board[potion.reel]?.reelState.symbols[potion.row];
				if (reelSymbol) reelSymbol.rawSymbol = { ...reelSymbol.rawSymbol, multiplier: bookEvent.multiplier };
			}
		};
		if (stateShell.skipping) return set();
		const pace = stateShellDerived.pace();
		const cauldron = stateGame.board[bookEvent.cauldron.reel]?.reelState.symbols[bookEvent.cauldron.row];
		if (cauldron) cauldron.symbolState = 'land';
		if (potionsOn()) potionFx.sync(cellAt(bookEvent.cauldron), bookEvent.potions.map(cellAt), SYMBOL_SIZE);
		audio.play('sfx.wildland');
		await waitForTimeout(420 * pace);
		set();
		for (const potion of bookEvent.potions) {
			const reelSymbol = stateGame.board[potion.reel]?.reelState.symbols[potion.row];
			if (reelSymbol) reelSymbol.symbolState = 'land';
		}
		audio.play('sfx.win');
		await waitForTimeout(520 * pace);
	},
	brewSpin: async (bookEvent: BookEventOfType<'brewSpin'>, context: BookEventContext) => {
		// Cauldron Queen, Brewing: the shelf spins in empty but for the potions kept so far, the new ones, any
		// ingredients and the Cauldron; the counter reads BREWING
		stateShell.freeSpins = { current: bookEvent.spin, total: bookEvent.total, label: 'BREWING' };
		const reels = stateGame.board.length;
		const rows = stateGame.board[0]?.reelState.symbols.length ?? 6;
		const board: RawSymbol[][] = Array.from({ length: reels }, () => Array.from({ length: rows }, () => ({ name: 'X' })));
		for (const potion of bookEvent.potions) board[potion.reel][potion.row] = { name: 'W', wild: true, multiplier: potion.multiplier };
		for (const ingredient of bookEvent.ingredients) board[ingredient.reel][ingredient.row] = { name: 'I' };
		if (bookEvent.cauldron) board[bookEvent.cauldron.reel][bookEvent.cauldron.row] = { name: 'C' };
		const reveal = bookEventHandlerMap.reveal as unknown as (event: BookEventOfType<'reveal'>, context: BookEventContext) => Promise<void>;
		brewing = true;
		holdPotions(bookEvent.potions.filter((potion) => !potion.isNew));
		await reveal(
			{ index: bookEvent.index, type: 'reveal', board, paddingPositions: board.map(() => 0), anticipation: board.map(() => 0), gameType: 'freegame' },
			context,
		).finally(() => (brewing = false));
		if (stateShell.skipping) return;
		const pace = stateShellDerived.pace();
		if (potionsOn()) {
			bookEvent.potions.filter((potion) => potion.isNew).forEach((potion, i) => potionFx.splash(...cellAt(potion), SYMBOL_SIZE, i * 90));
			for (const potion of bookEvent.potions.filter((each) => !each.isNew)) potionFx.bubbles(...cellAt(potion), SYMBOL_SIZE, 2);
		}
		// ingredients: the potions beside each one bump up (or the Pouring spins go up by one)
		for (const ingredient of bookEvent.ingredients) {
			const cell = stateGame.board[ingredient.reel]?.reelState.symbols[ingredient.row];
			if (cell) cell.symbolState = 'land';
			for (const target of ingredient.boosted) {
				const reelSymbol = stateGame.board[target.reel]?.reelState.symbols[target.row];
				if (reelSymbol) reelSymbol.symbolState = 'land';
				if (potionsOn()) potionFx.boost(cellAt(ingredient), cellAt(target), SYMBOL_SIZE);
			}
			// an ingredient with no potion beside it adds a Pouring spin: it bursts in place
			if (potionsOn() && !ingredient.boosted.length) potionFx.splash(...cellAt(ingredient), SYMBOL_SIZE);
			audio.play('sfx.bonusland');
			await waitForTimeout(380 * pace);
		}
		if (bookEvent.cauldron) {
			const cell = stateGame.board[bookEvent.cauldron.reel]?.reelState.symbols[bookEvent.cauldron.row];
			if (cell) cell.symbolState = 'land';
			if (potionsOn()) potionFx.sync(cellAt(bookEvent.cauldron), bookEvent.potions.map(cellAt), SYMBOL_SIZE);
			audio.play('sfx.wildland');
			await waitForTimeout(500 * pace);
		}
	},
	roadSpecial: async (bookEvent: BookEventOfType<'roadSpecial'>) => {
		// Gear Jammer: no card. The reels are already turning; the truck itself shows what is coming (shell/Road.svelte)
		if (stateShell.skipping) return;
		const now = performance.now();
		const pace = Math.max(0.45, stateShellDerived.pace());
		const { kind } = bookEvent;
		stateRoad.act = { kind, at: now };
		if (kind === 'nitro' || kind === 'convoy') stateRoad.nitroUntil = now + 3200 * pace;
		if (kind === 'horn' || kind === 'convoy') {
			stateRoad.hornUntil = now + 900;
			tumbleBoard.honk();
		}
		if (!audio.fx(`call-${kind}`)) audio.play('sfx.bonusland');
		stateShellDerived.react(kind === 'horn' && game.character?.extras?.includes('honk') ? 'honk' : 'smallwin');
		// a press goes straight on to the reels
		for (let waited = 0; waited < 700 * pace && !stateShell.hurry; waited += 40) await waitForTimeout(40);
	},
	rigs: async (bookEvent: BookEventOfType<'rigs'>) => {
		// where the Big Rigs stand on the board that follows
		rigTotal = bookEvent.rigs.reduce((sum, rig) => sum + rig.value, 0);
		tumbleBoard.park(bookEvent.rigs);
	},
	fullLoad: async (bookEvent: BookEventOfType<'fullLoad'>) => {
		stateRoad.kick += 1;
		await tumbleBoard.change(bookEvent.positions, () => ({ name: bookEvent.symbol }), 'load');
	},
	towHook: async (bookEvent: BookEventOfType<'towHook'>) => {
		stateRoad.kick += 1;
		await tumbleBoard.tow(bookEvent.positions);
	},
	airHorn: async (bookEvent: BookEventOfType<'airHorn'>) => {
		if (stateShell.skipping) return;
		hornBlown = true;
		stateRoad.hornUntil = performance.now() + 650;
		stateRoad.kick += 1;
		tumbleBoard.honk();
		if (!audio.fx('horn')) audio.play('sfx.bonusland', 0.7);
		await tumbleBoard.rattle(bookEvent.positions);
	},
	hitch: async (bookEvent: BookEventOfType<'hitch'>) => {
		if (!stateShell.skipping) stateShellDerived.react('smallwin');
		if (bookEvent.nitro && !stateShell.skipping) stateRoad.nitroUntil = performance.now() + 2200;
		await tumbleBoard.hitch(bookEvent, (total) => tumbleBoard.setMult(total, true));
		stateRoad.kick += 1;
	},
	brewEnd: async (bookEvent: BookEventOfType<'brewEnd'>) => {
		// Cauldron Queen: Brewing is over; the potions stay put for every Pouring spin
		if (!stateShell.skipping) {
			audio.play('sfx.bonustrigger');
			await stateShellDerived.present({ type: 'title', name: 'Pouring', spins: bookEvent.totalFs, retrigger: false, spinsLabel: 'Pouring spins', line: 'The potions stay put while the reels spin under them' });
		}
		stateShell.freeSpins = { current: 0, total: bookEvent.totalFs, label: 'POURING' };
		pourPotions = bookEvent.potions.map(({ reel, row, multiplier }) => ({ reel, row, multiplier }));
	},
	createBonusSnapshot: async (bookEvent: BookEventOfType<'createBonusSnapshot'>) => {
		const { bookEvents } = bookEvent;
		const findLast = <T extends BookEvent['type']>(type: T) =>
			_.findLast(bookEvents, (event) => event.type === type) as BookEventOfType<T> | undefined;

		const trigger = findLast('freeSpinTrigger');
		const update = findLast('updateFreeSpin');
		const total = findLast('setTotalWin');

		if (trigger) {
			stateGame.gameType = 'freegame';
			stateShell.bonusTier = Math.min(trigger.positions.length, 5);
			stateShellDerived.setScene('bonus');
			clearBonusSymbols();
			stateShell.freeSpins = { current: 0, total: trigger.totalFs };
		}
		// Cauldron Queen: left during Pouring, so the kept potions and the POURING counter come back
		// Wicker Husband: the sticky wilds already on the board when the player left are held there again
		const stuck = findLast('stickyWilds');
		if (stuck && trigger) pourPotions = stuck.wilds.map(({ reel, row, multiplier, who }) => ({ reel, row, multiplier, who }));
		const brewed = findLast('brewEnd');
		if (brewed) {
			pourPotions = brewed.potions.map(({ reel, row, multiplier }) => ({ reel, row, multiplier }));
			stateShell.freeSpins = { current: 0, total: brewed.totalFs, label: 'POURING' };
		}
		// Ribbit Ronin: what his golden cuts had added up to hangs on its sign again
		if (game.slash?.meter && trigger) stateShell.cutMeter = { value: bookEvents.reduce((last, event) => (event.type === 'slash' && (event as BookEventOfType<'slash'>).bonus) || last, 1), add: 0, key: 0, beat: 0 };
		const strength = findLast('power');
		const washed = findLast('pressureWash');
		if (washed?.gauge && trigger) await playBookEvent({ ...washed, washes: [], start: true }, { bookEvents });
		const kept = findLast('spots');
		if (kept && trigger) stateGame.spots = kept.spots;
		if (strength && trigger) await playBookEvent({ ...strength, was: strength.power }, { bookEvents });
		if (update) await playBookEvent(update, { bookEvents });
		if (total) await playBookEvent(total, { bookEvents });
		// Captain Squawk: his grab level comes from the bonus size and every parrot seen so far, and the coins
		// held when the player left are back on the board (Dec 2026)
		if (game.grab && trigger) {
			startLevel = game.grab.startLevel[Math.min(Math.max(trigger.positions.length, 3), 5)] ?? 0;
			parrotsSeen = bookEvents
				.filter((event): event is BookEventOfType<'reveal'> => event.type === 'reveal' && (event as BookEventOfType<'reveal'>).gameType === 'freegame')
				.reduce((sum, reveal) => sum + reveal.board.flat().filter((symbol) => symbol?.name === 'P').length, 0);
			const coins = findLast('coinsHeld');
			stateGame.heldCoins = (coins?.coins ?? []).filter((coin) => !coin.isNew).map((coin) => ({ id: `coin:${coin.reel}:${coin.row}`, ...coin, isNew: false }));
			pendingCoins = [];
			showGrab();
		}
		// the last bat swarm before the player left: only remembers where the bats stand (nothing flies yet)
		const swarm = findLast('batSwarm');
		if (swarm) {
			lastBats = [];
			await playBookEvent(swarm, { bookEvents });
		}
	},
};
