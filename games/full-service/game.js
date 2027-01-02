// Full Service on the DNL shell: a roadside car wash at sunset, and a mechanic with a pressure washer (BRIEF.md, PRODUCTION.md).
// Numbers in the lines below are measured from its own maths (maths/full-service, math/mode_stats.json).

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'full-service',
	title: 'Full Service',
	version: '0.1.0',

	questionnaire: {
		character: 'A confident mechanic of about thirty, hair up in a scarf, denim work outfit, a brass pressure washer in her hands',
		setting: 'A chrome-and-neon roadside car wash at sunset; the same place at midnight for the free spins',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'Pressure Wash: a washer turns its whole reel wild with a 2x to 100x multiplier; a gauge raises the least it can be in the free spins',
		maxWin: 25000,
	},

	palette: { primary: '#e3262f', secondary: '#ffc83c' },

	// the painted chrome frame's window for the 5x4 board (source/tools/make_assets.py measures it)
	frameArt: { size: [1349, 1137], window: [97, 108, 1153, 922] },

	// She stands on the left and faces the board, so the water crosses it from her side.
	// Her clips are filmed from her standing picture (source/tools/make_films.py). Four reactions and no more: a nod for a line win, the
	// spray for a wash, fingers crossed in a tease, one celebration for a bonus and the great wins (Dylan, 31 Dec 2026).
	character: { side: 'left', handOver: true, calm: true, film: true, quietMs: 2833, clipRest, scale: 1, canvas: [900, 1600], portrait: true, portraitScale: 1.45, portraitRise: 0.16, fitGutter: 2.35, clipMs: 3200, tap: true,
		extras: ['smallwin', 'spray'], fullWinFrom: 500,
		clipLengths: { idle: 9833, smallwin: 3042, spray: 4000, bigwin: 6042 } },

	// Pressure Wash (game/washFx.ts) and the gauge (shell/GaugeMeter.svelte): the maths' GAUGE, three washes to a step
	// (make_films.py writes this line)
	nozzle: { from: 1.0833, hold: [1.4583, 2.8750], step: 0.0833, tips: [[0.9072, 0.2508, 0.7909, -0.612], [0.9077, 0.2488, 0.7897, -0.6135], [0.908, 0.2496, 0.7907, -0.6122], [0.9006, 0.2576, 0.795, -0.6065], [0.9021, 0.2566, 0.7941, -0.6078], [0.8984, 0.2582, 0.7942, -0.6077], [0.8984, 0.2566, 0.7917, -0.6109], [0.8968, 0.2575, 0.7938, -0.6082], [0.8954, 0.2569, 0.7921, -0.6104], [0.8957, 0.2553, 0.7908, -0.6121], [0.8958, 0.2548, 0.7903, -0.6128], [0.8948, 0.2546, 0.7913, -0.6115], [0.8958, 0.2527, 0.7897, -0.6135], [0.8942, 0.255, 0.792, -0.6105], [0.8952, 0.2537, 0.7902, -0.6129], [0.8944, 0.2552, 0.792, -0.6105], [0.8933, 0.2562, 0.792, -0.6105], [0.8946, 0.2561, 0.7914, -0.6113], [0.8954, 0.2555, 0.7901, -0.6129], [0.8939, 0.2575, 0.793, -0.6092], [0.8973, 0.2542, 0.7895, -0.6138], [0.8968, 0.2576, 0.7931, -0.6091]] },
	wash: { gauge: [2, 3, 5, 10, 20], perStep: 3, clip: 'spray' },

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Pressure Wash', line: 'A washer turns its whole reel wild, x2 to x100', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Midnight Wash', line: 'Every third wash raises the lowest multiplier', featureSlot: 8, video: 'cards/intro-2.mp4' },
		],
	},

	polish: { smallWin: true, stillCamera: true },
	// a dark, calm board (top-30 study) with the symbols straight on it, no boxes
	glass: { color: '#0d2730', alpha: 0.95 },
	symbolScale: 0.96,
	labelFont: 'Titan One',
	// the painted win numbers (source/tools/make_digits.py)
	digits: { width: 3050, height: 200, glyphs: { 0: [4, 35, 112, 130], 1: [120, 36, 76, 128], 2: [200, 35, 97, 129], 3: [301, 35, 96, 130], 4: [401, 36, 99, 128], 5: [504, 36, 97, 129], 6: [605, 35, 104, 130], 7: [713, 36, 92, 127], 8: [809, 35, 104, 130], 9: [917, 35, 104, 130], '.': [1025, 102, 51, 58], ',': [1080, 102, 51, 77], x: [1135, 49, 113, 110], '+': [1252, 62, 89, 97], '$': [1345, 27, 104, 146], '€': [1453, 37, 101, 128], '£': [1558, 27, 97, 137], '¥': [1659, 37, 114, 127], A: [1777, 36, 120, 127], C: [1901, 35, 103, 130], X: [2008, 37, 118, 127], M: [2130, 37, 131, 127], R: [2265, 35, 112, 129], S: [2381, 35, 104, 130], G: [2489, 35, 106, 130], U: [2599, 36, 110, 129], D: [2713, 37, 111, 127], T: [2828, 37, 105, 127], B: [2937, 35, 109, 129] } },
	hud: { accent: '#ffc83c', skipCoin: true, buyCoin: true, buyFace: 'ui/dnl-emblem.webp', deck: { title: ['Pick your', 'wash'], tones: ['#0a2f3a', '#12586a', '#c8202b', '#ffcf4a'] } },
	// the painting moves (tools/make-scene-life.py, source/scene-life.json; rule 26)
	sceneLife: {
		title: true,
		wide: { glow: true, drift: true, lights: [[0.366, 0.28, 0.06], [0.515, 0.332, 0.05], [0.63, 0.372, 0.04], [0.797, 0.685, 0.05], [0.912, 0.68, 0.045]] },
		tall: { glow: true, drift: true, lights: [[0.193, 0.276, 0.035], [0.5, 0.292, 0.035], [0.79, 0.316, 0.03]] },
		bonusWide: { glow: true, drift: true, lights: [[0.366, 0.28, 0.06], [0.515, 0.332, 0.05], [0.63, 0.372, 0.04], [0.797, 0.685, 0.06], [0.912, 0.68, 0.055], [0.875, 0.375, 0.1]], fireColor: [0.9, 0.3, 0.7] },
		bonusTall: { glow: true, drift: true, lights: [[0.193, 0.276, 0.035], [0.5, 0.292, 0.035], [0.79, 0.316, 0.03]] },
	},
	titleScreen: { caps: 'symbol:L5', films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } }, // source/tools/make_signs.py
	cardScene: { glow: '#ff5fb0', bright: true, sharp: true, left: true, clips: { start: 'bigwin', end: 'bigwin' } },
	// painted foam drops over the screen and slides off; the board comes in behind it. The same between the game and the free spins
	foam: true,
	entrance: { style: 'sauce', tones: ['#0a5a6b', '#1597ab', '#4cc7d6', '#9be7ee', '#d9f8fb', '#ffffff'] },
	bonusStart: { style: 'sauce', drip: '#d9f8fb' },
	tease: { style: 'brew', tones: [0xffffff, 0xbdf1f7, 0x35b9cc, 0x0b4a59] },
	// every symbol's own animation (source/tools/sprite_moves.py): as it wins, and now and then while it rests
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 24, ms: 2000 }, H2: { frames: 24, ms: 2000 }, H3: { frames: 24, ms: 2000 }, H4: { frames: 24, ms: 2000 }, L1: { frames: 24, ms: 2000 }, L2: { frames: 24, ms: 2000 }, L3: { frames: 24, ms: 2000 }, L4: { frames: 24, ms: 2000 }, L5: { frames: 24, ms: 2000 }, S: { frames: 24, ms: 2000 }, W: { frames: 24, ms: 2000 } } },
	liveRest: [2600, 7500],
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W'],
	react: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'nod', L2: 'swing', L3: 'pop', L4: 'swing', L5: 'pop', W: 'flare', S: 'jump' },
	idle: { H1: 'tick', H2: 'beat', H3: 'bob', H4: 'tip', W: 'rock', S: 'rock', L1: 'jiggle', L2: 'jiggle', L3: 'jiggle', L4: 'jiggle', L5: 'jiggle' },
	idleLevel: 1.9,
	ambient: {},
	// a spin that pays nothing is over in about 1.3 s, 0.6 on turbo and 0.4 on super turbo (tools/check-timing.mjs)
	spin: { normal: { reelPaddingMultiplierNormal: 0.28, reelSpinDelay: 80, reelPreSpinSpeed: 3.4, reelSpinSpeed: 4.5 }, turbo: { reelPreSpinSpeed: 3.4, reelSpinSpeed: 3.4 }, super: { reelPreSpinSpeed: 2.8, reelSpinSpeed: 2.8 } },
	// a different show for each win tier (shell/washShow.ts)
	washShow: true,
	// ElevenLabs takes, cut and levelled by source/tools/make_sounds.py
	audio: {
		fx: { spray: 'audio/spray', foam: 'audio/foam', mult: 'audio/mult', gauge: 'audio/gauge', tease: 'audio/tease', flood: 'audio/sfx-transition', transitionOut: 'audio/transition-out', bonusEnd: 'audio/bonus-end',
			winlow: 'audio/winlow', winover: 'audio/winover', countup: 'audio/countup', countupEnd: 'audio/countup-end',
			'tier-nice': 'audio/tier-1', 'tier-amazing': 'audio/tier-2', 'tier-epic': 'audio/tier-3', 'tier-mega': 'audio/tier-4', 'tier-insane': 'audio/tier-5', 'tier-max': 'audio/stinger-maxwin' },
		// one win or bonus sound at a time, over a lowered song
		lane: ['sfx.win', 'winlow', 'winover', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'transitionOut', 'bonusEnd', 'tier-nice', 'tier-amazing', 'tier-epic', 'tier-mega', 'tier-insane', 'tier-max'],
		duck: { 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, transitionOut: 0.25, spray: 0.55, tease: 0.35, bonusEnd: 0.2, winover: 0.6, 'tier-nice': 0.12, 'tier-amazing': 0.12, 'tier-epic': 0.12, 'tier-mega': 0.12, 'tier-insane': 0.12, 'tier-max': 0.12 },
		limiter: true, oneWin: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.5,
		ambience: 'audio/ambience', ambienceVolume: 0.5,
	},


	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Suds', tag: 'More bonuses', line: 'Midnight Wash lands about four times as often.', rating: 2 },
		{ slot: 4, mode: 'double', name: 'Double Wash', tag: '2 reels washed', line: 'One spin with 2 full reels washed wild. Each is at least x3.', rating: 4 },
		{ slot: 5, mode: 'triple', name: 'Triple Wash', tag: '3 reels washed', line: 'One spin with 3 full reels washed wild. Each is at least x2.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Midnight Wash', tag: '10 free spins', line: '10 free spins. Every wash is at least x2 to start.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Midnight Wash', tag: 'Super bonus', line: '10 free spins. Every wash is at least x5 to start.', rating: 5 },
	],

	bonus: {
		name: 'Midnight Wash',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Midnight Wash', 4: 'Super Midnight Wash', 5: 'The Full Service' },
		tierSlots: { 3: 7, 4: 8, 5: 8 },
		tierLines: {
			3: '10 free spins · every wash at least x2 · every third wash raises it',
			4: '10 free spins · every wash at least x5 · every third wash raises it',
			5: '12 free spins · every wash at least x10 · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The golden pressure washer is wild and lands on reels 2 to 5. Wilds substitute for every symbol except the ticket.',
		'Pressure Wash: when a washer lands, its whole reel is washed. All 4 cells of the reel are wild for that spin, and the reel gets a multiplier of x2, x3, x5, x10, x20, x50 or x100.',
		'The multiplier of a washed reel applies to every win that runs through that reel. When a win runs through more than one washed reel, their multipliers are added together.',
		'Double Wash is one spin with 2 washed reels, each with a multiplier of x3, x5, x10, x20, x50 or x100. Triple Wash is one spin with 3 washed reels, each with a multiplier of x2, x3, x5, x10, x20, x50 or x100. No tickets land on these spins.',
		'3 tickets start Midnight Wash with 10 free spins, 4 start Super Midnight Wash with 10, and 5 start The Full Service with 12. Tickets do not land in the free spins.',
		'The pressure gauge works in the free spins. It shows the lowest multiplier a wash can give, and every third wash raises it: x2, x3, x5, x10, then x20.',
		'Midnight Wash starts with the gauge at x2, Super Midnight Wash at x5 and The Full Service at x10. The gauge never goes down during the free spins.',
		'The Full Service always pays at least 1,000x the bet.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 250 },
};
