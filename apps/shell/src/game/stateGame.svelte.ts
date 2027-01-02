// Reel state. Built on the Web SDK's spinning-reel helpers (utils-slots),
// following the structure of its "lines" sample.
import _ from 'lodash';

import { createEnhanceBoard, createReelForSpinning } from 'utils-slots';

import type { GameType, RawSymbol, SymbolState } from './types';
import { stateLayoutDerived } from './stateLayout';
import {
	SYMBOL_SIZE,
	BOARD_SIZES,
	INITIAL_BOARD,
	BOARD_DIMENSIONS,
	BOARD_PLACEMENT,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	SPIN_OPTIONS_FASTEST,
	INITIAL_SYMBOL_STATE,
} from './constants';
import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
import { game } from './gameConfig';
import { audio } from '../shell/audio';

// Landing sounds for the spin in play. Set from the reveal before the reels move, so only
// symbols that end up in view make a sound, and each bonus symbol can sound a step higher
// than the one before it: the build-up towards a bonus.
const BONUS_STEPS = [0, 2, 4, 5, 7, 9]; // semitones above the first bonus symbol
const landing = { plan: [] as { scatters: number; wilds: number }[], done: [] as boolean[], step: 0, anticipation: [] as number[], teaseAt: 0 };

/** the game's tease sound (game.audio.fx.tease), looping while the last reels are held */
let hushTease: (() => void) | undefined;

export const endTease = () => {
	hushTease?.();
	hushTease = undefined;
	if (stateGame.teaseFrom === null) return;
	stateGame.teaseFrom = null;
	stateShell.zoom = false;
	if (game.character?.calm) return stateShellDerived.endTeaseClip();
	// the character's side of it: the bonus landed (its own reaction follows) or it missed and he is let down
	// (on a hit he stays leaning in and the bonus reaction takes over from it; idle only if that never comes)
	if (landing.step >= Math.max(game.bonus.triggerCount, landing.teaseAt + 1)) setTimeout(() => stateShellDerived.endTeaseClip(), 1500);
	else if (!(game.character?.handOver && stateShell.moveSpin)) stateShellDerived.react('letdown');
};

export const planLandingSounds = (revealBoard: RawSymbol[][], anticipation: number[] = []) => {
	landing.anticipation = anticipation;
	// a wild under a hammer (or bat) already held on the board is not a new wild: it got its sound when it
	// arrived, so it lands silently; only a wild that is new this spin plays the wild sound
	const held = new Set((stateGame.flyingBats ?? []).flatMap((bat) => (bat.to ? [`${bat.to.reel}:${bat.to.row}`] : [])));
	landing.plan = revealBoard.map((reel, reelIndex) => {
		const rows = _.range(1, 1 + BOARD_DIMENSIONS.y);
		return {
			scatters: rows.filter((row) => reel[row]?.scatter).length,
			wilds: rows.filter((row) => reel[row]?.wild && !held.has(`${reelIndex}:${row}`)).length,
		};
	});
	landing.done = revealBoard.map(() => false);
	landing.step = 0;
};

const onReelLand = (reelIndex: number) => {
	const plan = landing.plan[reelIndex];
	if (!plan || landing.done[reelIndex]) return;
	landing.done[reelIndex] = true;
	// The tease: the next reel spins on with the bonus one symbol away. The lit outline
	// covers the reels still to land and shrinks as each one stops.
	if ((landing.anticipation[reelIndex + 1] ?? 0) > 0) {
		if (stateGame.teaseFrom === null) {
			landing.teaseAt = landing.step + plan.scatters;
			stateShell.zoom = !stateShell.moveSpin;
			hushTease?.();
			hushTease = stateShell.skipping ? undefined : audio.fxLoop('tease');
			// he leans in for the last bonus symbol (not when a move is coming: that is his next clip)
			if (!(game.character?.handOver && stateShell.moveSpin)) stateShellDerived.react('tease');
		}
		stateGame.teaseFrom = reelIndex + 1;
	}
	if (plan.wilds) audio.play('sfx.wildland');
	// Full Service: she brings the washer up as the first one lands, so she is there with it when the reels stand, at every speed
	// (Dylan, 31 Dec 2026: "she doesn't always get the animation on time on turbo"). In a tease she waits for its end.
	if (plan.wilds && stateShell.sprayDue && stateGame.teaseFrom === null) {
		stateShell.sprayDue = false;
		stateShell.spraying = true;
		stateShellDerived.react(game.wash?.clip ?? 'win');
	}
	for (let i = 0; i < plan.scatters; i += 1) {
		const semitones = BONUS_STEPS[Math.min(landing.step, BONUS_STEPS.length - 1)];
		// a game with its own rising set (game.audio.fx.scatter: one file per bonus symbol) plays it; otherwise the
		// one bonus-land sound is pitched up a step each time
		if (!audio.fxAt('scatter', landing.step + 1)) audio.play('sfx.bonusland', 2 ** (semitones / 12));
		landing.step += 1;
		// one bonus symbol short and no tease to come: he perks up (his anticipate clip, else his tease clip)
		if (landing.step === game.bonus.triggerCount - 1 && stateGame.teaseFrom === null && (!game.character?.handOver || game.character.extras?.includes('anticipate'))) stateShellDerived.react('anticipate');
	}
	// the tease ends once its reel is down (counted after this reel's bonus symbols, so a hit is a hit)
	if ((landing.anticipation[reelIndex + 1] ?? 0) <= 0 && stateGame.teaseFrom !== null) endTease();
};

const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForSpinning<RawSymbol, SymbolState>({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		onReelStopping: () => { if (!audio.fx('reeltick')) audio.play('sfx.reelstop'); },
		onSymbolLand: () => onReelLand(reelIndex),
	});

	reel.reelState.spinOptions = () => {
		if (reel.reelState.spinType !== 'fast') return { ...SPIN_OPTIONS_DEFAULT, ...game.spin?.normal };
		return stateShell.turbo === 2 ? { ...SPIN_OPTIONS_FASTEST, ...game.spin?.super } : { ...SPIN_OPTIONS_FAST, ...game.spin?.turbo };
	};

	return reel;
});

export type Reel = (typeof board)[number];
export type ReelSymbol = Reel['reelState']['symbols'][number];

/** A walking wild in flight. `to` is null when it leaves the board. Rows count the padding row. */
export type FlyingBat = {
	id: string;
	from: { reel: number; row: number };
	to: { reel: number; row: number } | null;
	/** What it shows on arrival. */
	multiplier: number;
	/** A wild that keeps its cell (a zombie that is not moving): drawn without the hop. */
	still?: boolean;
	/** The multiplier does not change on the way (bats gain 1 as they walk; zombies do not). */
	steady?: boolean;
};

export const stateGame = $state({
	board,
	gameType: 'basegame' as GameType,
	flyingBats: [] as FlyingBat[],
	/** Goat of Valhalla: the goat's lightning bolts striking cells (rows count the padding row). */
	/** Ribbit Ronin's Golden Cut: what its multipliers come to so far, big in the middle of the board, just before the spin pays */
	cutMulti: null as null | { total: number; last: boolean },
	zapBolts: [] as { id: string; reel: number; row: number }[],
	/** Goat of Valhalla: the Thunder multiplier on this spin (all hammer charges added), or null. */
	thunderMult: null as number | null,
	/** Captain Squawk: gold coins held on the board through the free spins (rows count the padding row). */
	/** Cauldron Queen: kept potions drawn over the reels while they spin */
	/** Cauldron Queen's bonus: the multiplier each spot keeps for the next wild (rows count the padding row) */
	/** Full Service: the reels washed on this spin; the tall wild (game/washFx.ts) stands in for their cells */
	washed: [] as number[],
	spots: [] as { reel: number; row: number; multiplier: number }[],
	/** every symbol's live rig is in (game/rigs.ts) */
	rigsReady: false,
	heldPotions: [] as { id: string; reel: number; row: number; multiplier: number; who?: number }[],
	heldCoins: [] as { id: string; reel: number; row: number; prize: number; isNew: boolean; hidden?: boolean }[],
	/** Captain Squawk: coins on their way into a parrot. */
	coinFlights: [] as { id: string; from: { reel: number; row: number }; to: { reel: number; row: number }; delay: number }[],
	/** Captain Squawk: what a parrot just grabbed, shown over him (book units), or null. */
	/** Captain Squawk: counts up at each grab; every coin on show plays its glint clip as it does */
	coinShine: 0,
	/** counts up as a spin's reels come to rest with nothing won: a few symbols then play their own clips (Symbol.svelte) */
	settled: 0,
	grabPop: null as null | { id: string; reel: number; row: number; amount: number; multiplier: number },
	/** Captain Squawk: the grab level in the free spins (index into game.grab.levels) and parrots towards the next. */
	grab: null as null | { level: number; seen: number },
	/** First reel of the tease outline, while the last reels spin on for the bonus. */
	teaseFrom: null as number | null,
	/** True while a win is being shown, so the other symbols can step back. */
	showingWin: false,
	/** The amount shown in the middle of the board while a win plays, in book units. */
	winAmount: null as number | null,
});

/** Centre, scale and size of the board in main-layout units. */
const boardLayout = () => {
	const placement = BOARD_PLACEMENT[stateLayoutDerived.layoutType()];
	// a short window (Engine's Popout S and L) has a taller bar for its size: a board that fills the screen
	// (game.placement) draws in a little so the bar never covers its bottom row
	const canvas = stateLayoutDerived.canvasSizes();
	const short = Boolean(game.placement) && canvas.height < 500 && canvas.width > canvas.height * 1.05;
	const placed = { ...placement, ...(short ? { scale: placement.scale * 0.93, y: placement.y - 24 } : {}) };
	return {
		...placed,
		scale: frameFit(placed.x, placed.scale, stateLayoutDerived.mainLayout().width),
		pivot: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
		...BOARD_SIZES,
	};
};

// The whole frame picture stays on the screen. Where its corner ornaments would run off the left or right edge (a wide
// frame on a phone), the board is drawn in until they fit: a corner badge cut flat by the screen's edge reads as a mistake
// (Engine's Discord on Captain Squawk, 29 Dec 2026). A frame that already fits is not touched, and a published game keeps
// the size it passed review with (frameArt.bleed).
const FRAME_MARGIN = 6;
const frameFit = (x: number, scale: number, mainWidth: number) => {
	const art = game.frameArt;
	if (!art || art.bleed) return scale;
	const per = BOARD_SIZES.width / art.window[2];
	const left = (art.window[0] + art.window[2] / 2) * per;
	const right = (art.size[0] - art.window[0] - art.window[2] / 2) * per;
	return Math.min(scale, (x - FRAME_MARGIN) / left, (mainWidth - x - FRAME_MARGIN) / right);
};

/** The board's rectangle in CSS pixels, so the HTML layer can line up with it. */
const boardRect = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const layout = boardLayout();
	const width = layout.width * layout.scale * main.scale;
	const height = layout.height * layout.scale * main.scale;
	const centreX = canvas.width / 2 + (layout.x - main.width / 2) * main.scale;
	const centreY = canvas.height / 2 + (layout.y - main.height / 2) * main.scale;
	return {
		left: centreX - width / 2,
		top: centreY - height / 2,
		width,
		height,
		/** CSS pixels per main-layout unit. */
		unit: main.scale,
	};
};

const { enhanceBoard } = createEnhanceBoard();
const enhancedBoard = enhanceBoard({ board: stateGame.board });

export const stateGameDerived = {
	boardLayout,
	boardRect,
	enhancedBoard,
};
