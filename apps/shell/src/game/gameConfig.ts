// One place that joins the game definition (games/<id>/game.js) with the
// front-end config the Math SDK writes (games/<id>/math/config_fe.json).
import { stateBet } from 'state-shared';

import game from '$game';
import mathConfig from '$gameMath';
import modeStatsFile from '$gameStats';
import { LADDER, type LadderSlot } from '$ladder';

import type { FeatureDefinition } from './gameTypes';

export type RawSymbol = {
	name: string;
	multiplier?: number;
	/** Seven Dead Husbands: which of the seven this wild is (1 to 7). */
	who?: number;
	/** Captain Squawk: a gold coin's value, x the bet. */
	prize?: number;
	/** Captain Squawk: the parrot that grabs the coins. */
	collector?: boolean;
	scatter?: boolean;
	wild?: boolean;
	/** Set by the shell while a walking wild has lifted off this cell. */
	hidden?: boolean;
	/** Set by the shell while this cell's cut symbol falls away (slashFx.ts): the cell is empty until its new symbol comes in. */
	sliced?: boolean;
	/** Set by the shell: poisoned, this symbol wilts away (Seven Dead Husbands). */
	wilt?: boolean;
	/** Set by the shell: the symbol pops up in its cell. */
	popIn?: boolean;
	/** Ribbit Ronin's Golden Cut: this symbol carries its multiplier on a gold plate. */
	gold?: boolean;
	/** Set by the shell while the goat's lightning burns this symbol away. */
	crisp?: boolean;
};

type MathSymbol = { paytable?: Record<string, number>[] | null; special_properties?: string[] };
type MathBetMode = { cost: number; feature: boolean; buyBonus: boolean; rtp: number; max_win: number };
type MathConfig = {
	gameID: string;
	rtp: number;
	numReels: number;
	numRows: number[];
	betModes: Record<string, MathBetMode>;
	paylines?: Record<string, number[]>;
	symbols: Record<string, MathSymbol>[] | Record<string, MathSymbol>;
	paddingReels: Record<string, RawSymbol[][]>;
};

const math = mathConfig as unknown as MathConfig;

const symbolEntries: [string, MathSymbol][] = Array.isArray(math.symbols)
	? math.symbols.flatMap((entry) => Object.entries(entry))
	: Object.entries(math.symbols);

const order = (name: string) =>
	(name.startsWith('H') ? 0 : name.startsWith('L') ? 100 : 200) + Number(name.slice(1) || 0);

export type SymbolInfo = {
	name: string;
	group: 'high' | 'low' | 'special';
	/** kind (symbols on a line) -> pay as a multiple of the bet */
	pays: { kind: number; pay: number }[];
	wild: boolean;
	bonus: boolean;
};

export const symbols: SymbolInfo[] = symbolEntries
	.map(([name, value]) => ({
		name,
		group: (name.startsWith('H') ? 'high' : name.startsWith('L') ? 'low' : 'special') as SymbolInfo['group'],
		pays: (value.paytable || [])
			.flatMap((row) => Object.entries(row).map(([kind, pay]) => ({ kind: Number(kind), pay })))
			.sort((a, b) => b.kind - a.kind),
		wild: Boolean(value.special_properties?.includes('wild')),
		bonus: Boolean(value.special_properties?.includes('scatter')),
	}))
	.sort((a, b) => order(a.name) - order(b.name));

export const symbolIds = symbols.map((symbol) => symbol.name);

export type Mode = {
	key: string;
	cost: number;
	rtp: number;
	maxWin: number;
	feature?: FeatureDefinition;
};

const featureByMode = new Map(game.features.map((feature) => [feature.mode, feature]));

export const modes: Mode[] = Object.entries(math.betModes).map(([key, value]) => ({
	key,
	cost: value.cost,
	rtp: value.rtp,
	maxWin: value.max_win,
	feature: featureByMode.get(key),
}));

export const BASE_MODE = 'base';
export const getMode = (key: string) =>
	modes.find((mode) => mode.key.toLowerCase() === key.toLowerCase()) ?? modes[0];

const ladderBySlot = new Map(LADDER.map((entry) => [entry.slot, entry]));

/** The game's features, each joined to its ladder slot. The cost shown and charged is the maths' own. */
export const features = game.features
	.slice()
	.sort((a, b) => a.slot - b.slot)
	.map((feature) => ({
		...feature,
		kind: feature.kind ?? (ladderBySlot.get(feature.slot) as LadderSlot).kind,
		ladderCost: (ladderBySlot.get(feature.slot) as LadderSlot).cost,
		cost: getMode(feature.mode).cost,
	}));

export type Feature = (typeof features)[number];

/** Ladder slots this game has not filled. Shown as empty cards on the dev server only. */
export const emptyLadderSlots = LADDER.filter((entry) => !game.features.some((feature) => feature.slot === entry.slot));

/** Odds per bet mode, computed from the maths by tools/export-dev-books.py. */
export type ModeStats = { profitChance: number; anyBonusOneIn: number | null; maxWinOneIn: number | null; rounds: number };
const modeStats = modeStatsFile as unknown as Record<string, ModeStats>;
export const getModeStats = (key: string): ModeStats | undefined => modeStats[key.toLowerCase()];

// Checked at start-up so a game definition that names a mode the maths does not
// have fails loudly instead of selling a feature that cannot be played.
export const configProblems: string[] = [
	...game.features
		.filter((feature) => !(feature.mode in math.betModes))
		.map((feature) => `Feature "${feature.name}" uses bet mode "${feature.mode}", which the maths does not define.`),
	...(modes.some((mode) => mode.maxWin !== game.questionnaire.maxWin)
		? [`Max win in game.js (${game.questionnaire.maxWin}x) does not match the maths for every mode.`]
		: []),
	...(game.strictLadder === false
		? []
		: features
				.filter((feature) => feature.mode in math.betModes && feature.cost !== feature.ladderCost)
				.map((feature) => `"${feature.name}" costs ${feature.cost}x in the maths; ladder slot ${feature.slot} is ${feature.ladderCost}x.`)),
	...(new Set(game.features.map((feature) => feature.slot)).size !== game.features.length
		? ['Two features use the same ladder slot.']
		: []),
];

export const numReels = math.numReels;
export const numRows = math.numRows[0];
export const paylines = Object.values(math.paylines || {});
export const paddingReels = math.paddingReels as Record<'basegame' | 'freegame', RawSymbol[][]>;
/** What the reels show while they spin. A one-spin feature can never start a bonus, so no bonus symbol rolls past in it. */
export const spinPadding = (gameType: 'basegame' | 'freegame') =>
	paddingReels[gameType === 'basegame' && features.find((feature) => feature.mode === stateBet.activeBetModeKey?.toLowerCase())?.kind === 'spin' ? 'freegame' : gameType];
export const maxWin = game.questionnaire.maxWin;

export { game };

/** the drawn effects this game's moves use: only these are built */
export const moveEffects = Object.values(game.moves ?? {}).map((move) => move.effect as string);
