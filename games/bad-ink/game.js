// Bad Ink on the DNL shell.
//
// STAND-IN: started by tools/new-game.mjs from Vampire Husband. The id, title and version are this
// game's; every feature name, rule, bonus name and tier line below still describes Vampire Husband
// and its maths. Rewrite them as BRIEF.md is answered and the maths in maths/bad-ink is built.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'bad-ink',
	title: 'Bad Ink',
	version: '0.1.0',

	questionnaire: {
		character: 'A scrawny, jittery tattoo artist on his ninth coffee: bloodshot eyes, walrus moustache, stained tank top, doodle tattoos',
		setting: 'A grimy, cheerful tattoo parlour: LICENSED-ISH on the wall, DAYS SINCE LAST MISTAKE: 0',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'Bat Swarm: wild bats with multipliers that walk one reel left every free spin',
		maxWin: 50000,
	},

	palette: { primary: '#d81b72', secondary: '#f6b52c' },

	// Dec 2026 remake in the studio's cartoon style (source/art-cartoon, cut by cut.py): the frame's window for the 5x4 board
	frameArt: { size: [1313, 1112], window: [80, 80, 1153, 952] },

	// He stands on the left and faces the board; the logo takes the right. Two drawn poses moved by code
	// (source/tools/make_clips.mjs): he is filmed small in the canvas so the lunge fits, and grown here.
	character: { side: 'left', scale: 0.92, shift: -0.06, canvas: [900, 1600], portrait: true, portraitScale: 1.3, clipMs: 4000, tap: true },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Bat Attack', line: 'One spin with wild bats on reels 2 and 3', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Max Husband', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// Rose petals drift down the scene.
	// each symbol's own small movement while it rests on the reels
	// the studio polish every game gets (Engine reviewer, Dec 2026): a push-in on every spin, a soft blurred scene,
	// the husband's own small-win reaction
	polish: { spinZoom: true, backgroundBlur: 0.35, smallWin: true },
	// a dark, calm board (top-30 study), not see-through glass
	glass: { color: '#15121c', alpha: 0.95 },
	// no plates: the symbols are stickers on a dark board (top-30 study: no box round every symbol)
	symbolScale: 0.96,
	// the DNL crest as the Buy Bonus coin, the studio's title screen
	hud: { accent: '#ffd23f', buyCoin: true },
	titleScreen: {},
	// the entrance: ink floods down the screen and drains, the board drops in, he bursts up out of it
	entrance: { style: 'sauce', tones: ['#12060f', '#2a0b22', '#5a1445', '#a0124f', '#e2207a', '#ff7fb8'] },
	bonusStart: { style: 'sauce' },
	// STAND-IN: how each symbol moves when it wins (apps/shell/src/game/react.ts); pick what suits the art
	react: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'hop', L2: 'swing', L3: 'pop', L4: 'hop', L5: 'swing', W: 'flare', S: 'jump' },
	idle: { H1: 'tick', H2: 'tip', H3: 'bob', H4: 'beat', W: 'flap', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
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
		{ slot: 1, mode: 'boost', name: 'Bonus Boost', line: 'Bat Swarm lands about five times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Blood Moon', line: 'Every bonus that lands is Super or Royal Bat Swarm.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Royal Hunt', line: 'Every bonus that lands is Royal Bat Swarm.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Bat Attack', line: 'One spin with a wild bat on reels 2 and 3, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Bat Swarm Spin', line: 'One spin with a wild bat on reels 2, 3 and 4, sometimes reel 5.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Husband',
			// Dec 2026, like the Bride's Max Bride: a chance at max win; every other spin still pays (maths: 1 in 33)
			line: 'A chance at the 50,000x max win. Every other spin still pays: high symbols with wild bats.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['High-symbol spin with wild bats', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: 'Bat Swarm', line: '10 free spins. Two bats start on reel 5.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Bat Swarm', line: '12 free spins. Three bats start on reel 5 and more bats land.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Coffin',
			line: 'Always a bonus: Bat Swarm, Super or Royal Bat Swarm.',
			rating: 5,
			// measured from the published maths (books_mystery weighted by lookUpTable_mystery_0), checked by tools/check-wins.py
			chances: [['Bat Swarm', 47.5], ['Super Bat Swarm', 41.0], ['Royal Bat Swarm', 11.5]],
		},
	],

	strictLadder: true,

	bonus: {
		name: 'Bat Swarm',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Bat Swarm', 4: 'Super Bat Swarm', 5: 'Royal Bat Swarm' },
		// Royal Bat Swarm has no buy of its own, so its start card borrows Royal Hunt's picture.
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 2 bats to start · they step one reel left each spin',
			4: '12 free spins · 3 bats to start · they step one reel left each spin',
			5: '15 free spins · 4 bats to start · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The wild substitutes for every symbol except the bonus symbol. Wilds land on reels 2, 3 and 4.',
		'A wild can carry a multiplier. Its multiplier applies to every win it is part of; multipliers on different reels multiply each other.',
		'3 bonus symbols start Bat Swarm with 10 free spins, 4 start Super Bat Swarm with 12, and 5 start Royal Bat Swarm with 15.',
		'Royal Bat Swarm always pays at least 1,000x the bet.',
		'In the free spins wilds are bats. Bats start on reel 5 and more can land on reels 3, 4 and 5.',
		'Before every free spin each bat moves one reel to the left and its multiplier goes up by 1. A bat on reel 2 flies away.',
		'A bat that lands on another bat joins it and their multipliers are added, up to x100.',
		'Bat Attack, Bat Swarm Spin and Max Husband are single spins with guaranteed wild bats. They do not start free spins.',
		'Max Husband pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin of high symbols with wild bats on reels 2, 3 and 4, sometimes reel 5.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
