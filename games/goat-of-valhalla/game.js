// Goat of Valhalla on the DNL shell.
//
// Maths: maths/goat-of-valhalla in this repo (Stake Engine Math SDK game). 6 reels x 5 rows,
// 15,625 ways, Thunder Hammers (wild hammers that stick and charge up every free spin; every win
// is multiplied by all their charges added together), the nine-feature DNL ladder, 96.70% in every
// mode, 50,000x. Everything a player reads below describes what that maths does.
// Art: the goat, scenes, symbols, logo, frame, cards and banners are painted (Layer, top quality).

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'goat-of-valhalla',
	title: 'Goat of Valhalla',
	version: '0.1.0',

	questionnaire: {
		character: 'A cocky cartoon viking goat: horned helmet, braided beard, gap-tooth grin, red cape, fur vest, a stone hammer on his shoulder',
		setting: 'A snowy Norse fjord village at golden sunset; the bonus is inside the golden hall of Valhalla',
		mathsModel: '6x5, 15,625 ways, left to right',
		twist: 'Thunder Hammers: wild hammers stick where they land and charge up every free spin; wins are multiplied by all their charges together',
		maxWin: 50000,
	},

	palette: { primary: '#2f6fd6', secondary: '#f2c14e' },

	// He stands on the right, opposite the logo.
	// he stands right of the board and turns to face it, a little smaller so his hammer fits on screen
	character: { side: 'right', flip: true, scale: 0.88, canvas: [900, 1600], portrait: true },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Hammer Drop', line: 'One spin with thunder hammers on reels 2 and 3', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Max Goat', line: 'One spin of high symbols and thunder hammers, up to 50,000x', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// Snow drifts down the scene and the lanterns glow.
	// each symbol's own small movement while it rests on the reels
	// living symbols: hand-drawn win clips made from each symbol's own picture (Dec 2026)
	liveSymbols: {
		frame: 160,
		cols: 6,
		scale: 768 / 560,
		clips: {
			H1: { frames: 30, ms: 1800 }, H2: { frames: 30, ms: 1800 }, H3: { frames: 30, ms: 1800 }, H4: { frames: 30, ms: 1800 },
			W: { frames: 30, ms: 1800 }, S: { frames: 30, ms: 1800 },
			L1: { frames: 30, ms: 1500 }, L2: { frames: 30, ms: 1400 }, L3: { frames: 30, ms: 1170 }, L4: { frames: 30, ms: 1500 }, L5: { frames: 30, ms: 1500 },
		},
	},
	idle: { H1: 'bob', H2: 'tip', H3: 'rock', H4: 'tick', W: 'beat', S: 'breathe', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	ambient: {
		petals: 26,
		petalColor: '#f4f8ff',
		rays: 3,
		candles: { wide: [], tall: [] },
	},

	// Live lightning over the painted logo and win banners (tools/make-bolts.py cuts it out of the art): the
	// painted bolts rest dim and a band of light travels round them, one turn every `period` seconds.
	bolts: {
		period: 2.8,
		files: {
			'title.logo': 'titles/logo-bolts.webp',
			'banner.nice': 'banners/nice-bolts.webp',
			'banner.amazing': 'banners/amazing-bolts.webp',
			'banner.epic': 'banners/epic-bolts.webp',
			'banner.mega': 'banners/mega-bolts.webp',
			'banner.insane': 'banners/insane-bolts.webp',
			'banner.max': 'banners/max-bolts.webp',
		},
	},

	// The win numbers counting up on the board, in this face (Dylan's pick).
	winFont: 'Germania One',
	// the slow-spin tease: lightning crawls down the waiting reel and arcs to the bonus symbols already down
	tease: {
		style: 'storm',
		color: 0x4f9dff,
		// Mead Hall Night needs 4 bonus symbols and Storm Hunt 5, so the slow spin starts at 3 there, not 2
		teaseAt: { blood: 3, crown: 3 },
	},
	// the high symbols (helmet, axe, shield, horn) on gold-rimmed plates, so they out-rank the rune stones
	// carved-wood control bar with gold trim, and the buy bonus on its own big gold coin
	// the bonus opens with lightning striking across the screen, then a bigger rimmed start card
	// opens on one full-scene title screen (logo, goat, loading bar, tap to continue)
	titleScreen: {},
	// after the tap: the sky darkens, lightning, the board drops in, the logo slams, the goat is struck in
	entrance: { style: 'storm' },
	bonusStart: { style: 'storm' },
	hud: { skin: 'viking', buyCoin: true, skipAside: true },
	// the frame's round corner shields reach into the corner cells: symbols sit a little smaller so none is covered
	symbolScale: 0.86,
	// the carved bars reach into the window: the frame is drawn over the spinning symbols so they pass behind it
	frameOnTop: true,
	plates: { symbols: ['H1', 'H2', 'H3', 'H4'], fill: 0x2a1408, rim: 0xf2b53a, glow: 0x8a3c10 },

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
		{ slot: 1, mode: 'boost', name: 'Gathering Storm', line: 'Thunder Hammers lands about five times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Mead Hall Night', line: 'Every bonus that lands is Hall of Hammers or Valhalla Storm.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Storm Hunt', line: 'Every bonus that lands is Valhalla Storm.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Hammer Drop', line: 'One spin with a thunder hammer on reels 2 and 3, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Thunder Spin', line: 'One spin with super-charged thunder hammers on reels 2, 3 and 4, sometimes reel 5.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Goat', line: 'One spin of high symbols only, with a thunder hammer on reels 2 to 5, sometimes reel 6.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Thunder Hammers', line: '10 free spins. One hammer starts on the board.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Hall of Hammers', line: '12 free spins. One hammer starts at x2 and more hammers land.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Gate',
			line: 'Always a bonus: Thunder Hammers, Hall of Hammers or Valhalla Storm.',
			rating: 5,
			// measured from the published maths v1 (books_mystery weighted by lookUpTable_mystery_0): 50.2 / 40.0 / 9.8 %
			chances: [['Thunder Hammers', 50.2], ['Hall of Hammers', 40.0], ['Valhalla Storm', 9.8]],
		},
	],

	// the carved viking frame: its window is the 6 x 5 board; the helmet crest stands above it
	frameArt: { size: [1024, 1122], window: [98, 209, 828, 698] },

	strictLadder: true,

	bonus: {
		name: 'Thunder Hammers',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Thunder Hammers', 4: 'Hall of Hammers', 5: 'Valhalla Storm' },
		// Valhalla Storm has no buy of its own, so its start card borrows Storm Hunt's picture.
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 1 hammer to start · hammers stick and charge up every spin',
			4: '12 free spins · 1 hammer at x2 to start · more hammers land',
			5: '15 free spins · 2 hammers to start · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3 or more of the same high symbol, or 4 or more of the same rune stone, on reels next to each other, starting from the first reel, in any row: 15,625 ways.',
		'The thunder hammer is wild: it substitutes for every symbol except the bonus symbol.',
		'Goat Zap: on any regular spin the goat may zap 1 or 2 wild hammers onto reels 2 to 6, each with a x2, x3 or x5 multiplier. A win through a zapped wild is multiplied by its multiplier; a win through two of them is multiplied by both.',
		'3 bonus symbols start Thunder Hammers with 10 free spins, 4 start Hall of Hammers with 12, and 5 or 6 start Valhalla Storm with 15.',
		'Valhalla Storm always pays at least 1,000x the bet.',
		'In the free spins a thunder hammer sticks where it lands until the free spins end. New hammers can land on reels 2 to 6, and on any free spin the goat may zap in an extra one.',
		'Every hammer starts with a charge (x1, sometimes x2) and charges up by 1 before every free spin after it landed.',
		'The Thunder multiplier is the charges of every hammer on the board added together. Every win in that spin is multiplied by it.',
		'Hammer Drop, Thunder Spin and Max Goat are single spins with guaranteed charged thunder hammers and the Thunder multiplier. They do not start free spins.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
