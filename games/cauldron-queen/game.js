// Cauldron Queen on the DNL shell (Dec 2026): a loud, goofy witch whose potion shop keeps blowing up.
// Play style after Wicker Husband, bigger and new: 6x5, 15,625 ways, five named spells that make the wilds, and a bonus
// where every spell she casts makes the next one stronger. Big-win maths: maths/cauldron-queen.

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'cauldron-queen',
	title: 'Cauldron Queen',
	version: '0.2.0',

	questionnaire: {
		character: 'A loud, goofy cartoon witch who runs a potion shop and gets every spell slightly wrong',
		setting: 'Her cluttered potion shop: shelves of bottles, a bubbling cauldron, candles and a grumpy black cat',
		mathsModel: '6x5, 15,625 ways, left to right',
		twist: 'Five named spells (Frog Rain, Broom Crash, Cat Attack, Boil Over, Oops!) that make the wilds; in the bonus each spell makes the next one stronger',
		maxWin: 50000,
	},

	// the shop is alive (source/tools/make_scenes.py): the fire flickers through the room, bottles glow, herbs sway, the brew
	// bubbles; at midnight the fire burns green and everything floats
	sceneLife: {
		wide: { pollen: true, glow: true, fires: [[0.853, 0.722, 0.135]], bubbles: { at: [0.859, 0.505, 0.05], color: [1, 0.42, 0.86] } },
		tall: { pollen: true, glow: true, fires: [[0.306, 0.768, 0.085]], bubbles: { at: [0.306, 0.652, 0.032], color: [1, 0.42, 0.86] } },
		bonusWide: { glow: true, float: true, fires: [[0.852, 0.738, 0.16]], fireColor: [0.35, 1, 0.12], bubbles: { at: [0.852, 0.52, 0.062], color: [0.72, 1, 0.3] } },
		bonusTall: { glow: true, float: true, fires: [[0.222, 0.808, 0.1]], fireColor: [0.35, 1, 0.12], bubbles: { at: [0.222, 0.715, 0.036], color: [0.72, 1, 0.3] } },
	},

	palette: { primary: '#7a2fd0', secondary: '#7cf0a4' },

	logoWide: 272,
	frameDye: false,
	frameArt: { size: [1576, 1377], window: [69, 100, 1440, 1200] }, // source/tools/make_frame.py
	glass: { color: '#0d1819', alpha: 0.97 },
	// Dylan, Dec 2026: the board as big as it can be. 6x5
	placement: {
		desktop: { x: 772, y: 402, scale: 0.9 },
		landscape: { x: 772, y: 402, scale: 0.9 },
		tablet: { x: 600, y: 512, scale: 0.92 },
		portrait: { x: 450, y: 606, scale: 0.9 },
	},

	// ElevenLabs takes, chosen and timed in source/tools/make_sounds.py
	audio: {
		fx: { M1: 'audio/move-frogs', M2: 'audio/move-broom', M3: 'audio/move-cat', M4: 'audio/move-boil', M5: 'audio/move-oops', cheer: ['audio/cackle-a', 'audio/cackle-b'], tease: 'audio/tease' },
		// one win or bonus sound at a time (docs/STUDIO-RULES.md)
		limiter: true,
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin', 'cheer', 'M1', 'M2', 'M3', 'M4', 'M5'],
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		// a wild landing: a small tick, no more (Dylan, Dec 2026)
		volumes: { 'sfx.wildland': 0.3 },
		duck: { M1: 0.35, M2: 0.35, M3: 0.35, M4: 0.35, M5: 0.35, cheer: 0.5, 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12 },
	},

	// her spells: each makes or lifts the wilds (maths: SPELL_POWER; scene: shell/Moves.svelte, drawn by shell/witchFx.ts)
	moves: {
		M1: { name: 'Frog Rain', color: '#6be33a', effect: 'frogs', windMs: 1042, source: [0.4, 0.3] },
		M2: { name: 'Broom Crash', color: '#c04bff', effect: 'broom', windMs: 1542, source: [0.1, 0.42] },
		M3: { name: 'Cat Attack', color: '#ff4fb0', effect: 'claws', windMs: 1333, source: [0.15, 0.6] },
		M4: { name: 'Boil Over', color: '#9be51e', effect: 'goo', windMs: 1375, source: [0.12, 0.72] },
		M5: { name: 'Oops!', color: '#ff6ac0', effect: 'poof', windMs: 1042, source: [0.33, 0.53] },
	},

	// she stands on the right, turned to the board (studio rule: the mascot always faces it)
	character: { side: 'right', scale: 0.96, shift: 0.17, canvas: [768, 1344], portrait: true, portraitScale: 1.7, clipMs: 2417, tap: true, handOver: true, clipRest,
		// filmed smaller so nothing is cut off at the picture's side; shown at her own size
		clipZoom: { M1: 1.3, M2: 1.3, M3: 1.3, M4: 1.3, M5: 1.3, win: 1.3, smallwin: 1.3, bigwin: 1.3, bonus: 1.3, letdown: 1.3, tease: 1.3, anticipate: 1.3, 'hero-cardwin': 1, 'hero-cardstart': 1 },
		clipLengths: { M1: 3708, M2: 3667, M3: 4167, M4: 3958, M5: 3917, win: 2417, bigwin: 4667, bonus: 4125, letdown: 4125, 'hero-cardwin': 4125, 'hero-cardstart': 4042 } },

	intro: {
		volatility: 4,
		callouts: [
			{ title: "Witch's Brew", line: 'Every spell makes the next one stronger', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Max Brew', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// the studio polish every game gets (Engine reviewer, Dec 2026)
	polish: { stillCamera: true, spinZoom: true, smallWin: true, anticipation: true },
	// The calm board (28 Dec 2026, docs/ENGINE-TOP30-STUDY.md): quiet lows with no box, each high on its own coloured tile, the wild
	// and the bonus bigger than their cell, the shop darker behind the board
	plates: {
		size: 0.895, flat: true,
		symbols: ['H1'], fill: 0x8f3d10, rim: 0xd98a2a, glow: 0,
		sets: [
			{ symbols: ['H2'], fill: 0x2c6a35, rim: 0x6fae55, glow: 0, flat: true },
			{ symbols: ['H3'], fill: 0x16607a, rim: 0x4fa6c0, glow: 0, flat: true },
			{ symbols: ['H4'], fill: 0x7d1f4c, rim: 0xc85a8c, glow: 0, flat: true },
		],
	},
	symbolSize: { W: 1.2, S: 1.2, H1: 1.0, H2: 1.0, H3: 1.0, H4: 1.0, L1: 0.92, L2: 0.92, L3: 0.92, L4: 0.92, L5: 0.92 },
	sceneShade: ['rgba(16, 12, 18, 0.42)', 'rgba(8, 14, 12, 0.14)'],
	symbolScale: 0.96,
	board: { kind: 'reels', winFx: 'potion', winBurst: { ground: 'sauce', symbols: { H1: ['star', 0xff6ad5], H2: ['bat', 0xa35bff], H3: ['bubble', 0xff5fc4], H4: ['bolt', 0x8a5bff], L1: ['bubble', 0xff5a4a], L2: ['flame', 0x4ab8ff], L3: ['bubble', 0x4ad0f0], L4: ['ghost', 0xb85aff], L5: ['star', 0xffb03a], W: ['bubble', 0xff5fc4], S: ['star', 0xffc43a] } } },
	// Dec 27 2026 (Engine: poor bet UI bar): the studio's standard bar, the card menu, SKIP BONUS in the coin's place
	hud: { accent: '#b6f45a', skipCoin: true, buyCoin: true, buyFace: 'ui/dnl-emblem.webp', deck: { title: ["What's", 'brewing?'], tones: ['#170a2c', '#331654', '#8a3fd1', '#c9f07a'], frame: ['#c79bff', '#8a4fd6', '#4c2390'] } },
	wildBadge: true,
	cardScene: { glow: '#7de04a', clips: { start: 'hero-cardstart', end: 'hero-cardwin' } },
	titleScreen: { signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] }, caps: 'bubble', films: true, filmsColumn: true },
	// she strolls in and blows herself up as the game opens
	entrance: { style: 'move', move: 'M5' },
	// into and out of the bonus: her brew boils over the screen with her surfing it on her broom (28 Dec 2026, source/tools/make_crossing.py)
	wipe: { tide: 'decor/rider.webp', rider: { clip: 'decor/rider.webm', still: 'decor/rider-live.webp' }, painted: true, tones: [{ back: '#ff8ae6', mid: '#d63fc0', front: '#8c1f9c', dark: '#4e1268', ink: '#22082f', foam: '#ffd9fb' }, { back: '#c8ff5a', mid: '#5fc422', front: '#23801f', dark: '#0f4a24', ink: '#082012', foam: '#f0ffc4' }] },
	// each symbol's own filmed win (as Goat and Vampire Husband, sharper)
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: {H1: {frames: 36, ms: 1600}, H2: {frames: 36, ms: 1849}, H3: {frames: 36, ms: 2000}, H4: {frames: 36, ms: 2000}, L1: {frames: 36, ms: 2000}, L2: {frames: 36, ms: 2000}, L3: {frames: 36, ms: 2000}, L4: {frames: 36, ms: 2000}, L5: {frames: 36, ms: 2000}, S: {frames: 36, ms: 2000}, W: {frames: 36, ms: 2000}} },
	// Engine's reviewers, Dec 2026 ("poor animations"): the symbols' own clips play now and then while they rest, and as the wild and the bonus land
	liveAtRest: ['W', 'S', 'H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5'],
	liveOnLand: ['W', 'S'],
	react: { H1: 'nod', H2: 'pop', H3: 'jump', H4: 'unfold', L1: 'roll', L2: 'hop', L3: 'slap', L4: 'swing', L5: 'flip', W: 'flare', S: 'jump' },
	idle: { H1: 'bob', H2: 'tip', H3: 'beat', H4: 'tick', W: 'rock', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	labelFont: 'Titan One',
	// big wins: the whole shop goes up in the air, with her dancing in the middle of the max win
	// one bonus symbol short: her brew boils up the waiting reels
	tease: { style: 'brew', tones: [0xf2ffc8, 0xb4f046, 0x4fb023, 0x0c4522] },
	winShow: { toss: ['L1', 'L2', 'L3', 'L4', 'L5', 'H3', 'H4'], hero: ['hero-cardwin', 'hero-cardstart'], fire: 'green', fine: true, raised: true },

	// Cuts of assets/ui/digits.png, the painted numbers used for win amounts.
	digits: {
		width: 1405,
		height: 114,
		glyphs: {
			0: [8, 0, 86, 114], 1: [104, 0, 59, 114], 2: [173, 0, 75, 114], 3: [258, 0, 74, 114], 4: [342, 0, 75, 114],
			5: [427, 0, 75, 114], 6: [512, 0, 80, 114], 7: [602, 0, 67, 114], 8: [679, 0, 79, 114], 9: [768, 0, 80, 114],
			$: [858, 0, 80, 114], '€': [948, 0, 76, 114], '£': [1034, 0, 73, 114], '¥': [1117, 0, 83, 114], '.': [1210, 0, 43, 114],
			',': [1263, 0, 43, 114], x: [1316, 0, 81, 114],
		},
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Moonlit Brew', tag: 'More bonuses', line: "Witch's Brew lands about four times as often.", rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Witching Hour', tag: 'Better bonuses', line: "Every bonus that lands is Bubbling Brew or Queen's Brew.", rating: 3 },
		{ slot: 3, mode: 'crown', name: "Queen's Call", tag: 'Top bonus only', line: "Every bonus that lands is Queen's Brew.", rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Potion Splash', tag: 'Two spell spin', line: 'One spin with 2 spells guaranteed, at power 2 or 3.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Potion Storm', tag: 'Strong spell spin', line: 'One spin with 2 spells guaranteed, at power 4.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Brew', tag: 'Max win chance',
			// a chance at max win, as on Max Husband; every other spin still has its spells (maths: 1 in 33)
			line: 'A chance at the 50,000x max win. Every other spin is high symbols with 2 spells.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['High-symbol spin with 2 spells', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: "Witch's Brew", tag: 'Bonus', line: '8 free spins. Spells grow stronger, and wilds that land on wilds add up.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Bubbling Brew', tag: 'Super bonus', line: '8 free spins from power 2, with more spells. Wilds on wilds add up.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Cauldron', tag: 'Mystery bonus',
			line: "Always a bonus: Witch's Brew, Bubbling Brew or Queen's Brew.",
			rating: 5,
			// from the maths; tools/check-wins.py checks them
			chances: [["Witch's Brew", 36.4], ['Bubbling Brew', 53.2], ["Queen's Brew", 10.4]],
		},
	],

	strictLadder: true,

	bonus: {
		name: "Witch's Brew",
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: "Witch's Brew", 4: 'Bubbling Brew', 5: "Queen's Brew" },
		looks: {
			3: { color: '#7de04a', accent: '#d6ffa0', air: 'fireflies', tag: 'Something smells wrong…', opens: 'Wilds that land on wilds add up', light: 'linear-gradient(180deg, rgba(40,120,30,0.18), rgba(20,60,30,0.10) 55%, rgba(10,20,10,0.15))' },
			4: { color: '#b06bff', accent: '#e2c4ff', air: 'fireflies', tag: 'Now it is bubbling…', opens: 'Power 2 · wilds that land on wilds add up', light: 'linear-gradient(180deg, rgba(60,20,120,0.42), rgba(50,20,100,0.24) 60%, rgba(20,8,40,0.35))' },
			5: { color: '#ff5fb8', accent: '#ffd23e', air: 'embers', tag: 'Who gave her that bottle…', opens: 'Power 3 · wilds that land on wilds add up', light: 'radial-gradient(ellipse at 50% 110%, rgba(255,80,180,0.42), rgba(150,20,120,0.30) 50%, rgba(30,0,40,0.5))' },
		},
		// Queen's Brew has no buy of its own, so its start card borrows Queen's Call's picture
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '8 free spins · starts at power 1 · every spell makes the next one stronger',
			4: '8 free spins · starts at power 2 · more spells',
			5: '8 free spins · starts at power 3 · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for the same symbol on reels next to each other, starting from the first reel, in any row: 15,625 ways. The pay table shows how many reels each symbol needs.',
		'The wild substitutes for every symbol except the bonus symbol. Wilds land on reels 2 to 6.',
		'A wild can carry a multiplier. Its multiplier applies to every win it is part of; multipliers on different reels multiply each other.',
		'When a wild lands on a wild, their multipliers add up. In the free spins every spot a wild has stood on keeps its multiplier until the bonus ends, and the next wild that lands there adds its own: x2, x3 and up, to 50x at most.',
		'When a spell symbol lands, she casts that spell and the symbol turns wild. Spells never replace bonus symbols. Every spell has a power from 1 to 5; the stronger it is, the more it does.',
		'Frog Rain drops 3 to 7 frogs, and each one lands as a wild. Broom Crash turns cells of a row wild, from 4 cells up to 2 whole rows across reels 2 to 6. Boil Over fills a reel with wilds from the bottom, from 3 cells up to 2 whole reels.',
		'Cat Attack raises the multiplier of every wild on the board by 1 to 3. Oops! turns 2 to 5 kinds of low symbols into high symbols.',
		"3 bonus symbols start Witch's Brew, 4 start Bubbling Brew and 5 start Queen's Brew, each with 8 free spins.",
		'The free spins start at spell power 1, 2 or 3 for those three bonuses. Every spell she casts makes the next one a step stronger, up to power 5. The power never drops during the bonus, and the first free spin always has a spell.',
		"Queen's Brew always pays at least 1,000x the bet.",
		'Potion Splash, Potion Storm and Max Brew are single spins with 2 spells guaranteed. They do not start free spins.',
		'Max Brew pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin of high symbols with 2 spells.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
