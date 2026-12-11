// One place that joins the game definition (games/<id>/game.js) with the
// front-end config the Math SDK writes (games/<id>/math/config_fe.json).
import game from '$game';
import mathConfig from '$gameMath';

import type { FeatureDefinition } from './gameTypes';

export type RawSymbol = {
	name: string;
	multiplier?: number;
	scatter?: boolean;
	wild?: boolean;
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

export const features = game.features
	.slice()
	.sort((a, b) => a.slot - b.slot)
	.map((feature) => ({ ...feature, cost: getMode(feature.mode).cost }));

// Checked at start-up so a game definition that names a mode the maths does not
// have fails loudly instead of selling a feature that cannot be played.
export const configProblems: string[] = [
	...game.features
		.filter((feature) => !(feature.mode in math.betModes))
		.map((feature) => `Feature "${feature.name}" uses bet mode "${feature.mode}", which the maths does not define.`),
	...(modes.some((mode) => mode.maxWin !== game.questionnaire.maxWin)
		? [`Max win in game.js (${game.questionnaire.maxWin}x) does not match the maths for every mode.`]
		: []),
	...(game.features.length > 6 ? ['A game has at most six feature slots.'] : []),
];

export const numReels = math.numReels;
export const numRows = math.numRows[0];
export const paylines = Object.values(math.paylines || {});
export const paddingReels = math.paddingReels as Record<'basegame' | 'freegame', RawSymbol[][]>;
export const maxWin = game.questionnaire.maxWin;

export { game };
