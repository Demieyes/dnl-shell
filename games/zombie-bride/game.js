// Zombie Bride on the DNL shell.
//
// Maths: maths/zombie-bride in this repo (Stake Engine Math SDK game). 5 reels x 4 rows,
// 1,024 ways, The Bite (zombie wilds that stay and spread), the nine-feature DNL ladder,
// 96.70% in every mode, 50,000x. Everything a player reads below describes what that maths does.
// Art: the character, main scene, symbols, frame and logo are painted. The bonus scene is a
// tinted stand-in, and cards, lettering, decor and character clips are still placeholders.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'zombie-bride',
	title: 'Zombie Bride',
	version: '0.1.0',

	questionnaire: {
		character: 'A zombie bride in a torn white gown and veil, a wilted bouquet in her hand',
		setting: 'An overgrown graveyard chapel at dusk, dressed for a wedding',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'The Bite: zombie wilds stay on the reels and bite their neighbours into more zombies',
		maxWin: 50000,
	},

	palette: { primary: '#3d8f2c', secondary: '#e8d28a' },

	// She stands on the left, as the Vampire Bride does; the logo takes the right.
	character: { side: 'left' },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Grave Hands', line: 'One spin with wild zombies on reels 2 and 3', featureSlot: 4 },
			{ title: 'Max Bride', line: 'One spin of high symbols and wild zombies, up to 50,000x', featureSlot: 6 },
		],
	},

	// Dead rose petals drift down the scene, and the lanterns and candles flicker.
	// each symbol's own small movement while it rests on the reels
	idle: { H1: 'bob', H2: 'tick', H3: 'tip', H4: 'rock', W: 'beat', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	ambient: {
		petals: 22,
		petalColor: '#c98aa0',
		rays: 4,
		// the two lanterns and the two candle stands of the scene
		candles: { wide: [[0.25, 0.29], [0.78, 0.29], [0.315, 0.5], [0.775, 0.53]], tall: [] },
	},

	// Cuts of assets/ui/digits.png, the painted numbers used for win amounts.
	digits: {
		width: 1088,
		height: 111,
		glyphs: {
			0: [2, 2, 68, 96], 1: [74, 2, 48, 96], 2: [126, 2, 60, 96], 3: [190, 2, 60, 96], 4: [254, 2, 60, 96],
			5: [318, 2, 56, 96], 6: [378, 2, 64, 96], 7: [446, 2, 51, 96], 8: [501, 2, 60, 96], 9: [565, 2, 63, 96],
			'.': [632, 59, 41, 39], ',': [677, 67, 39, 44], x: [720, 18, 86, 80],
			$: [810, 2, 72, 109], '€': [886, 2, 90, 99], '¥': [980, 2, 102, 98],
		},
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Open Graves', line: 'The Bite lands about five times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Hungry Night', line: 'Every bonus that lands is Feeding Frenzy or Outbreak.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Outbreak Hunt', line: 'Every bonus that lands is Outbreak.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Grave Hands', line: 'One spin with a wild zombie on reels 2 and 3, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Horde Spin', line: 'One spin with a wild zombie on reels 2, 3 and 4, sometimes reel 5.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Bride', line: 'One spin of high symbols only, with a wild zombie on reels 2 to 5.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'First Bite', line: '10 free spins. One zombie starts on reel 3.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Feeding Frenzy', line: '12 free spins. Two zombies start on reel 3.', rating: 4 },
		{ slot: 9, mode: 'mystery', name: 'Mystery Grave', line: 'Always a bonus: First Bite, Feeding Frenzy or Outbreak.', rating: 5 },
	],

	strictLadder: true,

	bonus: {
		name: 'The Bite',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'First Bite', 4: 'Feeding Frenzy', 5: 'Outbreak' },
		// Outbreak has no buy of its own, so its start card borrows Outbreak Hunt's picture.
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 1 zombie to start · zombies stay and bite their neighbours',
			4: '12 free spins · 2 zombies to start · zombies stay and bite their neighbours',
			5: '15 free spins · 3 zombies to start · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The wild substitutes for every symbol except the bonus symbol. Wilds land on reels 2, 3 and 4.',
		'A wild can carry a multiplier. Its multiplier applies to every win it is part of; multipliers on different reels multiply each other.',
		'3 bonus symbols start First Bite with 10 free spins, 4 start Feeding Frenzy with 12, and 5 start Outbreak with 15.',
		'Outbreak always pays at least 1,000x the bet.',
		'In the free spins wilds are zombies. They start on reel 3 and stay where they are until the free spins end.',
		'Before every free spin after the first, each zombie may bite a symbol next to it (above, below, left or right, on reels 2 to 5). The bitten symbol becomes a zombie too.',
		'In Outbreak a bitten zombie can carry a x2 multiplier.',
		'Grave Hands, Horde Spin and Max Bride are single spins with guaranteed wild zombies. They do not start free spins.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
