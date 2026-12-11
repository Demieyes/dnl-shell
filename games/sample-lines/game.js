// Game definition for the shell's test game.
//
// This is the one file a new game fills in besides its art and maths.
// It runs on Stake Engine's sample "lines" maths (Math SDK, games/0_0_lines),
// so it only has the two features that maths defines. A real DNL game fills
// all nine ladder slots.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'sample-lines',
	title: 'Sample Lines',
	version: '0.1.0',

	// The five questionnaire answers.
	questionnaire: {
		character: 'Placeholder figure (no character art yet)',
		setting: 'Placeholder chapel at dusk',
		mathsModel: 'Stake Engine sample lines maths: 5x3, 20 lines, free spins with multiplier wilds',
		twist: 'Multiplier wilds: every wild carries a multiplier in the bonus',
		maxWin: 5000,
	},

	// Two dominant colours. They skin the frame glow, buttons and feature cards.
	palette: { primary: '#9b1b30', secondary: '#e2b04a' },

	// Which side of the reels the character stands on.
	character: { side: 'left' },

	// Intro card: two feature callouts, one line each.
	intro: {
		callouts: [
			{ title: 'Multiplier Wilds', line: 'Wilds multiply every line they complete.' },
			{ title: 'Free Spins', line: 'Three bonus symbols start the free spins.' },
		],
	},

	// Bonus menu. `slot` is the position in the DNL feature ladder
	// (manifest/ladder.js), which fixes the kind of feature, its price and its
	// card art (cards/feature-<slot>.jpg). `mode` is the bet mode in the maths.
	features: [
		{
			slot: 1,
			mode: 'ante',
			name: 'Extra Chance',
			line: 'A higher chance to enter the free spins on every spin.',
			rating: 3,
		},
		{
			slot: 7,
			mode: 'bonus',
			name: 'Free Spins',
			line: 'Free spins. Every wild carries a multiplier that applies to the lines it completes.',
			rating: 3,
		},
	],

	// The sample maths was not built to the ladder (its ante is 2x, not 3x), so
	// the price check is off for this game only.
	strictLadder: false,

	// Bonus title card.
	bonus: {
		name: 'Free Spins',
		triggerSymbol: 'S',
		triggerCount: 3,
	},

	// Short rules for the rules page, in order.
	rules: [
		'Wins pay on 20 fixed lines, left to right, starting from the first reel.',
		'Only the highest win on each line is paid.',
		'The wild substitutes for every symbol except the bonus symbol.',
		'Three or more bonus symbols start the free spins.',
		'In the free spins every wild carries a multiplier that applies to the lines it completes.',
	],

	// Win banner thresholds, as multiples of the bet. A win at or above "nice"
	// gets a banner; "max" is shown when the round reaches the max win.
	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
