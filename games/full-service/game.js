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

	// the painted chrome frame's window for the 5x4 board (set again when the frame is painted)
	frameArt: { size: [1313, 1112], window: [80, 80, 1153, 952] },

	// She stands on the left and faces the board, so the water crosses it from her side.
	character: { side: 'left', scale: 0.92, canvas: [900, 1600], portrait: true, portraitScale: 1.3, tap: true },

	// Pressure Wash (game/washFx.ts) and the gauge (shell/GaugeMeter.svelte): the maths' GAUGE, three washes to a step
	wash: { gauge: [2, 3, 5, 10, 20], perStep: 3, clip: 'win' },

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
	hud: { accent: '#ffc83c', buyCoin: true, skipCoin: true },
	titleScreen: {},
	// foam floods the screen and drains; the board drops in
	entrance: { style: 'sauce', tones: ['#0a5a6b', '#1597ab', '#4cc7d6', '#9be7ee', '#d9f8fb', '#ffffff'] },
	bonusStart: { style: 'sauce', drip: '#d9f8fb' },
	tease: { style: 'brew', tones: [0xffffff, 0xbdf1f7, 0x35b9cc, 0x0b4a59] },
	react: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'nod', L2: 'swing', L3: 'pop', L4: 'swing', L5: 'pop', W: 'flare', S: 'jump' },
	idle: { H1: 'tick', H2: 'beat', H3: 'bob', H4: 'tip', W: 'rock', S: 'rock', L1: 'jiggle', L2: 'jiggle', L3: 'jiggle', L4: 'jiggle', L5: 'jiggle' },
	idleLevel: 1.9,
	ambient: {},

	// Cuts of assets/ui/digits.png, the painted numbers used for win amounts.
	digits: {
		width: 1088,
		height: 111,
		glyphs: {
			0: [2, 2, 68, 96], 1: [74, 2, 48, 96], 2: [126, 2, 60, 96], 3: [190, 2, 60, 96], 4: [254, 2, 60, 96],
			5: [318, 2, 56, 96], 6: [378, 2, 64, 96], 7: [446, 2, 51, 96], 8: [501, 2, 60, 96], 9: [565, 2, 63, 96],
			'.': [632, 59, 41, 39], ',': [677, 67, 39, 44], x: [720, 18, 86, 80],
			$: [810, 2, 72, 109], '€': [886, 2, 90, 99], '¥': [980, 2, 102, 98],
		},
	},

	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Suds', line: 'Midnight Wash lands about four times as often.', rating: 2 },
		{ slot: 7, mode: 'swarm', name: 'Midnight Wash', line: '10 free spins. Every wash is at least x2 to start.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Midnight Wash', line: '10 free spins. Every wash is at least x5 to start.', rating: 5 },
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
