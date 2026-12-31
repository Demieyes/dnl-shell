// Bad Ink on the DNL shell.
//
// Started by tools/new-game.mjs from Vampire Husband (Dec 29 2026); the features, rules, bonus and art below are Bad Ink's own,
// measured from its own maths (maths/bad-ink).

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'bad-ink',
	title: 'Bad Ink',
	version: '0.1.0',

	questionnaire: {
		character: 'A scrawny, jittery tattoo artist on his ninth coffee: bloodshot eyes, walrus moustache, stained tank top, doodle tattoos',
		setting: 'A grimy, cheerful tattoo parlour: LICENSED-ISH on the wall, DAYS SINCE LAST MISTAKE: 0',
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: 'Cover-Up: in the free spins bottle colours get covered in wild ink one after another, a needle on reel 3 covers the next',
		maxWin: 50000,
	},

	palette: { primary: '#d81b72', secondary: '#f6b52c' },

	// a garage-rock strut for the main game and a faster rock song of its own for the Cover-Up free spins (Dylan chose both by
	// ear, Dec 29 2026; source/tools/make_music.py)
	audio: {
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		limiter: true,
		// one win or bonus sound at a time (docs/STUDIO-RULES.md, the Captain Squawk standard): no sound is changed, they take turns
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin'],
		// what still rings steps aside for the next thing
		cuts: { 'sfx.bonusland': ['sfx.bonusland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
		// and the song dips under each
		duck: { 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12 },
	},

	// Dec 2026 remake in the studio's cartoon style (source/art-cartoon, cut by cut.py): the frame's window for the 5x4 board
	frameArt: { size: [1313, 1112], window: [80, 80, 1153, 952] },

	// He stands on the left and faces the board; the logo takes the right. Two drawn poses moved by code
	// (source/tools/make_clips.mjs): he is filmed small in the canvas so the lunge fits, and grown here.
	character: { side: 'left', scale: 0.92, shift: -0.06, canvas: [900, 1600], portrait: true, portraitScale: 1.3, clipMs: 4000, tap: true,
		// what he does as a spin starts and when left alone: a quick lunge at the board, a caffeine jolt (source/tools/make_clips.mjs)
		extras: ['idle2', 'idle3'], spinBeats: ['idle2', 'idle3'], clipLengths: { idle2: 1600, idle3: 1500 } },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Cover-Up', line: 'Covered bottle colours turn into wild ink', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Max Ink', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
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
	hud: { accent: '#ffd23f', buyCoin: true, skipCoin: true, deck: { title: ['Pick your', 'mistake'], tones: ['#1a0a18', '#4a1236', '#d81b72', '#ffd23f'] } },
	// the title screen's labels are painted shop signs (source/tools/make_signs.py), its two films are the game itself being played
	// (source/tools/make_films.sh)
	titleScreen: { films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } },
	// he acts on the Free Spins and Total Win cards (studio rule 10)
	cardScene: { glow: '#ff2f92', clips: { start: 'bonus', end: 'bigwin' } },
	// the slow spin for the last bonus symbol: ink boils up the waiting reels (shell TeaseBrew; foam, light, mid, deep)
	tease: { style: 'brew', tones: [0xffd9ec, 0xff5fae, 0xd81b72, 0x3a0a2a] },
	// the entrance: ink floods down the screen and drains, the board drops in, he bursts up out of it
	entrance: { style: 'sauce', tones: ['#12060f', '#2a0b22', '#5a1445', '#a0124f', '#e2207a', '#ff7fb8'] },
	bonusStart: { style: 'sauce', drip: '#ff2f92' },
	// the change from the shop to the free spins and back: a tide of ink rolls over the screen with a bottle riding it
	// (shell/Tide.svelte; pink on the way in, violet on the way out)
	wipe: { tide: 'decor/rider.png', tones: [{ back: '#ff8fc4', mid: '#f0328a', front: '#b8145e', dark: '#6a1048', ink: '#16060f', foam: '#ffe0ee' }, { back: '#c59bff', mid: '#8a3fe0', front: '#55209c', dark: '#30105e', ink: '#0e0518', foam: '#eadcff' }] },
	// how each symbol moves when it wins (apps/shell/src/game/react.ts)
	// every symbol's own animation, made in code from its picture (source/tools/sprite_moves.py, tools/spritekit.py): it plays when the
	// symbol wins, as a quiet spin comes to rest, and now and then while it rests (liveAtRest)
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 24, ms: 1400 }, H2: { frames: 24, ms: 1400 }, H3: { frames: 24, ms: 1400 }, H4: { frames: 24, ms: 1400 }, L1: { frames: 24, ms: 1400 }, L2: { frames: 24, ms: 1400 }, L3: { frames: 24, ms: 1400 }, L4: { frames: 24, ms: 1400 }, L5: { frames: 24, ms: 1400 }, S: { frames: 24, ms: 1400 }, W: { frames: 24, ms: 1400 } } },
	liveRest: [2600, 7500],
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W'],
	react: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'hop', L2: 'swing', L3: 'pop', L4: 'hop', L5: 'swing', W: 'flare', S: 'jump' },
	idle: { H1: 'tick', H2: 'tip', H3: 'bob', H4: 'beat', W: 'flap', S: 'rock', L1: 'jiggle', L2: 'jiggle', L3: 'jiggle', L4: 'jiggle', L5: 'jiggle' },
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

	// Cover-Up (Dylan, 29 Dec 2026: "what if instead it turned them into a wild"; "they feel they only need one more symbol turned
	// into a wild for a huge win"). Every number in these lines is measured from the published maths (math/mode_stats.json).
	features: [
		{ slot: 1, mode: 'boost', name: 'Walk-In Special', tag: 'More bonuses', line: 'Cover-Up lands about five and a half times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Regulars Only', tag: 'Bigger bonuses', line: 'Every bonus that lands is Super Cover-Up or Blackout.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'VIP Chair', tag: 'Top bonus only', line: 'Every bonus that lands is Blackout.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Touch-Up', tag: '3 colours covered', line: 'One spin with 3 bottle colours covered in wild ink, often a 4th.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Full Sleeve', tag: 'All 5 covered', line: 'One spin with all 5 bottle colours covered in wild ink.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Ink', tag: 'Max win chance',
			line: 'A chance at the 50,000x max win. Every other spin still pays: 4 bottle colours covered in wild ink, sometimes all 5.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['Spin with 4 or 5 colours covered', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: 'Cover-Up', tag: '10 free spins', line: '10 free spins. 1 bottle colour starts covered.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Cover-Up', tag: '8 free spins', line: '8 free spins. 2 bottle colours start covered.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Ink', tag: 'Random bonus',
			line: 'Always a bonus: Cover-Up, Super Cover-Up or Blackout.',
			rating: 5,
			// measured from the published maths (books_mystery weighted by lookUpTable_mystery_0), checked by tools/check-wins.py
			chances: [['Cover-Up', 45.3], ['Super Cover-Up', 40.6], ['Blackout', 14.1]],
		},
	],

	strictLadder: true,

	// Cover-Up's meter on the frame (shell/CoverMeter.svelte): the bottle colours in the order the maths covers them (10, J, Q, K, A),
	// and pink and violet ink splashes as a bottle is covered (board.winFx)
	coverUp: { order: ['L5', 'L4', 'L3', 'L2', 'L1'], clip: 'win' },
	board: { winFx: 'ink' },

	bonus: {
		name: 'Cover-Up',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Cover-Up', 4: 'Super Cover-Up', 5: 'Blackout' },
		// Blackout has no buy of its own, so its start card borrows VIP Chair's picture.
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 1 bottle colour covered · every needle covers one more',
			4: '8 free spins · 2 bottle colours covered · every needle covers one more',
			5: '12 free spins · 3 bottle colours covered · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The wild substitutes for every symbol except the bonus symbol. In the main game wilds land on reels 2, 3 and 4.',
		'In the main game a wild can carry a multiplier of x2 or x3. It applies to every win the wild is part of; multipliers on different reels multiply each other.',
		'3 bonus symbols start Cover-Up with 10 free spins, 4 start Super Cover-Up with 8, and 5 start Blackout with 12. Bonus symbols do not land in the free spins.',
		'Blackout always pays at least 1,000x the bet.',
		'In the free spins bottle colours get covered in ink. Every bottle of a covered colour pays as a wild on reels 2 to 5 and as the tiger on reel 1, for the rest of the free spins.',
		'Colours are covered in this order: 10, J, Q, K, A. Cover-Up starts with 1 colour covered, Super Cover-Up with 2 and Blackout with 3.',
		'The needle is a wild that lands on reel 3 in the free spins. Each needle covers the next colour before that spin pays.',
		'Once all 5 colours are covered, each needle adds 1 to the win multiplier instead. The win multiplier multiplies every win for the rest of the free spins.',
		'Touch-Up, Full Sleeve and Max Ink are single spins with colours already covered. They do not start free spins.',
		'A Touch-Up or Full Sleeve spin can have a win multiplier of x2 or x3. A spin that reaches the max win can show a win multiplier of up to x100.',
		'Max Ink pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin with 4 colours covered, sometimes all 5.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],
	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
