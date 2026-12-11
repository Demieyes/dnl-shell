// Game definition for the shell's test game.
//
// This is the one file a new game fills in besides its art and maths.
// It runs on Stake Engine's sample "lines" maths (Math SDK, games/0_0_lines),
// so it only has the two features that maths defines. A real DNL game fills
// all six feature slots.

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

	// Features menu. `slot` is the position in the six-slot ladder (1-6) and picks
	// the card art (cards/feature-<slot>.jpg). `mode` is the bet mode name in the maths.
	features: [
		{
			slot: 1,
			mode: 'ante',
			kind: 'activate',
			name: 'Bonus Hunt',
			line: 'Raises the chance of the free spins on every spin.',
			rating: 2,
		},
		{
			slot: 2,
			mode: 'bonus',
			kind: 'buy',
			name: 'Free Spins',
			line: 'Buys straight into the free spins.',
			rating: 4,
		},
	],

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
