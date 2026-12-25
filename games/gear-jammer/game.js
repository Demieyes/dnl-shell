// Gear Jammer on the DNL shell (Dec 2026): a loud trucker drives at you, his trailer is the board, and the road never stops.
// Made for people who spin (Dylan: "less bonus options more random special spins"): any spin can turn special, there is one
// bonus and three cards on the menu. Play style of the wilds after Ghost Moto, look and rules our own. Maths: maths/gear-jammer.
//
// Symbols: H1 air horn (STAND-IN until its own picture is made), H2 chrome rooster, H3 dented mug, H4 burger, L1-L5 lug nuts,
// W a loaded wild (tow hook with a number), P a wild whose load is gone, R the Big Rig (one cell or 2x2), S the night motel sign.

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'gear-jammer',
	title: 'Gear Jammer',
	version: '0.1.0',

	questionnaire: {
		character: 'A big burly loudmouth trucker with a huge moustache, hanging out of the window of his red big rig, laughing up at the reels',
		setting: 'A desert highway at sunset that never stops rolling; the bonus drives into the night',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'The Big Rig wild chains up every loaded wild and adds their numbers to its own; any spin can turn into one of five special spins',
		maxWin: 10000,
	},

	palette: { primary: '#c8161f', secondary: '#ffb52e' },

	// the highway and the truck (shell/Road.svelte) stand where other games have a scene and a character
	road: { day: 'decor/road-day.jpg', night: 'decor/road-night.jpg', roadside: 'decor/roadside.webp', cab: 'decor/cab.webp', cabSolo: 'decor/cab-solo.webp' },
	character: { side: 'right', canvas: [900, 1600] },

	// the trailer: its window is the 6 x 5 board
	frameArt: { size: [984, 869], window: [47, 79, 890, 752] },
	placement: {
		desktop: { x: 466, y: 412, scale: 0.88 },
		landscape: { x: 466, y: 412, scale: 0.88 },
		tablet: { x: 600, y: 470, scale: 0.86 },
		portrait: { x: 450, y: 500, scale: 0.9 },
	},
	logoWide: 330,

	board: { kind: 'tumble', hitch: true, tease: true, symbolScale: { H1: 0.96, H2: 0.96, H3: 0.94, H4: 0.94, L1: 0.9, L2: 0.9, L3: 0.9, L4: 0.9, L5: 0.9, W: 0.98, P: 0.98, R: 1 } },
	titleScreen: { caps: 'symbol:L2' },
	bonusStart: {},
	hud: { skin: 'clean', tone: ['#1c0d12', '#d7dbe6', '#e0202a'], skipGutter: true, buyCoin: true, buyFace: 'ui/buy-coin.webp' },
	cardScene: { glow: '#ff9a2e', bright: true },
	tease: { style: 'glow', color: 0xffb52e },
	labelFont: 'Rye',
	winFont: 'Rye',

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'The Big Rig', line: 'It hooks every loaded wild and adds their numbers up', featureSlot: 4 },
			{ title: 'Night Haul', line: 'The Big Rig never leaves and never loses its number', featureSlot: 7 },
		],
	},

	polish: { stillCamera: true, spinZoom: false, smallWin: true },
	idle: { H1: 'rock', H2: 'bob', H3: 'tip', H4: 'beat', W: 'rock', P: 'breathe', R: 'beat', S: 'rock', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	react: { H1: 'swing', H2: 'jump', H3: 'nod', H4: 'pop', L1: 'roll', L2: 'flip', L3: 'hop', L4: 'roll', L5: 'flip', W: 'swing', P: 'swing', S: 'jump' },

	features: [
		{ slot: 1, mode: 'boost', name: 'CB Radio', line: 'About two in three spins turn special, and Night Haul lands more often.', rating: 3 },
		{ slot: 4, mode: 'attack', name: 'Convoy', line: 'One spin with all four specials at once: Air Horn, Nitro, Tow Hook and Full Load.', rating: 4 },
		{ slot: 7, mode: 'swarm', name: 'Night Haul', line: '8 free spins. The Big Rig is there from the first one and never loses its number.', rating: 4 },
	],
	strictLadder: false, // Convoy is 100x and Night Haul 85x: what they are worth

	bonus: { name: 'Night Haul', triggerSymbol: 'S', triggerCount: 4, tierSlots: { 4: 7, 5: 7, 6: 7 }, tierLines: { 4: 'The Big Rig never leaves and never loses its number', 5: 'The Big Rig never leaves and never loses its number', 6: 'The Big Rig never leaves and never loses its number' } },

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols clear. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'A loaded wild lands with a number from x2 to x100. Wilds substitute for every symbol except the bonus symbol, and a win is multiplied by the numbers on the board added together.',
		'The Big Rig is a wild with a number of its own, from x2 to x5. It hooks every loaded wild on the board and adds their numbers to its own; those stay on the board as plain wilds. The Big Rig is not cleared by a win, so it also hooks loaded wilds that drop in later in the same spin.',
		'Any spin can turn special. Air Horn blows two or three kinds of low symbol off the board, up to three times, until something wins. Nitro brings the Big Rig and doubles its number once. Tow Hook adds 1 or 2 loaded wilds of up to x10. Full Load turns symbols into 8 to 11 of one symbol. Convoy is all four at once.',
		'4 or more bonus symbols start Night Haul with 8 free spins. The Big Rig is on the board for every one of them. It moves to a new place each spin and keeps its number until the bonus ends.',
		'In Night Haul, once the Big Rig\'s number is x20 or more it takes up 2x2 from the next spin and counts as 2 wilds.',
		'No bonus symbols land in Night Haul. It always pays at least 5x the bet.',
		'CB Radio costs 3x the bet a spin. Convoy is one spin with all four specials and does not start free spins.',
		'The most a round can pay is 10,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 500 },
};
