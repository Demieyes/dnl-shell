// Hot Mess on the DNL shell (Dec 2026): a cocky gator at a bayou hot sauce eating contest. Kept simple on purpose, and drawn
// like the games that passed review (flat cartoon, thick dark outline; tools/review/style.py).
// Play style after Sweet Bonanza 2500 (Dylan, Dec 26); look, names, maths and rules our own. Maths: maths/hot-mess.
//
// Symbols: H1 the champion's hot sauce, H2 wing, H3 crawfish, H4 buttered corn, L1 chilli, L2 frosty cherry pepper, L3 shocking bell, L4 ghost pepper, L5 starry habanero,
// M pepper bomb (carries a multiplier), S the boiling pot (bonus).

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'hot-mess',
	title: 'Hot Mess',
	version: '0.1.0',

	questionnaire: {
		character: 'A pot-bellied, cocky alligator with a gold tooth, a checked bib and a torn tank top, the reigning hot sauce champion',
		setting: 'A hot sauce eating contest on a bayou dock at sunset; the bonus turns the heat up at night',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'Pepper bombs of up to x2,500 add up and multiply the win; the hotter the bonus, the longer the total stays',
		maxWin: 25000,
	},

	// his voice, out of his own talking clips ( source/tools/make_voice.py); the music steps back under it
	audio: {
		fx: { sayhi: 'audio/sayhi', idle7: 'audio/idle7', sayone: 'audio/sayone', sayshucks: 'audio/sayshucks', saybonus: 'audio/saybonus', saybig: 'audio/saybig', saymore: 'audio/saymore', saymax: 'audio/saymax',
			// the effects (ElevenLabs through Layer, source/tools/make_sounds.py)
			land: 'audio/land', pop: 'audio/pop', tease: 'audio/tease', bombland: 'audio/bombland', petrol: 'audio/boom', multup: 'audio/multup', flood: 'audio/flood' },
		// the drum roll always ends as the last column lands, however long the tease
		teaseEnds: true,
		limiter: true,
		// one win or bonus sound at a time (docs/STUDIO-RULES.md, the Captain Squawk standard)
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin'],
		// what still rings steps aside for the next thing
		cuts: { 'sfx.bonusland': ['sfx.bonusland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
		// lazy zydeco for the main game, a fast one for the bonuses (Lyria 3 Pro, loops cut in source/tools/make_music.py)
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		duck: { 'sfx.bonusland': 0.6, 'sfx.transition': 0.25, 'sfx.bonustrigger': 0.15, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12, petrol: 0.45, flood: 0.4 },
	},

	labelFont: 'Titan One',
	logoWide: 396,
	palette: { primary: '#d3261a', secondary: '#ffc933' },

	// a tumbling, pay-anywhere board. Bombs (M) show their value and multiply the win; the sign over the board holds the
	// total in the two bonuses that keep it.
	// slimmer beams (source/tools/make_frame_slim.py) and a bigger board: symbols of about 100 px on a 1280 x 720 screen (they were 84)
	frameArt: { size: [1543, 1323], window: [112, 120, 1319, 1099] },
	placement: {
		desktop: { x: 772, y: 402, scale: 0.86 },
		landscape: { x: 772, y: 402, scale: 0.86 },
		tablet: { x: 600, y: 548, scale: 0.94 },
		portrait: { x: 450, y: 720, scale: 0.85 },
	},
	// symbols at rest, landing and in a small win are the layered rigs (docs/STUDIO-RULES.md rule 21); big wins keep their drawn sheets
	board: { kind: 'tumble', l2d: 'hot_mess', l2dRest: true, bombs: { label: 'TOTAL MULTI' }, signLines: ['WIN UP TO 25,000x', 'BOMBS UP TO x2,500', '4 POTS = FREE SPINS'], signShift: -1.15, signUp: 0.25, signSize: 0.68, landBounce: 0.2, flyColor: 0xffb01e, winHold: 1600,
		// depth, as on Goat's board (source/tools/make_board.py): brass plates under the high symbols, a shadow under every one
		tiles: { H1: 'ui/plate-high.png', H2: 'ui/plate-high.png', H3: 'ui/plate-high.png', H4: 'ui/plate-high.png' }, tileSize: 0.97, shadows: true,
		// wins under 3x the bet (97 in 100) stay calm: a snappy jump, flash and shine (game/popFx.ts), then a pop; the rest
		// and the bonus pots jump again and again over bigger light
		calmWin: { blast: { H1: 'drop', H2: 'crumb', H3: 'drop', H4: 'corn', L1: 'flame', L2: 'ice', L3: 'bolt', L4: 'drop', L5: 'flame' }, below: 300, hold: 640, dim: 0.5, amount: 0.62, pop: { H1: 0xe8301a, H2: 0xff8a2a, H3: 0xf0432e, H4: 0xffd23a, L1: 0xf0402a, L2: 0x4fb4ff, L3: 0x7ddc3a, L4: 0xb455ff, L5: 0xff9a2a, S: 0xffb02a }, strong: { hold: 1500, beat: 0.74, dim: 0.8, trigger: 1700 } },
		 // (teaseEarly: also held with two pots down while three or more columns are still to come: 1 spin in 37, was 1 in 130)
		 tease: true, teaseEarly: 1, symbolScale: { H1: 0.94, H2: 0.91, H3: 0.92, H4: 0.92, S: 1.08, L1: 1.01, L2: 1, L3: 1, L4: 1, L5: 1, M: 1.2 } },

	// his clips are filmed with room round him for the raised bottle and the fire; source/tools/key_gator.py
	character: { side: 'right', scale: 1.08, shift: 0.17, canvas: [900, 1600], portrait: true, portraitScale: 2, clipMs: 5167, tap: true, handOver: true, clipRest,
		// idle2 swig and burp, idle3 flex, idle4 gold tooth, idle5 juggling, idle6 tapping his foot; the rest are for moments in the game
		extras: ['smallwin', 'anticipate', 'boom', 'dance', 'max', 'idle2', 'idle3', 'idle4', 'idle5', 'idle6',
			// his lines (source/tools/make_voice.py)
			'idle7', 'sayhi', 'sayone', 'sayshucks', 'saybonus', 'saybig', 'saymore', 'saymax'],
		clipLengths: { win: 3625, bigwin: 4708, bonus: 4125, tease: 4542, letdown: 4125, smallwin: 1917, anticipate: 4292, boom: 4333, dance: 4958, max: 4833, idle2: 4167, idle3: 4500, idle4: 4208, idle5: 4667, idle6: 4375, idle7: 4417, sayhi: 4708, sayone: 4542, sayshucks: 3958, saybonus: 4542, saybig: 2417, saymore: 4792, saymax: 5000 } },
	// a nearly solid backing, so the scene behind never competes with the symbols
	glass: { color: '#1b1030', alpha: 0.92 },
	// signs: the three labels are planks from the sauce shack, painted in code (source/tools/make_signs.py), not outlined pills
	titleScreen: { caps: 'symbol:L1', films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } },
	// the bonus and total cards: his bright night scene with him in it, and a plank running with sauce
	// one pot short of a bonus, the columns still to come catch fire (the studio's own fire, tools/fx)
	tease: { style: 'blaze', clears: true, color: 0xff7a1a, fire: { src: 'decor/fire.webp', frames: 32, size: [192, 384], fps: 24 } },
	bonusStart: { style: 'sauce' },
	// clips: he really moves on the two cards (his own filmed bonus laugh and his dance), not a still that sways
	cardScene: { glow: '#ff8a2e', bright: true, figureRight: '-3.5vw', clips: { start: 'bonus', end: 'dance' } },
	entrance: { style: 'sauce' },
	// into and out of the bonus: a wave of hot sauce rises over the screen with him riding it in his boiling pot (28 Dec 2026,
	// source/tools/make_scatter.py); the sauce burns darker in the night scene
	wipe: { tide: 'decor/rider.png', tones: [{ back: '#ffb03a', mid: '#f4602a', front: '#d8301f', dark: '#aa1c17', ink: '#2b0708', foam: '#ffe6a6' }, { back: '#ff7a2a', mid: '#c4243f', front: '#821a4c', dark: '#5f123f', ink: '#22061c', foam: '#ffc27a' }] },
	// the painted win numbers (source/tools/make_digits.py)
	digits: { width: 3065, height: 150, glyphs: { 0: [4, 23, 112, 125], 1: [120, 21, 77, 123], 2: [201, 19, 98, 124], 3: [303, 22, 99, 125], 4: [406, 23, 99, 122], 5: [509, 21, 97, 125], 6: [610, 21, 105, 125], 7: [719, 22, 93, 123], 8: [816, 19, 103, 125], 9: [923, 21, 103, 125], '.': [1030, 89, 53, 56], ',': [1087, 77, 52, 67], x: [1143, 35, 115, 109], '+': [1262, 49, 88, 94], '$': [1354, 11, 102, 139], '€': [1460, 26, 104, 124], '£': [1568, 13, 100, 134], '¥': [1672, 22, 114, 124], A: [1790, 21, 119, 123], C: [1913, 24, 104, 125], X: [2021, 23, 116, 124], M: [2141, 23, 129, 122], R: [2274, 19, 116, 126], S: [2394, 20, 104, 125], G: [2502, 22, 105, 124], U: [2611, 22, 109, 123], D: [2724, 20, 114, 125], T: [2842, 22, 105, 124], B: [2951, 24, 110, 124] } },
	hud: { skin: 'viking', accent: '#ffc933', skipCoin: true, buyCoin: true, buyFace: 'ui/dnl-emblem.webp', deck: { title: ['Pick your', 'heat'], tones: ['#200806', '#4a1711', '#e0301a', '#ffb347'] } },
	polish: { stillCamera: true, spinZoom: false, smallWin: true, anticipation: true, livingBoard: true, litCharacter: true },
	// the painting moves (tools/make-scene-life.py, source/scene-life.json; rule 26)
	sceneLife: {
		title: true,
		wide: { glow: true, drift: true, water: 0.595, swings: [[0.022, 0.33, 0.075, 0.27]], fires: [[0.765, 0.745, 0.085]], lights: [[0.266, 0.03, 0.06], [0.358, 0.08, 0.06], [0.445, 0.105, 0.05], [0.689, 0.09, 0.055], [0.745, 0.075, 0.055], [0.271, 0.127, 0.045], [0.347, 0.177, 0.045], [0.182, 0.172, 0.09]] },
		tall: { glow: true, drift: true, water: 0.585, fires: [[0.88, 0.722, 0.045]], lights: [[0.07, 0.147, 0.03], [0.215, 0.163, 0.03], [0.375, 0.172, 0.03], [0.515, 0.174, 0.03], [0.655, 0.17, 0.03], [0.795, 0.162, 0.03], [0.935, 0.147, 0.03], [0.085, 0.34, 0.05]] },
		bonusWide: { glow: true, drift: true, water: 0.6, swings: [[0.022, 0.33, 0.075, 0.27]], flies: 8, fires: [[0.762, 0.75, 0.3], [0.065, 0.725, 0.09], [0.13, 0.875, 0.08]], lights: [[0.266, 0.03, 0.06], [0.358, 0.08, 0.06], [0.445, 0.105, 0.05], [0.689, 0.09, 0.055], [0.745, 0.075, 0.055], [0.271, 0.127, 0.045], [0.347, 0.177, 0.045], [0.182, 0.172, 0.09]] },
		bonusTall: { glow: true, drift: true, water: 0.59, flies: 6, fires: [[0.88, 0.735, 0.19], [0.055, 0.845, 0.04]], lights: [[0.07, 0.147, 0.03], [0.215, 0.163, 0.03], [0.375, 0.172, 0.03], [0.515, 0.174, 0.03], [0.655, 0.17, 0.03], [0.795, 0.162, 0.03], [0.935, 0.147, 0.03], [0.085, 0.34, 0.05]] },
	},

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Pepper Bombs', line: 'Up to x2,500 each, and they all add up', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Ghost Pepper', line: 'Every bomb is x10 or more and the total never resets', featureSlot: 9, video: 'cards/intro-2.mp4' },
		],
	},

	// only the bomb is filmed: its blast (source/live2), with the new bomb painted into it (source/tools/bomb_blast.py)
	// every other symbol's own animation is made in code from its picture, at no cost (source/tools/sprite_moves.py, tools/spritekit.py;
	// Engine's Discord, 29 Dec 2026: "the symbols on the reels feel a bit static... try using sprite sheets")
	liveSymbols: { frame: 352, cols: 6, clips: { M: { frames: 30, ms: 1500, scale: 1024 / 460, anchorY: 0.5273, glance: false, front: true }, H1: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, H2: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, H3: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, H4: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, L1: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, L2: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, L3: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, L4: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, L5: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 }, S: { frames: 24, ms: 1400, frame: 256, scale: 768 / 560 } } },

	// each symbol's own move when it wins (apps/shell/src/game/react.ts), until its animated clip is in
	react: { H1: 'swing', H2: 'nod', H3: 'hop', H4: 'pop', S: 'jump', M: 'flare', L1: 'swing', L2: 'nod', L3: 'pop', L4: 'nod', L5: 'pop' },
	idle: { M: 'beat' }, // the rest breathe in their own rigs
	ambient: {},

	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Spicy', tag: 'More bonuses', line: 'Bonuses land over five times as often.', rating: 2 },
		{ slot: 4, mode: 'attack', name: 'Bomb Bite', tag: 'One bomb spin', line: 'One spin with at least 3 pepper bombs. It always wins.', rating: 3 },
		{ slot: 7, mode: 'swarm', name: 'Medium Heat', tag: 'Bonus', line: '10 free spins with pepper bombs of up to x2,500.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Extra Hot', tag: 'Super bonus', line: '10 free spins. Bombs in a win add to a total that never resets.', rating: 4 },
		{ slot: 9, kind: 'buy', mode: 'ultra', name: 'Ghost Pepper', tag: 'Legendary bonus', line: '10 free spins. Every bomb is x10 or more and the total never resets.', rating: 5 },
	],
	strictLadder: false, // five options at their own prices (Dylan: keep it simple)

	bonus: {
		name: 'Free Spins',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Medium Heat', 5: 'Extra Hot', 6: 'Ghost Pepper' },
		tierSlots: { 4: 7, 5: 8, 6: 9 },
		tierLines: {
			4: 'Pepper bombs add up and multiply the win',
			5: 'Bombs in a win add to a total that never resets',
			6: 'Every bomb is x10 or more, and the total never resets',
		},
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'A pepper bomb lands with a multiplier from x2 to x2,500. Bombs land only in free spins and in Bomb Bite. They stay on the board while symbols fall. When the falling ends with a win, every bomb on the board is added up and the win is multiplied by the total.',
		'4 bonus symbols start Medium Heat, 5 start Extra Hot and 6 start Ghost Pepper, each with 10 free spins.',
		'In Medium Heat the bombs multiply the win of their own spin. In Extra Hot and Ghost Pepper every bomb in a winning spin is added to a total that never resets, and the win is multiplied by that total. In Ghost Pepper every bomb is x10 or more.',
		'No bonus symbols land in free spins. A bonus always pays at least 1x the bet.',
		'Extra Spicy costs 3x the bet a spin. Bomb Bite is a single spin with 3 to 6 bombs and does not start free spins.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
