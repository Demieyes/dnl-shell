import { type SpinningReelSymbolState } from 'utils-slots';

export type { RawSymbol } from './gameConfig';

export type GameType = 'basegame' | 'freegame';
export type SymbolState = SpinningReelSymbolState | 'win' | 'postWinStatic';
export type Position = { reel: number; row: number };
