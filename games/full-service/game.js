// Full Service on the DNL shell: a roadside car wash at sunset, and a mechanic with a pressure washer (BRIEF.md, PRODUCTION.md).
// Numbers in the lines below are measured from its own maths (maths/full-service, math/mode_stats.json).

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
	// Her clips are her painted poses and faces, moved by code (source/tools/make_clips.py).
	character: { side: 'left', handOver: true, scale: 1, canvas: [900, 1600], portrait: true, portraitScale: 1.45, portraitRise: 0.16, fitGutter: 2.35, clipMs: 3200, tap: true,
		extras: ['idle2', 'idle3', 'smallwin', 'spray'], spinBeats: ['idle2', 'idle3'], fullWinFrom: 500,
		clipLengths: { idle: 11292, idle2: 2292, idle3: 2708, smallwin: 2083, win: 3792, spray: 4833, bigwin: 5750, bonus: 5333, tease: 4750, letdown: 3208 } },

	// Pressure Wash (game/washFx.ts) and the gauge (shell/GaugeMeter.svelte): the maths' GAUGE, three washes to a step
	// (make_clips.py writes this line)
	nozzle: { hold: [0.8333, 3.5833], step: 0.0833, tips: [[0.7596, 0.339, 0.5714, -0.8206], [0.7449, 0.3371, 0.5621, -0.8271], [0.7396, 0.3365, 0.5594, -0.8289], [0.7373, 0.3362, 0.5584, -0.8295], [0.7382, 0.3362, 0.559, -0.8291], [0.7419, 0.3364, 0.5607, -0.828], [0.7465, 0.3367, 0.5629, -0.8266], [0.75, 0.337, 0.5648, -0.8253], [0.7508, 0.3371, 0.5658, -0.8246], [0.7488, 0.3371, 0.5654, -0.8248], [0.7448, 0.3367, 0.5634, -0.8262], [0.7402, 0.3361, 0.5598, -0.8286], [0.7356, 0.3353, 0.5551, -0.8318], [0.7312, 0.3345, 0.5499, -0.8352], [0.7265, 0.3338, 0.5449, -0.8385], [0.7215, 0.3333, 0.5409, -0.8411], [0.7171, 0.333, 0.5385, -0.8426], [0.7149, 0.333, 0.5379, -0.843], [0.7161, 0.3334, 0.5391, -0.8422], [0.721, 0.334, 0.5417, -0.8406], [0.728, 0.3347, 0.545, -0.8384], [0.735, 0.3354, 0.5483, -0.8363], [0.7397, 0.336, 0.5509, -0.8346], [0.741, 0.3364, 0.5522, -0.8337], [0.7392, 0.3366, 0.552, -0.8339], [0.736, 0.3365, 0.5503, -0.835], [0.7326, 0.3362, 0.5476, -0.8368], [0.73, 0.3359, 0.5444, -0.8388], [0.7281, 0.3356, 0.5415, -0.8407], [0.7267, 0.3355, 0.5396, -0.8419], [0.7261, 0.3355, 0.5391, -0.8422], [0.7272, 0.3359, 0.5405, -0.8414], [0.7312, 0.3366, 0.5438, -0.8392]] },
	wash: { gauge: [2, 3, 5, 10, 20], perStep: 3, clip: 'spray' },

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Pressure Wash', line: 'A washer turns its whole reel wild, x2 to x100', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Midnight Wash', line: 'Every third wash raises the lowest multiplier', featureSlot: 8, video: 'cards/intro-2.mp4' },
		],
	},

	polish: { backgroundBlur: 0.35, smallWin: true, stillCamera: true },
	// a dark, calm board (top-30 study) with the symbols straight on it, no boxes
	glass: { color: '#0d2730', alpha: 0.95 },
	symbolScale: 0.96,
	// the painted win numbers (source/tools/make_digits.py)
	digits: { width: 3050, height: 200, glyphs: { 0: [4, 35, 112, 130], 1: [120, 36, 76, 128], 2: [200, 35, 97, 129], 3: [301, 35, 96, 130], 4: [401, 36, 99, 128], 5: [504, 36, 97, 129], 6: [605, 35, 104, 130], 7: [713, 36, 92, 127], 8: [809, 35, 104, 130], 9: [917, 35, 104, 130], '.': [1025, 102, 51, 58], ',': [1080, 102, 51, 77], x: [1135, 49, 113, 110], '+': [1252, 62, 89, 97], '$': [1345, 27, 104, 146], '€': [1453, 37, 101, 128], '£': [1558, 27, 97, 137], '¥': [1659, 37, 114, 127], A: [1777, 36, 120, 127], C: [1901, 35, 103, 130], X: [2008, 37, 118, 127], M: [2130, 37, 131, 127], R: [2265, 35, 112, 129], S: [2381, 35, 104, 130], G: [2489, 35, 106, 130], U: [2599, 36, 110, 129], D: [2713, 37, 111, 127], T: [2828, 37, 105, 127], B: [2937, 35, 109, 129] } },
	hud: { accent: '#ffc83c', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'wash'], tones: ['#0a2f3a', '#12586a', '#c8202b', '#ffcf4a'] } },
	titleScreen: { caps: 'symbol:L5', films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } }, // source/tools/make_signs.py
	cardScene: { glow: '#ff5fb0', bright: true, left: true, clips: { start: 'bonus', end: 'bigwin' } },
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
		limiter: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.5,
		ambience: 'audio/ambience', ambienceVolume: 0.5,
	},


	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Suds', tag: 'More bonuses', line: 'Midnight Wash lands about four times as often.', rating: 2 },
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
		'3 tickets start Midnight Wash with 10 free spins, 4 start Super Midnight Wash with 10, and 5 start The Full Service with 12. Tickets do not land in the free spins.',
		'The pressure gauge works in the free spins. It shows the lowest multiplier a wash can give, and every third wash raises it: x2, x3, x5, x10, then x20.',
		'Midnight Wash starts with the gauge at x2, Super Midnight Wash at x5 and The Full Service at x10. The gauge never goes down during the free spins.',
		'The Full Service always pays at least 1,000x the bet.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 250 },
};
