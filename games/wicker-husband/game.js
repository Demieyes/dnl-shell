// Wicker Husband on the DNL shell (Dec 2026): the next game in the Husband line. A laid-back wicker man in a trucker
// cap and plaid shirt, red cup in hand, in a sunny backyard with a grill smoking by the fence (Dylan's cover art).
// Play style: Vampire Husband's 5x4, 1,024 ways and nine-feature ladder, with a new bonus: sticky wicker wilds that stay
// where they land for the rest of the bonus, multipliers adding when one lands on another. Maths: maths/wicker-husband.
// ART IS PLACEHOLDER (the cover is the style anchor) until the Layer set is made.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'wicker-husband',
	title: 'Wicker Husband',
	version: '0.1.0',

	questionnaire: {
		character: 'A laid-back wicker man in a trucker cap, mirrored shades and an open plaid shirt, red cup in hand',
		setting: 'A sunny suburban backyard: lawn chair, wooden fence, grill smoking, house behind',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'Sticky wicker wilds with multipliers that stay put for the whole bonus',
		maxWin: 50000,
	},

	palette: { primary: '#d9762e', secondary: '#f2c25a' },

	frameArt: { size: [1400, 1333], window: [124, 232, 1153, 952] },

	// he lounges on the right; clips to come from the Layer set
	character: { side: 'right', scale: 0.86, canvas: [900, 1600], portrait: true, portraitScale: 1.6, clipMs: 6560, tap: true },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Sticky Wicker', line: 'Wilds stay put for the whole bonus', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Max Wicker', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// the studio polish every game gets (Engine reviewer, Dec 2026)
	polish: { spinZoom: true, backgroundBlur: 0.35, smallWin: true, anticipation: true },
	// every symbol on a plate (studio rule): highs gold-rimmed, lows on straw
	plates: {
		symbols: ['H1', 'H2', 'H3', 'H4'],
		fill: 0x3a2210,
		rim: 0xf2b53a,
		glow: 0x8a4a1c,
		sets: [{ symbols: ['L1', 'L2', 'L3', 'L4', 'L5'], fill: 0x2a2416, rim: 0xd8c08a, glow: 0x5a4a22 }],
	},
	symbolScale: 0.88,
	// straw-and-gold splashes as wicker wilds land (shell game/snowFx.ts potionFx, straw palette)
	board: { kind: 'reels', winFx: 'straw' },
	// fence-board wood with a gold trim; the DNL crest as the Buy Bonus coin
	hud: { skin: 'viking', buyCoin: true, buyFace: 'ui/dnl-emblem.png' },
	titleScreen: { films: true, filmsColumn: true },
	entrance: { style: 'rise' },
	idle: { H1: 'bob', H2: 'tip', H3: 'beat', H4: 'tick', W: 'rock', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },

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
		{ slot: 1, mode: 'boost', name: 'Cookout Boost', line: 'Sticky Wicker lands about five times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Backyard Legend', line: 'Every bonus that lands is Super Sticky Wicker or King of the Yard.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Yard King', line: 'Every bonus that lands is King of the Yard.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Wicker Drop', line: 'One spin with a wicker wild on reels 2 and 3, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Wicker Storm', line: 'One spin with a wicker wild on reels 2, 3 and 4, sometimes reel 5.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Wicker',
			// a chance at max win, as on Max Husband; every other spin still pays (maths: 1 in 33)
			line: 'A chance at the 50,000x max win. Every other spin still pays: high symbols with wicker wilds.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['High-symbol spin with wicker wilds', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: 'Sticky Wicker', line: '10 free spins. Wicker wilds stick where they land.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Sticky Wicker', line: '10 free spins. Richer sticky wilds land more often.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Cooler',
			line: 'Always a bonus: Sticky Wicker, Super Sticky Wicker or King of the Yard.',
			rating: 5,
			// from the published maths; tools/check-wins.py checks them
			chances: [['Sticky Wicker', 47.5], ['Super Sticky Wicker', 41.0], ['King of the Yard', 11.5]],
		},
	],

	strictLadder: true,

	bonus: {
		name: 'Sticky Wicker',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Sticky Wicker', 4: 'Super Sticky Wicker', 5: 'King of the Yard' },
		// King of the Yard has no buy of its own, so its start card borrows Yard King's picture
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 2 wilds to start · every wild sticks',
			4: '10 free spins · 2 wilds to start · richer wilds land more often · every wild sticks',
			5: '10 free spins · 2 wilds to start · x2 to x5 wilds · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The wild substitutes for every symbol except the bonus symbol. In the main game wilds land on reels 2, 3 and 4; in the free spins on reels 2 to 5.',
		'A wild can carry a multiplier. Its multiplier applies to every win it is part of; multipliers on different reels multiply each other.',
		'3 bonus symbols start Sticky Wicker, 4 start Super Sticky Wicker and 5 start King of the Yard, each with 10 free spins.',
		'King of the Yard always pays at least 1,000x the bet.',
		'In the free spins every wicker wild that lands sticks where it is for the rest of the bonus.',
		'A wild that lands on a sticky wild joins it and their multipliers are added, up to x100.',
		'Wicker Drop, Wicker Storm and Max Wicker are single spins with guaranteed wicker wilds. They do not start free spins.',
		'Max Wicker pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin of high symbols with wicker wilds on reels 2, 3 and 4, sometimes reel 5.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
