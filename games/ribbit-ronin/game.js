// Ribbit Ronin on the DNL shell: a bullfrog samurai beside a riverside village at sunset (BRIEF.md). Built on Goat of Valhalla's recipe (board,
// ladder, pace, character on the right) with its own character, world, feature and maths.
// Numbers in the lines below are measured from its own maths (maths/ribbit-ronin, math/mode_stats.json).

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'ribbit-ronin',
	title: 'Ribbit Ronin',
	version: '0.1.0',

	questionnaire: {
		character: 'A cocky bullfrog samurai: torn straw hat, navy robe, red shoulder armour, orange sash, a long sword on his shoulder',
		setting: 'A stilt-house river village at sunset; the free spins are at a mossy shrine in a bamboo swamp by moonlight',
		mathsModel: '6x5, 15,625 ways, left to right',
		twist: 'The Cut: he slashes a line across the board and every symbol on it turns into the same symbol. A golden cut puts multipliers on them, and they multiply each other',
		maxWin: 50000,
	},

	palette: { primary: '#c3272b', secondary: '#f6b83a' },

	// He stands on the right and looks at the board. His clips are four filmed takes from one picture (source/tools/make_films.py)
	character: { side: 'right', handOver: true, calm: true, film: true, calmPlays: { win: 'win', bonus: 'win', bigwin: 'bigwin', max: 'bigwin', letdown: 'letdown', tease: 'tease' }, scale: 1, shift: 0.1, canvas: [900, 1600], portrait: true, portraitScale: 1.9, portraitRise: 0.3, clipMs: 2458, tap: true,
		extras: ['slash'],
		clipLengths: { idle: 5000, slash: 1125, win: 2979, bonus: 2979, bigwin: 4729, letdown: 5042, tease: 5042 } },

	// The Cut (game/slashFx.ts): the blade strikes 458 ms into his clip; he stands in the strike from 750 ms while there are cuts to make
	slash: { hit: 458, hold: 750, meter: 'ui/sign-multi.webp' },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'The Cut', line: 'Every symbol he slices turns into the same one. A golden cut adds multis that multiply each other', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Swamp Duel', line: 'He cuts on every free spin, and the golden multis stay and grow', featureSlot: 7, video: 'cards/intro-2.mp4' },
		],
	},

	polish: { stillCamera: true },
	glass: { color: '#0e2430', alpha: 0.96 },
	// slim beams and a big board: symbols of about 100 px on a 1280 x 720 screen
	frameArt: { size: [1460, 1258], window: [118, 120, 1224, 1020] },
	placement: {
		desktop: { x: 772, y: 408, scale: 0.9 },
		landscape: { x: 772, y: 408, scale: 0.9 },
		tablet: { x: 600, y: 548, scale: 0.96 },
		portrait: { x: 450, y: 690, scale: 0.87 },
	},
	frameName: true,
	frameDye: false,
	symbolScale: 0.92,
	labelFont: 'Titan One',
	winFont: 'Titan One',
	// the painted win numbers (source/tools/make_assets.py digits)
	digits: { width: 3804, height: 200, glyphs: { 0: [4, 12, 154, 176], 1: [162, 12, 111, 176], 2: [277, 12, 135, 176], 3: [416, 12, 133, 176], 4: [553, 12, 136, 176], 5: [693, 12, 133, 176], 6: [830, 12, 150, 176], 7: [984, 12, 142, 176], 8: [1130, 12, 155, 176], 9: [1289, 12, 143, 176], '.': [1436, 117, 73, 71], ',': [1513, 116, 73, 83], '$': [1590, 12, 135, 176], '€': [1729, 12, 152, 176], '£': [1885, 12, 146, 176], '¥': [2035, 12, 158, 176], x: [2197, 21, 142, 158], '+': [2343, 21, 142, 158], A: [2489, 12, 128, 176], C: [2621, 12, 128, 176], M: [2753, 12, 128, 176], R: [2885, 12, 128, 176], S: [3017, 12, 123, 176], G: [3144, 12, 128, 176], U: [3276, 12, 128, 176], D: [3408, 12, 128, 176], T: [3540, 12, 128, 176], B: [3672, 12, 128, 176] } },
	plates: { symbols: ['H1', 'H2', 'H3', 'H4'], fill: 0x4a1418, rim: 0xf0b43a, glow: 0x7a4310, size: 0.93 },
	hud: { skin: 'viking', accent: '#f6b83a', buyCoin: true, buyFace: 'ui/dnl-emblem.webp', skipAside: true, skipCoin: true, skipFace: 'ui/skip.webp' },
	titleScreen: { stand: 'decor/pad.webp', caps: 'symbol:W', films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'], drop: 11 } },
	cardScene: { glow: '#f6b83a', bright: true, sharp: true, clips: { start: 'win', end: 'win' } },
	// two painted doors shut, and he cuts them open: out of the title, into the free spins and back
	wipe: { doors: 'decor/doors.webp', flyers: false },
	entrance: { style: 'cut' },
	tease: { style: 'blade', color: 0xf6b83a, teaseAt: { blood: 3, crown: 3 } },
	idle: { H1: 'breathe', H2: 'rock', H3: 'tip', H4: 'rock', W: 'beat', S: 'breathe', L1: 'bob', L2: 'bob', L3: 'rock', L4: 'bob', L5: 'breathe' },
	idleLevel: 1.9,
	// every symbol's own animation (source/tools/sprite_moves.py): as it wins, and now and then while it rests
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 24, ms: 1700 }, H2: { frames: 24, ms: 1700 }, H3: { frames: 24, ms: 1700 }, H4: { frames: 24, ms: 1700 }, L1: { frames: 24, ms: 1700 }, L2: { frames: 24, ms: 1700 }, L3: { frames: 24, ms: 1700 }, L4: { frames: 24, ms: 1700 }, L5: { frames: 24, ms: 1700 }, S: { frames: 24, ms: 1700 }, W: { frames: 24, ms: 1700 } } },
	liveRest: [2600, 7500],
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W'],
	react: { H1: 'nod', H2: 'swing', H3: 'swing', H4: 'pop', L1: 'hop', L2: 'flip', L3: 'roll', L4: 'hop', L5: 'pop', W: 'flare', S: 'jump' },
	// the painting moves (tools/make-scene-life.py makes its life maps from source/scene-life.json): clouds, leaves, water, lanterns, and fireflies in the swamp
	sceneLife: {
		title: true,
		wide: { glow: true, drift: true, water: 0.69, lights: [[0.052, 0.275, 0.17], [0.14, 0.36, 0.13], [0.215, 0.52, 0.09], [0.288, 0.646, 0.06], [0.247, 0.637, 0.07], [0.04, 0.375, 0.12]], swings: [[0.052, 0.195, 0.066, 0.165], [0.14, 0.3, 0.052, 0.12], [0.215, 0.485, 0.034, 0.066]] },
		tall: { glow: true, drift: true, water: 0.69, lights: [[0.01, 0.435, 0.07], [0.122, 0.481, 0.06], [0.2, 0.578, 0.04], [0.291, 0.651, 0.03], [0.142, 0.598, 0.045]], swings: [[0.122, 0.452, 0.027, 0.058], [0.2, 0.561, 0.016, 0.034]] },
		bonusWide: { glow: true, drift: true, water: 0.64, flies: 12, lights: [[0.089, 0.665, 0.14], [0.28, 0.53, 0.11], [0.935, 0.545, 0.15]] },
		bonusTall: { glow: true, drift: true, water: 0.69, flies: 9, lights: [[0.035, 0.718, 0.07], [0.275, 0.656, 0.05], [0.97, 0.67, 0.07]] },
	},
	ambient: { petals: 22, petalsBehind: true },
	spin: { normal: { reelPaddingMultiplierNormal: 0.16, reelSpinDelay: 58, reelPreSpinSpeed: 3.6, reelSpinSpeed: 4.8 }, turbo: { reelPreSpinSpeed: 3.6, reelSpinSpeed: 3.4 }, super: { reelPreSpinSpeed: 2.8, reelSpinSpeed: 2.8 } },

	// the songs are our own recorded-instrument score (source/tools/import_llmdb.py), the effects ElevenLabs through Layer (source/tools/make_sounds.py):
	// one win or bonus sound at a time, over a lowered song
	audio: {
		fx: { slash: ['audio/slash', 'audio/slash-2', 'audio/slash-3', 'audio/slash-4'], goldslash: 'audio/slash-gold', multi: 'audio/multi', draw: 'audio/draw', turn: 'audio/turn', tease: 'audio/tease', transitionOut: 'audio/transition-out', bonusEnd: 'audio/bonus-end',
			winlow: 'audio/winlow', winover: 'audio/winover', countup: 'audio/countup', countupEnd: 'audio/countup-end',
			'tier-nice': 'audio/tier-1', 'tier-amazing': 'audio/tier-2', 'tier-epic': 'audio/tier-3', 'tier-mega': 'audio/stinger-bigwin', 'tier-insane': 'audio/tier-5', 'tier-max': 'audio/stinger-maxwin' },
		lane: ['sfx.win', 'sfx.wildland', 'winlow', 'winover', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'transitionOut', 'bonusEnd', 'tier-nice', 'tier-amazing', 'tier-epic', 'tier-mega', 'tier-insane', 'tier-max'],
		duck: { 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, transitionOut: 0.25, slash: 0.6, goldslash: 0.45, multi: 0.55, tease: 0.35, bonusEnd: 0.1, winover: 0.6, 'tier-nice': 0.12, 'tier-amazing': 0.12, 'tier-epic': 0.12, 'tier-mega': 0.1, 'tier-insane': 0.1, 'tier-max': 0.1 },
		limiter: true, oneWin: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.5,
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Lucky Lily', line: 'Free spins land about four times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Moonlit Hunt', line: 'Every bonus that lands is Double Edge or Ronin Rage.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Rage Hunt', line: 'Every bonus that lands is Ronin Rage. He cuts more often too.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Triple Cut', line: 'One spin with 3 cuts, sometimes 4. The last one can be golden.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Five Blades', line: 'One spin with 5 cuts. The last one can be golden.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Ribbit', line: 'One spin of high symbols only, with 3 or 4 cuts. The last one can be golden.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Swamp Duel', line: '10 free spins, a cut on every one. Golden cuts build a multiplier that stays.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Double Edge', line: '12 free spins with more cuts and more golden ones. The multiplier stays and grows.', rating: 4 },
		{ slot: 9, mode: 'mystery', name: 'Mystery Scroll', line: 'Always a bonus: Swamp Duel, Double Edge or Ronin Rage.', rating: 5, chances: [['Swamp Duel', 44.0], ['Double Edge', 40.0], ['Ronin Rage', 16.0]] },
	],
	strictLadder: true,

	bonus: {
		name: 'Swamp Duel',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Swamp Duel', 4: 'Double Edge', 5: 'Ronin Rage' },
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · He cuts on every spin · Golden multis stay and grow',
			4: '12 free spins · He cuts on every spin, often twice · Golden multis stay and grow',
			5: '15 free spins · At least 2 cuts on every spin · Golden multis stay and grow · Pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3 or more of the same high symbol, or 4 or more of the same paper animal, on reels next to each other, starting from the first reel, in any row: 15,625 ways.',
		'The golden frog is wild: it substitutes for every symbol except the bonus symbol. It lands on reels 2 to 5.',
		'The Cut: on any regular spin the frog may slash the board once or twice. A cut is a straight line across all six reels, and every symbol it runs through turns into the same symbol, picked at random. The wins are counted after the cuts.',
		'When a spin has more than one cut, every cut symbol turns into the same symbol. Wilds on the line stay wild. A cut never runs through a bonus symbol.',
		'The Golden Cut: in every mode, the last cut of a spin can be golden. Then 1 to 6 of the symbols on it (1 to 3 in the free spins) also carry a multiplier of x2, x3, x5 or x10, never two on the same reel. The multipliers on the board multiply each other, and the total multiplies everything that spin wins.',
		'The bonus multiplier: the free spins start at x1. The first golden cut sets the bonus multiplier to its total, and every later golden cut adds its total to it. It multiplies every win from then on, including the spin it grows on, and it stays until the free spins end.',
		'3 bonus symbols start Swamp Duel with 10 free spins, 4 start Double Edge with 12, and 5 or 6 start Ronin Rage with 15.',
		'In the free spins he cuts on every spin: 1 to 3 cuts in Swamp Duel, 1 to 4 in Double Edge and 2 to 4 in Ronin Rage. A new symbol is picked on every spin. Bonus symbols do not land in the free spins.',
		'A free spin or one-spin feature can also be cut five times from edge to edge, turning the whole board into helmets. That pays the most the game can pay. Golden cuts can reach it too.',
		'Ronin Rage always pays at least 1,000x the bet. In Mystery Scroll that is twice its price.',
		'Triple Cut is one spin with 3 or 4 cuts, Five Blades is one spin with 5 cuts, and Max Ribbit is one spin of high symbols only with 3 or 4 cuts. They do not start free spins.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
