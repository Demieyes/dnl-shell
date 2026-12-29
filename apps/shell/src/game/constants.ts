import _ from 'lodash';

import { game, numReels, numRows, paddingReels } from './gameConfig';
import type { RawSymbol, SymbolState } from './types';

export const SYMBOL_SIZE = 150;
export const REEL_PADDING = 0.5;

export const BOARD_DIMENSIONS = { x: numReels, y: numRows };
export const BOARD_SIZES = {
	width: SYMBOL_SIZE * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

// The frame art has a 100 px side and 90 px top and bottom border around a reel window of
// 240 px a symbol (manifest/slots.js), so the border keeps its thickness whatever the rows.
export const FRAME_SIZES = {
	width: (BOARD_SIZES.width * 1400) / 1200,
	height: BOARD_SIZES.height + (SYMBOL_SIZE * 180) / 240,
};

// The board shown before the first spin: the top of each base-game reel strip,
// with one symbol of padding above and below.
export const INITIAL_BOARD: RawSymbol[][] = _.range(numReels).map((reelIndex) =>
	paddingReels.basegame[reelIndex].slice(0, numRows + 2).map((symbol) => ({ name: symbol.name })),
);

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

export const MAIN_SIZES_MAP = {
	desktop: { width: 1600, height: 900 },
	landscape: { width: 1600, height: 900 },
	tablet: { width: 1200, height: 1200 },
	portrait: { width: 900, height: 1600 },
};

/** Where the centre of the board sits in each layout, in main-layout units. */
// On wide screens the board is as tall as Vampire Bride's: the frame runs from just under the
// top of the screen to just above the control bar (about three quarters of the height), so
// a board of any number of rows is scaled to that height. A wider board is scaled to fit the
// upright layouts.
const tallFit = Math.min(1.1, 3.82 / numRows);
const wideFit = Math.min(1, 5 / numReels);
const STANDARD_PLACEMENT = {
	desktop: { x: 800, y: 410, scale: Math.min(tallFit, wideFit * 1.2) },
	landscape: { x: 800, y: 396, scale: Math.min(tallFit, wideFit * 1.2) },
	tablet: { x: 600, y: 520, scale: 1.2 * Math.min(tallFit, wideFit) },
	portrait: { x: 450, y: 720, scale: wideFit },
};
// a game can set its own (game.placement): Wicker Husband's board is as big as the top games' (83% of the screen's height)
export const BOARD_PLACEMENT = _.mapValues(STANDARD_PLACEMENT, (place, layout) => ({ ...place, ...game.placement?.[layout as keyof typeof STANDARD_PLACEMENT] }));

const SPIN_OPTIONS_SHARED = {
	reelBounceBackSpeed: 0.15,
	reelSpinSpeedBeforeBounce: 4,
	reelPaddingMultiplierNormal: 1.2,
	// how much longer a teasing reel spins: about a second a reel in Vampire Bride
	reelPaddingMultiplierAnticipated: game.tease?.long ?? 5,
	// reels land this far apart: 0.115 s in Vampire Bride
	reelSpinDelay: 115,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 2,
	reelSpinSpeed: 3,
	reelBounceSizeMulti: 0.3,
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 5,
	reelSpinSpeed: 5,
	reelBounceSizeMulti: 0.05,
};

export const SPIN_OPTIONS_FASTEST = {
	...SPIN_OPTIONS_FAST,
	reelSpinDelay: 40,
	reelPreSpinSpeed: 7,
	reelSpinSpeed: 7,
};

/** a wild's multiplier badge, in symbols across: in its corner, never over the word WILD (0.56 was "to big", Dylan, 28 Dec 2026; tools/check-polish.mjs) */
export const WILD_BADGE = 0.38;
