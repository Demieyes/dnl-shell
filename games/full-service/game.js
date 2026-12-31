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
	frameArt: { size: [1325, 1113], window: [85, 96, 1153, 922] },

	// She stands on the left and faces the board, so the water crosses it from her side.
	// Her clips are her painted poses and faces, moved by code (source/tools/make_clips.py).
	character: { side: 'left', handOver: true, scale: 1, canvas: [900, 1600], portrait: true, portraitScale: 1.45, portraitRise: 0.16, clipMs: 3200, tap: true,
		extras: ['idle2', 'idle3', 'smallwin', 'spray'], spinBeats: ['idle2', 'idle3'], fullWinFrom: 500,
		clipLengths: { idle: 8000, idle2: 2000, idle3: 2400, smallwin: 1600, win: 3200, spray: 2400, bigwin: 4800, bonus: 4400, tease: 4000, letdown: 3200 } },

	// Pressure Wash (game/washFx.ts) and the gauge (shell/GaugeMeter.svelte): the maths' GAUGE, three washes to a step
	wash: { gauge: [2, 3, 5, 10, 20], perStep: 3, clip: 'spray', nozzle: [0.733, 0.34] },

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Pressure Wash', line: 'A washer turns its whole reel wild, x2 to x100', featureSlot: 7 },
			{ title: 'Midnight Wash', line: 'Every third wash raises the lowest multiplier', featureSlot: 8 },
		],
	},

	polish: { backgroundBlur: 0.35, smallWin: true },
	// a dark, calm board (top-30 study) with the symbols straight on it, no boxes
	glass: { color: '#0d2730', alpha: 0.95 },
	symbolScale: 0.96,
	// the painted win numbers (tools/make-digits.py)
	digits: { width: 2470, height: 150, glyphs: { 0: [4, 26, 90, 103], 1: [98, 26, 62, 102], 2: [164, 25, 78, 103], 3: [246, 26, 78, 103], 4: [328, 27, 80, 101], 5: [412, 26, 78, 103], 6: [494, 25, 83, 104], 7: [581, 25, 74, 103], 8: [659, 26, 82, 103], 9: [745, 25, 83, 104], '.': [832, 76, 43, 49], ',': [879, 76, 43, 64], x: [926, 36, 90, 88], '+': [1020, 45, 72, 80], '$': [1096, 20, 83, 115], '€': [1183, 27, 81, 102], '£': [1268, 19, 78, 109], '¥': [1350, 26, 90, 102], A: [1444, 27, 94, 101], C: [1542, 26, 82, 103], X: [1628, 26, 93, 102], M: [1725, 26, 106, 103], R: [1835, 25, 90, 103], S: [1929, 26, 83, 103], G: [2016, 25, 85, 104], U: [2105, 26, 89, 103], D: [2198, 27, 89, 101], T: [2291, 26, 84, 102], B: [2379, 25, 87, 103] } },
	hud: { accent: '#ffc83c', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'wash'], tones: ['#0a2f3a', '#12586a', '#c8202b', '#ffcf4a'] } },
	titleScreen: {},
	// painted foam drops over the screen and slides off; the board comes in behind it. The same between the game and the free spins
	foam: true,
	entrance: { style: 'sauce', tones: ['#0a5a6b', '#1597ab', '#4cc7d6', '#9be7ee', '#d9f8fb', '#ffffff'] },
	bonusStart: { style: 'sauce', drip: '#d9f8fb' },
	tease: { style: 'brew', tones: [0xffffff, 0xbdf1f7, 0x35b9cc, 0x0b4a59] },
	// every symbol's own animation (source/tools/sprite_moves.py): as it wins, and now and then while it rests
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 24, ms: 1400 }, H2: { frames: 24, ms: 1400 }, H3: { frames: 24, ms: 1400 }, H4: { frames: 24, ms: 1400 }, L1: { frames: 24, ms: 1400 }, L2: { frames: 24, ms: 1400 }, L3: { frames: 24, ms: 1400 }, L4: { frames: 24, ms: 1400 }, L5: { frames: 24, ms: 1400 }, S: { frames: 24, ms: 1400 }, W: { frames: 24, ms: 1400 } } },
	liveRest: [2600, 7500],
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W'],
	react: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'nod', L2: 'swing', L3: 'pop', L4: 'swing', L5: 'pop', W: 'flare', S: 'jump' },
	idle: { H1: 'tick', H2: 'beat', H3: 'bob', H4: 'tip', W: 'rock', S: 'rock', L1: 'jiggle', L2: 'jiggle', L3: 'jiggle', L4: 'jiggle', L5: 'jiggle' },
	idleLevel: 1.9,
	ambient: {},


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
