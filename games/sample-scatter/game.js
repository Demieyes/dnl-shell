// Sample Scatter on the DNL shell: the studio's SCATTER TEMPLATE (tools/new-game.mjs <id> "<Title>" --template scatter).
//
// Maths: maths/sample-scatter (Stake Engine Math SDK game). 6 columns x 5 rows, 8 or more of a symbol anywhere pays,
// winners tumble, multiplier bombs (M) that add up and multiply the win when the tumbles end, super bonus symbols (Z)
// that pay an instant prize when a bonus starts, the nine-feature DNL ladder, 96.70% in every mode, 50,000x.
//
// STAND-IN: every name and line below is the template's own wording. A new game rewrites them in its theme
// (BRIEF.md); the numbers in the rules and bonus lines match the template maths and change only if it does.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'sample-scatter',
	title: 'Sample Scatter',
	version: '0.1.0',

	questionnaire: {
		character: 'STAND-IN: the game\'s mascot',
		setting: 'STAND-IN: where the game is set',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'Multiplier bombs that add up at the end of a tumble sequence; super bonus symbols that pay a prize at once',
		maxWin: 50000,
	},

	palette: { primary: '#b3122e', secondary: '#f2c14e' },

	// a tumbling, pay-anywhere board. Bombs (M) show their value and multiply the win; the sign over the board holds the
	// bomb total in free spins. Z is the super bonus symbol.
	board: { kind: 'tumble', bombs: { label: 'TOTAL MULTI', superSymbol: 'Z' }, symbolScale: { L1: 0.85, L2: 0.85, L3: 0.85, L4: 0.85, L5: 0.85, M: 0.9 } },

	// the studio standard (every game since Goat of Valhalla): one full-scene title screen, then an animated entrance
	character: { side: 'right', scale: 0.88, canvas: [900, 1600], portrait: true },
	titleScreen: {},
	entrance: { style: 'storm' },
	hud: { skipAside: true },

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Super Bonus Symbols', line: 'Start a bonus with them for up to 50,000x at once', featureSlot: 9 },
			{ title: 'Max Bombs', line: 'One spin of high symbols with 9 to 11 big bombs', featureSlot: 6 },
		],
	},

	// each symbol's own move when it wins (apps/shell/src/game/react.ts); STAND-IN: pick the move that suits the new art
	react: { H1: 'swing', H2: 'pop', H3: 'hop', H4: 'nod', S: 'jump', Z: 'jump', M: 'flare', L1: 'flip', L2: 'roll', L3: 'hop', L4: 'swing', L5: 'pop' },
	idle: { H1: 'tick', H2: 'tip', H3: 'bob', H4: 'beat', S: 'rock', Z: 'rock', M: 'beat', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	ambient: {},

	features: [
		{ slot: 1, mode: 'boost', name: 'Bonus Boost', line: 'Free spins land about seven times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Super Chance', line: 'Every bonus that lands is Super Free Spins or Top Free Spins.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Top Hunt', line: 'Every bonus that lands is Top Free Spins, and every spin starts with 2 or 3 double bombs.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Bomb Spin', line: 'One spin with 6 to 8 bombs.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Big Bomb Spin', line: 'One spin with 9 to 11 bombs of x100 to x500.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Bombs', line: 'One spin of high symbols with 9 to 11 big bombs.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Free Spins', line: '15 free spins. Every bomb adds to the total multiplier.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Free Spins', line: '15 free spins with the total multiplier starting on x35.', rating: 4 },
		{ slot: 9, mode: 'mystery', name: 'Mystery Bonus', line: 'Always a bonus: Free Spins, Super Free Spins or Top Free Spins.', rating: 5 },
	],

	strictLadder: true,

	bonus: {
		name: 'Free Spins',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Free Spins', 5: 'Super Free Spins', 6: 'Top Free Spins' },
		// Top Free Spins has no buy of its own, so its start card borrows Top Hunt's picture.
		tierSlots: { 4: 7, 5: 8, 6: 3 },
		tierLines: {
			4: '15 free spins · every bomb adds to the total multiplier',
			5: '15 free spins · the total multiplier starts on x35',
			6: '15 free spins · the total multiplier starts on x60 · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'A multiplier bomb lands with a value: x2 to x100 in the main game and free spins, up to x250 in Top Free Spins and up to x500 in the feature spins. When the tumbles end with a win, every bomb on the board is added up and the win is multiplied by the total.',
		'4 bonus symbols start Free Spins, 5 start Super Free Spins and 6 start Top Free Spins, each with 15 free spins.',
		'A super bonus symbol counts as a bonus symbol. When a bonus starts, its super bonus symbols pay at once: 1 pays 100x the bet, 2 pay 500x, 3 pay 5,000x and 4 pay 50,000x.',
		'In free spins every bomb in a winning sequence is added to the total multiplier, which never resets, and the sequence\'s win is multiplied by the total. Super Free Spins start it on x35 and Top Free Spins on x60.',
		'Top Free Spins always pays at least 1,000x the bet.',
		'3 or more bonus symbols in a free spin add 5 more free spins.',
		'Bomb Spin, Big Bomb Spin and Max Bombs are single spins with bombs guaranteed. They do not start free spins.',
		'Top Hunt\'s spins each start with 2 or 3 bombs at double value.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
