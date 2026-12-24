// State of the DNL shell screens. The Pixi board never reads this; the HTML
// layer and the book event handlers do.
import { stateBet, stateBetDerived, stateConfig, stateUrlDerived } from 'state-shared';

import { game, getMode, maxWin, BASE_MODE, type Mode } from '../game/gameConfig';
import type { WinTier } from '../game/gameTypes';
import { audio } from './audio';

export type Overlay =
	| { type: 'title'; name: string; spins: number; retrigger: boolean; featureSlot?: number; line?: string; symbols?: number; lettering?: string; /** what the count counts: 'Brewing spins' (default 'free spins') */ spinsLabel?: string }
	| { type: 'banner'; tier: WinTier; amount: number; quick?: boolean; /** what one spin cost, in bets: the tiers count from it */ per?: number }
	| { type: 'summary'; amount: number };

export type TurboLevel = 0 | 1 | 2;

export type CharacterClip = 'idle' | 'win' | 'smallwin' | 'anticipate' | 'bonus' | 'bigwin' | 'letdown' | 'tease' | 'throw' | MoveClip;
export const moveClock: { /** true once the clip for this move can play through (undefined: no such video) */ ready?: (id: string) => boolean | undefined; /** ms into the move clip he is playing, or undefined where pictures stand in for video */ now?: () => number | undefined; /** which move that clock belongs to: the last one's clip may still be fading out */ id?: string } = {};
/** his own clip for a named move (game.moves with `windMs`) */
export type MoveClip = 'M1' | 'M2' | 'M3' | 'M4' | 'M5';

/** Which reaction wins when one is asked for while another is still playing: a bigger moment takes over
 *  (a big win cuts in on a win), a smaller one waits its turn and is dropped (a win never cuts a bonus short). */
const CLIP_RANK: Record<CharacterClip, number> = { idle: 0, letdown: 1, smallwin: 2, anticipate: 2, win: 2, throw: 2, tease: 3, bonus: 4, bigwin: 4, M1: 5, M2: 5, M3: 5, M4: 5, M5: 5 };

export const stateShell = $state({
	screen: 'loading' as 'loading' | 'intro' | 'game',
	/** A replay link's round, kept as fetched so the Replay button can play it again. */
	replayBet: null as unknown,
	/** Counts the spins pressed: scene life that reacts to a spin starting watches it. */
	spins: 0,
	/** counts each spin's symbols arriving (game.polish.spinZoom pushes the board in on each one) */
	spinPulse: 0,
	/** Which panel is open over the game. */
	panel: null as null | 'features' | 'rules',
	/** Feature picked in the menu and waiting on its confirm card. */
	pendingMode: null as string | null,
	/** Bet mode the next spin will play. Stays set after a buy so it can be repeated. */
	armedMode: BASE_MODE,
	overlay: null as Overlay | null,
	turbo: 0 as TurboLevel,
	muted: false,
	/** Master volume, 0 to 100. */
	volume: 100,
	scene: 'base' as 'base' | 'bonus',
	freeSpins: null as null | { current: number; total: number; label?: string },
	/** Win of the current spin, in book units, for the win field. */
	spinWin: 0,
	/** True while the board may be slam-stopped. */
	canStop: false,
	characterClip: 'idle' as CharacterClip,
	/** how many bonus symbols started the bonus being played: it picks the bonus's look (game.bonus.looks) */
	bonusTier: null as number | null,
	/** the move the character is playing (game.moves): 'name' the card is up, 'wind' the camera is on him, 'hit' it strikes */
	/** Cauldron Queen's bonus: how strong her next spell is, 1 to 5 */
	power: null as null | { now: number; was: number; key: number },
	/** a move's effect with no spin behind it: he burps as the game opens (game.entrance 'move') */
	flourish: null as null | { id: string; key: number },
	move: null as null | { id: string; key: number; /** how strong it is, where moves grow (Cauldron Queen) */ power?: number; phase: 'name' | 'wind' | 'hit'; from: { reel: number; row: number }; cells: { reel: number; row: number }[] },
	/** snowballs (or whatever he throws) in flight from his hand to a spot on the screen, screen pixels */
	throws: [] as { id: number; x0: number; y0: number; x1: number; y1: number; ms: number }[],
	/** Main-game spins in a row that paid nothing. */
	deadSpins: 0,
	/** The player pressed Skip: the rest of the bonus is settled without being played out. */
	skipping: false,
	// camera pushes in on the reels while a bonus trigger plays
	zoom: false,
	/** this spin has one of the character's moves: the camera stays still for it */
	moveSpin: false,
	/** a spin with a move or a one-spin feature: its win plays at full length even on turbo (Dylan, Dec 2026) */
	special: false,
	/** the storm entrance after the title screen is playing (game.entrance) */
	entering: false,
	/** the title screen is leaving behind the sailing ship (game.titleScreen.exit) */
	sailing: false,
	// the player pressed spin during a round: stop the reels and cut the waits short
	hurry: false,
	// counts up each time the scene wipe plays; 0 while none is on screen
	wipe: 0,
	/** What the round in play pays in the end, in book units: lets Skip warn when a big win is still to come. */
	roundWin: 0,
});

/** the character's throw clip, kept loaded and played on the spot (Character.svelte): resolves the moment the ball
 *  leaves his hand in the clip (`releaseMs` in), so the thrown ball takes over from the clip's own on the same frame */
export const characterThrow: { run?: (releaseMs: number) => Promise<void> } = {};

/** what runs when a thrown snowball lands, by throw id: the throw's own animation calls it as it ends (Throws.svelte) */
export const throwHits = new Map<number, () => void>();

let resolveOverlay: (() => void) | undefined;

/** Shows a card or banner and waits until the player moves on. */
const present = (overlay: Overlay) =>
	new Promise<void>((resolve) => {
		stateShell.overlay = overlay;
		resolveOverlay = resolve;
	});

const dismissOverlay = () => {
	stateShell.overlay = null;
	const resolve = resolveOverlay;
	resolveOverlay = undefined;
	resolve?.();
};

// the operator's settings, with social mode also on when the launch link says social=true
const jurisdiction = () => {
	const config = (stateConfig.jurisdiction || {}) as Record<string, boolean | number>;
	return stateUrlDerived.social() && !config.socialCasino ? { ...config, socialCasino: true } : config;
};

const armedMode = (): Mode => getMode(stateShell.armedMode);
const spinCost = () => stateBet.betAmount * armedMode().cost;
const canAfford = () => spinCost() > 0 && spinCost() <= stateBet.balanceAmount;

const arm = (modeKey: string) => {
	stateShell.armedMode = modeKey;
	stateBet.activeBetModeKey = modeKey.toUpperCase();
};

const maxTurbo = (): TurboLevel => {
	if (jurisdiction().disabledTurbo) return 0;
	if (jurisdiction().disabledSuperTurbo) return 1;
	return 2;
};

const setTurbo = (level: TurboLevel) => {
	stateShell.turbo = Math.min(level, maxTurbo()) as TurboLevel;
	stateBetDerived.updateIsTurbo(stateShell.turbo > 0, { persistent: true });
};

const cycleTurbo = () => setTurbo(((stateShell.turbo + 1) % (maxTurbo() + 1)) as TurboLevel);

/** Card and banner timings shorten with turbo, never to zero. */
const pace = () => (stateShell.hurry ? 0.12 : [1, 0.6, 0.35][stateShell.turbo]);

const tierForMultiple = (multiple: number): WinTier | null => {
	if (multiple >= maxWin) return 'max';
	const tiers = game.winTiers;
	if (multiple >= tiers.insane) return 'insane';
	if (multiple >= tiers.mega) return 'mega';
	if (multiple >= tiers.epic) return 'epic';
	if (multiple >= tiers.amazing) return 'amazing';
	if (multiple >= tiers.nice) return 'nice';
	return null;
};

/** How long the wipe takes; the scene changes under it at the half-way point. */
export const WIPE_MS = 1900;
let wipes = 0;
const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));
const wipe = async (mid: () => void) => {
	wipes += 1;
	stateShell.wipe = wipes;
	// the sound starts with the first creature on screen, not at the scene change half-way
	// out of a bonus a game can have its own falling version of the sound
	if (!(stateShell.scene === 'bonus' && audio.fx('transitionOut'))) audio.play('sfx.transition');
	await wait(WIPE_MS / 2);
	mid();
	await wait(WIPE_MS / 2);
	stateShell.wipe = 0;
};

const setScene = (scene: 'base' | 'bonus') => {
	if (stateShell.scene === scene) return;
	stateShell.scene = scene;
	audio.music(scene === 'bonus' ? 'music.bonus' : 'music.base');
};

/** game.character.handOver: the reaction that follows the clip playing now */
let waiting: { clip: CharacterClip; at: number } | undefined;
/** His clip has played to its end: on to the one that waited, unless its moment has long passed, else back to idle. */
const clipEnded = () => {
	const next = waiting;
	waiting = undefined;
	stateShell.characterClip = next && performance.now() - next.at < 1900 ? next.clip : 'idle';
};
/** Lets the clip he is playing finish, for at most `ms`, before a move starts. */
const clipFree = async (ms: number) => {
	waiting = undefined;
	const until = performance.now() + ms;
	while (!['idle', 'tease'].includes(stateShell.characterClip) && performance.now() < until && !stateShell.hurry && !stateShell.skipping) await wait(16);
};

/** Plays a character reaction once; the Character component returns to idle. A reaction never cuts in on a
 *  bigger one still playing; the tease gives way to whatever the spin turns out to be (bonus, win or let-down). */
const react = (clip: Exclude<CharacterClip, 'idle'>) => {
	const now = stateShell.characterClip;
	if (game.character?.handOver) {
		// his clips all start and end in the same pose: one is played to its end and the next then follows on, so he never
		// jumps out of a movement half-way (Dylan, Dec 2026). Only a move cuts in, as the board waits for it.
		if (now === clip) return;
		if (now === 'idle' || now === 'tease' || game.moves?.[clip]) {
			waiting = undefined;
			stateShell.characterClip = clip;
		} else if (clip !== 'tease' && (!waiting || CLIP_RANK[clip] >= CLIP_RANK[waiting.clip])) waiting = { clip, at: performance.now() };
		return;
	}
	if (now !== 'tease' && CLIP_RANK[clip] < CLIP_RANK[now]) return;
	stateShell.characterClip = clip;
};

/** The tease is over and nothing took its place: back to idle. */
const endTeaseClip = () => {
	if (stateShell.characterClip === 'tease') stateShell.characterClip = 'idle';
};

export const stateShellDerived = {
	present,
	dismissOverlay,
	jurisdiction,
	armedMode,
	spinCost,
	canAfford,
	arm,
	maxTurbo,
	setTurbo,
	cycleTurbo,
	pace,
	tierForMultiple,
	setScene,
	wipe,
	react,
	clipEnded,
	clipFree,
	endTeaseClip,
};
