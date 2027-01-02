// Seven Dead Husbands on the DNL shell: a 1920s widow, and seven husbands whose portraits are the wilds (BRIEF.md).
// Look: Vampire Bride and Voodoo Doll's (large bare symbols, plain frame, calm dark board, one striking lead, the black bar).
// Everything that moves on the board, and she herself, is a live LLM2D rig. Numbers below are measured from its own maths
// (maths/seven-dead-husbands, math/mode_stats.json).

/** @type {import('../../apps/shell/src/game/gameTypes').GameDefinition} */
export default {
	id: 'seven-dead-husbands',
	title: 'Seven Dead Husbands',
	version: '0.1.0',

	questionnaire: {
		character: 'A glamorous widow of about thirty-five in the 1920s: black lace gown, long gloves, veiled hat, a green martini in her hand',
		setting: 'Her emerald and gold art deco parlour at night; the free spins are in her family graveyard by moonlight',
		mathsModel: '6x4, 4,096 ways, left to right',
		twist: 'She raises her glass and a symbol dies: it turns into one of her seven husbands, a wild with a multiplier. In the free spins every husband stays, and when all seven are seated every multiplier doubles',
		maxWin: 25000,
	},

	palette: { primary: '#0f6b4a', secondary: '#f0b43c' },

	// her gold and wood frame (source/tools/make_assets.py measures its window)
	frameArt: { size: [1464, 1014], window: [99, 102, 1265, 811] },
	frameDye: false,
	placement: {
		desktop: { x: 872, y: 400, scale: 0.95 },
		landscape: { x: 872, y: 400, scale: 0.95 },
		tablet: { x: 600, y: 520, scale: 1.14 },
		portrait: { x: 450, y: 640, scale: 0.94 },
	},

	// She stands on the left and looks at the board. One live rig (source/rig): these are its clips.
	character: {
		side: 'left', handOver: true, film: true, scale: 0.84, inset: 0.06, canvas: [900, 1600], portrait: true, portraitScale: 1.5, portraitRise: 0.02, tap: true, extras: ['idle2', 'idle3', 'smallwin'],
		clipLengths: { idle: 7000, smallwin: 2400, win: 2400, bigwin: 3600, bonus: 3600, letdown: 2800, M1: 2300, idle2: 3400, idle3: 3000 },
		rig: {
			file: 'widow',
			clips: { idle: 'idle', win: 'win_small', smallwin: 'win_small', bigwin: 'win_big', bonus: 'win_big', max: 'win_big', letdown: 'letdown', M1: 'pour', idle2: 'idle2', idle3: 'idle3' },
			// what of her picture is shown, in the rig's units (her feet at 0): the glass arm and the free arm at their widest stay inside
			frame: [-500, -1530, 1010, 1560],
		},
	},
	// her toast: the glass tips at 833 ms, and that is when symbols die
	moves: { M1: { name: 'To My Husband', color: '#a8f01e', effect: 'toast', windMs: 833 } },

	rigs: { symbols: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'S', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7'], scale: 1.02 },
	liveAtRest: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'S', 'W'],
	liveRest: [5000, 15000],
	noGlow: true,

	intro: {
		volatility: 4,
		callouts: [
			{ title: 'The Funeral', line: 'Free spins where every husband stays', featureSlot: 7, video: 'cards/intro-1.mp4' },
			{ title: 'All Seven Double', line: 'Seat all seven husbands and every multiplier doubles', featureSlot: 8, video: 'cards/intro-2.mp4' },
		],
	},

	polish: { smallWin: true, stillCamera: true },
	glass: { color: '#07140f', alpha: 0.9 },
	symbolScale: 1,
	labelFont: 'Limelight',
	winFont: 'Limelight',
	logoWide: 250,
	hud: { accent: '#f0b43c', buyCoin: true, buyFace: 'ui/dnl-emblem.webp', skipAside: true, skipGutter: true, skipSign: 'ui/skip.webp', deck: { title: ['How shall', 'we play?'], tones: ['#0b2019', '#14402f', '#8a1430', '#f0b43c'] } },
	// the painted win numbers (source/tools/make_lettering.py)
	digits: { width: 1409, height: 200, glyphs: { 0: [4, 13, 108, 163], 1: [116, 13, 64, 163], 2: [184, 13, 98, 163], 3: [286, 11, 96, 165], 4: [386, 14, 103, 162], 5: [493, 12, 98, 164], 6: [595, 11, 101, 165], 7: [700, 13, 92, 163], 8: [796, 11, 100, 165], 9: [900, 11, 100, 165], '.': [1004, 128, 44, 48], ',': [1052, 127, 45, 69], x: [1101, 53, 104, 123], '+': [1209, 52, 92, 111], '$': [1305, 4, 100, 188] } },
	titleScreen: { logoWide: 50, films: true, filmsColumn: true, caps: 'symbol:S', signs: { max: 'ui/sign-max.webp', films: ['ui/tag-1.webp', 'ui/tag-2.webp'], drop: 7 } },
	// two velvet curtains, out of the title, into the free spins and back
	wipe: { curtains: 'decor/curtains.webp', flyers: false },
	familySign: 'ui/tag-2.webp',
	winToss: ['L2', 'H1', 'L1', 'S'],
	cardScene: { glow: '#f0b43c', bright: true, sharp: true, left: true, clips: { start: 'bigwin', end: 'win' } },
	// the background lives quietly (source/scene-life.json): flames, lanterns, ivy, the clouds round the moon. No light halos
	sceneLife: { wide: { glow: true, drift: true }, tall: { glow: true, drift: true }, bonusWide: { glow: true, drift: true }, bonusTall: { glow: true, drift: true } },
	ambient: {},
	// a spin that pays nothing is over in about 1.3 s, 0.6 on turbo and 0.4 on super turbo (tools/check-timing.mjs)
	spin: { normal: { reelPaddingMultiplierNormal: 0.28, reelSpinDelay: 52, reelPreSpinSpeed: 3.4, reelSpinSpeed: 4.5 }, turbo: { reelPreSpinSpeed: 3.4, reelSpinSpeed: 3.4 }, super: { reelPreSpinSpeed: 2.8, reelSpinSpeed: 2.8 } },

	// one small band plays the songs and every win (source/music, source/tools/make_sounds.py); one win or bonus sound at a time, over a lowered song
	audio: {
		fx: { reeltick: ['audio/reel-1', 'audio/reel-2', 'audio/reel-3'], multtick: 'audio/watch', M1: 'audio/toast', family: 'audio/family', bonusEnd: 'audio/bonus-end', winlow: 'audio/winlow', winover: 'audio/winover', countup: 'audio/countup', countupEnd: 'audio/countup-end',
			'tier-nice': 'audio/tier-1', 'tier-amazing': 'audio/tier-2', 'tier-epic': 'audio/tier-3', 'tier-mega': 'audio/stinger-bigwin', 'tier-insane': 'audio/tier-5', 'tier-max': 'audio/stinger-maxwin' },
		lane: ['sfx.win', 'winlow', 'winover', 'sfx.bonusland', 'sfx.bonustrigger', 'sfx.transition', 'family', 'bonusEnd', 'tier-nice', 'tier-amazing', 'tier-epic', 'tier-mega', 'tier-insane', 'tier-max'],
		duck: { M1: 0.55, 'sfx.bonusland': 0.6, 'sfx.bonustrigger': 0.15, 'sfx.transition': 0.3, family: 0.15, bonusEnd: 0.1, 'sfx.win': 0.6, winover: 0.5, 'tier-nice': 0.1, 'tier-amazing': 0.1, 'tier-epic': 0.08, 'tier-mega': 0.08, 'tier-insane': 0.08, 'tier-max': 0.08 },
		limiter: true, oneWin: true,
		levels: { base: ['audio/music-base'], bonus: ['audio/music-bonus'] },
		musicVolume: 0.5,
	},

	// six options chosen for this game, at its own prices
	strictLadder: false,
	features: [
		{ slot: 1, mode: 'boost', name: 'Extra Coffins', tag: 'More bonuses', line: 'The Funeral starts about four times as often.', rating: 2 },
		{ slot: 4, mode: 'attack', name: 'One for the Road', tag: '2 or 3 husbands', line: 'One spin. She makes 2 or 3 husbands, side by side from reel 2.', rating: 3 },
		{ slot: 7, mode: 'swarm', name: 'The Funeral', tag: '10 free spins', line: '10 free spins with 1 husband seated. Every husband stays.', rating: 3 },
		{ slot: 9, mode: 'mystery', name: 'The Will', tag: 'Mystery bonus', line: 'Always a bonus: The Funeral, The Wake or Family Plot.', rating: 4, chances: [['The Funeral', 79.2], ['The Wake', 20.0], ['Family Plot', 0.8]] },
		{ slot: 8, mode: 'super', name: 'The Wake', tag: 'Super bonus', line: '10 free spins with 3 husbands seated. Every husband stays.', rating: 5 },
		{ slot: 5, mode: 'spins', name: 'Last Call', tag: '5 husbands', line: 'One spin with 5 husbands, one on every reel from 2 to 6. Each is at least x5.', rating: 5 },
	],

	bonus: {
		name: 'The Funeral',
		triggerSymbol: 'S',
		triggerCount: 3,
		tiers: { 3: 'The Funeral', 4: 'The Wake', 5: 'Family Plot' },
		tierSlots: { 3: 7, 4: 8, 5: 8 },
		tierLines: {
			3: '10 free spins · 1 husband seated · every husband stays',
			4: '10 free spins · 3 husbands seated · every husband stays',
			5: '12 free spins · 5 husbands seated · pays at least 1,000x',
		},
	},

	rules: [
		'Wins pay for 3, 4, 5 or 6 of the same symbol on reels next to each other, starting from the first reel, in any row: 4,096 ways.',
		'The seven husbands are wild. A husband substitutes for every symbol except the coffin, lands on reels 2 to 6 and carries a multiplier of x2, x3, x5, x10, x25, x50 or x100.',
		'When a win runs through husbands, their multipliers are added together and the win is multiplied by the total.',
		'To My Husband: on any main game spin the widow can raise her glass and turn 1, 2 or 3 symbols into husbands.',
		'Each of the seven husbands can be on the board once at a time.',
		'3 coffins start The Funeral with 10 free spins and 1 husband seated, 4 start The Wake with 10 and 3 husbands, and 5 or more start Family Plot with 12 and 5 husbands. Coffins do not land in the free spins.',
		'In the free spins every husband stays where he is until the last spin. New husbands can arrive on any spin.',
		'Once all seven husbands are on the board, every multiplier is doubled. This happens once in each bonus.',
		'One for the Road is one spin with 2 or 3 husbands. Last Call is one spin with 5 husbands, each x5, x10, x25, x50 or x100.',
		'The Will always starts a bonus: The Funeral (79.2%), The Wake (20.0%) or Family Plot (0.8%).',
		'Family Plot always pays at least 1,000x the bet.',
		'The most a round can pay is 25,000x the bet. The round ends if that is reached.',
	],

	winTiers: { nice: 10, amazing: 25, epic: 50, mega: 100, insane: 250 },
};
