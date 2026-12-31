// God of Dice on the DNL shell (31 Dec 2026): Dice Studios' second game, for DiceDad (his idea, his character). Anime throughout: every
// picture is drawn from his own character. Brief: BRIEF.md. Maths: maths/god-of-dice. Art: source/tools/make_art.py.
//
// Symbols: H1 Sun God, H2 Medusa, H3 Cyclops, H4 Hermes, L1 Fire, L2 Sea, L3 Storm, L4 Forest, L5 Titan, S his own dice head (bonus).
// The multiplier is not a symbol: his hand throws 1 to 4 dice over a winning board (shell/DiceRoll.svelte).

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'god-of-dice',
	studio: 'dice-studios',
	title: 'God of Dice',
	version: '0.1.0',

	questionnaire: {
		character: 'The God of Dice: a tall man in a burnt orange coat with an ivory dice for a head, one glowing red pip for an eye, an amber dice floating over his palm',
		setting: 'A broken marble temple above the clouds at sunset; the bonus is the same place in a night storm',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'His giant hand throws 1 to 4 dice over a win: their faces read side by side are the multiplier, up to x6,666',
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
	glass: { color: '#260c24', alpha: 0.93 },
	diceRoll: true,
	board: { kind: 'tumble', bombs: { label: 'TOTAL MULTI' }, signUp: 0.2, signSize: 0.72, landBounce: 0.2, flyColor: 0xffb01e, winHold: 1600, shadows: true,
		calmWin: { blast: { H1: 'flame', H2: 'drop', H3: 'drop', H4: 'crumb', L1: 'flame', L2: 'drop', L3: 'bolt', L4: 'crumb', L5: 'crumb' }, below: 300, hold: 640, dim: 0.5, amount: 0.62, pop: { H1: 0xffb51f, H2: 0x1fc9a4, H3: 0xe83a8c, H4: 0xdfe6ff, L1: 0xf0402a, L2: 0x3aa0ff, L3: 0xa85cff, L4: 0x86d63a, L5: 0xb9b9c8, S: 0xffb02a }, strong: { hold: 1500, beat: 0.74, dim: 0.8, trigger: 1700 } },
		tease: true, teaseEarly: 1, symbolScale: { H1: 1.02, H2: 1.02, H3: 0.98, H4: 1.02, S: 1.08, L1: 0.96, L2: 0.96, L3: 0.96, L4: 0.94, L5: 0.94 } },

	character: { side: 'right', scale: 1.02, shift: 0.05, canvas: [864, 1512], portrait: true, portraitScale: 1.25, clipMs: 5167, tap: true, handOver: true, clipRest, extras: ['boom', 'dance', 'idle2', 'idle3', 'idle4'], spinBeats: ['idle3', 'idle4'], clipLengths: { idle: 4792, boom: 4583, idle3: 1917, idle4: 2333 } },
	titleScreen: { caps: 'symbol:S', signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } },
	tease: { style: 'blaze', clears: true, color: 0xff7a1a, fire: { src: 'decor/fire.webp', frames: 32, size: [192, 384], fps: 24 } },
	bonusStart: { style: 'storm' },
	cardScene: { glow: '#ff8a2e', bright: true, clips: { start: 'bonus', end: 'dance' } },
	wipe: { dice: true }, // into and out of the bonus: a giant dice rolls the next scene in (shell/DiceWipe.svelte)
	entrance: { style: 'storm' },
	digits: { width: 4679, height: 200, glyphs: { 0: [1, 22, 157, 150], 1: [170, 22, 107, 150], 2: [289, 22, 157, 150], 3: [458, 22, 149, 150], 4: [619, 22, 144, 150], 5: [775, 22, 147, 150], 6: [934, 22, 146, 150], 7: [1092, 22, 153, 150], 8: [1257, 22, 141, 150], 9: [1410, 22, 141, 150], '.': [1563, 121, 56, 51], ',': [1627, 127, 62, 72], x: [1697, 73, 141, 99], '+': [1850, 49, 114, 109], '$': [1976, 21, 154, 152], '€': [2142, 22, 171, 150], '£': [2325, 22, 150, 150], '¥': [2487, 22, 153, 150], A: [2652, 22, 165, 150], C: [2829, 22, 145, 150], X: [2986, 22, 215, 150], M: [3213, 22, 187, 150], R: [3412, 22, 159, 150], S: [3583, 22, 160, 150], G: [3755, 22, 165, 150], U: [3932, 22, 168, 150], D: [4112, 22, 176, 150], T: [4300, 22, 177, 150], B: [4489, 22, 175, 150] } },
	hud: { plank: 'bar', accent: '#ffb51f', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'fate'], tones: ['#260c24', '#4a1a42', '#f0600c', '#ffb51f'], frame: ['#ffb51f', '#e07a10', '#ffe9b0'] } },
	polish: { stillCamera: true, spinZoom: false, smallWin: true, anticipation: true, livingBoard: true, litCharacter: true, keepSpins: true },
	winShow: { toss: ['S', 'H1', 'H2', 'H3', 'H4'], hero: ['bigwin', 'dance'], flat: ['#ff7a14', '#ffb51f'] },
	uiFont: 'racing-sans-one', // a slanted action face everywhere the shell writes Titan One (vite.config.js)
	labelFont: 'Titan One',
	skin: 'anime', // slashed shapes and split colours on the bar, the menu and the cards (shell/anime.css)

	audio: {
		fx: { power: 'audio/power', strike: 'audio/strike', throw: 'audio/throw', dieland: 'audio/dieland', multup: 'audio/multup', tease: 'audio/tease', pop: 'audio/pop' },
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
			{ title: 'Olympus Rolls', line: 'Every roll adds to a total that never resets', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Hand of God', line: 'One spin that always wins and always gets a roll', featureSlot: 4, video: 'cards/intro-2.mp4' },
		],
	},

	// filmed for each symbol (MiniMax H3 Max through Layer, first and last frame its own picture; source/live, tools/make-live-symbols.py)
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: {H1: {frames: 36, ms: 1700, front: true}, H2: {frames: 36, ms: 1700, front: true}, H3: {frames: 36, ms: 1700, front: true}, H4: {frames: 36, ms: 1700, front: true}, L1: {frames: 36, ms: 1700, front: true}, L2: {frames: 36, ms: 1700, front: true}, L3: {frames: 36, ms: 1700, front: true}, L4: {frames: 36, ms: 1700, front: true}, L5: {frames: 36, ms: 1700, front: true}, S: {frames: 36, ms: 1700, front: true}} },
	react: { H1: 'swing', H2: 'nod', H3: 'hop', H4: 'pop', S: 'jump', L1: 'swing', L2: 'nod', L3: 'pop', L4: 'nod', L5: 'pop' },
	landing: { H1: 'party', H2: 'reel', H3: 'stomp', H4: 'swagger', S: 'wobble', L1: 'rattle', L2: 'blub', L3: 'clank', L4: 'strut', L5: 'flop' },
	idle: { H1: 'laugh', H2: 'woozy', H3: 'rage', H4: 'swagger', S: 'hatch', L1: 'boil', L2: 'sob', L3: 'startle', L4: 'strut', L5: 'munch' },
	idleGain: 0.55,
	ambient: {},

	features: [
		{ slot: 1, mode: 'boost', name: 'Divine Favor', tag: 'More bonuses', line: 'The bonuses land over five times as often.', rating: 2 },
		{ slot: 4, mode: 'hand', name: 'Hand of God', tag: 'Always a roll', line: 'One spin that always wins, and the hand always throws the dice.', rating: 3 },
		{ slot: 7, mode: 'bonus', name: 'Olympus Rolls', tag: 'Bonus', line: '10 free spins. Every roll adds to a total that never resets.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Wrath of Dice', tag: 'Super bonus', line: '10 free spins. Every roll throws 2, 3 or 4 dice and adds to the total.', rating: 5 },
	],
	strictLadder: false, // Dylan's prices for Dice Studios: 3x, 30x, 100x, 300x

	bonus: {
		name: 'Olympus Rolls',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Olympus Rolls', 5: 'Wrath of Dice' },
		tierOf: { 4: 4, 5: 5, 6: 5 },
		tierSlots: { 4: 7, 5: 8 },
		tierLines: { 4: 'Every roll adds to a total that never resets', 5: 'Every roll throws 2, 3 or 4 dice' },
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'When the falling ends with a win, the God of Dice may throw 1 to 4 dice. Their faces are read side by side: a 2 and a 5 make x25, and 4, 6, 3 and 1 make x4,631. The win of the spin is multiplied by that number. Every face of every dice is equally likely.',
		'4 bonus symbols start Olympus Rolls. 5 or 6 start Wrath of Dice. Each has 10 free spins.',
		'In both bonuses every roll is added to a total that never resets, and a win with a roll is multiplied by the total. In Wrath of Dice every roll throws at least 2 dice.',
		'No bonus symbols land in free spins. A bonus always pays at least 1x the bet.',
		'Divine Favor costs 3x the bet a spin and the bonuses land over five times as often.',
		'Hand of God costs 30x the bet a spin. The spin always wins and always gets a roll. It does not start free spins.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
