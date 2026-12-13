export type FeatureKind = 'chance' | 'spin' | 'buy' | 'mystery';

export type FeatureDefinition = {
	/** Slot in the DNL feature ladder (manifest/ladder.js), 1 to 9. Fixes the kind, the cost and the card art. */
	slot: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9;
	/** Bet mode name in the maths. */
	mode: string;
	/** The feature's name in this game's theme. */
	name: string;
	/** One or two plain sentences. Shown on the confirm card. */
	line: string;
	/** Volatility, 1 to 5 bolts. */
	rating: 1 | 2 | 3 | 4 | 5;
};

export type WinTier = 'nice' | 'amazing' | 'epic' | 'mega' | 'insane' | 'max';

export type IntroCallout = { title: string; line: string; featureSlot?: number };

export type GameDefinition = {
	id: string;
	title: string;
	version: string;
	questionnaire: {
		character: string;
		setting: string;
		mathsModel: string;
		twist: string;
		maxWin: number;
	};
	palette: { primary: string; secondary: string };
	character: {
		/** the clips' canvas in pixels (the poster has the same size) */
		canvas?: [number, number];
		/** a folder of clips (idle, win, bigwin, letdown, tease .webm and poster.png) worn in the bonus scene */
		bonusOutfit?: string;
		side: 'left' | 'right';
		/**
		 * The character on LLM2D's FlipStage player (files in assets/<folder>: clips.json, packs, blockstream.json,
		 * morphs.bin, transcode.js, basis/). `frame` is the rectangle [x, y, width, height], in still pixels, that the
		 * video version's picture covers, so both stand in the same place; `stillHeight` the still's height in pixels;
		 * `cues` maps the shell's reactions (win, bonus, bigwin, letdown) to this character's cues.
		 */
		llm2d?: {
			folder: string;
			frame: [number, number, number, number];
			stillHeight: number;
			graph: { rest: string; accents?: string[]; reactions?: Record<string, { clip: string; over?: string[]; lagMs?: number }>; holds?: Record<string, unknown> };
			cues: Record<string, string>;
		};
	};
	intro: {
		/** Volatility shown on the start screen, 1 to 5. */
		volatility?: number;
		/** Two features to show off. `featureSlot` gives the callout that feature's lettering and picture. */
		callouts: [IntroCallout, IntroCallout];
	};
	/** Each symbol's own small movement at rest: tick, tip, bob, beat, flap, rock or breathe. */
	/** 'tumble': a pay-anywhere board whose symbols drop in and tumble (no spinning reels). symbolScale draws a symbol smaller or larger than its cell. */
	/** frame/reels.png drawn at any size: its pixel size and the board window inside it [x, y, width, height] */
	frameArt?: { size: [number, number]; window: [number, number, number, number] };
	board?: { kind: 'reels' | 'tumble'; symbolScale?: Record<string, number>; /** an exported LLM2D symbol set (src/l2d), ids = symbol names in lower case */ l2d?: string; l2dFit?: Record<string, [number, number, number]> };
	idle?: Record<string, 'tick' | 'tip' | 'bob' | 'beat' | 'flap' | 'rock' | 'breathe'>;
	/** Scene life: how many petals (or leaves, embers, snow) drift down, and their colour. */
	ambient?: {
		petals?: number;
		petalColor?: string;
		/** Slanted beams of light across the scene. */
		rays?: number;
		/** Warm flicker over each candle: [x, y] as fractions of the background picture. */
		candles?: { wide: [number, number][]; tall: [number, number][] };
		/** Small flocks of decor/flyer.png cross the top of the scene now and then. */
		flocks?: boolean;
	};
	/** The cuts of ui/digits.png: sheet size, and [x, y, width, height] for each character. */
	digits?: { width: number; height: number; glyphs: Record<string, [number, number, number, number]> };
	/** The tint of the reel window, which the scene shows through. */
	glass?: { color: string; alpha: number };
	features: FeatureDefinition[];
	/** False only for test games whose maths was not built to the ladder's prices. */
	strictLadder?: boolean;
	/** `tiers` names the bonus by how many trigger symbols landed, when more of them gives a better bonus. */
	bonus: { name: string; triggerSymbol: string; triggerCount: number; tiers?: Record<number, string>;
		/** For each tier: the ladder slot whose card art and title lettering its start card shows. */
		tierSlots?: Record<number, number>;
		/** For each tier: the line under the title on its start card. */
		tierLines?: Record<number, string>;
	};
	rules: string[];
	winTiers: Record<Exclude<WinTier, 'max'>, number>;
};
