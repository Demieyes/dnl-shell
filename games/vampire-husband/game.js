// Vampire Husband on the DNL shell.
//
// STAND-IN MATHS. This build plays Stake Engine's sample "lines" maths
// (5x3, 20 lines, free spins with multiplier wilds, 5,000x), not Vampire
// Husband's own. It exists so the art, the bar and the bonus menu can be seen
// and judged in the shell. The real maths (the nine-feature ladder at 96.70%,
// Bat Swarm walking wilds) replaces games/vampire-husband/math when built.
// Everything a player would read below describes what this maths really does.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'vampire-husband',
	title: 'Vampire Husband',
	version: '0.2.0',

	questionnaire: {
		character: 'A vampire groom in a caped tailcoat, a rose on his lapel',
		setting: 'A castle hall under a full moon, dressed for a wedding',
		mathsModel: 'STAND-IN: Stake Engine sample lines maths, 5x3, 20 lines',
		twist: 'STAND-IN: multiplier wilds in the free spins',
		maxWin: 5000,
	},

	palette: { primary: '#c40b0d', secondary: '#e8be64' },

	// He stands on the right, opposite the Bride's side; the logo takes the left.
	character: { side: 'right' },

	intro: {
		callouts: [
			{ title: 'Bat Swarm', line: 'Three bonus coffins start the free spins.' },
			{ title: 'Multiplier Wilds', line: 'In the free spins every wild carries a multiplier.' },
		],
	},

	features: [
		{
			slot: 1,
			mode: 'ante',
			name: 'Bonus Boost',
			line: 'A higher chance to enter the free spins on every spin.',
			rating: 3,
		},
		{
			slot: 7,
			mode: 'bonus',
			name: 'Bat Swarm',
			line: 'Free spins. Every wild carries a multiplier that applies to the lines it completes.',
			rating: 4,
		},
	],

	// The stand-in maths was not built to the ladder's prices.
	strictLadder: false,

	bonus: { name: 'Bat Swarm', triggerSymbol: 'S', triggerCount: 3 },

	rules: [
		'Wins pay on 20 fixed lines, left to right, starting from the first reel.',
		'Only the highest win on each line is paid.',
		'The wild substitutes for every symbol except the bonus symbol.',
		'Three or more bonus symbols start the free spins.',
		'In the free spins every wild carries a multiplier that applies to the lines it completes.',
	],

	// This game has no "amazing" banner, so that tier shares the epic threshold and never shows.
	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
