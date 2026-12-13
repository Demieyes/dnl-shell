// Dumpster Fire on the DNL shell.
//
// Maths: maths/dumpster-fire in this repo (Stake Engine Math SDK game). 7 columns x 5 rows, 8 or more of a
// symbol anywhere pays, winners tumble, a fire multiplier that grows with every tumble, the nine-feature DNL
// ladder. FIRST DRAFT: the maths is not tuned and the optimiser has not been run, so nothing here is final.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'dumpster-fire',
	title: 'Dumpster Fire',
	version: '0.1.0',

	questionnaire: {
		character: 'A scrappy raccoon in a torn hi-vis vest with a bin lid on his head and a lighter in his hand',
		setting: 'A back alley at night around a burning dumpster',
		mathsModel: '7x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'The fire multiplier: up by one with every tumble, never reset in free spins; petrol cans add to it',
		maxWin: 50000,
	},

	// A tumbling board: symbols drop in and fall, there are no spinning reels. The caps are drawn smaller
	// than the picture symbols so the high symbols carry the board.
	// the dumpster-steel frame: its window is the 7 x 5 board; the corner flames stand above it
	// the win banners are taller than the default 1400 x 500: the big ones burst with flames above the plate
	bannerSize: [1400, 700],
	frameArt: { size: [1396, 1128], window: [98, 176, 1200, 857] },
	board: { kind: 'tumble', symbolScale: { L1: 0.8, L2: 0.8, L3: 0.8, L4: 0.8, L5: 0.8, H1: 1.05, M: 1.05 }, l2d: 'dumpster_fire',
		// each animated symbol drawn at the still picture's size: [scale, art centre x, art centre y] (0..1 of its square)
		l2dFit: {H1: [1.127, 0.499, 0.5], H2: [1.129, 0.5, 0.499], H3: [1.133, 0.5, 0.499], H4: [0.937, 0.455, 0.509], L1: [1.22, 0.499, 0.501], L2: [1.22, 0.499, 0.501], L3: [1.22, 0.499, 0.501], L4: [1.22, 0.499, 0.501], L5: [1.22, 0.499, 0.501], S: [0.917, 0.496, 0.499], M: [1.169, 0.524, 0.513]} },

	palette: { primary: '#e8641c', secondary: '#ffd23c' },

	// He stands on the right, opposite the Bride's side; the logo takes the left.
	character: {
		side: 'right',
		// the clips' canvas (and so the poster's)
		canvas: [980, 1772],
		// in free spins he wears the flame shirt and sunglasses
		bonusOutfit: 'character/bonus',
		// he sits in an open dumpster, so he stands higher on the screen
		seat: { back: 'character/seat_back.png', front: 'character/seat_front.png', aspect: 960 / 1020, width: 44, bottom: 2, lift: 34, scale: 0.84, shift: 2 },
		// The raccoon on LLM2D's player. A big win may cut in on a small win or the waiting clip; nothing cuts a big win.
		llm2d: {
			folder: 'character/llm2d',
			frame: [-247, -1031, 1400, 2531],
			stillHeight: 1536,
			graph: {
				rest: 'idle',
				accents: [],
				reactions: {
					win: { clip: 'win', lagMs: 300 },
					tease: { clip: 'tease', over: ['win'], lagMs: 300 },
					letdown: { clip: 'letdown', lagMs: 500 },
					bigwin: { clip: 'bigwin', over: ['win', 'tease', 'letdown'], lagMs: 300 },
				},
				holds: {},
			},
			cues: { win: 'win', bonus: 'tease', bigwin: 'bigwin', letdown: 'letdown' },
		},
	},

	intro: {
		volatility: 4,
		callouts: [
			// live cards: the multiplier ticks up over real flames; the petrol can hops out of the fire
			{ title: 'Fire Multiplier', line: 'Up by one with every tumble. In free spins it never resets', live: { flame: 'decor/flame.png', count: [1, 2, 3, 4, 5, 8, 12, 25] } },
			{ title: 'Max Burn', line: 'One spin starting on a x2,650 fire, up to 50,000x', live: { flame: 'decor/flame.png', symbol: 'M', tag: 'x2,650' } },
		],
	},

	ambient: {},

	// Scene life (from the Only on Stake study): bulbs twinkle, the door lamp stutters, the wall vent
	// steams, the painted bonus fires burn, embers rise and the frame's corner flames move.
	// sound built from the DNL sound standard (docs/SOUND-STANDARD.md); made by source/tools/make_audio.py
	audio: {
		fx: {
			land: ['audio/land-1', 'audio/land-2', 'audio/land-3', 'audio/land-4'],
			pop: 'audio/pop', multup: 'audio/multup', petrol: 'audio/petrol',
			anticipation: 'audio/anticipation', tick: 'audio/tick', winlow: 'audio/winlow', winover: 'audio/winover',
		},
		levels: {
			base: ['audio/music-base-0', 'audio/music-base-1', 'audio/music-base-2', 'audio/music-base-3'],
			bonus: ['audio/music-bonus-0', 'audio/music-bonus-1', 'audio/music-bonus-2', 'audio/music-bonus-3'],
		},
		ambience: 'audio/ambience', ambienceVolume: 0.5, musicVolume: 0.55,
		// kept simple: quiet lands, a soft pop, and no extra note when winners are found
		volumes: { land: 0.3, pop: 0.5 },
		silence: ['sfx.win'],
	},
	// into and out of free spins: a wave of fire with the alley's rubbish thrown up in it
	wipe: { flame: 'decor/flame.png', debris: ['H1', 'H2', 'H3', 'H4', 'M', 'L1', 'L3'] },
	life: {
		flame: 'decor/flame.png',
		steam: 'decor/steam.png',
		embers: 22,
		wide: {
			lights: [[0.336, 0.285], [0.4, 0.307], [0.463, 0.299], [0.527, 0.279], [0.589, 0.247], [0.647, 0.207], [0.5, 0.458, 0.8], [0.54, 0.438, 0.8], [0.574, 0.42, 0.8], [0.614, 0.392, 0.8], [0.655, 0.361, 0.8]],
			lamp: [0.852, 0.339],
			steam: [[0.1, 0.41, 1]],
			// the bonus background's own painted fires, animated in place (no added flames)
			painted: [
				{ img: 'decor/painted_fire_wide_0.png', box: [0, 0.27, 0.15, 0.67], scene: 'bonus' },
				{ img: 'decor/painted_fire_wide_1.png', box: [0.875, 0.38, 1, 0.69], scene: 'bonus' },
			],
		},
		tall: {
			lights: [[0.273, 0.198], [0.362, 0.203], [0.453, 0.197], [0.549, 0.185], [0.645, 0.167], [0.735, 0.144], [0.446, 0.293, 0.8], [0.515, 0.284, 0.8], [0.585, 0.272, 0.8], [0.658, 0.256, 0.8], [0.726, 0.238, 0.8]],
			lamp: [0.877, 0.569],
			steam: [[0.085, 0.62, 1]],
			painted: [
				{ img: 'decor/painted_fire_tall_0.png', box: [0, 0.7, 0.18, 0.86], scene: 'bonus' },
				{ img: 'decor/painted_fire_tall_1.png', box: [0.83, 0.71, 1, 0.87], scene: 'bonus' },
			],
		},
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
		{ slot: 1, mode: 'boost', name: 'Bonus Boost', line: 'Free spins land more often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Hot Streak', line: 'Every bonus that lands is Grease Fire or Inferno.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Inferno Hunt', line: 'Every bonus that lands is Inferno, and every spin starts with the fire on x9.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Flare Up', line: 'One spin that starts with the fire on x330.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Blaze Spin', line: 'One spin that starts with the fire on x1,350.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Burn', line: 'One spin that starts with the fire on x2,650.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Dumpster Fire', line: '10 free spins. The fire starts on x1 and never resets.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Grease Fire', line: '12 free spins. The fire starts on x10 and never resets.', rating: 4 },
		{ slot: 9, mode: 'mystery', name: 'Mystery Bin', line: 'Always a bonus: Dumpster Fire, Grease Fire or Inferno.', rating: 5 },
	],

	strictLadder: true,

	bonus: {
		name: 'Dumpster Fire',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Dumpster Fire', 5: 'Grease Fire', 6: 'Inferno', 7: 'Inferno' },
		// Inferno has no buy of its own, so its start card borrows Inferno Hunt's picture.
		tierSlots: { 4: 7, 5: 8, 6: 3, 7: 3 },
		tierLines: {
			4: '10 free spins · fire starts on x1 · it never resets',
			5: '12 free spins · fire starts on x10 · it never resets',
			6: '15 free spins · fire starts on x25 · pays at least 1,000x',
			7: '15 free spins · fire starts on x25 · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'The fire multiplier applies to every win. It goes up by 1 with every tumble.',
		'A petrol can adds its value to the fire multiplier when it lands.',
		'In the main game the fire multiplier starts again at x1 on every spin (x9 in Inferno Hunt).',
		'4 bonus symbols start Dumpster Fire with 10 free spins, 5 start Grease Fire with 12, and 6 or more start Inferno with 15.',
		'In free spins the fire multiplier never resets. It starts on x1, x10 or x25 by bonus.',
		'Inferno always pays at least 1,000x the bet.',
		'3 or more bonus symbols in a free spin add 3 to 10 more free spins.',
		'Flare Up, Blaze Spin and Max Burn are single spins that start with the fire already high. They do not start free spins.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
