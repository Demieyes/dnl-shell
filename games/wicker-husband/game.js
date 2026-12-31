// Wicker Husband on the DNL shell (Dec 2026): the next game in the Husband line. A laid-back wicker man in a trucker
// cap and plaid shirt, red cup in hand, in a sunny backyard with a grill smoking by the fence (Dylan's cover art).
// Play style: 5x5, 3,125 ways, the nine-feature ladder. He plays named moves that make the wilds; in the bonus every
// wild sticks. Big-win maths (Dec 2026). Maths: maths/wicker-husband.
// ART IS PLACEHOLDER (the cover is the style anchor) until the Layer set is made.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'wicker-husband',
	title: 'Wicker Husband',
	version: '0.9.0',

	questionnaire: {
		character: 'A laid-back wicker man in a trucker cap, mirrored shades and an open plaid shirt, red cup in hand',
		setting: 'A sunny suburban backyard: lawn chair, wooden fence, grill smoking, house behind',
		mathsModel: '5x5, 3,125 ways, left to right',
		twist: 'Five named moves (Grill Flare, Cup Toss, Belly Flop, Lawn Mower, Beer Burp) that make the wilds; in the bonus they all stick',
		maxWin: 50000,
	},

	// the backyard is alive: clouds, leaves, bulbs, and the grill smokes (and flames up with his Grill Flare)
	// (the bonus is the same yard after sunset, source/tools/dusk_yard.py)
	sceneLife: { wide: { smoke: [0.926, 0.538, 0.085], pollen: true }, tall: { smoke: [0.839, 0.552, 0.062], pollen: true } },

	palette: { primary: '#d9762e', secondary: '#f2c25a' },

	frameArt: { size: [1272, 1272], window: [36, 36, 1200, 1200] },
	// Dylan, Dec 2026: the board as big as Bloo Man's: 5x5, frame 83% of the screen's height and 47% of its width
	placement: {
		desktop: { x: 800, y: 390, scale: 0.94 },
		landscape: { x: 800, y: 390, scale: 0.94 },
		tablet: { x: 600, y: 510, scale: 1.16 },
		portrait: { x: 450, y: 620, scale: 1.08 },
	},

	// his named moves: each makes or lifts the wilds (maths: maths/wicker-husband MOVES; scene: shell/Moves.svelte)
	moves: {
		M1: { name: 'Grill Flare', color: '#ff8a1e', effect: 'fire', windMs: 1458, source: [0.87, 0.33] },
		M2: { name: 'Cup Toss', color: '#ffc94d', effect: 'splash', windMs: 1333, source: [0.88, 0.36] },
		M3: { name: 'Belly Flop', color: '#e0a060', effect: 'quake', windMs: 1500, source: [0.5, 0.9] },
		M4: { name: 'Lawn Mower', color: '#7ddc4a', effect: 'mow', windMs: 1625, source: [0.9, 0.35] },
		M5: { name: 'Beer Burp', color: '#d3ec5a', effect: 'burp', windMs: 1208, source: [0.79, 0.4] },
	},

	// he stands on the left, turned to the board (studio rule: the mascot always faces it)
	character: { side: 'left', handOver: true, cropped: true, scale: 0.76, inset: -0.1, canvas: [720, 1280], portrait: true, portraitScale: 1.45, clipMs: 2250, tap: true,
		// what he does while the reels turn and when left alone: a swig from his cup, a lean-in look at the reels (both cut from
		// his own films, source/tools/key_moves.py BEATS)
		extras: ['idle2', 'idle3'], spinBeats: ['idle3', 'idle2'], clipShift: { tease: -0.16 }, clipZoom: { M2: 1.29, M3: 1.29, win: 1.29, bigwin: 1.29, bonus: 1.29, tease: 1.29 }, clipLengths: { idle2: 1750, idle3: 1710, win: 2000, bigwin: 3950, bonus: 3660, letdown: 3410, M1: 3410, M2: 3160, M3: 3830, M4: 3330, M5: 3700 } },

	// one sound per move, picked by Dylan by ear (Dec 2026); the music is slow blues in both, so the moves stand out, and dips under them
	audio: {
		fx: { M1: 'audio/move-fire', M2: 'audio/move-splash', M3: 'audio/move-flop', M4: 'audio/move-mower', M5: 'audio/move-burp' },
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		// a wild landing: a small tick, no more (Dylan, Dec 2026)
		volumes: { 'sfx.wildland': 0.18 },
		// one win or bonus sound at a time (docs/STUDIO-RULES.md, the Captain Squawk standard): no sound is changed, they take turns
		lane: ['sfx.win', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'stinger.bigwin', 'stinger.maxwin', 'M1', 'M2', 'M3', 'M4', 'M5'],
		// what still rings steps aside for the next thing
		cuts: { 'sfx.bonusland': ['sfx.bonusland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
		// and the song dips under each
		duck: { M1: 0.35, M2: 0.35, M3: 0.35, M4: 0.35, M5: 0.35, 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.2, 'sfx.transition': 0.25, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12 },
	},

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'Sticky Wicker', line: 'Wilds stay put for the whole bonus', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'Max Wicker', line: 'A 3% chance at the 50,000x max win', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// the studio polish every game gets (Engine reviewer, Dec 2026)
	polish: { stillCamera: true, spinZoom: true, smallWin: true, anticipation: true },
	// every symbol on a plate (studio rule). The highs keep the thick bright gold rim; the lows sit on a plain dark tile with a
	// thin dull rim, so high and low can be told apart at a glance (Engine's Discord on Captain Squawk, 29 Dec 2026: "no real
	// hierarchy for the symbols"; both rims were gold here. Dylan the same day: "fix the border").
	plates: {
		symbols: ['H1', 'H2', 'H3', 'H4'],
		fill: 0x3a2210,
		rim: 0xf2b53a,
		glow: 0x8a4a1c,
		sets: [{ symbols: ['L1', 'L2', 'L3', 'L4', 'L5'], fill: 0x1d1a14, rim: 0x55493a, glow: 0x1d1a14, flat: true }],
	},
	symbolScale: 0.88,
	// straw-and-gold splashes as wicker wilds land (shell game/snowFx.ts potionFx, straw palette)
	board: { kind: 'reels', winFx: 'straw', winBurst: { ground: 'none', symbols: { H1: ['straw', 0xffd98a], H2: ['flame', 0xff7a2a], H3: ['ice', 0x8fd8ff], H4: ['star', 0x5ad07a], L1: ['drop', 0xffc62e], L2: ['drop', 0xe0402a], L3: ['drop', 0x3ac0ff], L4: ['nut', 0xc9d4e0], L5: ['star', 0xb06bff], W: ['straw', 0xffb52e], S: ['star', 0xffc42e] } } },
	// fence-board wood with a gold trim; the DNL crest as the Buy Bonus coin
	// Dec 27 2026: the studio's standard bar, the card menu, SKIP BONUS in the coin's place, as in Hot Mess
	// the painted win numbers (tools/make-digits.py)
	digits: { width: 2470, height: 150, glyphs: { 0: [4, 26, 90, 103], 1: [98, 26, 62, 102], 2: [164, 25, 78, 103], 3: [246, 26, 78, 103], 4: [328, 27, 80, 101], 5: [412, 26, 78, 103], 6: [494, 25, 83, 104], 7: [581, 25, 74, 103], 8: [659, 26, 82, 103], 9: [745, 25, 83, 104], '.': [832, 76, 43, 49], ',': [879, 76, 43, 64], x: [926, 36, 90, 88], '+': [1020, 45, 72, 80], '$': [1096, 20, 83, 115], '€': [1183, 27, 81, 102], '£': [1268, 19, 78, 109], '¥': [1350, 26, 90, 102], A: [1444, 27, 94, 101], C: [1542, 26, 82, 103], X: [1628, 26, 93, 102], M: [1725, 26, 106, 103], R: [1835, 25, 90, 103], S: [1929, 26, 83, 103], G: [2016, 25, 85, 104], U: [2105, 26, 89, 103], D: [2198, 27, 89, 101], T: [2291, 26, 84, 102], B: [2379, 25, 87, 103] } },
	// the change from game to bonus: a wave of beer rises over the screen with the cooler riding its crest, the scene changes
	// behind it, and it drains away (shell/Tide.svelte; painted waves for painted art). Amber by day, darker at dusk.
	wipe: { tide: 'decor/rider.png', painted: true, tones: [{ back: '#ffd772', mid: '#f4a92c', front: '#d47d14', dark: '#9c540c', ink: '#3a1c05', foam: '#fff6d6' }, { back: '#ffb45a', mid: '#dc7420', front: '#a84c12', dark: '#702e0a', ink: '#2a1004', foam: '#ffe6b0' }] },
	hud: { accent: '#ffc933', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Backyard', 'menu'], tones: ['#1c1006', '#43280f', '#d9561a', '#ffc65a'], frame: ['#f6d489', '#dba24a', '#a8671f'] } },
	// signs: the three labels are cedar boards from his yard, painted in code (source/tools/make_signs.py), not outlined pills
	titleScreen: { films: true, filmsColumn: true, signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'] } },
	// the bonus's start and total cards keep the yard in view and he acts on them (his own filmed laugh and his cheer)
	cardScene: { glow: '#ffc65a', clips: { start: 'bonus', end: 'bigwin' } },
	// he strolls in and burps as the game opens (Dylan, Dec 2026)
	entrance: { style: 'move', move: 'M5' },
	// each symbol's own move when it wins (shell game/react.ts)
	// every symbol's own animation, made in code from its picture at no cost (source/tools/sprite_moves.py, tools/spritekit.py;
	// Engine's Discord, 29 Dec 2026: "the symbols on the reels feel a bit static... try using sprite sheets"). It plays when the
	// symbol wins, and now and then while it rests (liveAtRest), so the board is never still.
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 24, ms: 1400 }, H2: { frames: 24, ms: 1400 }, H3: { frames: 24, ms: 1400 }, H4: { frames: 24, ms: 1400 }, L1: { frames: 24, ms: 1400 }, L2: { frames: 24, ms: 1400 }, L3: { frames: 24, ms: 1400 }, L4: { frames: 24, ms: 1400 }, L5: { frames: 24, ms: 1400 }, S: { frames: 24, ms: 1400 }, W: { frames: 24, ms: 1400 }, M1: { frames: 24, ms: 1400 }, M2: { frames: 24, ms: 1400 }, M3: { frames: 24, ms: 1400 }, M4: { frames: 24, ms: 1400 }, M5: { frames: 24, ms: 1400 } } },
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W'],
	react: { H1: 'nod', H2: 'sizzle', H3: 'pop', H4: 'unfold', L1: 'roll', L2: 'hop', L3: 'slap', L4: 'swing', L5: 'flip', W: 'flare', S: 'jump' },
	idle: { H1: 'bob', H2: 'tip', H3: 'beat', H4: 'tick', W: 'rock', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },

	// waiting on the last bonus symbol, the reels still turning catch fire like the grill
	tease: { style: 'blaze', color: 0xff7a1a, fire: { src: 'decor/fire.webp', frames: 32, size: [192, 384], fps: 24 } },
	labelFont: 'Titan One',
	// big wins: the cookout goes up in fire and fireworks; the max win has him in the middle of it
	// raised: he stands higher and the max win's title sits under his face, with the amount and the multiple all on the screen
	// (studio polish check, 29 Dec 2026: the title reached over his chin and the multiple ran off the bottom)
	winShow: { toss: ['L1', 'L2', 'L3', 'L4', 'L5', 'H2', 'H3'], hero: ['bigwin', 'bonus', 'M5'], raised: true },

	features: [
		{ slot: 1, mode: 'boost', name: 'Cookout Boost', tag: 'More bonuses', line: 'Sticky Wicker lands about three times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Backyard Legend', tag: 'Better bonuses', line: 'Every bonus that lands is Super Sticky Wicker or King of the Yard.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Yard King', tag: 'Top bonus only', line: 'Every bonus that lands is King of the Yard.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Wicker Drop', tag: 'Wild spin', line: 'One spin with a wicker wild on reels 2 and 3, sometimes reel 4.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Wicker Storm', tag: 'Big wild spin', line: 'One spin with a wicker wild on reels 2, 3 and 4, sometimes reel 5.', rating: 5 },
		{
			slot: 6,
			mode: 'maxh',
			name: 'Max Wicker', tag: 'Max win chance',
			// a chance at max win, as on Max Husband; every other spin still pays (maths: 1 in 33)
			line: 'A chance at the 50,000x max win. Every other spin still pays: high symbols with wicker wilds.',
			rating: 5,
			chances: [['50,000x max win', 3.0], ['High-symbol spin with wicker wilds', 97.0]],
		},
		{ slot: 7, mode: 'swarm', name: 'Sticky Wicker', tag: 'Bonus', line: '8 free spins. He plays his moves and every wild sticks.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Super Sticky Wicker', tag: 'Super bonus', line: '8 free spins. Opens with a Cup Toss; more moves, every wild sticks.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Cooler', tag: 'Mystery bonus',
			line: 'Always a bonus: Sticky Wicker, Super Sticky Wicker or King of the Yard.',
			rating: 5,
			// from the published maths; tools/check-wins.py checks them
			chances: [['Sticky Wicker', 19.0], ['Super Sticky Wicker', 69.2], ['King of the Yard', 11.8]],
		},
	],

	strictLadder: true,

	bonus: {
		name: 'Sticky Wicker',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'Sticky Wicker', 4: 'Super Sticky Wicker', 5: 'King of the Yard' },
		// each bonus is its own time of day in the yard, with its own frame colour and big title (shell/BonusLook.svelte)
		looks: {
			3: { color: '#ffb52e', accent: '#ffe27a', air: 'straw', tag: 'Somebody lit the grill…', opens: 'Every wild sticks', light: 'linear-gradient(180deg, rgba(255,150,60,0.16), rgba(255,130,50,0.08) 55%, rgba(60,20,10,0.12))' },
			4: { color: '#4ad0ff', accent: '#9be8ff', air: 'fireflies', stringLights: true, tag: 'The neighbors showed up…', opens: 'Opens with a Cup Toss', light: 'linear-gradient(180deg, rgba(8,14,70,0.55), rgba(16,40,110,0.30) 60%, rgba(6,40,50,0.35))' },
			5: { color: '#ff4a26', accent: '#ffc42e', air: 'embers', tag: 'He owns this yard now…', opens: 'Opens with a whole reel of wilds', light: 'radial-gradient(ellipse at 50% 110%, rgba(255,120,20,0.45), rgba(180,20,10,0.32) 50%, rgba(40,0,10,0.55))' },
		},
		// King of the Yard has no buy of its own, so its start card borrows Yard King's picture
		tierSlots: { 3: 7, 4: 8, 5: 3 },
		tierLines: {
			3: '8 free spins · 1 wild to start · every wild sticks',
			4: '8 free spins · opens with a Cup Toss · every wild sticks',
			5: '8 free spins · opens with a full reel of wilds · pays at least 1,000x',
		},
	},

	rules: [
		'High symbols pay for 3 or more and low symbols for 4 or more of the same kind on reels next to each other, starting from the first reel, in any row: 3,125 ways.',
		'The wild substitutes for every symbol except the bonus symbol. Wilds land on reels 2 to 5.',
		'A wild can carry a multiplier. Its multiplier applies to every win it is part of; multipliers on different reels multiply each other.',
		'When a move symbol lands, he plays that move and the symbol turns wild. Moves never replace bonus symbols.',
		'Grill Flare turns a row wild on reels 2 to 5. Cup Toss splashes 2 to 4 wilds onto the board. Lawn Mower turns a whole reel wild.',
		'Belly Flop raises the multiplier of every wild on the board by 1 or 2. Beer Burp turns one kind of low symbol into a high symbol.',
		'3 bonus symbols start Sticky Wicker, 4 start Super Sticky Wicker and 5 start King of the Yard, each with 8 free spins.',
		'In the free spins every wild sticks where it is for the rest of the bonus, including the wilds his moves make. A wild that lands on a sticky wild joins it and their multipliers are added, up to x100.',
		'Super Sticky Wicker opens with a Cup Toss. King of the Yard opens with a Lawn Mower and always pays at least 1,000x the bet.',
		'Wicker Drop, Wicker Storm and Max Wicker are single spins with guaranteed wicker wilds. They do not start free spins.',
		'Max Wicker pays the 50,000x max win on about 1 in 33 rounds (3.0%). Every other round is a spin of high symbols with wicker wilds on reels 2, 3 and 4, sometimes reel 5.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
