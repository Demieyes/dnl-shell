// What the shell does for each event in a book. This is where the DNL bonus
// flow lives: title card, scene change, win banners, summary card.
import _ from 'lodash';

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet } from 'state-shared';
import { sequence } from 'utils-shared/sequence';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { playBookEvent } from './utils';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { game, features, paddingReels } from './gameConfig';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
import { bookAmountToMultiple } from '../shell/format';
import { audio } from '../shell/audio';

const animateSymbols = (positions: Position[]) =>
	eventEmitter.broadcastAsync({ type: 'boardWithAnimateSymbols', symbolPositions: positions });

const armedPurchase = () =>
	features.find((feature) => feature.mode === stateShell.armedMode && feature.kind !== 'chance');
const armedFeatureSlot = () => armedPurchase()?.slot;

export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		// In a bonus the RGS is told which spin the player has reached, so a reload resumes there.
		if (checkIsMultipleRevealEvents({ bookEvents })) recordBookEvent({ bookEvent });

		stateGame.gameType = bookEvent.gameType;
		stateShell.spinWin = 0;
		stateShell.canStop = !stateShellDerived.jurisdiction().disabledSlamstop;
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: bookEvent,
			paddingBoard: paddingReels[bookEvent.gameType],
		});
		stateShell.canStop = false;
	},
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		await sequence(bookEvent.wins, async (win) => {
			audio.play('sfx.win');
			await animateSymbols(win.positions);
		});
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		stateShell.spinWin = bookEvent.amount;
		const multiple = bookAmountToMultiple(bookEvent.amount);
		// House rule: on a bought round a win is only celebrated from twice the price paid.
		const price = armedPurchase()?.cost ?? 0;
		const tier = multiple >= price * 2 ? stateShellDerived.tierForMultiple(multiple) : null;
		if (tier) {
			stateShellDerived.react(['nice', 'amazing'].includes(tier) ? 'win' : 'bigwin');
			await stateShellDerived.present({ type: 'banner', tier, amount: bookEvent.amount });
		} else {
			await waitForTimeout(450 * stateShellDerived.pace());
		}
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	wincap: async () => {
		// The max-win banner is raised by setWin; nothing more to show.
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		const spunIn = !armedFeatureSlot();
		if (spunIn) {
			// A bonus that lands during play ends autoplay and starts at normal speed.
			stateBet.autoSpinsCounter = 0;
			stateShellDerived.setTurbo(0);
		}
		audio.play('sfx.bonustrigger');
		stateShellDerived.react('bonus');
		await animateSymbols(bookEvent.positions);
		await stateShellDerived.present({
			type: 'title',
			name: game.bonus.tiers?.[bookEvent.positions.length] ?? game.bonus.name,
			spins: bookEvent.totalFs,
			retrigger: false,
			featureSlot: armedFeatureSlot(),
		});
		stateGame.gameType = 'freegame';
		stateShellDerived.setScene('bonus');
		stateShell.freeSpins = { current: 0, total: bookEvent.totalFs };
		await waitForTimeout(500);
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
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		stateShell.freeSpins = { current: bookEvent.amount + 1, total: bookEvent.total };
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		// The game does not return on its own: the summary waits for the player.
		await stateShellDerived.present({ type: 'summary', amount: bookEvent.amount });
		stateGame.gameType = 'basegame';
		stateShell.freeSpins = null;
		stateShellDerived.setScene('base');
		await waitForTimeout(500);
	},
	batSwarm: async (bookEvent: BookEventOfType<'batSwarm'>) => {
		// The bats are already on the board of the reveal that follows. Until the walk is
		// animated, a new bat is marked by its sound and the character's reaction.
		if (bookEvent.bats.some((bat) => bat.isNew)) {
			audio.play('sfx.wildland');
			stateShellDerived.react('win');
		}
	},
	finalWin: async () => {
		// The balance is updated from the RGS when the round ends.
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
			stateShellDerived.setScene('bonus');
			stateShell.freeSpins = { current: 0, total: trigger.totalFs };
		}
		if (update) await playBookEvent(update, { bookEvents });
		if (total) await playBookEvent(total, { bookEvents });
	},
};
