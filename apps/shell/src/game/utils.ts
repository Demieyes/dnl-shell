import { noAlphaVideo } from '../shell/preload';
import { fileUrl } from './assets';
import { game, features, staysOn, BASE_MODE } from './gameConfig';
import { stateUrlDerived } from 'state-shared';
import { createPlayBookUtils } from 'utils-book';

import { SYMBOL_SIZE, REEL_PADDING } from './constants';
import type { Bet, BookEventOfType } from './typesBookEvent';
import { bookEventHandlerMap, newRound } from './bookEventHandlerMap';
import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';

export const { playBookEvent, playBookEvents } = createPlayBookUtils({ bookEventHandlerMap });

export const playBet = async (bet: Bet) => {
	stateShell.spinWin = 0;
	// (hurry is not cleared here: a tap made while the result was still on its way belongs to this round)
	newRound();
	const last = [...bet.state].reverse().find((event) => event.type === 'finalWin');
	stateShell.roundWin = last && 'amount' in last ? last.amount : 0;
	// the max win's clips are big and rare: fetched as its round starts, so they are there when it goes off
	if (bet.state.some((event) => event.type === 'wincap')) for (const name of game.winShow?.hero ?? []) { const url = fileUrl(`character/${name}.${noAlphaVideo ? 'webp' : 'webm'}`); if (url) void fetch(url).then((file) => file.blob()).catch(() => undefined); }
	await playBookEvents(bet.state);
	stateShell.canStop = false;
	stateShell.hurry = false;
	// five main-game spins in a row with nothing: the character is let down
	stateShell.deadSpins = stateShell.roundWin === 0 ? stateShell.deadSpins + 1 : 0;
	if (stateShell.deadSpins >= 5) {
		stateShell.deadSpins = 0;
		stateShellDerived.react('letdown');
	}
	// one buy, one round: what was bought is let go when its round is over, or the next press of Spin would buy it again at
	// full price (Dylan, 28 Dec 2026). An enhancer (kind 'chance') is meant to stay on and does; so does a replay's own mode.
	if (!stateUrlDerived.replay() && features.some((feature) => feature.mode === stateShell.armedMode && !staysOn(feature))) stateShellDerived.arm(BASE_MODE);
};

// A round interrupted part-way (a reload during a bonus) resumes from the event
// the RGS last recorded. Events before it that carry state are replayed silently.
// batSwarm: the bats standing on the board when the player left, so they fly on from there (Vampire Husband, Dec 2026)
// coinsHeld and reveal: Captain Squawk's held coins and the parrots seen so far, which set his grab level
// brewEnd: Cauldron Queen's potions kept for Pouring (a Brewing spin carries its whole shelf, so it needs nothing)
// yardStart, yardSpin, yardWheel: Dice Yard's nests, and the egg spins used and left
const EVENTS_KEPT_FOR_SNAPSHOT = ['freeSpinTrigger', 'updateFreeSpin', 'setTotalWin', 'batSwarm', 'coinsHeld', 'reveal', 'brewEnd', 'stickyWilds', 'power', 'spots', 'pressureWash', 'diceRoll', 'diceGrab', 'yardStart', 'yardSpin', 'yardWheel', 'yardFull'];

export const convertToResumableBet = (betToResume: Bet): Bet => {
	const resumingIndex = Number(betToResume.event);
	const before = betToResume.state.filter((_, index) => index < resumingIndex);
	const after = betToResume.state.filter((_, index) => index >= resumingIndex);
	const snapshot: BookEventOfType<'createBonusSnapshot'> = {
		index: 0,
		type: 'createBonusSnapshot',
		bookEvents: before.filter((bookEvent) => EVENTS_KEPT_FOR_SNAPSHOT.includes(bookEvent.type)),
	};
	return { ...betToResume, state: [snapshot, ...after] };
};

export const getSymbolX = (reelIndex: number) => SYMBOL_SIZE * (reelIndex + REEL_PADDING);
