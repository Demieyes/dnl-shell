import { createEventEmitter } from 'utils-event-emitter';

import type { RawSymbol, Position } from './types';

export type EmitterEvent =
	// state machine
	| { type: 'bet' }
	| { type: 'autoBet' }
	| { type: 'resumeBet' }
	// board
	| { type: 'boardStop' }
	| { type: 'boardSettle'; board: RawSymbol[][] }
	| { type: 'boardWithAnimateSymbols'; symbolPositions: Position[]; amount?: number };

export const { eventEmitter } = createEventEmitter<EmitterEvent>();
