// The DNL feature ladder.
//
// Every game sells the same nine features at the same prices, in the same
// order. A game names each one in its own theme and supplies the maths for it;
// the slot, the kind of feature and the cost (as a multiple of the bet) are
// fixed here so the bonus menu is identical from game to game.
//
//   chance   costs more on every spin and raises the chance of the bonus.
//            Stays on until switched off. Autoplay allowed.
//   spin     one priced spin with something guaranteed on it. Stays selected
//            so it can be repeated; each one is started by hand.
//   buy      buys straight into a bonus. Started by hand.
//   mystery  one priced spin that awards a bonus or nothing.

/** @typedef {{ slot: number, kind: 'chance'|'spin'|'buy'|'mystery', cost: number, role: string }} LadderSlot */

/** @type {LadderSlot[]} */
export const LADDER = [
	{ slot: 1, kind: 'chance', cost: 3, role: 'Chance 1: a higher chance of the bonus' },
	{ slot: 2, kind: 'chance', cost: 6, role: 'Chance 2: a much higher chance, and every entry is the super or top bonus' },
	{ slot: 3, kind: 'chance', cost: 20, role: 'Chance 3: every entry is the top bonus' },
	{ slot: 4, kind: 'spin', cost: 250, role: 'Feature spin 1: the signature mechanic guaranteed once' },
	{ slot: 5, kind: 'spin', cost: 1000, role: 'Feature spin 2: the signature mechanic guaranteed in strength' },
	{ slot: 6, kind: 'spin', cost: 2000, role: 'Max spin: only the top symbols land; the route to the max win' },
	{ slot: 7, kind: 'buy', cost: 100, role: 'Bonus buy' },
	{ slot: 8, kind: 'buy', cost: 300, role: 'Super bonus buy' },
	{ slot: 9, kind: 'mystery', cost: 500, role: 'Mystery spin: super bonus, top bonus or nothing' },
];

export const FEATURE_SLOTS = LADDER.map((entry) => entry.slot);
