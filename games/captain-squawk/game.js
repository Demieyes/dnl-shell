// Captain Squawk on the DNL shell. A cocky cartoon pirate parrot on his ship's deck; Squawk's Grab:
// gold coins land with values and the parrot grabs every coin on the board.
// Maths: maths/captain-squawk (5x4, 1,024 ways, 96.70% in every mode, 25,000x).

import clipRest from './clip-rest.js';

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'captain-squawk',
	title: 'Captain Squawk',
	version: '0.1.0',

	questionnaire: {
		character: 'Captain Squawk, a cocky cartoon pirate parrot in a black tricorn and a navy captain\'s coat',
		setting: "A pirate ship's deck in a sunny tropical bay; the bonus in the treasure cave",
		mathsModel: '5x4, 1,024 ways, left to right',
		twist: "Squawk's Grab: gold coins with values; the parrot grabs every coin on the board",
		maxWin: 25000,
	},

	// ocean teal and gold
	palette: { primary: '#0f8fa3', secondary: '#f2c14e' },

	// he stands on the right, like the goat; the logo takes the left
	// his clips are 6.6 s (158 frames at 24 a second; the iPhone pictures 79 at 12): clipMs keeps them whole
	// Dec 2026: bigger on phones (seen above the bar) and he reacts when tapped, like Vampire Husband; clips shrunk to
	// 0.88 inside their picture (source/tools/shrink_clips.py) so his wings never meet its edge, scale 1.0 makes up for it
	character: { side: 'right', scale: 0.94, shift: 0.09, canvas: [900, 1600], portrait: true, portraitScale: 1.6, clipMs: 6550, tap: true, handOver: true, clipRest, inset: 0.06,
		// Dec 2026: he lunges for the coins, dances on the max win, and juggles his coin or gets his spyglass out between spins
		// Dec 27: a laugh and a coin toss on small wins (his full win from 5x the bet up), and a wide-eyed look one chest short of the bonus
		fullWinFrom: 500,
		extras: ['grab', 'max', 'idle2', 'idle3', 'smallwin', 'anticipate',
			// idle4 cutlass tricks, idle5 bites the coin, idle6 nods off, idle7 puffs up; dance on four winning spins in a row
			'idle4', 'idle5', 'idle6', 'idle7', 'dance'], clipLengths: { idle4: 5150, idle5: 5150, idle6: 5150, idle7: 5150, dance: 5150, grab: 3125, max: 5150, idle2: 5150, idle3: 5150, smallwin: 3875, anticipate: 4540 } },

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Broadside', line: 'Squawk lands and grabs every coin', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Max Squawk', line: 'A 6% chance at the 25,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// living symbols: win clips made from each symbol's own picture (tools/make-live-symbols.py, Dec 2026)
	liveSymbols: {
		frame: 256,
		cols: 6,
		scale: 768 / 560,
		clips: {
			// every symbol's own animation, made in code from its picture (source/tools/sprite_moves.py, tools/spritekit.py); Squawk is filmed
			// 28 Dec 2026: he leans out of a brass porthole (source/tools/make_parrot_symbol.py)
			P: { frames: 36, ms: 2000, frame: 384, scale: 860 / 512 }, P2: { frames: 36, ms: 2300, frame: 384, scale: 860 / 512 },
			H1: { frames: 24, ms: 1400 }, H2: { frames: 24, ms: 1400 }, H3: { frames: 24, ms: 1400 }, H4: { frames: 24, ms: 1400 }, L1: { frames: 24, ms: 1400 }, L2: { frames: 24, ms: 1400 }, L3: { frames: 24, ms: 1400 }, L4: { frames: 24, ms: 1400 }, L5: { frames: 24, ms: 1400 }, W: { frames: 24, ms: 1400 }, S: { frames: 24, ms: 1400 }, C: { frames: 24, ms: 1400 },
		},
	},
	// the sign sways on its ropes and gold glints catch the coins and letters (the shell also breathes and shines it)
	logoLife: { sway: true, glints: [[0.25, 0.87], [0.31, 0.24], [0.7, 0.87], [0.22, 0.52], [0.63, 0.44], [0.79, 0.56], [0.5, 0.28]] },

	// each symbol's own move when it wins (shell game/react.ts)
	react: { H1: 'unfold', H2: 'nod', H3: 'roll', H4: 'swing', L1: 'nod', L2: 'hop', L3: 'swing', L4: 'pop', L5: 'nod', W: 'flare', S: 'pop', C: 'flip' },
	// each symbol's own small movement while it rests on the reels
	idle: { H1: 'tick', H2: 'tip', H3: 'bob', H4: 'beat', W: 'flap', S: 'rock', C: 'bob', P: 'beat', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },

	// Squawk's Grab (maths: GRAB_LEVELS, PER_LEVEL, BONUS_TIERS levels)
	grab: { levels: [1, 2, 3, 5, 10], perLevel: 3, startLevel: { 3: 0, 4: 1, 5: 2 } },

	// Dec 27 2026: the studio's standard bar, the card menu and SKIP BONUS in the coin's place, as in Hot Mess
	// the painted win numbers (tools/make-digits.py)
	digits: { width: 2470, height: 150, glyphs: { 0: [4, 26, 90, 103], 1: [98, 26, 62, 102], 2: [164, 25, 78, 103], 3: [246, 26, 78, 103], 4: [328, 27, 80, 101], 5: [412, 26, 78, 103], 6: [494, 25, 83, 104], 7: [581, 25, 74, 103], 8: [659, 26, 82, 103], 9: [745, 25, 83, 104], '.': [832, 76, 43, 49], ',': [879, 76, 43, 64], x: [926, 36, 90, 88], '+': [1020, 45, 72, 80], '$': [1096, 20, 83, 115], '€': [1183, 27, 81, 102], '£': [1268, 19, 78, 109], '¥': [1350, 26, 90, 102], A: [1444, 27, 94, 101], C: [1542, 26, 82, 103], X: [1628, 26, 93, 102], M: [1725, 26, 106, 103], R: [1835, 25, 90, 103], S: [1929, 26, 83, 103], G: [2016, 25, 85, 104], U: [2105, 26, 89, 103], D: [2198, 27, 89, 101], T: [2291, 26, 84, 102], B: [2379, 25, 87, 103] } },
	hud: { accent: '#ffce54', skipCoin: true, buyCoin: true, buyFace: 'ui/dnl-emblem.webp', deck: { title: ["Squawk's", 'loot'], tones: ['#061f2b', '#0f3f52', '#0f8fa3', '#ffce54'] } },
	// the painting moves (tools/make-scene-life.py, source/scene-life.json; rule 26)
	sceneLife: {
		title: true,
		wide: { glow: true, drift: true, water: 0.475, swings: [[0.133, 0.205, 0.05, 0.2], [0.035, 0.345, 0.036, 0.14]] },
		tall: { glow: true, drift: true, water: 0.55 },
		bonusWide: { glow: true, drift: true, water: 0.485, lights: [[0.134, 0.32, 0.13], [0.036, 0.425, 0.1], [0.9, 0.78, 0.2]], swings: [[0.133, 0.205, 0.05, 0.2], [0.035, 0.345, 0.036, 0.14]] },
		bonusTall: { glow: true, drift: true, water: 0.555, lights: [[0.145, 0.32, 0.07], [0.11, 0.51, 0.06], [0.88, 0.8, 0.1]], swings: [[0.145, 0.275, 0.028, 0.088], [0.11, 0.47, 0.026, 0.078]] },
	},
	// winners stay on the reels: each goes off like a small cannon shot, powder smoke and its own bits flying
	board: { kind: 'reels', winBurst: { ground: 'smoke', symbols: { H1: ['coin', 0xffd98a], H2: ['coin', 0xffc46a], H3: ['splinter', 0xe0a060], H4: ['skull', 0xdfe8f2], L1: ['gem', 0xff4a4a], L2: ['gem', 0x4a8cff], L3: ['gem', 0x46e07a], L4: ['gem', 0xc05aff], L5: ['gem', 0xffc23a], W: ['skull', 0x9a92b8], S: ['coin', 0xffd23a], C: ['coin', 0xffd23a], P: ['coin', 0xff7a4a] } } },
	// the bonus's start and total cards: the treasure cave in full colour with him in it
	// (he acts on them: his own bonus and dance clips, not a still)
	cardScene: { glow: '#ffc94a', bright: true, clips: { start: 'bonus', end: 'dance' } },
	// scene life (Goat has snow and lanterns): sunbeams on the deck, the ship's lanterns flicker, gulls cross the sky
	ambient: {
		rays: 3,
		candles: { wide: [[0.122, 0.315], [0.036, 0.42]], tall: [] },
		flocks: 'natural',
		// the pirate version of Goat's snow: the sea glitters all the time and clouds drift across the sky
		glints: { count: 40, wide: [0.15, 0.48, 1, 0.7], tall: [0, 0.555, 1, 0.76] },
		clouds: { count: 4, wide: [0.03, 0.28], tall: [0.02, 0.2] },
	},
	// into and out of the bonus: the sea rises over the screen with the ship on it (28 Dec 2026; it was a plain fade that read as blank)
	wipe: { flyers: false, tide: 'decor/ship.png' },
	// the high symbols (map, spyglass, barrel, cutlass) on oak-and-gold plates, so they out-rank the gems
	// his short small-win reaction on every win (Dec 2026, more interactive after Engine review)
	polish: { stillCamera: true, spinZoom: false, backgroundBlur: 0.35, smallWin: true },
	plates: {
		symbols: ['H1', 'H2', 'H3', 'H4'],
		fill: 0x2a1408,
		rim: 0xf2b53a,
		glow: 0x0f8fa3,
		// studio rule (Dec 2026): every symbol sits on a plate; the gems on a steel-rimmed one
		sets: [{ symbols: ['L1', 'L2', 'L3', 'L4', 'L5'], fill: 0x10202a, rim: 0xb9c4cc, glow: 0x1d4a5c }],
	},
	// every symbol (and its plate) a little inside its cell, so plates stay off the frame (studio rule, Dec 2026)
	symbolScale: 0.88,
	// the win numbers in the logo's chunky face
	winFont: 'Rye',
	// the gold coins glint on their own now and then (and at every grab), on the reels and held in the bonus
	liveAtRest: ['P', 'H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S', 'C'],
	liveRest: [3000, 9000],
	idleLevel: 1.8,
	// Squawk plays his clip as he lands and again as he grabs the coins
	liveOnLand: ['P'],
	grabbers: ['P'],
	// big wins: coins and gems thrown about, fireworks; he dances in the middle of the max win
	winShow: { toss: ['C', 'L1', 'L2', 'L3', 'L4', 'L5', 'H1'], hero: ['max', 'bigwin', 'bonus'], raised: true, grow: 1.24 },
	// the bonus opens with a broadside: three cannons fire across the screen, then the card lands in oak and gold
	bonusStart: { style: 'broadside' },
	// the Goat intro, pirate style: one full-scene title screen (logo, Squawk, loading bar, tap to continue), then the
	// board rises out of the sea, a cannon fires, the logo swings down on its ropes and Squawk slides in
	titleScreen: { caps: 'symbol:C', films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] }, // source/tools/make_signs.py
	 exit: { style: 'sail', mastAt: 0.52 } },
	// 28 Dec 2026: he swings in on a rope and lands into a jig (source/tools/make_swing.py)
	entrance: { style: 'rise', hero: { art: 'character/swing.webp', grip: [0.372, 0.428], flourish: 'dance' } },

	// the bonus song: a Soundza loop Dylan picked (28 Dec 2026), source/tools/make_bonus_song.py; the rest is
	// LLMdB sound (source/llmdb, imported by source/tools/import_llmdb.py): thumps, stomps and a jig; no chimes or
	// twang (Dylan, 15 Dec 2026)
	audio: {
		fx: {
			scatter: ['audio/sfx-bonusland', 'audio/scatter-2', 'audio/scatter-3', 'audio/scatter-4', 'audio/scatter-5'],
			anticipation: 'audio/anticipation', transitionOut: 'audio/transition-out',
			winlow: 'audio/winlow', winover: 'audio/winover', countup: 'audio/countup', countupEnd: 'audio/countup-end',
		},
		// one win or bonus sound at a time over a lowered song (Dylan, 28 Dec 2026: "too many overlaps for wins and bonus")
		lane: ['sfx.win', 'winlow', 'winover', 'scatter', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'transitionOut', 'stinger.bigwin', 'stinger.maxwin'],
		duck: { scatter: 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, transitionOut: 0.25, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12, winover: 0.6 },
		limiter: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.5,
		// the reel landing sits back (Dylan, 15 Dec 2026: a bit softer); the count-up roll is silent, the fanfare plays over it
		volumes: { 'sfx.reelstop': 0.45, countup: 0, countupEnd: 0 },
	},

	// the slow spin waits for 3 bonus symbols where fewer can never start a bonus
	// the slow spin glows gold down the waiting reel
	tease: { style: 'glow', color: 0xf2c14e, teaseAt: { blood: 3, crown: 3 } },

	// no painted number sheet: banners and the total win are lettered in the win font (Rye), like the board


	features: [
		{ slot: 1, mode: 'boost', name: 'Parrot Lure', tag: 'More bonuses', line: 'Treasure Spins lands about five times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: "Captain's Map", tag: 'Better bonuses', line: "Every bonus that lands is Golden Haul or Squawk's Fortune.", rating: 3 },
		{ slot: 3, mode: 'crown', name: "Squawk's Call", tag: 'Top bonus only', line: "Every bonus that lands is Squawk's Fortune.", rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Broadside', tag: 'Grab spin', line: 'One spin with Squawk on reel 5 and 5 to 8 rich gold coins.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Full Broadside', tag: 'Double grab spin', line: 'One spin with Squawk on reels 1 and 5, both grabbing 5 to 8 big coins.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Squawk',
			tag: 'Max win chance',
			// Dec 2026, like Max Husband: a chance at max win; every other spin still pays (maths: 1 in 16.5)
			line: 'A chance at the 25,000x max win. Every other spin still pays: high symbols, Squawk and gold coins.',
			rating: 5,
			chances: [['25,000x max win', 6.1], ['High-symbol spin with Squawk and coins', 93.9]],
		},
		{ slot: 7, mode: 'swarm', name: 'Treasure Spins', tag: 'Bonus', line: '10 free spins. Coins stay; every parrot grabs them all.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Golden Haul', tag: 'Super bonus', line: '12 free spins. The grab starts at x2 with 6 coins down.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Chest',
			tag: 'Mystery bonus',
			line: "Always a bonus: Treasure Spins, Golden Haul or Squawk's Fortune.",
			rating: 5,
			// measured from the maths (books_mystery weighted by lookUpTable_mystery_0), checked by tools/check-wins.py
			chances: [['Treasure Spins', 51.5], ['Golden Haul', 30.0], ["Squawk's Fortune", 18.4]],
		},
	],

	// a bigger board (Dec 2026): from the top of the screen to the bar on wide screens, edge to edge on a phone
	placement: {
		desktop: { x: 752, y: 403, scale: 1.035 },
		landscape: { x: 752, y: 403, scale: 1.035 },
		tablet: { x: 600, y: 510, scale: 1.13 },
		portrait: { x: 450, y: 722, scale: 1.045 },
	},
	// the oak-and-gold frame (Layer, 15 Dec 2026), made slimmer for a bigger board (source/tools/make_frame.py, Dec 2026)
	frameArt: { size: [1360, 1132], window: [105, 101, 1152, 922] },
	frameDye: false,
	strictLadder: true,

	bonus: {
		name: 'Treasure Spins',
		triggerSymbol: 'S',
		triggerCount: 3,
		// each bonus in its own light, with its own big slammed-in title
		boldTitles: true,
		looks: {
			3: { color: '#ffd23e', accent: '#7ff0ff', air: 'fireflies', tag: 'X marks the spot!', opens: 'Coins stay · every parrot grabs them all', light: 'linear-gradient(180deg, rgba(255,170,60,0.12), rgba(120,50,120,0.10) 60%, rgba(20,10,40,0.18))' },
			4: { color: '#ffb02e', accent: '#fff1a8', air: 'embers', tag: 'Now we are talking…', opens: '6 coins down · the grab starts at x2', light: 'linear-gradient(180deg, rgba(255,140,20,0.30), rgba(200,80,20,0.20) 60%, rgba(60,20,10,0.32))' },
			5: { color: '#ff5a4a', accent: '#ffd23e', air: 'embers', tag: 'All of it. Mine!', opens: 'The grab starts at x3 · at least 1,000x', light: 'radial-gradient(ellipse at 50% 110%, rgba(255,70,40,0.42), rgba(150,20,60,0.28) 50%, rgba(30,0,40,0.45))' },
		},
		tiers: { 3: 'Treasure Spins', 4: 'Golden Haul', 5: "Squawk's Fortune" },
		// Squawk's Fortune has no buy of its own, so its start card borrows Squawk's Call's picture.
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '10 free spins · 2 coins to start · the grab starts at x1',
			4: '12 free spins · 6 coins to start · the grab starts at x2',
			5: '15 free spins · 4 coins to start · the grab starts at x3 · pays at least 1,000x',
		},
		retrigger: 'Free spins cannot be retriggered: no bonus symbols land during the free spins.',
	},

	rules: [
		'Wins pay for 3, 4 or 5 of the same symbol on reels next to each other, starting from the first reel, in any row: 1,024 ways.',
		'The Jolly Roger is wild: it substitutes for every symbol except the bonus chest, gold coins and Squawk. Wilds land on reels 2, 3 and 4.',
		'Gold coins land with a value (shown at your bet). Coins pay only when Squawk grabs them.',
		'In the main game Squawk lands on reel 5 only. When he lands, he grabs every gold coin on the board and pays their values added together.',
		"3 bonus chests start Treasure Spins with 10 free spins, 4 start Golden Haul with 12, and 5 start Squawk's Fortune with 15.",
		"Squawk's Fortune always pays at least 1,000x the bet.",
		'In the free spins Squawk can land on any reel. Gold coins that land stay where they are until the free spins end, and every Squawk that lands grabs all of them again.',
		"Squawk's Grab multiplies what he grabs: x1, x2, x3, x5 and x10. Every 3 Squawks that land lift it one step. Treasure Spins starts at x1, Golden Haul at x2 and Squawk's Fortune at x3.",
		'Broadside, Full Broadside and Max Squawk are single spins with Squawk and gold coins guaranteed. They do not start free spins.',
		'Max Squawk pays the 25,000x max win on about 1 in 16.5 rounds (6.1%). Every other round is a spin of high symbols with Squawk on reel 5 and gold coins.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
