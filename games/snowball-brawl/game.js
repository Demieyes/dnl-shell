// Snowball Brawl on the DNL shell, started from the scatter template (Sample Scatter) by tools/new-game.mjs.
// A grumpy snowman in a snowball fight: his snowball bombs add up and multiply the win; golden snow globes pay at once.
//
// Maths: maths/snowball-brawl (Stake Engine Math SDK game). 6 columns x 5 rows, 8 or more of a symbol anywhere pays,
// winners tumble, multiplier bombs (M) that add up and multiply the win when the tumbles end, super bonus symbols (Z)
// that pay an instant prize when a bonus starts, the nine-feature DNL ladder, 96.70% in every mode, 50,000x.
//
// Symbols: H1 golden sleigh bell, H2 gingerbread man, H3 candy cane, H4 red mitten; L1-L5 glass baubles (red, green,
// blue, purple, gold); S a wrapped present; Z a golden snow globe; M a snowball bomb with its value.
// Art, sound and character clips are still placeholders. The numbers match the template maths (maths/snowball-brawl).

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'snowball-brawl',
	title: 'Snowball Brawl',
	version: '0.1.0',

	questionnaire: {
		character: 'Frosty Pete, a grumpy, round cartoon snowman in a battered top hat and red scarf, arms full of snowballs',
		setting: 'A snowy village square at dusk, snow forts and fairy lights; the bonus in a howling blizzard',
		mathsModel: '6x5, 8 or more of a symbol anywhere pays, tumbling wins',
		twist: 'Snowball bombs that add up and multiply the win; golden snow globes that pay up to 50,000x when a bonus starts',
		maxWin: 50000,
	},

	palette: { primary: '#1b6fb8', secondary: '#f3c64a' },

	// a tumbling, pay-anywhere board. Bombs (M) show their value and multiply the win; the sign over the board holds the
	// bomb total in free spins. Z is the super bonus symbol.
	// the snowy plank frame (Layer); its window is the 6 x 5 board, the straight candy-cane sides stretched to fit
	frameArt: { size: [1524, 1470], window: [104, 191, 1316, 1097] },
	board: { kind: 'tumble', bombs: { label: 'SNOWBALL MULTI', superSymbol: 'Z' }, winFx: 'snow', tease: true, symbolScale: { L1: 0.85, L2: 0.85, L3: 0.85, L4: 0.85, L5: 0.85, M: 0.9 } },

	// the studio standard (every game since Goat of Valhalla): one full-scene title screen, then an animated entrance
	// he throws a real snowball (from the one in his raised hand) and it becomes the snowball bomb where it hits, as Goat's
	// zap becomes the wild; he reacts to a tap (reviewers marked Captain Squawk down: "the character could be more interactive")
	character: { side: 'right', scale: 0.88, canvas: [900, 1600], portrait: true, clipMs: 5000, portraitScale: 1.55, crossMs: 220, throw: { from: [0.07, 0.37], clip: 'throw', releaseMs: 960 }, tap: true },
	// the title screen plays the two intro films in framed cards (cards/intro-N.mp4, posters cards/callout-N.jpg)
	titleScreen: { films: true },
	entrance: { style: 'snowball' },
	// the bonus opens in a blizzard: a gust and snowballs splatting, the card in an icy panel; snow keeps falling on it and
	// the presents keep hopping (Dylan, Dec 2026: the plain card was flat)
	bonusStart: { style: 'blizzard' },
	// the frosted bar with a snow cap, the spin button in candy-cane stripes, and the DNL mark struck into an icy buy coin
	hud: { skin: 'snow', buyCoin: true, buyMark: 'ui/dnl-mark.png', skipAside: true },
	// the slow tease freezes the columns still to drop
	tease: { style: 'frost' },

	intro: {
		volatility: 5,
		callouts: [
			{ title: 'Golden Snow Globes', line: 'Start a bonus with them for up to 50,000x at once', featureSlot: 9, video: 'cards/intro-1.mp4' },
			{ title: 'Max Brawl', line: 'One spin of top symbols and 9 to 11 giant snowballs', featureSlot: 6, video: 'cards/intro-2.mp4' },
		],
	},

	// living symbols: each symbol's own clip (tools/make-live-symbols.py, MiniMax H3 Max, Dec 2026), played as it wins,
	// as a present or snow globe triggers and as a snowball goes off
	liveSymbols: { frame: 160, cols: 6, scale: 768 / 560, clips: {H1: {frames: 30, ms: 1800}, H2: {frames: 30, ms: 1800}, H3: {frames: 30, ms: 1800}, H4: {frames: 30, ms: 1800}, L1: {frames: 30, ms: 1800}, L2: {frames: 30, ms: 1800}, L3: {frames: 30, ms: 1800}, L4: {frames: 30, ms: 1800}, L5: {frames: 30, ms: 1800}, M: {frames: 30, ms: 1800}, S: {frames: 30, ms: 1800}, Z: {frames: 30, ms: 1800}} },

	// Engine reviewer (Dec 2026), every game from now on: a push on the board each spin, a softly blurred scene, symbols that
	// play their clips between spins, and his own small-win and anticipation clips (character/smallwin, character/anticipate)
	polish: { spinZoom: true, backgroundBlur: 0.35, livingBoard: true, smallWin: true, anticipation: true },
	idle: { H1: 'tick', H2: 'tip', H3: 'bob', H4: 'beat', S: 'rock', Z: 'rock', M: 'beat', L1: 'breathe', L2: 'breathe', L3: 'breathe', L4: 'breathe', L5: 'breathe' },
	// snow falls over the village (decor/petals.png: six snowflakes drawn by source/make_snowflakes in the art notes)
	ambient: { petals: 46 },
	// sound: an LLMdB pack (source/tools/import_llmdb.py). Dylan, 15 Dec 2026: no twang and no chimes, ever; solid
	// sounds like Goat and Captain Squawk, and as few as Goat: the shell's twelve sounds only, one per action. The
	// board's columns land on the reel thud and a snowball bomb bursts on the snowball smash (sfx.wildland).
	// the board's landing thud sits far back (Dylan, Dec 2026: much quieter)
	// and each bonus sound takes over cleanly from the one before (Dylan, Dec 2026: they overlapped)
	audio: {
		musicVolume: 0.6,
		// the bonus symbol sits back too, and each new one cuts the last so several never stack (Dylan, Dec 2026)
		volumes: { 'sfx.reelstop': 0.15, 'sfx.bonusland': 0.35 },
		cuts: { 'sfx.bonusland': ['sfx.bonusland'], 'sfx.bonustrigger': ['sfx.bonusland', 'sfx.win'], 'sfx.transition': ['sfx.bonustrigger', 'sfx.bonusland', 'sfx.win'], 'stinger.bigwin': ['sfx.win'], 'stinger.maxwin': ['sfx.win'] },
	},

	// the logo sways a little and its icy letters glint
	logoLife: { sway: true, glints: [[0.18, 0.3], [0.46, 0.2], [0.8, 0.3], [0.3, 0.72], [0.62, 0.7], [0.86, 0.66]] },

	// the count-up and win amounts are lettered in a Christmas face
	winFont: 'Mountains of Christmas',

	features: [
		{ slot: 1, mode: 'boost', name: 'Snow Day', line: 'The Snowball Fight lands about seven times as often.', rating: 2 },
		{ slot: 2, mode: 'blood', name: 'Cold Front', line: 'Every bonus that lands is Blizzard Brawl or Avalanche.', rating: 3 },
		{ slot: 3, mode: 'crown', name: 'Avalanche Watch', line: 'Every bonus that lands is Avalanche, and every spin starts with 2 or 3 double snowballs.', rating: 4 },
		{ slot: 4, mode: 'attack', name: 'Snowball Volley', line: 'One spin with 6 to 8 snowball bombs.', rating: 4 },
		{ slot: 5, mode: 'spins', name: 'Big Freeze', line: 'One spin with 9 to 11 snowballs of x100 to x500.', rating: 5 },
		{ slot: 6, mode: 'maxh', name: 'Max Brawl', line: 'One spin of top symbols with 9 to 11 giant snowballs.', rating: 5 },
		{ slot: 7, mode: 'swarm', name: 'Snowball Fight', line: '15 free spins. Every snowball adds to the snowball multiplier.', rating: 3 },
		{ slot: 8, mode: 'super', name: 'Blizzard Brawl', line: '15 free spins with the snowball multiplier starting on x35.', rating: 4 },
		{
			slot: 9,
			mode: 'mystery',
			name: 'Mystery Present',
			line: 'Always a bonus: Snowball Fight, Blizzard Brawl or Avalanche.',
			rating: 5,
			// measured from the published maths v1 (books_mystery weighted by lookUpTable_mystery_0): 42.99 / 33.00 / 24.01 %
			chances: [['Snowball Fight', 43.0], ['Blizzard Brawl', 33.0], ['Avalanche', 24.0]],
		},
	],

	strictLadder: true,

	bonus: {
		name: 'Snowball Fight',
		triggerSymbol: 'S',
		triggerCount: 4,
		tiers: { 4: 'Snowball Fight', 5: 'Blizzard Brawl', 6: 'Avalanche' },
		// Avalanche has no buy of its own, so its start card borrows Avalanche Watch's picture.
		tierSlots: { 4: 7, 5: 8, 6: 3 },
		tierLines: {
			4: '15 free spins · every snowball adds to the multiplier',
			5: '15 free spins · the snowball multiplier starts on x35',
			6: '15 free spins · the snowball multiplier starts on x60 · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 8 or more of the same symbol anywhere on the board.',
		'Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.',
		'A snowball bomb lands with a value: x2 to x100 in the main game and free spins, up to x250 in Avalanche and up to x500 in the feature spins. When the tumbles end with a win, every snowball on the board is added up and the win is multiplied by the total.',
		'4 presents start Snowball Fight, 5 start Blizzard Brawl and 6 start Avalanche, each with 15 free spins.',
		'A golden snow globe counts as a present. When a bonus starts, its golden snow globes pay at once: 1 pays 100x the bet, 2 pay 500x, 3 pay 5,000x and 4 pay 50,000x.',
		'In free spins every snowball in a winning sequence is added to the snowball multiplier, which never resets, and the sequence\'s win is multiplied by it. Blizzard Brawl starts it on x35 and Avalanche on x60.',
		'Avalanche always pays at least 1,000x the bet.',
		'3 or more presents in a free spin add 5 more free spins.',
		'Snowball Volley, Big Freeze and Max Brawl are single spins with snowballs guaranteed. They do not start free spins.',
		'Avalanche Watch\'s spins each start with 2 or 3 snowballs at double value.',
		'The most a round can pay is 50,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 50, epic: 50, mega: 100, insane: 500 },
};
