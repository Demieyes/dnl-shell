// Trash Alley (first named Dumpster Fire; renamed Dec 2026 at Engine's review: that name is taken on Stake) on the DNL shell.
//
// Maths: maths/dumpster-fire in this repo (Stake Engine Math SDK game). 7 columns x 5 rows, 8 or more of a
// symbol anywhere pays, winners tumble, a fire multiplier that grows with every tumble, the nine-feature DNL
// ladder. FIRST DRAFT: the maths is not tuned and the optimiser has not been run, so nothing here is final.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'dumpster-fire',
	title: 'Trash Alley',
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
	board: { kind: 'tumble', tease: true, symbolScale: { L1: 1.1, L2: 1.1, L3: 1.1, L4: 1.1, L5: 1.1, H1: 1.12, H2: 1.08, H3: 1.08, H4: 1.08, M: 0.9 }, l2d: 'dumpster_fire',
		// a metal plate behind each low symbol and a hot gold-rimmed plate behind each high one (source/tools/make_tiles.py):
		// the board reads as a grid and the highs stand out, as on Goat
		tiles: { L1: 'ui/tile-low.png', L2: 'ui/tile-low.png', L3: 'ui/tile-low.png', L4: 'ui/tile-low.png', L5: 'ui/tile-low.png', H1: 'ui/tile-high.png', H2: 'ui/tile-high.png', H3: 'ui/tile-high.png', H4: 'ui/tile-high.png' },
		// winners light up on a white-hot plate
		tileLit: 'ui/tile-lit.png',
		// the low symbols are themed soda cans now (Dec 2026, replacing the 10-J-Q-K-A caps): drawn from their pictures and
		// live clips, not the caps' old rigs
		l2dSkip: ['L1', 'L2', 'L3', 'L4', 'L5'],
		// each animated symbol drawn at the still picture's size: [scale, art centre x, art centre y] (0..1 of its square)
		l2dFit: {H1: [1.127, 0.499, 0.5], H2: [1.129, 0.5, 0.499], H3: [1.133, 0.5, 0.499], H4: [0.937, 0.455, 0.509], L1: [1.22, 0.499, 0.501], L2: [1.22, 0.499, 0.501], L3: [1.22, 0.499, 0.501], L4: [1.22, 0.499, 0.501], L5: [1.22, 0.499, 0.501], S: [0.917, 0.496, 0.499], M: [1.169, 0.524, 0.513]},
		// the bonus symbol's fire was choppy: a 24-frame inked fire plays over it (tools/fx/flames.py --outline)
		scatterFire: { src: 'decor/fire_scatter.webp', frames: 24, cols: 6, size: [360, 260], fps: 15, at: [0.54, 0.475], w: 0.74,
			// the same place on the scatter's flames bone (skeleton units, y up), so it grows with the symbol (v10)
			bone: { name: 'flames', at: [25.4, 10.7], w: 620 } } },

	// the soda cans' own clips (tools/make-live-symbols.py, MiniMax H3 Max, Dec 2026): each hops, fizzes and does its
	// doodle's trick as it wins and between spins (the picture symbols keep their rigs)
	liveSymbols: { frame: 160, cols: 6, scale: 768 / 560, clips: {L1: {frames: 30, ms: 1800}, L2: {frames: 30, ms: 1800}, L3: {frames: 30, ms: 1800}, L4: {frames: 30, ms: 1800}, L5: {frames: 30, ms: 1693}} },

	palette: { primary: '#e8641c', secondary: '#ffd23c' },

	// the DNL crest on the Buy Bonus coin, as on Snowball Brawl (rebrand, Dec 2026)
	hud: { buyCoin: true, buyFace: 'ui/dnl-emblem.png', skipGutter: true },

	// Engine reviewer (Dec 2026), every game made or changed: a push on the board each spin, a softly blurred scene,
	// symbols that play between spins, and the raccoon reacting to small wins and to a near bonus
	polish: { spinZoom: true, backgroundBlur: 0.35, livingBoard: true, smallWin: true, anticipation: true },

	// He stands on the right, opposite the Bride's side; the logo takes the left.
	character: {
		side: 'right',
		// on a phone held upright he stands between the board and the bar (Dylan, Dec 2026: the mascot well seen on mobile)
		portrait: true,
		portraitScale: 1.55,
		// on phones he plays his plain video clips (character/*.webm), as Goat does; the frame player stays on desktop
		// (Dylan, Dec 2026: on his phone the entrance burst came and then no raccoon)
		llm2dDesktopOnly: true,
		// the clips' canvas (and so the poster's)
		canvas: [980, 1772],
		// in free spins he wears the flame shirt and sunglasses
		bonusOutfit: 'character/bonus',
		// he sits in an open dumpster, so he stands higher on the screen
		seat: { back: 'character/seat_back.png', front: 'character/seat_front.png', aspect: 960 / 1020, width: 44, bottom: 2, lift: 34, scale: 0.84, shift: 2 },
		// The raccoon on LLM2D's player. A big win may cut in on a small win or the waiting clip; nothing cuts a big win.
		llm2d: {
			folder: 'character/llm2d',
			// played a little slower than cut: he moved too quickly
			speed: 0.78,
			frame: [-247, -1031, 1400, 2531],
			stillHeight: 1536,
			graph: {
				rest: 'idle',
				accents: [],
				reactions: {
					win: { clip: 'win', lagMs: 300 },
					// his own small-win grin and fist pump, and the near-bonus paw rub (Dec 2026, Engine reviewer: react more)
					smallwin: { clip: 'smallwin', lagMs: 250 },
					anticipate: { clip: 'anticipate', over: ['win', 'smallwin'], lagMs: 150 },
					tease: { clip: 'tease', over: ['win', 'smallwin', 'anticipate'], lagMs: 300 },
					letdown: { clip: 'letdown', lagMs: 500 },
					bigwin: { clip: 'bigwin', over: ['win', 'smallwin', 'anticipate', 'tease', 'letdown'], lagMs: 300 },
				},
				holds: {},
			},
			cues: { win: 'win', bonus: 'tease', bigwin: 'bigwin', letdown: 'letdown', smallwin: 'smallwin', anticipate: 'anticipate' },
		},
	},

	// the studio standard (every game since Goat of Valhalla): one full-scene title screen (it also carries the replay's
	// start details), then a themed entrance: flare-ups and embers, the board drops in, he pops out of a fireball
	// the title screen plays the two intro films in framed cards (cards/intro-N.mp4, drawn by source/tools/make_intro_films.py)
	titleScreen: { films: true },
	// realistic fire drawn in code (tools/fx/realfire.py): a wall of flame along the bottom, and the fireball he pops out of
	// the slow tease (one bonus symbol short): the waiting columns catch fire and drop slowly
	tease: { style: 'blaze', fire: { src: 'decor/fire_real.webp', frames: 32, size: [192, 384], fps: 24 } },
	entrance: {
		style: 'blaze',
		fire: { src: 'decor/fire_real.webp', frames: 32, size: [192, 384], fps: 24 },
		burst: { src: 'decor/burst_real.webp', frames: 24, size: [256, 256], ms: 900 },
	},

	intro: {
		volatility: 4,
		callouts: [
			// live cards: the multiplier ticks up over real flames; the petrol can hops out of the fire
			{ title: 'Fire Multiplier', line: 'Up by one with every tumble. In free spins it never resets', live: { strip: 'pile', label: 'FIRE MULTI', count: [1, 2, 3, 4, 5, 8, 12, 25] }, video: 'cards/intro-1.mp4' },
			{ title: 'Max Burn', line: 'One spin starting on a x2,650 fire, up to 50,000x', live: { strip: 'pile', symbol: 'M', tag: 'x2,650' }, video: 'cards/intro-2.mp4' },
		],
	},

	ambient: {},

	// Scene life (from the Only on Stake study): bulbs twinkle, the door lamp stutters, the wall vent's painted
	// smoke drifts, the bonus dumpsters burn (fire strips over the painted fires), embers rise.
	// Sound: the effects Dylan picked by ear from the first test batch (source/sound, made by
	// source/tools/make_audio.py), with his fixes: no board whoosh, quiet lands, a much quieter tin can, the petrol
	// can's shake only, no sound after the tumble pop, no extra note when winners are found. The bonus fire wipe
	// and the big-win sounds are silent until he picks new ones. The music is the funky 4-level loop.
	audio: {
		fx: {
			land: ['audio/land-1', 'audio/land-2', 'audio/land-3', 'audio/land-4'],
			pop: 'audio/pop', petrol: 'audio/petrol',
			// no anticipation (the fire roar after a bonus symbol) and no winover (the coin shimmer): Dylan, v10
			tick: 'audio/tick', winlow: 'audio/winlow',
			// Dec 2026, chosen by Claude at Dylan's ask (LLMdB, source in /home/claude/df/sfx): the fire roar and fireball of the
			// entrance, and the rising fire roar of the slow tease
			entrance: 'audio/fire-entrance', tease: 'audio/fire-tease',
		},
		// the music and the street dip while those two play, so they never fight it
		duck: { entrance: 0.3, tease: 0.35 },
		levels: {
			base: ['audio/music-base-0', 'audio/music-base-1', 'audio/music-base-2', 'audio/music-base-3'],
			bonus: ['audio/music-bonus-0', 'audio/music-bonus-1', 'audio/music-bonus-2', 'audio/music-bonus-3'],
		},
		// the street ambience sits under the music (v12: the music was lost under it)
		ambience: 'audio/ambience', ambienceVolume: 0.25, musicVolume: 0.7,
		volumes: { land: 0.3, pop: 0.5 },
		silence: ['sfx.win', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin', 'sfx.wildland', 'sfx.reelstop'],
		// the bonus music starts full (level 2), and its loop now opens on the guitar section (source/tools/make_bonus_loop.py)
		// v12: the main music too starts on its full level: its muffled level 0 was hard to hear over the street
		// v13: every bonus plays the music's fullest mix (level 3) from its first moment, as the 6-scatter bonus did
		// (it starts its fire at x25, which already put the music on level 3)
		levelFloor: { base: 2, bonus: 3 },
	},
	// into and out of free spins: a wave of fire with the alley's rubbish thrown up in it
	wipe: { flame: 'decor/flame.png', debris: ['H1', 'H2', 'H3', 'H4', 'M', 'L1', 'L3'] },
	life: {
		flame: 'decor/flame.png',
		embers: 22,
		// fire strips drawn by tools/fx/flames.py (see source/tools/README for the commands)
		strips: {
			pile: { src: 'decor/fire_pile.webp', frames: 24, size: [320, 480], fps: 15 },
			// the bonus dumpsters' fire (Dec 2026, Dylan: better animated): realistic fire from tools/fx/realfire.py, 24 fps,
			// three tongues a pile, out of step, so it never repeats visibly
			blaze: { src: 'decor/fire_pile_real.webp', frames: 32, size: [192, 288], fps: 24 },
			// the vent's smoke, drawn by tools/fx/smoke.py: puffs rise, slow, drift, swell and thin out
			smoke: { src: 'decor/smoke.webp', frames: 36, size: [240, 300], fps: 12 },
		},
		wide: {
			lights: [[0.336, 0.285], [0.4, 0.307], [0.463, 0.299], [0.527, 0.279], [0.589, 0.247], [0.647, 0.207], [0.5, 0.458, 0.8], [0.54, 0.438, 0.8], [0.574, 0.42, 0.8], [0.614, 0.392, 0.8], [0.655, 0.361, 0.8]],
			lamp: [0.852, 0.339],
			// the rubbish in the left bin hops when a spin starts (source/tools/make_trash.py)
			jiggle: [{ img: 'decor/trash_wide.png', box: [0, 0.5597, 0.1367, 0.6472], scene: 'base' }],
			// the vent smoke rises from where the painted wisp leaves the vent (the painted puffs are taken out of
			// the picture by source/tools/make_smoke.py)
			burns: [
				{ strip: 'smoke', at: [0.11, 0.424], w: 22, light: false, scene: 'base' },
				{ strip: 'blaze', at: [0.068, 0.66], w: 44, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.044, 0.665], w: 32, light: false, flip: true, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.093, 0.665], w: 32, light: false, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.945, 0.685], w: 35, flip: true, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.926, 0.69], w: 26, light: false, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.965, 0.69], w: 26, light: false, flip: true, screen: true, scene: 'bonus' },
			],
		},
		tall: {
			lights: [[0.273, 0.198], [0.362, 0.203], [0.453, 0.197], [0.549, 0.185], [0.645, 0.167], [0.735, 0.144], [0.446, 0.293, 0.8], [0.515, 0.284, 0.8], [0.585, 0.272, 0.8], [0.658, 0.256, 0.8], [0.726, 0.238, 0.8]],
			lamp: [0.877, 0.569],
			jiggle: [{ img: 'decor/trash_tall.png', box: [0, 0.8047, 0.1521, 0.8441], scene: 'base' }],
			burns: [
				{ strip: 'smoke', at: [0.118, 0.636], w: 12, light: false, scene: 'base' },
				{ strip: 'blaze', at: [0.085, 0.85], w: 17, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.058, 0.853], w: 13, light: false, flip: true, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.112, 0.853], w: 13, light: false, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.925, 0.862], w: 16, flip: true, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.902, 0.865], w: 12, light: false, screen: true, scene: 'bonus' },
				{ strip: 'blaze', at: [0.95, 0.865], w: 12, light: false, flip: true, screen: true, scene: 'bonus' },
			],
		},
	},

	// the logo's own life on top of its breathing and shine: sparks off the lid (shell/LogoArt.svelte)
	logoLife: {
		sparks: [[0.48, 0.05], [0.52, 0.08], [0.5, 0.13]],
		// the ALLEY letters' painted flame crowns, cut out by source/tools/make_logo_tips.py, lick upwards (v10; Trash Alley logo Dec 2026)
		tips: [
			{ src: 'titles/fire_tip_0.png', box: [0.2483, 0.5017, 0.345, 0.6] },
			{ src: 'titles/fire_tip_1.png', box: [0.345, 0.475, 0.445, 0.6] },
			{ src: 'titles/fire_tip_2.png', box: [0.445, 0.4517, 0.5533, 0.6] },
			{ src: 'titles/fire_tip_3.png', box: [0.5533, 0.4967, 0.6617, 0.6] },
			{ src: 'titles/fire_tip_4.png', box: [0.6617, 0.495, 0.8017, 0.6] },
		],
	},


	// Cuts of assets/ui/digits.png, the painted numbers used for win amounts.
	digits: {
		width: 1579,
		height: 135,
		glyphs: {
			0: [4, 9, 111, 106], 1: [119, 10, 78, 104], 2: [201, 9, 98, 105], 3: [303, 9, 97, 106], 4: [404, 10, 98, 104],
			5: [506, 10, 97, 105], 6: [607, 9, 103, 106], 7: [714, 10, 89, 104], 8: [807, 9, 103, 106], 9: [914, 8, 103, 107],
			'.': [1021, 73, 59, 42], ',': [1084, 74, 59, 59], x: [1147, 26, 105, 88],
			$: [1256, 2, 104, 120], '€': [1364, 10, 99, 105], '¥': [1467, 10, 108, 104],
		},
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Bonus Boost', line: 'Free spins land more often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Hot Streak', line: 'Every bonus that lands is Grease Fire or Inferno.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Inferno Hunt', line: 'Every bonus that lands is Inferno, and every spin starts with the fire on x9.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Flare Up', line: 'One spin that starts with the fire on x330.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Blaze Spin', line: 'One spin that starts with the fire on x1,350.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Burn', line: 'One spin that starts with the fire on x2,650.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Trash Fire', line: '10 free spins. The fire starts on x1 and never resets.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Grease Fire', line: '12 free spins. The fire starts on x10 and never resets.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Bin',
			line: 'Always a bonus: Trash Fire, Grease Fire or Inferno.',
			rating: 5,
			// measured from the published maths (books_mystery weighted by lookUpTable_mystery_0), checked by tools/check-wins.py
			chances: [['Trash Fire', 42.6], ['Grease Fire', 35.0], ['Inferno', 22.4]],
		},
	],

	strictLadder: true,

	bonus: {
		name: 'Trash Fire',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Trash Fire', 5: 'Grease Fire', 6: 'Inferno', 7: 'Inferno' },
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
		'4 bonus symbols start Trash Fire with 10 free spins, 5 start Grease Fire with 12, and 6 or more start Inferno with 15.',
		'In free spins the fire multiplier never resets. It starts on x1, x10 or x25 by bonus.',
		'Inferno always pays at least 1,000x the bet.',
		'3 or more bonus symbols in a free spin add 3 to 10 more free spins.',
		'Flare Up, Blaze Spin and Max Burn are single spins that start with the fire already high. They do not start free spins.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
