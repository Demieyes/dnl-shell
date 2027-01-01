// Dice Yard on the DNL shell (Dec 2026): Dice Studios' first game, for DiceDad. Farm Dad (his dice head is the studio's, the rest of him
// changes per game) in a farmyard where every pay symbol is a dice with a face of its own. The bonus is hold and win with eggs.
// Decisions: BRIEF.md. Maths: maths/dice-yard. Art: source/art and source/tools/make_art.py.
//
// Symbols (3D figures drawn in ink and three tones, source/tools/dice3d): H1 orange rooster, H2 milk can, H3 hay bale, H4 sprouting crate, L1 furious bull, L2 weeping cow, L3 queasy pig,
// L4 winking goat, L5 shocked sheep, W the laughing white dice in a straw hat (wild), S the golden egg in its nest (bonus).

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'dice-yard',
	studio: 'dice-studios',
	title: 'Dice Yard',
	version: '0.8.3',

	questionnaire: {
		character: 'Farm Dad: a dad with a big white dice for a head, an orange jacket, a cream vest and a grumpy brown hen under his arm',
		setting: 'A cartoon farmyard at sunrise; the bonus is inside the hen house at night',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'Eggs double the nest they land on, up to x128; then a dice coin rolls on every marked nest and is paid times its number',
		maxWin: 10000,
	},

	palette: { primary: '#f0700c', secondary: '#ffd23a' },
	frameArt: { size: [1320, 1124], window: [85, 101, 1152, 922] }, // source/tools/make_art.py
	frameDye: false,
	placement: {
		desktop: { x: 752, y: 403, scale: 1.035 },
		landscape: { x: 752, y: 403, scale: 1.035 },
		tablet: { x: 600, y: 510, scale: 1.13 },
		portrait: { x: 450, y: 722, scale: 1.045 },
	},
	glass: { color: '#2a1312', alpha: 0.94 },
	symbolScale: 0.87,
	board: { kind: 'reels', winBurst: { ground: 'none', symbols: { H1: ['coin', 0xffd23a], H2: ['star', 0xdfe8f2], H3: ['straw', 0xffc62e], H4: ['splinter', 0xe0a060], L1: ['star', 0xff5a3c], L2: ['drop', 0x58b8ff], L3: ['drop', 0x7ddc3a], L4: ['star', 0xc07aff], L5: ['star', 0xff8ac0], W: ['straw', 0xffc62e], S: ['straw', 0xffd23a] } } },
	plates: {
		symbols: ['H1', 'H2', 'H3', 'H4'],
		fill: 0x5a2c22,
		rim: 0xf2a53a,
		glow: 0x8a4a1c,
		sets: [{ symbols: ['L1', 'L2', 'L3', 'L4', 'L5'], fill: 0x43211d, rim: 0x8a5a48, glow: 0x5a3228 }],
	},

	// the egg bonus (shell game/yard.svelte.ts and shell/Yard.svelte)
	yard: true,

	// his clips: MiniMax H3 through Layer, keyed by source/tools/keyvid.py; every one starts and ends in the same pose
	character: { side: 'right', scale: 0.84, gapFit: 2.15, shift: 0.01, canvas: [768, 1344], portrait: true, portraitScale: 1.36, portraitIn: 2.5, cut: true, clipMs: 5167, clipLengths: { anticipate: 2833, bigwin: 4375, bonus: 4083, dance: 4583, 'hero-cardstart': 4333, 'hero-cardwin': 4958, 'hero-maxwin': 4458, idle: 3833, idle2: 4250, idle3: 3500, idle4: 4000, idle5: 4667, letdown: 4500, smallwin: 4208, tease: 4750, win: 4375 }, tap: true, handOver: true, clipRest, extras: ['smallwin', 'anticipate', 'dance', 'idle2', 'idle3', 'idle4', 'idle5'], fullWinFrom: 500, clipZoom: { anticipate: 1.087, smallwin: 1.1875, bonus: 1.1875, dance: 1.1875, idle2: 1.1875, idle3: 1.1875, 'hero-cardstart': 1.1875, 'hero-cardwin': 1.1875, win: 1.484, bigwin: 1.484, letdown: 1.484, 'hero-maxwin': 1.484 } },
	titleScreen: { signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'], lift: 7.5 }, caps: 'symbol:S', films: true, filmsColumn: true, filmsWide: '21vw', filmsAspect: '5 / 4', heroRight: '-4vw', heroScale: 0.88 },
	entrance: { style: 'barrow', barrow: 'decor/barrow.webp' },
	cardScene: { filmHeight: '101vh', uprightHeight: '43vh', glow: '#ffb347', bright: true, crisp: true, sign: 'decor/win-sign.webp', clips: { start: 'hero-cardstart', end: 'hero-cardwin' }, uprightRight: '1vw' },
	wipe: { stampede: { wall: 'decor/straw-wall.webp', hens: 'yard/hens.webp' } },
	// 4 of the 6 eggs down with a reel to come (a reel can bring 4): about 1 spin in 31, 1 in 8 of them a bonus (tools/check-teases.py)
	tease: { style: 'hay', long: 11, teaseAt: { base: 4, boost: 4 } },
	winShow: { size: 0.7, lift: '12vh', sizeUp: 0.86, toss: ['S', 'H1', 'L1', 'L2', 'L4', 'H3'], hero: ['hero-maxwin', 'hero-cardwin'], step: { from: 'epic', clips: ['bigwin', 'dance'] }, raised: true, flat: ['#ff8a1e', '#ffb53c'], bits: 'straw' },
	// the painted win numbers (tools/make-digits.py)
	digits: { width: 2470, height: 150, glyphs: { 0: [4, 26, 90, 103], 1: [98, 26, 62, 102], 2: [164, 25, 78, 103], 3: [246, 26, 78, 103], 4: [328, 27, 80, 101], 5: [412, 26, 78, 103], 6: [494, 25, 83, 104], 7: [581, 25, 74, 103], 8: [659, 26, 82, 103], 9: [745, 25, 83, 104], '.': [832, 76, 43, 49], ',': [879, 76, 43, 64], x: [926, 36, 90, 88], '+': [1020, 45, 72, 80], '$': [1096, 20, 83, 115], '€': [1183, 27, 81, 102], '£': [1268, 19, 78, 109], '¥': [1350, 26, 90, 102], A: [1444, 27, 94, 101], C: [1542, 26, 82, 103], X: [1628, 26, 93, 102], M: [1725, 26, 106, 103], R: [1835, 25, 90, 103], S: [1929, 26, 83, 103], G: [2016, 25, 85, 104], U: [2105, 26, 89, 103], D: [2198, 27, 89, 101], T: [2291, 26, 84, 102], B: [2379, 25, 87, 103] } },
	hud: { plank: 'bar', accent: '#ffd23a', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'eggs'], tones: ['#2a120c', '#5a2a16', '#f0700c', '#ffd23a'] } },
	polish: { stillCamera: true, spinZoom: false, smallWin: true, anticipation: true, litCharacter: true, bigWins: true, keepSpins: true, restless: true },
	labelFont: 'Titan One',

	// Soundza AI takes (source/tools/import_sounds.py, source/SOUNDS.md) and a few made here (source/tools/make_sounds.py). Main song: Dylan's pick (29 Dec 2026)
	audio: {
		fx: { eggland: 'audio/eggland', crack: 'audio/crack', roll: 'audio/roll', extra: 'audio/extra', wheel: 'audio/wheel', coins: 'audio/coins', coinstop: 'audio/coinstop', coinpay: 'audio/coinpay', barrow: 'audio/barrow', tease: 'audio/tease' },
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'wheel', 'extra', 'stinger.bigwin', 'stinger.maxwin'],
		duck: { 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12, wheel: 0.5 },
		limiter: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
	},

	// every dice is a 3D figure drawn in ink and three hard tones (source/tools/dice3d, free): its own win move, and what it does while it waits
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: {
		H1: { frames: 36, ms: 1700, anchorY: 0.57 }, H2: { frames: 36, ms: 1550, anchorY: 0.57 }, H3: { frames: 36, ms: 1500, anchorY: 0.57 }, H4: { frames: 36, ms: 1700, anchorY: 0.57 }, L1: { frames: 36, ms: 1600, anchorY: 0.57 }, L2: { frames: 36, ms: 1800, anchorY: 0.57 }, L3: { frames: 36, ms: 1700, anchorY: 0.57 }, L4: { frames: 36, ms: 1500, anchorY: 0.57 }, L5: { frames: 36, ms: 1500, anchorY: 0.57 }, S: { frames: 36, ms: 1900, anchorY: 0.57 }, W: { frames: 36, ms: 1600, anchorY: 0.57 },
		H12: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, H22: { frames: 48, ms: 2050, frame: 232, scale: 720 / 560 }, H32: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, H42: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, L12: { frames: 48, ms: 2000, frame: 232, scale: 720 / 560 }, L22: { frames: 48, ms: 2050, frame: 232, scale: 720 / 560 }, L32: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, L42: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, L52: { frames: 48, ms: 2000, frame: 232, scale: 720 / 560 }, S2: { frames: 48, ms: 2150, frame: 232, scale: 720 / 560 }, W2: { frames: 48, ms: 1700, frame: 232, scale: 720 / 560 } } },
	liveIdle: true,
	landing: { H1: 'strut', H2: 'clank', H3: 'flop', H4: 'rattle', W: 'party', S: 'wobble', L1: 'stomp', L2: 'blub', L3: 'reel', L4: 'swagger', L5: 'gasp' },
	react: { H1: 'jump', H2: 'swing', H3: 'hop', H4: 'nod', L1: 'sizzle', L2: 'slap', L3: 'roll', L4: 'flip', L5: 'pop', W: 'flare', S: 'unfold' },
	idle: { H1: 'strut', H2: 'boil', H3: 'munch', H4: 'sprout', W: 'laugh', S: 'hatch', L1: 'rage', L2: 'sob', L3: 'woozy', L4: 'swagger', L5: 'startle' },
	idleWave: true,
	idleGain: 0.15,
	farm: true, // scarecrow, clouds, hens, lantern (source/tools/make_farm.py)
	ambient: {},

	intro: {
		volatility: 3,
		callouts: [
			{ title: 'Egg Bonus', line: 'Every egg doubles its nest, up to x128', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Wagon Wheel', line: 'More spins, five golden eggs, or double them all', featureSlot: 8, video: 'cards/intro-2.mp4' },
		],
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Eggs', tag: 'More bonuses', line: 'The bonuses land about five times as often.', rating: 2 },
		{ slot: 4, mode: 'stampede', name: 'Hen Stampede', tag: 'Always wins', line: 'Hens run over the reels and leave 3 to 12 wilds. A golden hen may multiply the win up to x10.', rating: 3 },
		{ slot: 5, mode: 'crop', name: 'Bumper Crop', tag: 'All nests x64', line: 'All 20 nests start at x64 and a coin rolls on every one. Every coin pays times 64.', rating: 5 },
		{ slot: 7, mode: 'bonus', name: 'Egg Bonus', tag: 'Bonus', line: '6 egg spins. Every egg doubles its nest, then coins pay times the nest.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Egg Bonus', tag: 'Super bonus', line: '6 egg spins. The first eggs start their nests at x4.', rating: 4 },
	],
	strictLadder: false, // five options at their own prices (Dylan, 29 Dec 2026: 100x and 300x bonuses, the 50x Hen Stampede; DiceDad: the 500x Bumper Crop)

	bonus: {
		name: 'Egg Bonus',
		triggerSymbol: 'S',
		triggerCount: 6,
		spinsLabel: 'egg spins',
		tierOf: { 6: 4, 7: 4, 8: 5, 9: 5, 10: 5, 11: 5, 12: 5 },
		tiers: { 4: 'Egg Bonus', 5: 'Super Egg Bonus' },
		tierSlots: { 4: 7, 5: 8 },
		tierLines: { 4: 'Every egg doubles its nest', 5: 'The first eggs start their nests at x4' },
		looks: {
			4: { color: '#ffb52e', accent: '#ffe27a', air: 'straw', tag: 'Shhh, they are laying…', opens: 'Every egg doubles its nest', light: 'rgba(255,170,60,0.05)' },
			5: { color: '#ff5a3c', accent: '#ffd23a', air: 'embers', tag: 'The whole coop is up!', opens: 'The first eggs start at x4', light: 'rgba(210,50,20,0.22)' },
		},
		retrigger: 'The bonuses cannot be retriggered: no bonus symbols land during the egg spins. 3 or more eggs on one egg spin give 1 extra spin, up to 15 egg spins in all.',
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The white dice is wild: it substitutes for every symbol except the bonus egg. Wilds land on reels 2, 3 and 4.',
		'6 or 7 bonus eggs anywhere start the Egg Bonus. 8 or more start the Super Egg Bonus. Each has 6 egg spins on a board of 20 nests.',
		'The eggs that started the bonus mark their nests: x2 in the Egg Bonus, x4 in the Super Egg Bonus.',
		'Every egg that lands on an empty nest marks it x2. Every egg that lands on a marked nest doubles it, up to x128. Nests keep their number until the bonus ends.',
		'3 or more eggs on one egg spin give 1 extra spin. A bonus has at most 15 egg spins.',
		'The wagon wheel can turn up between egg spins. It gives 2 more spins (40%), 5 golden eggs (35%) or doubles every marked nest (25%).',
		'When the egg spins are over, a coin worth 0.5x to 100x the bet rolls on every marked nest. Each coin is paid times the number on its nest. Bronze coins are worth up to 1x, silver 2x or 4x, gold 10x or more.',
		'Extra Eggs costs 3x the bet a spin and the bonuses land about five times as often.',
		'Hen Stampede costs 50x the bet a spin and every spin wins. It stays on until you turn it off. When the reels stop, hens run over them and turn 3 to 12 symbols on reels 2, 3 and 4 into wilds, at least one on each of these reels. Then a golden hen may follow and multiply the whole win by x2, x3, x5 or x10. No bonus eggs land in this spin.',
		'Bumper Crop costs 500x the bet a spin. It stays on until you turn it off. All 20 nests start at x64 and a coin worth 0.1x to 100x the bet rolls on every one. Each coin is paid times 64, so a 0.5x coin pays 32x: bronze is worth 0.1x or 0.2x, silver 0.5x to 2x, gold 5x or more. The dice do not pay and no bonus eggs land in this spin.',
		'The most a round can pay is 10,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
