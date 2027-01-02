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

export type CharacterClip = 'idle' | 'win' | 'smallwin' | 'anticipate' | 'bonus' | 'bigwin' | 'letdown' | 'tease' | 'throw' | ExtraClip | MoveClip;
/** Clips only some games have (game.character.extras): his own grab, his max-win dance, and what he does to pass the time. */
export type ExtraClip = 'spray' | 'slash' | 'grab' | 'max' | 'idle2' | 'idle3' | 'idle4' | 'idle5' | 'idle6' | 'honk' | 'boom' | 'dance' | 'idle7' | 'sayhi' | 'sayone' | 'sayshucks' | 'saybonus' | 'saybig' | 'saymore' | 'saymax';
export const moveClock: { /** true once the clip for this move can play through (undefined: no such video) */ ready?: (id: string) => boolean | undefined; /** ms into the move clip he is playing, or undefined where pictures stand in for video */ now?: () => number | undefined; /** which move that clock belongs to: the last one's clip may still be fading out */ id?: string } = {};
/** Full Service: seconds into her spraying clip, for the water that comes out of it (Character.svelte) */
export const sprayClock: { now?: () => number } = {};
/** the character on one canvas (CharacterFilm.svelte): `away` is how many ms she still is from her standing pose, 0 when anything may begin */
export const characterFilm: { on?: boolean; /** the film on now (for the studio's checks) */ name?: () => string; away?: () => number; /** where her glass is, in the window's pixels */ glass?: () => { x: number; y: number } } = {};
/** his own clip for a named move (game.moves with `windMs`) */
export type MoveClip = 'M1' | 'M2' | 'M3' | 'M4' | 'M5';

/** Which reaction wins when one is asked for while another is still playing: a bigger moment takes over
 *  (a big win cuts in on a win), a smaller one waits its turn and is dropped (a win never cuts a bonus short). */
const CLIP_RANK: Record<CharacterClip, number> = { idle: 0, idle2: 0, idle3: 0, idle4: 0, idle5: 0, idle6: 0, idle7: 0, sayhi: 1, sayone: 3, sayshucks: 1, saymore: 2, saybonus: 4, saybig: 4, saymax: 6, boom: 3, dance: 3, grab: 3, honk: 3, spray: 5, slash: 5, max: 6, letdown: 1, smallwin: 2, anticipate: 2, win: 2, throw: 2, tease: 3, bonus: 4, bigwin: 4, M1: 5, M2: 5, M3: 5, M4: 5, M5: 5 };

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
	/** The "skip the bonus?" question is up. */
	askSkip: false,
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
	/** ms the next clip takes to fade in, by how far apart the two poses are (handOver) */
	clipFade: 130,
	/** counts the swaps between two poses that do not match: each gets a squash and bounce */
	clipSquash: 0,
	/** the time (performance.now) by which the clip playing should have ended; 0: at its own speed */
	clipRush: 0,
	/** game.character.calm: something is about to happen, so the resting clip goes on to its standing pose a little faster */
	idleRush: false,
	/** the next spin of this round has a move in it */
	moveNext: false,
	/** how many bonus symbols started the bonus being played: it picks the bonus's look (game.bonus.looks) */
	bonusTier: null as number | null,
	/** the move the character is playing (game.moves): 'name' the card is up, 'wind' the camera is on him, 'hit' it strikes */
	/** Cauldron Queen's bonus: how strong her next spell is, 1 to 5 */
	power: null as null | { now: number; was: number; key: number },
	/** Ribbit Ronin: there are cuts still to make, so he holds his strike */
	slashing: false,
	/** Ribbit Ronin's free spins: the multiplier golden cuts add to, which stays until they end (shell/CutMeter.svelte). `add`: what is flying in; `beat` counts the wins it multiplied */
	cutMeter: null as null | { value: number; add: number; key: number; beat: number },
	/** Full Service: a washer is coming down on this spin and she will spray it (not on a spin that starts a bonus) */
	sprayDue: false,
	/** Full Service: there is water on: her spraying clip goes round its middle until it is off, then she steps back */
	spraying: false,
	/** Full Service's pressure gauge (shell/GaugeMeter.svelte): the least multiplier a wash gives, and its step */
	gauge: null as null | { least: number; level: number },
	/** Bad Ink's Cover-Up (shell/CoverMeter.svelte): the colours covered so far, the ones just added, the win multiplier */
	cover: null as null | { covered: string[]; fresh: string[]; multiplier: number; grew: boolean; key: number },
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
	/** a painted sign hanging over the board for a moment (game.familySign) */
	sign: undefined as string | undefined,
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

// game.foam: a bonus's card stays up until the foam has covered the screen. Taken away at once it showed the other scene's board for
// four tenths of a second, a flash of daylight between two night pictures (filmed, 31 Dec 2026).
let cardWaits = false;
const clearCard = () => {
	if (!cardWaits) return;
	cardWaits = false;
	stateShell.overlay = null;
};

const dismissOverlay = () => {
	const shown = stateShell.overlay;
	if ((game.foam || game.wipe?.doors || game.wipe?.curtains) && resolveOverlay && (shown?.type === 'summary' || (shown?.type === 'title' && !shown.retrigger))) {
		cardWaits = true;
		const before = stateShell.wipe;
		setTimeout(() => stateShell.wipe === before && clearCard(), game.wipe?.curtains ? 800 : 400); // (no change of scene follows: it goes by itself)
	} else if (!cardWaits) stateShell.overlay = null;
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
const pace = () => (stateShell.hurry ? 0.12 : [1, game.board?.kind === 'tumble' ? 0.46 : 0.6, 0.35][stateShell.turbo]);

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
export const WIPE_MS = game.wipe?.rider ? 2500 : game.wipe?.tide ? 2700 : game.wipe?.doors ? 2200 : game.wipe?.curtains ? 2100 : 1900;
let wipes = 0;
const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));
const wipe = async (mid: () => void, quiet = false) => {
	wipes += 1;
	stateShell.wipe = wipes;
	// the sound starts with the first creature on screen, not at the scene change half-way
	// out of a bonus a game can have its own falling version of the sound
	if (!quiet && !(stateShell.scene === 'bonus' && audio.fx('transitionOut'))) audio.play('sfx.transition');
	await wait(WIPE_MS / 2);
	clearCard();
	mid();
	// (Ribbit Ronin: he cuts the doors open himself; his blade strikes as the line crosses them)
	if (game.wipe?.doors && game.slash) setTimeout(() => { if (!stateShell.skipping) show('slash'); }, Math.max(0, WIPE_MS * 0.19 - game.slash.hit));
	await wait(WIPE_MS / 2);
	stateShell.wipe = 0;
};

const setScene = (scene: 'base' | 'bonus') => {
	if (stateShell.scene === scene) return;
	stateShell.scene = scene;
	audio.music(scene === 'bonus' ? 'music.bonus' : 'music.base');
};

// ---- one clip into the next (game.character.handOver) ----
// His clips all start and end in one pose, so they join cleanly when one plays to its end. When something else is due
// first (Dylan, Dec 2026: "flow into each other when overlapping events happen"):
//   1. the clip playing is hurried to its end rather than cut (Character.svelte turns its speed up smoothly);
//   2. if there is no time even for that, it is left at the moment coming up that is nearest that pose (clipRest);
//   3. two poses that match fade into each other; two that do not are swapped fast under a quick squash and bounce (a long
//      fade between them showed him double, as a ghost);
//   4. a small reaction that would run into a move about to come is not started.
/** Where the clip on screen is, in ms, read off its own clock (set by Character.svelte). */
export const clipClock: { now?: () => number | undefined; canHold?: boolean } = {};
const REST_STEP = 1000 / 12;
/** How far the clip is from the clips' common pose `ahead` ms from now (0 = the same). */
const gapAt = (ahead = 0) => {
	const rest = game.character?.clipRest?.[stateShell.characterClip] ?? game.character?.clipRest?.[stateShell.characterClip === 'smallwin' ? 'win' : stateShell.characterClip === 'anticipate' ? 'tease' : stateShell.characterClip];
	const now = clipClock.now?.();
	if (!rest || now === undefined) return undefined;
	const at = Math.round((now + ahead) / REST_STEP);
	return rest[['idle', 'tease', 'anticipate'].includes(stateShell.characterClip) ? at % rest.length : Math.min(rest.length - 1, at)];
};
/** Puts a clip on: a 130 ms fade when the poses match, a fast swap under a squash when they are far apart. */
const show = (clip: CharacterClip) => {
	// (a clip that starts in a pose of its own, as the tease does, counts that gap too)
	const gap = Math.max(gapAt() ?? 14, clip === 'idle' ? 0 : (game.character?.clipRest?.[clip]?.[0] ?? 0));
	stateShell.clipFade = gap > 18 ? 70 : 130;
	if (gap > 18) stateShell.clipSquash += 1;
	stateShell.clipRush = 0;
	stateShell.characterClip = clip;
};
/** What he does to pass the time: anything that happens hurries him out of it. */
const PASTIMES: CharacterClip[] = ['idle2', 'idle3', 'idle4', 'idle5', 'idle6', 'idle7'];
/** The reaction that follows the clip playing now. */
let waiting: { clip: CharacterClip; at: number } | undefined;
/** A move is about to take over: the clip that ends stands on its last frame for it instead of going back to idle first. */
let holdFor = 0;
let held = false;
/** His clip has played to its end: on to the one that waited, unless its moment has long passed, else back to idle. */
const clipEnded = () => {
	if (clipClock.canHold && performance.now() < holdFor) {
		held = true;
		const clip = stateShell.characterClip;
		setTimeout(() => held && stateShell.characterClip === clip && ((held = false), show('idle')), 1100);
		return;
	}
	const next = waiting;
	waiting = undefined;
	if (!next && teasing && stateShell.characterClip === 'sayone') return show('tease');
	// (the max win has two: he shouts it, then does his own max-win move while the banner still counts)
	if (!next && stateShell.characterClip === 'saymax' && (game.character?.extras as string[] | undefined)?.includes('max')) return show('max');
	// (a big win, a bonus or the max win waits as long as it takes: on a slow phone the max win move was dropped behind a small one)
	show(next && performance.now() - next.at < (CLIP_RANK[next.clip] >= 4 ? 6000 : 1900) && !(stateShell.moveNext && CLIP_RANK[next.clip] <= 2) ? next.clip : 'idle');
};
/** Before a move starts: hurries the clip he is playing to its end within `ms`, or finds the best moment to leave it. */
const clipFree = async (ms: number) => {
	waiting = undefined;
	held = false;
	const free = () => held || ['idle', 'tease'].includes(stateShell.characterClip) || stateShell.hurry || stateShell.skipping;
	if (free()) return;
	const until = performance.now() + ms;
	holdFor = until + 700;
	stateShell.clipRush = until;
	while (!free() && performance.now() < until) await wait(16);
	if (free()) return;
	let best = 0;
	for (let ahead = REST_STEP; ahead <= 500; ahead += REST_STEP) if ((gapAt(ahead) ?? 99) < (gapAt(best) ?? 0) - 1) best = ahead;
	const leave = performance.now() + best;
	while (!free() && performance.now() < leave) await wait(16);
};

// His lines (clips with a voice, game.audio.fx under the clip's own name): each stands in for the silent reaction. The two biggest
// moments are always spoken; the others the first time, then now and then, so a line never wears out. In turbo, or with the
// player skipping, he keeps to the short moves.
const SPOKEN: Partial<Record<CharacterClip, { say: CharacterClip; every: number }>> = {
	bonus: { say: 'saybonus', every: 1 },
	max: { say: 'saymax', every: 1 },
	bigwin: { say: 'saybig', every: 1 },
	tease: { say: 'sayone', every: 3 },
	letdown: { say: 'sayshucks', every: 3 },
};
const said: Partial<Record<CharacterClip, number>> = {};
export const isSpoken = (clip: CharacterClip) => clip.startsWith('say') || clip === 'idle7';
const spokenFor = <T extends CharacterClip>(clip: T): T => {
	const line = SPOKEN[clip];
	if (!line || !(game.character?.extras as string[] | undefined)?.includes(line.say)) return clip;
	if (line.every > 1 && (stateShell.turbo || stateShell.skipping)) return clip;
	said[clip] = (said[clip] ?? -1) + 1;
	return (said[clip]! % line.every === 0 ? line.say : clip) as T;
};
/** the slow spin is still on: after his line he goes on leaning in, until it is decided */
let teasing = false;

/** Plays a character reaction once; the Character component returns to idle. A reaction never cuts in on a
 *  bigger one still playing; the tease gives way to whatever the spin turns out to be (bonus, win or let-down). */
// game.character.calm (Dylan, 31 Dec 2026: "limit those to only a few triggers"): three reactions and no more. A nod for a line win,
// and only if she is standing at rest; her move (the spray); and the celebration, for a bonus and the great wins. One never cuts into
// another: it starts as she passes through the pose every clip begins and ends in, so no two poses are ever seen at once.
const CALM: Partial<Record<CharacterClip, CharacterClip | null>> = { win: 'smallwin', bonus: 'bigwin', max: 'bigwin', tease: null, anticipate: null, letdown: null, idle2: null, idle3: null };
const AT_REST = 6;
const atRest = () => (characterFilm.away ? characterFilm.away() <= 60 : stateShell.characterClip === 'idle' && (gapAt() ?? 0) <= AT_REST);
let turn = 0;
/** Resolves as she stands at rest, or after `ms` at the latest. */
const rested = async (ms: number) => {
	const until = performance.now() + ms;
	stateShell.idleRush = true;
	stateShell.clipRush = until;
	while (!atRest() && performance.now() < until && !stateShell.skipping) await wait(16);
	stateShell.idleRush = false;
	stateShell.clipRush = 0;
};
const calmly = async (asked: CharacterClip) => {
	// (she leans in for a tease where she has the clip for it: Dylan, the same evening, "No tease animation for her")
	const own = game.character.calmPlays as typeof CALM | undefined;
	const clip = own && asked in own ? own[asked] : asked === 'tease' && characterFilm.on ? 'tease' : CALM[asked] === undefined ? asked : CALM[asked];
	// (one still on its way over a slow line is left out rather than shown half loaded)
	if (!clip || moveClock.ready?.(clip) === false) return;
	if (clip === 'smallwin') return void (atRest() && stateShell.characterClip === 'idle' && show(clip));
	const mine = (turn += 1);
	// (on the one canvas her resting clip never leaves her standing pose while a spin is on, so what she does for the board is never late)
	await rested(characterFilm.on ? (clip === 'spray' || clip === 'slash' ? 120 : clip === 'tease' ? 200 : 1500) : clip === 'spray' || clip === 'slash' ? 900 : 2600);
	if (mine === turn && stateShell.characterClip !== clip) show(clip);
};

const react = (asked: Exclude<CharacterClip, 'idle'>) => {
	if (game.character?.calm) return void calmly(asked);
	const now = stateShell.characterClip;
	if (asked === 'tease' && now === 'sayone') return;
	const clip = spokenFor(asked);
	teasing = asked === 'tease';
	if (game.character?.handOver) {
		// his clips all start and end in the same pose: one is played to its end and the next then follows on, so he never
		// jumps out of a movement half-way (Dylan, Dec 2026). Only a move cuts in, as the board waits for it.
		if (now === clip) return;
		// (a bomb going off startles him out of whatever he is doing: queued, he ducked after the bang)
		if (now === 'idle' || now === 'tease' || now === 'sayone' || held || game.moves?.[clip] || (clip === 'boom' && CLIP_RANK[now] < 4) || clip === 'spray') {
			// a let-down or a look-up with a move due on the very next spin would only be in its way
			if (stateShell.moveNext && (clip === 'letdown' || clip === 'anticipate')) return;
			waiting = undefined;
			held = false;
			holdFor = 0;
			show(clip);
		} else if (((clip !== 'tease' && clip !== 'sayone') || PASTIMES.includes(now)) && !PASTIMES.includes(clip) && (!waiting || CLIP_RANK[clip] >= CLIP_RANK[waiting.clip])) {
			waiting = { clip, at: performance.now() };
			// the bigger the moment waiting, the sooner he is done with this one
			// (a line is spoken to its end, never gabbled: only a big moment may cut it off)
			if (!isSpoken(now) || CLIP_RANK[clip] >= 4) stateShell.clipRush = performance.now() + (clip === 'boom' ? 350 : CLIP_RANK[clip] >= 4 ? 650 : 1000);
		}
		return;
	}
	if (now !== 'tease' && CLIP_RANK[clip] < CLIP_RANK[now]) return;
	stateShell.characterClip = clip;
};

/** The tease is over and nothing took its place: back to idle. */
const endTeaseClip = () => {
	teasing = false;
	if (game.character?.calm) {
		turn += 1;
		if (stateShell.characterClip === 'tease') show('idle');
		return;
	}
	if (waiting?.clip === 'tease' || waiting?.clip === 'sayone') waiting = undefined;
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
	rested,
	endTeaseClip,
};

// for the studio's own screen checks (tools/check-tiers.mjs), never in a build
if (import.meta.env.DEV && typeof window !== 'undefined') (window as unknown as { __dnl?: unknown }).__dnl = { stateShell, characterFilm, sprayClock, ...stateShellDerived };
