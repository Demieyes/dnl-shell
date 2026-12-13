import _ from 'lodash';

import { checkIsMultipleRevealEvents } from 'utils-book';
import { createPrimaryMachines, createIntermediateMachines, createGameActor } from 'utils-xstate';

import type { Bet } from './typesBookEvent';
import { playBet, convertToResumableBet } from './utils';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { paddingReels, game } from './gameConfig';
import { tumbleBoard } from './stateTumble.svelte';
import { stateShell } from '../shell/stateShell.svelte';
import { audio } from '../shell/audio';

const primaryMachines = createPrimaryMachines<Bet>({
	onResumeGameActive: (betToResume) => convertToResumableBet(betToResume),
	onResumeGameInactive: (betToResume) => {
		const lastReveal = _.findLast(betToResume.state, (bookEvent) => bookEvent?.type === 'reveal');
		if (lastReveal && lastReveal.type === 'reveal') {
			stateGameDerived.enhancedBoard.settle(lastReveal.board);
		}
	},
	onNewGameStart: async () => {
		stateShell.spinWin = 0;
		stateShell.spins += 1;
		// a tumbling board drops out at once and the new one falls in when the result arrives
		if (game.board?.kind === 'tumble') return tumbleBoard.clear();
		// At the fastest speed the reels skip the wind-up.
		if (stateShell.turbo === 2) return;
		await stateGameDerived.enhancedBoard.preSpin({
			paddingBoard: paddingReels[stateGame.gameType],
		});
	},
	onNewGameError: () => (game.board?.kind === 'tumble' ? tumbleBoard.restore() : stateGameDerived.enhancedBoard.settle()),
	onPlayGame: async (bet) => await playBet(bet),
	checkIsBonusGame: (bet) => checkIsMultipleRevealEvents({ bookEvents: bet.state }),
});

const intermediateMachines = createIntermediateMachines(primaryMachines);

export const gameActor = createGameActor(intermediateMachines);
