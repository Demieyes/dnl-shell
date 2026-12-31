// DNL asset manifest.
//
// Every game is made by filling these slots. The slot names never change from
// game to game; only the files inside games/<game-id>/assets/ change.
// The shell, the validator (tools/validate-assets.mjs) and the placeholder
// generator (tools/make-placeholders.mjs) all read this one file.
//
// Fields
//   path      file path inside games/<game-id>/assets/
//   kind      image | video | audio
//   size      [width, height] in pixels of the full-size file (images, video)
//   required  true  = the build fails validation without it
//             false = the shell has a fallback and still runs
//   mobile    true  = a half-size copy is exported to assets/mobile/<path>
//   use       what the shell does with it
//
// Symbol slots are generated from the game's own symbol list (see symbolSlots),
// so a game with four high symbols has four high slots, not five.

import { FEATURE_SLOTS } from './ladder.js';

/** @typedef {{ id: string, path: string, kind: 'image'|'video'|'audio', size?: [number, number], required: boolean, mobile?: boolean, use: string }} Slot */

export const SYMBOL_SIZE = [512, 512];

/** Symbol ids the maths may use. H = high, L = low, W = wild, S = bonus (scatter), M = multiplier (a bomb in the scatter template), Z = super bonus (scatter template), C = coin with a value (Cauldron Queen: the Cauldron), P = collector (Captain Squawk's parrot; Gear Jammer: a wild whose load has been taken), R = the Big Rig (Gear Jammer), I = ingredient (Cauldron Queen), X = an empty cell (Cauldron Queen's Brewing shelf), M1-M5 = the character's moves (Wicker Husband, game.moves). */
export const SYMBOL_IDS = ['H1', 'H2', 'H3', 'H4', 'H5', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'R', 'S', 'Z', 'M', 'C', 'P', 'I', 'X', 'M1', 'M2', 'M3', 'M4', 'M5'];

/**
 * @param {string[]} symbolIds symbols this game's maths uses
 * @returns {Slot[]}
 */
export const symbolSlots = (symbolIds) =>
	symbolIds.flatMap((id) => [
		{
			id: `symbol.${id}`,
			path: `symbols/${id}.png`,
			kind: 'image',
			size: SYMBOL_SIZE,
			required: true,
			mobile: true,
			use: `Symbol ${id}: the whole painting, transparent background. Used on the reels and in the paytable.`,
		},
		{
			id: `symbol.${id}.mid`,
			path: `symbols/${id}.mid.png`,
			kind: 'image',
			size: SYMBOL_SIZE,
			required: false,
			mobile: true,
			use: `Symbol ${id}, optional middle layer of the same painting. Moves a little more than the base when the symbol wins.`,
		},
		{
			id: `symbol.${id}.front`,
			path: `symbols/${id}.front.png`,
			kind: 'image',
			size: SYMBOL_SIZE,
			required: false,
			mobile: true,
			use: `Symbol ${id}, optional front layer (highlights, gems). Moves the most when the symbol wins.`,
		},
	]);

/** @type {Slot[]} */
export const BACKGROUND_SLOTS = [
	{
		id: 'background.base',
		path: 'backgrounds/base.jpg',
		kind: 'image',
		size: [2560, 1440],
		required: true,
		mobile: true,
		use: 'Main game scene behind the reels (desktop and landscape).',
	},
	{
		id: 'background.bonus',
		path: 'backgrounds/bonus.jpg',
		kind: 'image',
		size: [2560, 1440],
		required: true,
		mobile: true,
		use: 'Bonus scene: the same setting at a different time or place.',
	},
	{
		id: 'background.base.portrait',
		path: 'backgrounds/base.portrait.jpg',
		kind: 'image',
		size: [1440, 2560],
		required: true,
		mobile: true,
		use: 'Main game scene for phones held upright.',
	},
	{
		id: 'background.bonus.portrait',
		path: 'backgrounds/bonus.portrait.jpg',
		kind: 'image',
		size: [1440, 2560],
		required: true,
		mobile: true,
		use: 'Bonus scene for phones held upright.',
	},
];

/** @type {Slot[]} */
export const FRAME_SLOTS = [
	{
		id: 'frame.reels',
		path: 'frame/reels.png',
		kind: 'image',
		size: [1400, 900],
		required: true,
		mobile: true,
		use: 'Ornate frame around the reels. The centre must be transparent; the reel window is the inner 1200 wide, 240 px a row (1200 x 720 for three rows, 1200 x 960 for four), inside a 100 px side and 90 px top and bottom border.',
	},
	{
		id: 'frame.backing',
		path: 'frame/backing.png',
		kind: 'image',
		size: [1200, 720],
		required: false,
		mobile: true,
		use: 'Panel behind the symbols. Without it the shell draws a dark translucent panel.',
	},
	{
		id: 'frame.plaque',
		path: 'frame/plaque.png',
		kind: 'image',
		size: [600, 300],
		required: false,
		mobile: false,
		use: "A tumbling game's multiplier sign, in the frame's own art: its label painted on, a dark window left for the number. Transparent PNG.",
	},
	{
		id: 'frame.gain',
		path: 'frame/gain.png',
		kind: 'image',
		size: [420, 140],
		required: false,
		mobile: false,
		use: 'God of Dice: the words that rise off a collected dice (+1 SPIN).',
	},
];

/** Character clips. Video with transparency: WebM (VP9 + alpha), 60 fps. */
/** @type {Slot[]} */
export const CHARACTER_SLOTS = [
	{
		id: 'character.poster',
		path: 'character/poster.png',
		kind: 'image',
		size: [900, 1400],
		required: true,
		mobile: false,
		use: 'Still of the character. Shown while clips load and wherever video cannot play.',
	},
	{
		id: 'character.idle',
		path: 'character/idle.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Looping idle clip beside the reels.',
	},
	{
		id: 'character.win',
		path: 'character/win.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Reaction to a win banner (Nice and above). Plays once, then back to idle.',
	},
	{
		id: 'character.bonus',
		path: 'character/bonus.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Reaction when a bonus triggers. Falls back to the win clip.',
	},
	{
		id: 'character.bigwin',
		path: 'character/bigwin.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Reaction to Epic and above. Falls back to the win clip.',
	},
	{
		id: 'character.tease',
		path: 'character/tease.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Waiting for the last bonus symbol: plays (and loops) while a reel spins on slowly with the bonus one symbol away. Starts and ends on the idle start frame. Without it he stays on idle.',
	},
	{
		id: 'character.letdown',
		path: 'character/letdown.webm',
		kind: 'video',
		size: [900, 1400],
		required: false,
		use: 'Disappointed reaction (hand to the bridge of the nose, shakes head): after five dead spins in a row in the main game, when a slow-spin tease misses the bonus, and when a bonus pays under 30x the bet. Nothing plays without it.',
	},
];

/** Pre-rendered lettering. One image per title, in the house lettering. */
/** @type {Slot[]} */
export const TITLE_SLOTS = [
	{
		id: 'title.logo',
		path: 'titles/logo.png',
		kind: 'image',
		size: [1200, 600],
		required: true,
		mobile: true,
		use: 'Game logo. Intro card and the top corner of the main game.',
	},
	{
		id: 'title.studio',
		path: 'titles/studio.png',
		kind: 'image',
		size: [600, 300],
		required: true,
		mobile: true,
		use: 'Studio logo. Loading screen and intro card. The same in every game of a studio (studios/<id>).',
	},
	{
		id: 'title.intro',
		path: 'titles/studio-intro.mp4',
		kind: 'video',
		size: [1920, 1080],
		required: false,
		use: 'The animated studio intro that plays while the game loads. Silent. The same in every game of a studio (studios/<id>). Without it the still logo shows.',
	},
	...FEATURE_SLOTS.map((n) => ({
		id: `title.feature.${n}`,
		path: `titles/feature-${n}.png`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([1000, 300]),
		required: false,
		mobile: true,
		use: `Lettered name of feature ${n} for its title card. Without it the shell sets the name in the display font.`,
	})),
	...[3, 4, 5, 6, 7].map((n) => ({
		id: `title.tier.${n}`,
		path: `titles/tier-${n}.png`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([1000, 460]),
		required: false,
		mobile: true,
		use: `Lettered name of the bonus won with ${n} trigger symbols, for its start card, when that bonus has no feature of its own to borrow lettering from.`,
	})),
	{
		id: 'title.totalwin',
		path: 'titles/total-win.png',
		kind: 'image',
		size: [1000, 300],
		required: false,
		mobile: true,
		use: 'Lettering for the bonus summary card. Without it the shell sets "Total win" in the display font.',
	},
];

/** Feature menu card art and intro callout art. */
/** @type {Slot[]} */
export const CARD_SLOTS = [
	...FEATURE_SLOTS.map((n) => ({
		id: `card.feature.${n}`,
		path: `cards/feature-${n}.jpg`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([640, 400]),
		required: true,
		mobile: true,
		use: `Art for ladder slot ${n} (manifest/ladder.js): its bonus menu card and confirm card. Required for every slot the game fills.`,
	})),
	...FEATURE_SLOTS.map((n) => ({
		id: `title.deck.${n}`,
		path: `titles/deck-${n}.png`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([800, 320]),
		required: false,
		mobile: true,
		use: `The name on the card menu's big picture of slot ${n}: one or two chunky lines (tools/make-deck.py). Without it title.feature.${n}.`,
	})),
	...FEATURE_SLOTS.map((n) => ({
		id: `card.deck.${n}`,
		path: `cards/deck-${n}.jpg`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([720, 760]),
		required: false,
		mobile: true,
		use: `The big picture of ladder slot ${n} in the card menu (game.hud.deck): one hero, nothing important in the bottom quarter (the lettering goes there). Without it the small card's art is used.`,
	})),
	...[1, 2].map((n) => ({
		id: `card.callout.${n}`,
		path: `cards/callout-${n}.jpg`,
		kind: /** @type {'image'} */ ('image'),
		size: /** @type {[number, number]} */ ([640, 400]),
		required: true,
		mobile: true,
		use: `Art for intro card callout ${n}.`,
	})),
];

/** Control bar art. Same files in every game. */
/** @type {Slot[]} */
export const UI_SLOTS = [
	{
		id: 'ui.mark',
		path: 'ui/dnl-mark.png',
		kind: 'image',
		size: [320, 320],
		required: true,
		mobile: false,
		use: 'DNL mark, white on transparent. Drawn on the bonus menu button in the control bar.',
	},
];

/**
 * Decorations: painted pieces that give a game's scene depth. All optional; a game without
 * them simply has a plainer scene.
 */
/** @type {Slot[]} */
export const DECOR_SLOTS = [
	{
		id: 'decor.garland',
		path: 'decor/garland.png',
		kind: 'image',
		size: [900, 360],
		required: false,
		mobile: true,
		use: 'Hangs over the top of the reel frame on wide screens and sways. Transparent PNG.',
	},
	{
		id: 'decor.bush',
		path: 'decor/bush.png',
		kind: 'image',
		size: [512, 440],
		required: false,
		mobile: true,
		use: 'Foreground piece for the bottom-left corner, rooted at the ground; mirrored for the right. Transparent PNG.',
	},
	{
		id: 'decor.petals',
		path: 'decor/petals.png',
		kind: 'image',
		size: [768, 512],
		required: false,
		mobile: true,
		use: 'Six painted petals (or leaves, embers, snowflakes) that fall through the scene: three across and two down, 256 px each, each centred in its cell. Transparent PNG. Without it the shell draws a shaded petal in the game colour.',
	},
	{
		id: 'decor.flyer',
		path: 'decor/flyer.png',
		kind: 'image',
		size: [512, 512],
		required: false,
		mobile: false,
		use: 'Four flap frames (2 by 2, 256 px each) of the creature that sweeps across in the scene wipe and crosses the sky in small flocks. Transparent PNG.',
	},
	{
		id: 'decor.cardframe',
		path: 'decor/card-frame.png',
		kind: 'image',
		size: [600, 906],
		required: false,
		mobile: true,
		use: 'Upright frame behind each feature callout on the start screen. Transparent PNG.',
	},
	{
		id: 'ui.digits',
		path: 'ui/digits.png',
		kind: 'image',
		size: [1088, 111],
		required: false,
		mobile: false,
		use: 'Painted number sheet for win amounts: 0-9 . , x and currency signs in one row. The cut for each glyph is listed in game.js under digits.',
	},
];

/** Win banners. Six tiers. A game that skips a tier sets its threshold equal to the next one in game.js. */
export const WIN_TIERS = ['nice', 'amazing', 'epic', 'mega', 'insane', 'max'];

/** @type {Slot[]} */
export const BANNER_SLOTS = WIN_TIERS.map((tier) => ({
	id: `banner.${tier}`,
	path: `banners/${tier}.png`,
	kind: 'image',
	size: [1400, 500],
	required: ['nice', 'epic', 'mega', 'max'].includes(tier),
	mobile: true,
	use: `Lettered "${tier}" win banner.`,
}));

/** Twelve sounds. A win amount counts up to quick rising taps of sfx.win, with no sound at its end. Pressing spin and the bonus tease are silent, as in Vampire Bride: the reel stops and the rising bonus-symbol notes carry them. MP3, 44.1 kHz. Music loops must loop cleanly. */
/** @type {Slot[]} */
export const AUDIO_SLOTS = [
	['music.base', 'audio/music-base.mp3', 'Main game music loop. Instrumental.'],
	['music.bonus', 'audio/music-bonus.mp3', 'Bonus music loop. Instrumental.'],
	['stinger.bigwin', 'audio/stinger-bigwin.mp3', 'Plays under Nice to Mega win banners.'],
	['stinger.maxwin', 'audio/stinger-maxwin.mp3', 'Plays under Insane and Max win banners.'],
	['sfx.reelstop', 'audio/sfx-reelstop.mp3', 'A reel lands. A soft thud.'],
	['sfx.win', 'audio/sfx-win.mp3', 'Symbols connect. A soft thud with a mellow note.'],
	['sfx.bonusland', 'audio/sfx-bonusland.mp3', 'A bonus symbol lands.'],
	['sfx.wildland', 'audio/sfx-wildland.mp3', 'A wild lands.'],
	['sfx.bonustrigger', 'audio/sfx-bonustrigger.mp3', 'Bonus triggered.'],
	['sfx.transition', 'audio/sfx-transition.mp3', 'Scene change into and out of the bonus.'],
	['sfx.click', 'audio/sfx-click.mp3', 'Any button.'],
	['sfx.confirm', 'audio/sfx-confirm.mp3', 'Confirm on a feature card.'],
].map(([id, path, use]) => ({
	id,
	path,
	kind: /** @type {'audio'} */ ('audio'),
	required: false,
	use,
}));

/**
 * The whole manifest for one game.
 * @param {{ symbolIds: string[], featureSlots: number[], rows?: number }} game featureSlots: the ladder slots the game fills; rows: symbols a reel shows
 * @returns {Slot[]}
 */
export const buildManifest = ({ symbolIds, featureSlots, rows = 3 }) => {
	const unknown = symbolIds.filter((id) => !SYMBOL_IDS.includes(id));
	if (unknown.length) throw new Error(`Symbols without a manifest slot: ${unknown.join(', ')}`);

	const featureInUse = (/** @type {Slot} */ slot) => {
		const match = slot.id.match(/feature\.(\d)$/);
		return !match || featureSlots.includes(Number(match[1]));
	};

	return [
		...symbolSlots(symbolIds),
		...BACKGROUND_SLOTS,
		// the frame keeps its border and grows with the rows: 240 px a row inside a 90 px top and bottom border
		...FRAME_SLOTS.map((slot) => ({
			...slot,
			size: /** @type {[number, number]} */ (slot.id === 'frame.reels' ? [1400, 240 * rows + 180] : slot.id === 'frame.plaque' ? slot.size : [1200, 240 * rows]),
		})),
		...CHARACTER_SLOTS,
		...TITLE_SLOTS.filter(featureInUse),
		...CARD_SLOTS.filter(featureInUse),
		...UI_SLOTS,
		...DECOR_SLOTS,
		...BANNER_SLOTS,
		...AUDIO_SLOTS,
	];
};

/** Audio is the only group where every slot is optional in code but required to ship. */
export const SHIP_REQUIRED_PREFIXES = ['music.', 'stinger.', 'sfx.'];
