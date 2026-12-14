import type { BetType } from 'rgs-requests';

import type { RawSymbol, GameType, Position } from './types';

// Events written by the Math SDK's lines games. A new maths model adds its
// events here and a handler for each in bookEventHandlerMap.ts.
type Reveal = {
	index: number;
	type: 'reveal';
	board: RawSymbol[][];
	paddingPositions: number[];
	anticipation: number[];
	gameType: GameType;
};
type WinInfo = {
	index: number;
	type: 'winInfo';
	totalWin: number;
	wins: { symbol: string; kind: number; win: number; positions: Position[] }[];
};
type SetWin = { index: number; type: 'setWin'; amount: number; winLevel: number };
type SetTotalWin = { index: number; type: 'setTotalWin'; amount: number };
type FinalWin = { index: number; type: 'finalWin'; amount: number };
type WinCap = { index: number; type: 'wincap'; amount: number };
type FreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
};
type FreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
};
type UpdateFreeSpin = { index: number; type: 'updateFreeSpin'; amount: number; total: number };
type FreeSpinEnd = { index: number; type: 'freeSpinEnd'; amount: number; winLevel: number };
// Walking wilds (Vampire Husband's bats). Sent before a reveal; the reveal's board already
// has the bats on it as wilds, so a game that ignores this event still pays correctly.
// Zombie Bride: every zombie wild on this spin. A new one that was bitten into being carries
// `from`, the cell of the zombie that bit it.
type Bite = {
	index: number;
	type: 'bite';
	zombies: { reel: number; row: number; multiplier: number; isNew: boolean; from?: { reel: number; row: number } }[];
};

// Goat of Valhalla: every thunder hammer on this spin and its charge. Hammers stick where they land;
// the Thunder multiplier for the spin is all their charges added together.
type Thunder = {
	index: number;
	type: 'thunder';
	hammers: { reel: number; row: number; multiplier: number; isNew: boolean; zapped?: boolean }[];
};

// Goat of Valhalla: before a regular spin's reveal, the goat zaps these wilds onto the board.
type GoatZap = {
	index: number;
	type: 'goatZap';
	wilds: { reel: number; row: number; multiplier: number }[];
	multiplier: number;
};

type BatSwarm = {
	index: number;
	type: 'batSwarm';
	bats: { reel: number; row: number; multiplier: number; isNew: boolean }[];
};
// Tumbling games (Dumpster Fire). Rows count the padding row. newSymbols[reel][0] becomes the symbol
// waiting above that column; the one that waited there falls in first.
type TumbleBoard = { index: number; type: 'tumbleBoard'; newSymbols: RawSymbol[][]; explodingSymbols: Position[] };
type UpdateTumbleWin = { index: number; type: 'updateTumbleWin'; amount: number };
type UpdateGlobalMult = { index: number; type: 'updateGlobalMult'; globalMult: number };
type FireBoost = { index: number; type: 'fireBoost'; cans: (Position & { value: number })[]; from: number; globalMult: number };
// Made by the shell when a round is resumed part-way through a bonus.
type CreateBonusSnapshot = { index: number; type: 'createBonusSnapshot'; bookEvents: BookEvent[] };

export type BookEvent =
	| Reveal
	| WinInfo
	| SetWin
	| SetTotalWin
	| FinalWin
	| WinCap
	| FreeSpinTrigger
	| FreeSpinRetrigger
	| UpdateFreeSpin
	| FreeSpinEnd
	| BatSwarm
	| TumbleBoard
	| UpdateTumbleWin
	| UpdateGlobalMult
	| FireBoost
	| Bite
	| Thunder
	| GoatZap
	| CreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
