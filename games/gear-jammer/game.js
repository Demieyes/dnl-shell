// Gear Jammer on the DNL shell (Dec 2026): a loud trucker drives at you, his trailer is the board, and the road never stops.
// Made for people who spin (Dylan): any spin can turn special and the truck acts it out. Wild play style and the set of six
// bonus options after Ghost Moto (Dylan, Dec 25); look, names and rules our own. Maths: maths/gear-jammer.
//
// Symbols: H1 his co-driver, a bulldog, H2 train horns, H3 a spiked wheel, H4 a skull gear knob, L1 fuel can, L2 cone, L3 CB mic,
// L4 fuzzy dice, L5 glove and wrench,
// W a loaded wild (tow hook with a number), P a wild whose load is gone, R the Big Rig (one cell or 2x2), S the night motel sign,
// X the blank of Pedal Down.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'gear-jammer',
	title: 'Gear Jammer',
	version: '0.1.2',

	questionnaire: {
		character: 'A big burly loudmouth trucker with a huge moustache, hanging out of the window of his red big rig, laughing up at the reels',
		setting: 'A desert highway at sunset that never stops rolling; the bonus drives into the night',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'The Big Rig wild chains up every loaded wild and adds their numbers to its own; any spin can turn into one of five special spins the truck acts out',
		maxWin: 10000,
	},

	palette: { primary: '#c8161f', secondary: '#ffb52e' },

	// ElevenLabs songs, Dylan's picks; loops cut in source/tools/make_music.py
	// and effects, all his picks; built by source/tools/make_effects.py
	audio: {
		fx: {
			horn: 'audio/horn', chain: 'audio/chain', climb: 'audio/climb', grow: 'audio/grow', nitro: 'audio/nitro', load: 'audio/load', tease: 'audio/tease', cheer: 'audio/woo', laugh: 'audio/laugh', tick: 'audio/climb',
			// a special spin is called by what the truck does (shell/Road.svelte); he laughs at the load that is coming
			'call-horn': 'audio/horn', 'call-convoy': 'audio/horn', 'call-nitro': 'audio/nitro', 'call-hook': 'audio/chain', 'call-load': 'audio/laugh',
		},
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.45,
		volumes: { tick: 0.35 },
		cuts: { 'sfx.win': ['sfx.win'], 'sfx.bonusland': ['sfx.bonusland'], 'sfx.wildland': ['sfx.wildland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
		// the songs step back under these, so the two never fight
		duck: { horn: 0.45, 'call-horn': 0.45, 'call-convoy': 0.45, grow: 0.45, cheer: 0.5, laugh: 0.6, 'call-load': 0.6, 'sfx.bonustrigger': 0.15, 'stinger.bigwin': 0.12, 'stinger.maxwin': 0.12 },
	},

	// the highway and the truck (shell/Road.svelte) stand where other games have a scene and a character
	road: { day: 'decor/road-day.jpg', night: 'decor/road-night.jpg', roadside: 'decor/roadside.webp', cab: 'decor/cab-empty.webp', cabSolo: 'decor/cab-solo-empty.webp', driver: 'decor/trucker.webp', driverBox: [690 / 1170, 0, 480 / 1170, 480 / 867] },
	character: { side: 'right', canvas: [900, 1600], handOver: true, extras: ['honk'], clipLengths: { honk: 3250, smallwin: 1208, win: 2375, bigwin: 3792, bonus: 3083, tease: 4000, letdown: 3208 } },

	// the trailer: its window is the 6 x 5 board
	frameArt: { size: [984, 869], window: [47, 79, 890, 752] },
	placement: {
		desktop: { x: 452, y: 386, scale: 0.83 },
		landscape: { x: 452, y: 386, scale: 0.83 },
		tablet: { x: 600, y: 470, scale: 0.86 },
		portrait: { x: 450, y: 500, scale: 0.9 },
	},
	logoWide: 330,

	board: { kind: 'tumble', hitch: true, roll: { blanksIn: 'spins' }, winFx: 'fire', winBlast: { ground: 'smoke', symbols: { H1: ['star', 0xffb04a], H2: ['star', 0xffd24a], H3: ['flame', 0x8a8f9c], H4: ['skull', 0xb45aff], L1: ['flame', 0xff5a3a], L2: ['crumb', 0xff8a2e], L3: ['bolt', 0x5ad06a], L4: ['nut', 0x4a9cff], L5: ['nut', 0xffc93a], W: ['nut', 0xffd24a], P: ['nut', 0xffd24a] } }, winHold: 820, tease: true, symbolScale: { H1: 1.1, H2: 1.1, H3: 1.06, H4: 1.06, S: 1.06, L1: 0.98, L2: 0.98, L3: 0.98, L4: 0.98, L5: 0.98, W: 0.98, P: 0.98, R: 1 } },
	liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { H1: { frames: 36, ms: 1406 }, H2: { frames: 36, ms: 1150 }, H3: { frames: 36, ms: 1354 }, H4: { frames: 36, ms: 1484 }, R: { frames: 36, ms: 1302 }, S: { frames: 36, ms: 2000 }, L1: { frames: 36, ms: 1700 }, L2: { frames: 36, ms: 1700 }, L3: { frames: 36, ms: 1700 }, L4: { frames: 36, ms: 1800 }, L5: { frames: 36, ms: 1700 }, W: { frames: 36, ms: 1500 }, P: { frames: 36, ms: 1500 } } }, // source/live, tools/make_low_clips.py
	titleScreen: { caps: 'symbol:L4', films: true },
	bonusStart: {},
	// Dec 27 2026: the studio's standard bar, the card menu, SKIP BONUS in the coin's place, as in Hot Mess
	// the painted win numbers (tools/make-digits.py)
	digits: { width: 2470, height: 150, glyphs: { 0: [4, 26, 90, 103], 1: [98, 26, 62, 102], 2: [164, 25, 78, 103], 3: [246, 26, 78, 103], 4: [328, 27, 80, 101], 5: [412, 26, 78, 103], 6: [494, 25, 83, 104], 7: [581, 25, 74, 103], 8: [659, 26, 82, 103], 9: [745, 25, 83, 104], '.': [832, 76, 43, 49], ',': [879, 76, 43, 64], x: [926, 36, 90, 88], '+': [1020, 45, 72, 80], '$': [1096, 20, 83, 115], '€': [1183, 27, 81, 102], '£': [1268, 19, 78, 109], '¥': [1350, 26, 90, 102], A: [1444, 27, 94, 101], C: [1542, 26, 82, 103], X: [1628, 26, 93, 102], M: [1725, 26, 106, 103], R: [1835, 25, 90, 103], S: [1929, 26, 83, 103], G: [2016, 25, 85, 104], U: [2105, 26, 89, 103], D: [2198, 27, 89, 101], T: [2291, 26, 84, 102], B: [2379, 25, 87, 103] } },
	hud: { accent: '#ffc24a', skipCoin: true, buyCoin: true, buyFace: 'ui/buy-coin.webp', deck: { title: ['Pick your', 'load'], tones: ['#12141c', '#2a3040', '#d8222c', '#ffc24a'], frame: ['#eef2f8', '#a9b3c4', '#5d6779'] } },
	cardScene: { glow: '#ff9a2e', bright: true },
	tease: { style: 'glow', color: 0xffb52e },
	labelFont: 'Rye',
	winFont: 'Rye',

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'The Big Rig', line: 'It hooks every loaded wild and adds their numbers up', featureSlot: 4, video: 'cards/intro-1.mp4' },
			{ title: 'Night Haul', line: 'Once the Big Rig is in, it stays and keeps its number', featureSlot: 7, video: 'cards/intro-2.mp4' },
		],
	},

	polish: { stillCamera: true, spinZoom: false, smallWin: true, livingBoard: true, anticipation: false },
	idle: { H1: 'rock', H2: 'bob', H3: 'tip', H4: 'beat', W: 'rock', P: 'breathe', R: 'beat', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	react: { H1: 'swing', H2: 'jump', H3: 'nod', H4: 'pop', L1: 'roll', L2: 'flip', L3: 'hop', L4: 'roll', L5: 'flip', W: 'swing', P: 'swing', S: 'jump' },

	features: [
		{ slot: 1, mode: 'boost', name: 'CB Radio', tag: 'More bonuses', line: 'Bonuses land about three times as often, and two in five spins turn special.', rating: 3 },
		{ slot: 4, mode: 'attack', name: 'Loaded Up', tag: 'Loaded wild spin', line: 'One spin with at least 2 loaded wilds.', rating: 3 },
		{ slot: 5, mode: 'spins', name: 'Pedal Down', tag: 'All wild spin', line: 'One spin with only loaded wilds, Big Rigs and blanks. It always wins.', rating: 4 },
		{ slot: 7, mode: 'swarm', name: 'Night Haul', tag: 'Bonus', line: '8 free spins with more loaded wilds. Once the Big Rig is in, it stays.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Long Haul', tag: 'Super bonus', line: '8 free spins that start with a Big Rig on the board.', rating: 4 },
		{ slot: 9, kind: 'buy', mode: 'ultra', name: 'King of the Road', tag: 'Legendary bonus', line: '8 free spins that start with 2 Big Rigs on the board.', rating: 4 },
	],
	strictLadder: false, // Loaded Up is 100x, King of the Road a straight buy: the same six options as the game Dylan picked

	bonus: {
		name: 'Night Haul', triggerSymbol: 'S', triggerCount: 4,
		tiers: { 4: 'Night Haul', 5: 'Long Haul', 6: 'King of the Road' },
		tierSlots: { 4: 7, 5: 8, 6: 9 },
		tierLines: { 4: 'Once the Big Rig is in, it stays and keeps its number', 5: 'The Big Rig is in from the first spin and keeps its number', 6: 'Two Big Rigs from the first spin, both keep their numbers' },
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols clear. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'A loaded wild lands with a number from x2 to x100. Wilds substitute for every symbol except the bonus symbol, and a win is multiplied by the numbers on the board added together.',
		'The Big Rig is a wild with a number of its own. It hooks the loaded wilds on the board and adds their numbers to its own; those stay on the board as plain wilds. With two Big Rigs, each hooks the loaded wilds nearest to it, and a win is multiplied by both numbers added together. A Big Rig is not cleared by a win, so it also hooks loaded wilds that drop in later in the same spin.',
		'A Big Rig whose number reaches x30 grows to 2x2 where it stands, replaces the symbols it covers and counts as 2 wilds. If nothing wins when it grows, it drops 8 or more of one symbol, itself counted, and every free spin it starts at 2x2 begins with a win. In Pedal Down it grows at x100 and there are at least 10 wilds on the board when it does.',
		'Any spin can turn special. Air Horn blows two or three kinds of low symbol off the board, up to three times, until something wins. Nitro brings the Big Rig and doubles its number once. Tow Hook adds 1 or 2 loaded wilds of up to x10. Full Load turns symbols into 8 to 11 of one symbol. Convoy is all four at once.',
		'4 bonus symbols start Night Haul, 5 start Long Haul and 6 or more start King of the Road, each with 8 free spins.',
		'In free spins a Big Rig that is on the board stays until the bonus ends. It moves to a new place each spin and keeps its number. Night Haul starts without one, Long Haul with one and King of the Road with two.',
		'No bonus symbols land in free spins. A bonus always pays at least 5x the bet.',
		'CB Radio costs 3x the bet a spin. Loaded Up and Pedal Down are single spins and do not start free spins. In Pedal Down, 8 or more wilds pay as the bulldog.',
		'The most a round can pay is 10,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
