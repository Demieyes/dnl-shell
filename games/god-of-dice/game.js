// God of Dice on the DNL shell (31 Dec 2026): Dice Studios' second game, for DiceDad (his idea, his character). Anime throughout: every
// picture is drawn from his own character. Brief: BRIEF.md. Maths: maths/god-of-dice. Art: source/tools/make_art.py.
//
// Symbols: H1 Sun God, H2 Medusa, H3 Cyclops, H4 Hermes, L1 to L5 the A, K, Q, J and 10 dice (fire, sea, storm, forest, stone; DiceDad, 31 Dec), S his own dice head (bonus).
// The multiplier is not a symbol: his hand rolls 2 to 6 dice at random over a main game win (shell/DiceRoll.svelte). In the bonus each S
// that lands is a dice he collects and one more spin, and one roll of them all at the end multiplies the whole win.

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'god-of-dice',
	studio: 'dice-studios',
	title: 'God of Dice',
	version: '0.5.5',

	questionnaire: {
		character: 'The God of Dice: a tall man in a burnt orange coat with an ivory dice for a head, one glowing red pip for an eye, an amber dice floating over his palm',
		setting: 'A broken marble temple above the clouds at sunset; the bonus is the same place in a night storm',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'His giant hand rolls dice over a win and their faces added up multiply it; in the bonus he collects dice and rolls them all at the end over the whole win',
		maxWin: 25000,
	},

	palette: { primary: '#f0700c', secondary: '#ffb51f' },
	frameArt: { size: [1880, 1443], window: [201, 147, 1477, 1231] },
	placement: {
		desktop: { x: 742, y: 402, scale: 0.86 },
		landscape: { x: 742, y: 402, scale: 0.86 },
		tablet: { x: 600, y: 548, scale: 0.94 },
		portrait: { x: 450, y: 720, scale: 0.85 },
	},
	// the scene is alive (source/tools/make_life.py): clouds drift, the torn banners blow, the giant dice and the temple hang and bob,
	// the halo glows; in the bonus the black sun, the cracks and the lightning pulse
	sceneLife: {
		wide: { glow: true, pollen: true, bobs: [[0.219, 0.127, 0.093, 0.150, 0.0065], [0.723, 0.069, 0.042, 0.079, 0.011], [0.635, 0.142, 0.021, 0.041, 0.014], [0.211, 0.341, 0.022, 0.037, 0.014], [0.781, 0.240, 0.135, 0.221, 0.0032]] },
		tall: { glow: true, pollen: true, bobs: [[0.167, 0.084, 0.140, 0.079, 0.005], [0.783, 0.039, 0.063, 0.036, 0.008], [0.693, 0.082, 0.033, 0.019, 0.009], [0.173, 0.187, 0.040, 0.021, 0.009], [0.740, 0.172, 0.207, 0.090, 0.0028]] },
	},
	glass: { color: '#260c24', alpha: 0.93 },
	diceRoll: true,
	lightning: 'gold', // forked gold bolts (game/lightning.ts): the entrance, the bonus card and sky, every dice that lands, the big win titles (1 Jan 2027)
	board: { kind: 'tumble', l2d: 'god_of_dice', l2dRest: true, bombs: { label: 'DICE' }, signUp: 0.2, signSize: 0.72, landBounce: 0.2, flyColor: 0xffb01e, winHold: 1600, shadows: true,
		calmWin: { acts: true, ground: 'shock', blast: { H1: 'flame', H2: 'die', H3: 'die', H4: 'bolt', L1: 'flame', L2: 'drop', L3: 'bolt', L4: 'die', L5: 'die' }, below: 300, hold: 900, dim: 0.5, amount: 0.62, pop: { H1: 0xffb51f, H2: 0x1fc9a4, H3: 0xe83a8c, H4: 0xdfe6ff, L1: 0xf0402a, L2: 0x3aa0ff, L3: 0xa85cff, L4: 0x86d63a, L5: 0xb9b9c8, S: 0xffb02a }, strong: { hold: 1500, beat: 0.74, dim: 0.8, trigger: 1700 } },
		tease: true, symbolScale: { H1: 1.02, H2: 1.02, H3: 0.98, H4: 1.02, S: 1.08, L1: 0.96, L2: 0.96, L3: 0.96, L4: 0.94, L5: 0.94 } },

	character: { side: 'right', scale: 1.02, shift: 0.05, canvas: [864, 1512], portrait: true, portraitScale: 1.25, clipMs: 5167, tap: true, handOver: true, clipRest, teaseHold: [2, 3.5], cut: true, // six clips and never two of him at once, as Goat (1 Jan 2027)
		 clipLengths: { idle: 8125, win: 3167, bigwin: 4500, bonus: 4292, letdown: 4625, tease: 4833 } },
	titleScreen: { caps: 'symbol:S', signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'], lift: 5 }, filmsTop: 68, heroScale: 0.92, films: true, filmsColumn: true, filmsWide: '21vw', filmsAspect: '5 / 4' },
	tease: { style: 'aura', clears: true, rare: true }, // only with 3 bonus dice down and a 4th still able to land, however seldom (Dylan, 1 Jan 2027); // inked flames, speed lines and gold bolts up the waiting columns (TeaseAura, 1 Jan 2027)
	bonusStart: { style: 'storm' },
	cardScene: { startAlone: true, glow: '#ff8a2e', bright: true, clips: { start: 'bonus', end: 'bigwin' } },
	wipe: { dice: true }, // into and out of the bonus: a giant dice rolls the next scene in (shell/DiceWipe.svelte)
	entrance: { style: 'storm' },
	digits: { width: 4679, height: 200, glyphs: { 0: [1, 22, 157, 150], 1: [170, 22, 107, 150], 2: [289, 22, 157, 150], 3: [458, 22, 149, 150], 4: [619, 22, 144, 150], 5: [775, 22, 147, 150], 6: [934, 22, 146, 150], 7: [1092, 22, 153, 150], 8: [1257, 22, 141, 150], 9: [1410, 22, 141, 150], '.': [1563, 121, 56, 51], ',': [1627, 127, 62, 72], x: [1697, 73, 141, 99], '+': [1850, 49, 114, 109], '$': [1976, 21, 154, 152], '€': [2142, 22, 171, 150], '£': [2325, 22, 150, 150], '¥': [2487, 22, 153, 150], A: [2652, 22, 165, 150], C: [2829, 22, 145, 150], X: [2986, 22, 215, 150], M: [3213, 22, 187, 150], R: [3412, 22, 159, 150], S: [3583, 22, 160, 150], G: [3755, 22, 165, 150], U: [3932, 22, 168, 150], D: [4112, 22, 176, 150], T: [4300, 22, 177, 150], B: [4489, 22, 175, 150] } },
	hud: { plank: 'bar', accent: '#ffb51f', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'fate'], tones: ['#260c24', '#4a1a42', '#f0600c', '#ffb51f'], frame: ['#ffb51f', '#e07a10', '#ffe9b0'] } },
	polish: { stillCamera: true, spinZoom: false, smallWin: true, anticipation: true, livingBoard: true, litCharacter: true, keepSpins: true },
	winShow: { toss: ['S', 'H1', 'H2', 'H3', 'H4'], hero: ['bigwin', 'win'], flat: ['#ff7a14', '#ffb51f'] },
	uiFont: 'racing-sans-one', // a slanted action face everywhere the shell writes Titan One (vite.config.js)
	labelFont: 'Titan One',
	skin: 'anime', // slashed shapes and split colours on the bar, the menu and the cards (shell/anime.css)

	audio: {
		fx: { grab: 'audio/grab', power: 'audio/power', strike: 'audio/strike', throw: 'audio/throw', dieland: 'audio/dieland', multup: 'audio/multup', tease: 'audio/tease', pop: 'audio/pop' },
		teaseEnds: true,
		limiter: true,
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin'],
		cuts: { 'sfx.bonusland': ['sfx.bonusland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		duck: { 'sfx.bonusland': 0.6, 'sfx.transition': 0.25, 'sfx.bonustrigger': 0.15, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12, power: 0.4, strike: 0.3 },
	},

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Olympus Rolls', line: 'Collect dice, then roll them all over the whole win', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Hand of God', line: 'One spin that always wins and always gets a roll', featureSlot: 4, video: 'cards/intro-2.mp4' },
		],
	},

	// filmed for each symbol (MiniMax H3 Max through Layer, first and last frame its own picture; source/live, tools/make-live-symbols.py)
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: {H1: {frames: 36, ms: 1500, front: true}, H2: {frames: 36, ms: 1500, front: true}, H3: {frames: 36, ms: 1500, front: true}, H4: {frames: 36, ms: 1500, front: true}, L1: {frames: 36, ms: 1500, front: true}, L2: {frames: 36, ms: 1500, front: true}, L3: {frames: 36, ms: 1500, front: true}, L4: {frames: 36, ms: 1500, front: true}, L5: {frames: 36, ms: 1500, front: true}, S: {frames: 36, ms: 1500, front: true}} },
	react: { H1: 'swing', H2: 'nod', H3: 'hop', H4: 'pop', S: 'jump', L1: 'swing', L2: 'nod', L3: 'pop', L4: 'nod', L5: 'pop' },
	landing: { H1: 'party', H2: 'reel', H3: 'stomp', H4: 'swagger', S: 'wobble', L1: 'rattle', L2: 'blub', L3: 'clank', L4: 'strut', L5: 'flop' },
	idle: { H1: 'laugh', H2: 'woozy', H3: 'rage', H4: 'swagger', S: 'hatch', L1: 'boil', L2: 'sob', L3: 'startle', L4: 'strut', L5: 'munch' },
	idleGain: 0.55,
	ambient: {},

	features: [
		{ slot: 1, mode: 'boost', name: 'Divine Favor', tag: 'More bonuses', line: 'The bonuses land over four times as often.', rating: 2 },
		{ slot: 4, mode: 'hand', name: 'Hand of God', tag: 'Always a roll', line: 'One spin that always wins, and the hand always rolls 4 dice or more.', rating: 3 },
		{ slot: 7, mode: 'bonus', name: 'Olympus Rolls', tag: 'Bonus', line: 'Collect dice for +1 spin each. One roll of them all multiplies the whole win.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Wrath of Dice', tag: 'Super bonus', line: 'The same, with 3 dice already in his hand and richer reels.', rating: 5 },
	],
	strictLadder: false, // Dylan's prices for Dice Studios: 3x, 30x, 100x, 300x

	bonus: {
		name: 'Olympus Rolls',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Olympus Rolls', 5: 'Wrath of Dice' },
		tierOf: { 4: 4, 5: 5, 6: 5 },
		tierSlots: { 4: 7, 5: 8 },
		tierLines: { 4: 'Collect dice: each gives +1 spin. They all roll at the end!', 5: 'He starts with 3 dice. Collect more, and they all roll at the end!' },
		startDice: { 5: 3 },
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'In the main game, when the falling ends with a win, the hand of the God of Dice may come down at random and roll 2 to 6 dice. The faces are added up and the win of the spin is multiplied by the total: 3, 5 and 1 make 9x. Every face of every dice is equally likely.',
		'4 bonus symbols start Olympus Rolls. 5 or 6 start Wrath of Dice. Each starts with 10 free spins.',
		'In the bonuses he collects every bonus symbol that lands. Each one is a dice for the final roll and gives 1 more free spin. New symbols fall into its place.',
		'When the free spins are over, the hand rolls all the dice he collected, once. The faces are added up and everything the round has won is multiplied by the total. There are always at least 2 dice in the final roll, and never more than 10.',
		'Wrath of Dice starts with 3 dice already collected and has richer reels. The hand does not roll during free spins, only at the end.',
		'A bonus always pays at least 1x the bet.',
		'Divine Favor costs 3x the bet a spin and the bonuses land over four times as often.',
		'Hand of God costs 30x the bet a spin. The spin always wins and always gets a roll of 4 to 10 dice. It does not start free spins.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
