// Cauldron Queen on the DNL shell (Dec 2026): a sassy witch's potion shop. Play style after Dylan's pick (a collect-then-
// pay wild bonus): 5x4, 10 paylines, potion wilds whose multipliers add up along a line, the Cauldron that brings every
// potion up to the highest, and a bonus in two parts, Brewing (potions collected on an empty shelf) then Pouring
// (paying symbols spin under them). Maths: maths/cauldron-queen. ART IS PLACEHOLDER until the Layer style test.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'cauldron-queen',
	title: 'Cauldron Queen',
	version: '0.1.0',

	questionnaire: {
		character: 'A sassy cartoon witch who runs a potion shop',
		setting: 'Her cosy, cluttered potion shop: shelves of bottles, a bubbling cauldron, candles and a black cat',
		mathsModel: '5x4, 10 paylines, left to right',
		twist: 'Potion wilds with multipliers that add up; the Cauldron syncs them; Brewing then Pouring',
		maxWin: 50000,
	},

	palette: { primary: '#7a2fd0', secondary: '#7cf0a4' },

	// Dec 2026 remake in the studio's cartoon style (source/art-cartoon, cut by cut.py): the frame's window for the 5x4 board
	frameArt: { size: [1400, 1333], window: [124, 232, 1153, 952] },

	// she stands on the right; clips to come from the Layer style test
	character: { side: 'right', scale: 0.86, canvas: [900, 1600], portrait: true, portraitScale: 1.6, clipMs: 6560, tap: true },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Potion Splash', line: 'Reels 2 and 3 fill with potion wilds', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Max Brew', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// the studio polish every game gets (Engine reviewer, Dec 2026): a push-in on every spin, a soft blurred scene,
	// her own small-win reaction
	polish: { spinZoom: true, backgroundBlur: 0.35, smallWin: true, anticipation: true },
	// every symbol on a plate (studio rule): highs gold-rimmed, lows silver-rimmed; plates stay inside their cells
	plates: {
		symbols: ['H1', 'H2', 'H3', 'H4'],
		fill: 0x24103a,
		rim: 0xf2b53a,
		glow: 0x5a2a8a,
		sets: [{ symbols: ['L1', 'L2', 'L3', 'L4', 'L5'], fill: 0x14202a, rim: 0xb9c4cc, glow: 0x1f5a4a }],
	},
	symbolScale: 0.88,
	// potion splashes, ingredient sparkles and the Cauldron's green waves on the board (shell game/snowFx.ts potionFx)
	board: { kind: 'reels', winFx: 'potion' },
	// the DNL crest as the Buy Bonus coin, the studio's title screen
	hud: { skin: 'witch', buyCoin: true, buyFace: 'ui/dnl-emblem.png' },
	titleScreen: { films: true, filmsColumn: true },
	entrance: { style: 'rise' },
	idle: { H1: 'bob', H2: 'tip', H3: 'beat', H4: 'tick', W: 'rock', S: 'rock', C: 'bob', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },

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
		{ slot: 1, mode: 'boost', name: 'Moonlit Brew', line: "Witch's Brew lands about five times as often.", rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Witching Hour', line: "Every bonus that lands is Bubbling Brew or Queen's Brew.", rating: 3 },
		{ slot: 3, mode: 'crown', name: "Queen's Call", line: "Every bonus that lands is Queen's Brew.", rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Potion Splash', line: 'One spin: reels 2 and 3 fill with potion wilds, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Potion Storm', line: 'One spin: reels 2, 3 and 4 fill with potion wilds, sometimes reel 5.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Brew',
			// a chance at max win, as on Max Husband; every other spin still pays (maths: 1 in 33)
			line: 'A chance at the 50,000x max win. Every other spin still pays: high symbols with potion wilds.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['High-symbol spin with potion wilds', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: "Witch's Brew", line: '5 Brewing spins with 1 potion to start, then 3 or more Pouring spins.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Bubbling Brew', line: '6 Brewing spins with 1 potion to start and more potions, then Pouring.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Cauldron',
			line: "Always a bonus: Witch's Brew, Bubbling Brew or Queen's Brew.",
			rating: 5,
			// from the maths targets; tools/check-wins.py checks them against the built maths
			chances: [["Witch's Brew", 72.2], ['Bubbling Brew', 16.7], ["Queen's Brew", 11.1]],
		},
	],

	strictLadder: true,

	bonus: {
		name: "Witch's Brew",
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: "Witch's Brew", 4: 'Bubbling Brew', 5: "Queen's Brew" },
		// Queen's Brew has no buy of its own, so its start card borrows Queen's Call's picture
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		// Brewing comes first: its spins are the count on the start card
		tierSpins: { 3: 5, 4: 6, 5: 7 },
		spinsLabel: 'Brewing spins',
		tierLines: {
			3: '5 Brewing spins · 1 potion to start · then 3+ Pouring spins',
			4: '6 Brewing spins · 1 potion to start · more potions · then Pouring',
			5: '7 Brewing spins · 2 potions to start · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay on 10 lines for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel.',
		'The potion is wild: it substitutes for every symbol except the bonus symbol and the Cauldron. In the main game potions land on reels 2 to 5; while Brewing they can land on any reel.',
		'Every potion carries a multiplier from x2 to x12. The multipliers of all potions in a winning line are added together and multiply that line win.',
		'The Cauldron lands on reels 2 to 5. When it lands, every potion on the board takes the highest multiplier showing.',
		"3 bonus symbols start Witch's Brew, 4 start Bubbling Brew, and 5 start Queen's Brew.",
		"The bonus has two parts. Brewing: the shelf spins empty; potions that land stay where they are. An ingredient raises every potion next to it by 1 to 3; an ingredient with no potion next to it adds a Pouring spin. A Cauldron brings every potion up to the highest.",
		'Pouring: the paying symbols spin under the potions you kept, for 3 spins plus any spins the ingredients added (up to 10). Potions stay for every Pouring spin.',
		"Queen's Brew always pays at least 1,000x the bet.",
		'Potion Splash, Potion Storm and Max Brew are single spins: the reels named fill with potion wilds. They do not start the bonus.',
		'Max Brew pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin of high symbols with reels 2 and 3 full of potions, sometimes reel 4.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
