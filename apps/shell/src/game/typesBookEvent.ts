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

// Captain Squawk: before a free spin's reveal, every gold coin held on the board (they stay until the
// free spins end) and its value x the bet; isNew marks the ones that landed on this spin.
type CoinsHeld = {
	index: number;
	type: 'coinsHeld';
	coins: { reel: number; row: number; prize: number; isNew: boolean }[];
};

// Captain Squawk: after a reveal, each parrot in turn grabs every coin, times the grab multiplier it
// landed on. amount and the parrots' amounts are x the bet x 100 (book units). The grab level may go
// up part-way (levelFrom -> levelTo; in the free spins only).
type SquawkGrab = {
	index: number;
	type: 'squawkGrab';
	parrots: { reel: number; row: number; multiplier: number; amount: number }[];
	coins: { reel: number; row: number; prize: number }[];
	levelFrom: number;
	levelTo: number;
	amount: number;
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
// Scatter template: bombs on the board when a winning tumble sequence ends multiply its win (in free spins they add
// to the bomb total, which multiplies); a bonus that starts with super bonus symbols pays their prize at once.
type BombBlast = { index: number; type: 'bombBlast'; bombs: (Position & { value: number })[]; add: number; total: number; keep?: boolean; from: number; to: number };
/** God of Dice: 1 to 4 dice thrown over the board, read side by side (`value`); in a bonus every roll adds to `total` */
type DiceRoll = { index: number; type: 'diceRoll'; dice: number[]; total: number; /** the one roll at the end of a bonus */ final: boolean; from: number; to: number };
type DiceGrab = { index: number; type: 'diceGrab'; positions: Position[]; /** dice he now holds */ count: number; /** free spins there now are in all */ spins: number };
type BombTotal = { index: number; type: 'bombTotal'; total: number };
type SuperScatter = { index: number; type: 'superScatter'; positions: Position[]; count: number; amount: number };
// Made by the shell when a round is resumed part-way through a bonus.
// Wicker Husband: he plays a named move; `from` is the move symbol (it turns wild), `wilds` those made or raised
type Move = {
	index: number;
	type: 'move';
	move: string;
	from: Position;
	wilds: (Position & { multiplier: number })[];
	changes: (Position & { name: string })[];
	/** Cauldron Queen: how strong the spell is, 1 to 5 */
	power?: number;
};
// Cauldron Queen's bonus: how strong her next spell is, sent as the bonus opens and after each one
type Power = { index: number; type: 'power'; power: number; was: number };
// Bad Ink's Cover-Up: the bottle colours covered in ink so far and the ones this event adds; the cells of this board that the
// new colour turns into wild ink (the tiger on reel 1); the free spins' win multiplier (it grows once all five are covered).
// start: the colours a bonus opens with, before its first spin.
// Full Service: she hoses the reels a washer landed on; each is wild with its multiplier until the spin ends. In the free spins
// `gauge` is the least multiplier a wash gives from here on and `level` its step; `start` opens the bonus with no washes
type PressureWash = { index: number; type: 'pressureWash'; washes: (Position & { multiplier: number })[]; gauge: number; level: number; start: boolean };
type CoverUp = { index: number; type: 'coverUp'; covered: string[]; new: string[]; changes: (Position & { symbol: string })[]; multiplier: number; start: boolean };
// Cauldron Queen's bonus: the multiplier every spot remembers; the next wild that lands there adds to it
type Spots = { index: number; type: 'spots'; spots: (Position & { multiplier: number })[] };
// Wicker Husband: every sticky wild on the board this spin; isNew marks those that just landed (or grew)
type StickyWilds = { index: number; type: 'stickyWilds'; wilds: (Position & { multiplier: number; isNew: boolean })[] };
// Cauldron Queen: the Cauldron brings every potion on the board up to the highest multiplier
type CauldronSync = { index: number; type: 'cauldronSync'; cauldron: Position; multiplier: number; potions: Position[] };
// one Brewing spin: the shelf after it, the ingredients that landed (who they boosted) and the Cauldron if one landed
type BrewSpin = {
	index: number;
	type: 'brewSpin';
	spin: number;
	total: number;
	potions: (Position & { multiplier: number; isNew: boolean })[];
	ingredients: (Position & { boost: number; boosted: Position[]; extraSpin: boolean })[];
	cauldron: Position | null;
	pourSpins: number;
};
// Brewing is over: the potions stay as wilds for every Pouring spin
type BrewEnd = { index: number; type: 'brewEnd'; totalFs: number; potions: (Position & { multiplier: number })[] };
// Gear Jammer. roadSpecial comes before the reveal of a special spin; fullLoad, towHook and airHorn as each one works; hitch as
// the Big Rig (R, one cell or 2x2) adds the numbers of the loaded wilds (W) to its own: they are plain wilds (P) from then on.
type RoadSpecial = { index: number; type: 'roadSpecial'; kind: 'horn' | 'nitro' | 'hook' | 'load' | 'convoy' };
type FullLoad = { index: number; type: 'fullLoad'; symbol: string; positions: Position[] };
type TowHook = { index: number; type: 'towHook'; positions: (Position & { value: number })[] };
type AirHorn = { index: number; type: 'airHorn'; symbols: string[]; positions: Position[] };
type Rigs = { index: number; type: 'rigs'; rigs: { id: number; cells: Position[]; value: number }[] };
type Hitch = { index: number; type: 'hitch'; loads: (Position & { value: number; rig: number })[]; rigs: { id: number; start: number; total: number; cells: Position[] }[]; nitro: boolean };
// Dice Yard's bonus: eggs double the nests they land on, a wheel helps, then coins pay times their nest (game/yard.svelte.ts). Amounts are book units.
type YardStart = { index: number; type: 'yardStart'; tier: 'bonus' | 'super'; spins: number; tiles: (Position & { mult: number })[] };
type YardSpin = { index: number; type: 'yardSpin'; eggs: (Position & { mult: number })[]; addedSpins: number; spinsLeft: number };
type YardWheel = { index: number; type: 'yardWheel'; prize: 'spins' | 'eggs' | 'double'; tiles: (Position & { mult: number })[]; spinsLeft: number };
/** Hen Stampede: the cells the hens turn into white dice, and what a golden hen multiplies the win by (1: no golden hen). */
type YardHens = { index: number; type: 'yardHens'; wilds: Position[]; mult: number };
/** Bumper Crop: every nest on the board shows this number, over the main game's reels. */
type YardFull = { index: number; type: 'yardFull'; mult: number };
type YardCoins = { index: number; type: 'yardCoins'; coins: (Position & { mult: number; coin: number; win: number })[] };
type CreateBonusSnapshot = { index: number; type: 'createBonusSnapshot'; bookEvents: BookEvent[] };

export type BookEvent =
	| YardStart
	| YardSpin
	| YardWheel
	| YardCoins
	| YardFull
	| YardHens
	| RoadSpecial
	| Rigs
	| FullLoad
	| TowHook
	| AirHorn
	| Hitch
	| StickyWilds
	| Power
	| CoverUp
	| PressureWash
	| Spots
	| Move
	| CauldronSync
	| BrewSpin
	| BrewEnd
	| BombBlast
	| DiceRoll
	| DiceGrab
	| BombTotal
	| SuperScatter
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
	| CoinsHeld
	| SquawkGrab
	| CreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
