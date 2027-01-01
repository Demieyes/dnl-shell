// A tumbling, pay-anywhere board (Dumpster Fire). Symbols drop in column by column; a win dims
// the rest and swells the winners; winners burst; what is left falls and new symbols drop in.
// The board is held as cells that move, not as reel strips. Rows here count the padding row,
// as the Math SDK's events do: row 1 is the top visible row.
import { numReels, numRows, game, paddingReels } from './gameConfig';
import { audio } from '../shell/audio';
import { SYMBOL_SIZE } from './constants';
import { idleClock } from './idle.svelte';
import type { RawSymbol, Position } from './types';
import { stateShell, stateShellDerived, throwHits, characterThrow } from '../shell/stateShell.svelte';
import { snowFx as fx, roadFx } from './snowFx';
import { rush } from './road.svelte';
import { blast as explode, canBlast } from './sauceBlast';

export type Cell = {
	id: number;
	symbol: RawSymbol;
	reel: number;
	/** 1..numRows while on the board */
	row: number;
	/** centre, board pixels */
	y: number;
	scaleX: number;
	scaleY: number;
	alpha: number;
	/** drawn above the dimming while it wins */
	lit: boolean;
	/** when its win began, in seconds (its own move, game.react) */
	/** when it came down, on the idle clock (game.landing) */ landAt?: number; wonAt?: number;
	rotation: number;
	/** the animated symbol's clip: static while falling, land, idle, win, trigger (scatter), boost (petrol can) */
	clip: string;
	/** board.hitch: moved sideways off its column by this many board pixels (the Big Rig driving to its next place) */
	dx?: number;
	/** board.hitch: 2 when the Big Rig takes up 2x2 (this is its top left cell); its other three cells are ghosts */
	span?: number;
	ghost?: boolean;
	/** the Big Rig: which one (two can stand on the board), on the cell that draws it and on its ghosts */
	rig?: number;
};

/** Gear Jammer: a loaded wild on its chain: `reach` 0..1 the chain runs out to it, `ride` 0..1 its number rides back to the rig */
export type Link = { id: number; rx: number; ry: number; x: number; y: number; value: number; reach: number; ride: number };

let nextId = 1;
/** The symbol waiting above each column (the padding row): it is the first to fall in a tumble. */
let topPad: RawSymbol[] = [];

export const stateTumble = $state({
	cells: [] as Cell[],
	/** 0..1: how dark the non-winning symbols are */
	dim: 0,
	/** win amount shown on the board, book units, and where */
	amount: null as number | null,
	amountAt: { x: 0, y: 0 },
	amountPop: 0,
	/** the fire multiplier and a 0..1 pulse when it changes */
	mult: 1,
	multPulse: 0,
	/** a short board shake (pixels) as a bonus symbol lands */
	shake: 0,
	/** game.tease.style 'frost': the columns still to drop during the slow tease (TeaseFrost), else null */
	frost: null as number[] | null,
	/** a value flying from a petrol can (or a bomb) to the multiplier or the win: 0..1 along the way. `to` sends it
	 *  somewhere other than the multiplier sign; `text` is what it reads (default `+value`). */
	boosts: [] as { id: number; x: number; y: number; value: number; t: number; to?: { x: number; y: number }; text?: string; /** starts on the sign wherever it is drawn */ fromSign?: boolean }[],
	/** God of Dice: a "+1 SPIN" rising off each dice he collected, 0..1 along its way */
	gains: [] as { id: number; x: number; y: number; t: number }[],
	/** the multiplier sign is shown (bomb games: in free spins only, where it holds the bomb total) */
	plaque: !game.board?.bombs && !game.board?.hitch,
	/** board.hitch: the Big Rig pulling in the loaded wilds (its place and the chains), and the number that slams up after */
	hitch: null as { links: Link[] } | null,
	slam: null as { text: string; t: number; blue?: boolean } | null,
	/** board.calmWin: this win is a small one, shown quietly */
	calm: false,
	/** board.calmWin.strong: this one is bigger, so the jump repeats over bigger light */
	strong: false,
	/** board.calmWin: the puffs the winners leave as they go */
	puffs: null as { t: number; at: { x: number; y: number; color: number; seed: number }[] } | null,
	/** true once the animated symbols are loaded: the clips then do the squash, swell and shake */
	animated: false,
});

export const cellX = (reel: number) => SYMBOL_SIZE * (reel + 0.5);
export const cellY = (row: number) => SYMBOL_SIZE * (row - 0.5);
/** Where the fire multiplier plaque sits: centred on the frame's top bar, where it is seen at a glance. */
export const MULT_AT = { x: (SYMBOL_SIZE * numReels) / 2, y: -SYMBOL_SIZE * (game.board?.signUp ?? 0.5) };
/** where the board draws things that move with the layout (the sign sits on the bottom bar when upright) */
// (and, in Gear Jammer, the roof of the cab: horn blasts and chains come from there)
export const boardMarks = { multAt: { ...MULT_AT }, cab: { x: (SYMBOL_SIZE * numReels) / 2, y: SYMBOL_SIZE * (numRows + 0.3) } };

const frame = () => new Promise<number>((resolve) => requestAnimationFrame(resolve));
const pace = () => stateShellDerived.pace();
/** Runs `step(t)` with t from 0 to 1 over `ms` at the pace in force (a press mid-way speeds up what is left). */
const animate = async (ms: number, step: (t: number) => void, speed: () => number = pace) => {
	let t = 0;
	let last = performance.now();
	if (ms <= 0) return step(1);
	while (t < 1) {
		const now = await frame();
		t = Math.min(1, t + (now - last) / (ms * speed()));
		last = now;
		step(t);
	}
};
const wait = (ms: number) => animate(ms, () => {});
const easeIn = (t: number) => t * t;
const easeOut = (t: number) => 1 - (1 - t) * (1 - t);
const easeBack = (t: number) => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2;

// board.winFx 'snow': the snow effects (game/snowFx.ts), drawn by the board's SnowFx layer
const snowFx = game.board?.winFx === 'snow';
// board.winFx 'fire' (Gear Jammer): winners burn, wheels and chains throw sparks
const sparks = game.board?.winFx === 'fire';

const make = (symbol: RawSymbol, reel: number, row: number, y: number, clip = 'static'): Cell => ({
	id: nextId++, symbol, reel, row, y, scaleX: 1, scaleY: 1, alpha: 1, lit: false, rotation: 0, clip,
});
/** Waits for a clip's moment. Symbol clips play at their own speed in every turbo (only a press hurries them),
 *  so this wait follows the same clock. */
const clipPace = () => (stateShell.hurry ? stateShellDerived.pace() : 1);
const hold = async (ms: number) => {
	let t = 0;
	let last = performance.now();
	while (t < 1) {
		const now = await frame();
		t = Math.min(1, t + (now - last) / (ms * clipPace()));
		last = now;
	}
};
/** a bonus symbol: the trigger symbol or the scatter template's super bonus symbol */
const isBonus = (cell: Cell) => cell.symbol.name === game.bonus.triggerSymbol || cell.symbol.name === game.board?.bombs?.superSymbol;
const find = (position: Position) => stateTumble.cells.find((cell) => cell.reel === position.reel && cell.row === position.row);

/**
 * Is the board held for the bonus here? With `count` bonus symbols down and `left` columns still to come: one symbol short
 * with a column to come, always; and (board.teaseEarly) two short while the columns to come outnumber the symbols still
 * needed by at least that many, so the rest can really still arrive (a column brings one at most). Hot Mess held its
 * board on 1 spin in 130 with the first rule alone; with teaseEarly 1 it is 1 in 37 (tools/check-teases.py counts by the
 * same rule; studio rule: 1 spin in 20 to 60).
 */
const heldFor = (count: number, left: number) => {
	const gap = game.bonus.triggerCount - count;
	const early = game.board?.teaseEarly;
	return (gap === 1 && left >= 1) || (early !== undefined && gap === 2 && left >= 2 + early);
};

/** A look-up two bonus symbols short: only for a character with a clip of its own for it. Without one it is his tease clip, and he teased a bonus that could
 *  not come any more (Dylan, 1 Jan 2027: "Game should only tease if theres a chance to get the bonus"). */
const looksUp = Boolean(game.polish?.anticipation) && (!game.character?.cut || Boolean(game.character.extras?.includes('anticipate')));

/** Falls each cell from where it is to its row, column by column, with a squash on landing. */
const fall = async (cells: Cell[], columnDelay: number, moved: Set<number> = new Set()) => {
	const starts = new Map(cells.map((cell) => [cell.id, cell.y]));
	const columns = [...new Set(cells.map((cell) => cell.reel))].sort((a, b) => a - b);
	const order = new Map(columns.map((reel, index) => [reel, index]));
	const longest = Math.max(0, ...cells.map((cell) => cellY(cell.row) - starts.get(cell.id)!));
	// One bonus symbol short of the trigger with columns still to come (board.tease): the rest of the board drops slowly,
	// a column at a time, while the camera pushes in (Dylan, Dec 2026: every game, like Goat's slow spin and zoom).
	// (God of Dice: in its bonus the same symbol is a dice to collect, and there is nothing to be one short of)
	const collecting = Boolean(game.diceRoll) && stateShell.scene === 'bonus';
	const teaseGap = game.board?.tease && !stateShell.skipping && !collecting ? 1100 : 0;
	let teaseFrom = -1;
	// the last column that is held: once the columns still to come can no longer bring the bonus, the rest drop as usual
	// (what is teased can always really happen)
	let teaseUntil = columns.length - 1;
	if (teaseGap) {
		let count = stateTumble.cells.filter((cell) => isBonus(cell) && !cells.includes(cell)).length;
		for (const [index, reel] of columns.entries()) {
			count += cells.filter((cell) => cell.reel === reel && isBonus(cell)).length;
			if (teaseFrom < 0) {
				if (heldFor(count, columns.length - 1 - index)) teaseFrom = index;
				else if (count >= game.bonus.triggerCount) break;
			} else if (count >= game.bonus.triggerCount) {
				// (it is there: nothing more to wait for)
				teaseUntil = index;
				break;
			} else if (count < game.bonus.triggerCount && game.bonus.triggerCount - count > columns.length - 1 - index) {
				teaseUntil = index;
				break;
			}
		}
	}
	// (the first one waits half a second longer: the tease starts once the bonus symbol that made it possible is down)
	const held = teaseFrom < 0 ? 0 : (teaseUntil - teaseFrom) * teaseGap + 500;
	const extra = (reel: number) => (teaseFrom < 0 || order.get(reel)! <= teaseFrom ? 0 : (Math.min(order.get(reel)!, teaseUntil) - teaseFrom) * teaseGap + 500);
	// what he throws becomes its symbol (game.character.throw): a bomb that falls in is hidden until his snowball hits
	// Nothing gives it away: until the snowball hits, the cell shows an ordinary low symbol (the one least seen on the
	// board, so it never looks like part of a win), and the hit splats it away into the bomb (Dylan, Dec 2026).
	const thrown = game.character.throw && !stateShell.skipping ? cells.filter((cell) => cell.symbol.multiplier && !moved.has(cell.id)) : [];
	const real = new Map(thrown.map((cell) => [cell.id, cell.symbol]));
	if (thrown.length) {
		const lows = ['L1', 'L2', 'L3', 'L4', 'L5'];
		const seen = (name: string) => stateTumble.cells.filter((cell) => cell.symbol.name === name).length;
		for (const cell of thrown) {
			const decoy = [...lows].sort((a, b) => seen(a) - seen(b))[0];
			cell.symbol = { name: decoy };
		}
	}
	// board.landBounce: a column that lands runs a little past its place and springs back, as a reel does (98 in 100 slots do, by
	// about a quarter of a cell: a studio's timing of 581 of them, Dec 2026)
	const bounce = game.board?.landBounce ?? 0;
	// a bonus symbol needs room to finish its pop after the last one lands
	const total =
		260 + columnDelay * columns.length + longest * 0.12 + (cells.some(isBonus) ? 380 : bounce ? 130 : 0) + held;
	let teasing = false;
	let hush: (() => void) | undefined;
	// a tease always plays at its own speed, in turbo and super turbo too (Dylan: "force the spins even on turbo to slow down and show the tease");
	// a press during it still hurries it
	let slow = false;
	const ended = () => {
		slow = false;
		hush?.();
		hush = undefined;
		if (!stateTumble.frost) return;
		// (TeaseAura lets its last flames sink away: gone in one frame was a cut)
		const over: number[] = [];
		stateTumble.frost = over;
		setTimeout(() => stateTumble.frost?.length === 0 && (stateTumble.frost = null), 420);
	};
	const landedAt = new Map<number, number>();
	const landedCols = new Set<number>();
	let bombAt = -1000;
	await animate(total, (t) => {
		let shake = 0;
		if (!teasing && teaseFrom >= 0 && cells.every((cell) => cell.reel !== columns[teaseFrom] || cell.clip !== 'static')) {
			teasing = slow = true;
			stateShell.hurry = false; // (pressed before it began)
			stateShell.zoom = true;
			// the game's tease sound (game.audio.fx.tease), if it has one
			// (a game with rolling reels stops it as the last column lands)
			if (!stateShell.skipping) {
				if (game.audio?.teaseEnds) hush = audio.fxEnding('tease', (teaseUntil - teaseFrom) * teaseGap + 500);
				else if (game.board?.roll) hush = audio.fxLoop('tease');
				else audio.fx('tease');
			}
			if (['frost', 'blaze', 'aura'].includes(game.tease?.style ?? '')) stateTumble.frost = columns.filter((reel) => order.get(reel)! > teaseFrom);
			stateShellDerived.react('tease');
		}
		for (const cell of cells) {
			const from = starts.get(cell.id)!;
			const to = cellY(cell.row);
			const delay = (order.get(cell.reel)! * columnDelay + extra(cell.reel) + (numRows - cell.row) * 14) / total;
			const span = Math.max(0.2 * (total - held), 200 + (to - from) * 0.12) / total; // (held for a tease they fall no slower than ever)
			const local = Math.min(1, Math.max(0, (t - delay) / span));
			cell.y = from + (to - from) * easeIn(local);
			if (bounce && local >= 1) {
				const k = Math.min(1, Math.max(0, (t - delay - span) / (190 / total)));
				cell.y = to + SYMBOL_SIZE * bounce * (k < 0.62 ? Math.sin((k / 0.62) * Math.PI) : -0.16 * Math.sin(((k - 0.62) / 0.38) * Math.PI));
			}
			if (local >= 1 && cell.clip === 'static') {
				cell.clip = 'land';
				cell.landAt = idleClock.now;
				// one themed hit per column as it lands, a random variant each time
				if (!landedCols.has(cell.reel) && !stateShell.skipping) {
					if (game.tease?.clears && stateTumble.frost) stateTumble.frost = stateTumble.frost.filter((reel) => reel !== cell.reel);
					landedCols.add(cell.reel);
					// a game without its own landing sounds lands each column on the reel thud, as Goat's reels do
					if (!audio.fx('land', 0.94 + Math.random() * 0.12)) audio.play('sfx.reelstop', 0.94 + Math.random() * 0.12);
				}
				// a new bomb's own thud (game.audio.fx.bombland); bombs landing together make one
				if (cell.symbol.multiplier && !moved.has(cell.id) && !stateShell.skipping && performance.now() - bombAt > 90) {
					bombAt = performance.now();
					audio.fx('bombland', 0.96 + Math.random() * 0.08);
				}
				// a bonus symbol that was already on the board and only drops down in a tumble lands quietly
				if (isBonus(cell) && !landedAt.has(cell.id) && !moved.has(cell.id)) {
					// each bonus symbol lands bigger, a step higher in pitch, with a jolt of the board
					landedAt.set(cell.id, t);
					// game.polish.anticipation: two short of the trigger, he looks round in surprise (one short, the tease takes over)
					if (looksUp && !collecting && !teasing && !stateShell.skipping) {
						const onBoard = stateTumble.cells.filter((each) => isBonus(each) && (!cells.includes(each) || landedAt.has(each.id))).length;
						if (onBoard === game.bonus.triggerCount - 2) stateShellDerived.react('anticipate');
					}
					if (!stateShell.skipping) {
						// a rising set of bonus landings if the game has one, else the one sound stepped up
						if (!audio.fxAt('scatter', landedAt.size)) audio.play('sfx.bonusland', 1 + 0.12 * (landedAt.size - 1));
						// one short of the trigger: the fire builds while the rest falls
						if (landedAt.size === game.bonus.triggerCount - 1 && !collecting && cells.some((each) => each.clip === 'static' && each.reel !== cell.reel)) audio.fx('anticipation'); // (not when no column is left to bring the last one)
					}
				}
			}
			const landed = landedAt.get(cell.id);
			if (landed !== undefined) {
				const k = Math.min(1, (t - landed) / (380 / total));
				const pop = Math.sin(k * Math.PI) * (0.35 + 0.06 * landedAt.size);
				cell.scaleX = cell.scaleY = 1 + pop;
				shake = Math.max(shake, (1 - k) * 10 * Math.min(3, landedAt.size));
				continue;
			}
			if (stateTumble.animated) continue;
			// squash as it lands, then back
			const after = Math.min(1, Math.max(0, (t - delay - span) / (120 / total)));
			const squash = local >= 1 ? Math.sin(after * Math.PI) * 0.12 * (1 - after * 0.3) : 0;
			cell.scaleX = 1 + squash;
			cell.scaleY = 1 - squash;
		}
		stateTumble.shake = shake;
		// decided: the bonus is there, or the columns still to come can no longer bring it. The tease ends there and then, and the rest drop as usual
		if (slow && cells.every((cell) => cell.reel !== columns[teaseUntil] || cell.clip !== 'static')) {
			ended();
			if (stateTumble.cells.filter((cell) => isBonus(cell) && (!cells.includes(cell) || landedAt.has(cell.id))).length < game.bonus.triggerCount) {
				stateShell.zoom = false;
				stateShellDerived.endTeaseClip();
			}
		}
	}, () => (slow && !stateShell.hurry ? 1 : pace()));
	if (slow) ended();
	hush?.();
	stateTumble.shake = 0;
	if (stateTumble.frost?.length) stateTumble.frost = null;
	for (const cell of cells) Object.assign(cell, { y: cellY(cell.row), scaleX: 1, scaleY: 1 });
	// a tease that ended in the bonus hands straight on to the trigger (it keeps the zoom and gives his clip to the
	// bonus reaction); dropping back to idle first made him switch clips twice and showed two of him mid-fade
	if (teasing && stateTumble.cells.filter(isBonus).length < game.bonus.triggerCount) {
		stateShell.zoom = false;
		stateShellDerived.endTeaseClip();
	}
	// he throws a snowball at each hidden bomb; it splats in as the bomb
	if (thrown.length)
		await throwAt(thrown, (cell) => {
			Object.assign(cell, { symbol: real.get(cell.id)!, alpha: 1, clip: 'land', scaleX: 1.25, scaleY: 0.8 });
			// a squash as the splat lands, then back
			animate(260, (t) => {
				cell.scaleX = 1.25 - 0.25 * easeOut(t);
				cell.scaleY = 0.8 + 0.2 * easeOut(t);
			});
			// the splat (vfx/snowball-multi-hit): a flat splat and a flash on contact, snow thrown out, a frost ring
			// round the multiplier as it stamps in
			if (snowFx) {
				const [x, y] = [cellX(cell.reel), cell.y];
				fx.flash(x, y, SYMBOL_SIZE * 1.1, 200);
				fx.splat(x, y, SYMBOL_SIZE * 1.1, 420);
				fx.lumps(x, y, 12, SYMBOL_SIZE, 0.8);
				fx.ring(x, y, SYMBOL_SIZE, 140, 520);
				fx.glitter(x, y, 4, SYMBOL_SIZE, 160);
			}
			audio.play('sfx.wildland');
		});
	for (const cell of thrown) Object.assign(cell, { symbol: real.get(cell.id)!, alpha: 1 });
};

export type RigSpot = { id: number; cells: Position[]; value: number };
/** Gear Jammer: where the maths has parked the Big Rigs on the board that comes next (the `rigs` event, before its reveal) */
let parked: RigSpot[] = [];
const park = (rigs: RigSpot[]) => (parked = rigs);
/** One cell draws a Big Rig (its top left one, at 2x2 when it holds four); the others are ghosts that hold its places. */
const joinRigs = (cells: Cell[]) => {
	const on = cells.filter((cell) => cell.symbol.name === 'R');
	const spots = parked.length ? parked : on.map((cell, id) => ({ id, value: cell.symbol.multiplier ?? 1, cells: [{ reel: cell.reel, row: cell.row }] }));
	parked = [];
	for (const spot of spots) {
		const [reel, row] = [Math.min(...spot.cells.map((cell) => cell.reel)), Math.min(...spot.cells.map((cell) => cell.row))];
		for (const cell of on) {
			if (!spot.cells.some((at) => at.reel === cell.reel && at.row === cell.row)) continue;
			cell.rig = spot.id;
			cell.span = spot.cells.length === 4 ? 2 : 1;
			cell.ghost = !(cell.reel === reel && cell.row === row);
		}
	}
};
/** the cells that draw the Big Rigs on the board, and the middle of one in board pixels */
const rigCells = () => (game.board?.hitch ? stateTumble.cells.filter((cell) => cell.symbol.name === 'R' && !cell.ghost) : []);
const rigAt = (cell: Cell) => ({ x: cellX(cell.reel) + (cell.dx ?? 0) + ((cell.span ?? 1) - 1) * SYMBOL_SIZE * 0.5, y: cell.y + ((cell.span ?? 1) - 1) * SYMBOL_SIZE * 0.5 });

/** Puts a board on show at once (a skipped spin, a resumed round, the first screen). */
const settle = (board: RawSymbol[][]) => {
	fx.fadeOut(['glaze', 'crack', 'halo'], 0);
	topPad = board.map((column) => column[0]);
	stateTumble.cells = board.flatMap((column, reel) =>
		column.slice(1, numRows + 1).map((symbol, index) => make(symbol, reel, index + 1, cellY(index + 1), 'idle')),
	);
	rolls = [];
	joinRigs(stateTumble.cells);
	Object.assign(stateTumble, { dim: 0, amount: null, boosts: [], hitch: null, slam: null });
};

/** What was on the board before it was cleared, put back if the spin request fails. */
let cleared: Cell[] = [];

/** The board drops out of the bottom. Done as soon as a spin is pressed, while the result is still on its way. */
const clear = async () => {
	if (game.board?.roll) return startRoll();
	const old = stateTumble.cells;
	if (!old.length) return;
	const oldIds = new Set(old.map((cell) => cell.id));
	cleared = old.map((cell) => ({ ...cell }));
	const height = SYMBOL_SIZE * (numRows + 1);
	const starts = new Map(old.map((cell) => [cell.id, cell.y]));
	await animate(240, (t) => {
		for (const cell of old) {
			const local = Math.min(1, Math.max(0, t * 1.6 - cell.reel * 0.07));
			cell.y = starts.get(cell.id)! + height * easeIn(local);
		}
	});
	// only the old cells go: a new board may already be falling in
	stateTumble.cells = stateTumble.cells.filter((cell) => !oldIds.has(cell.id));
};

/** The spin request failed: the board that was cleared comes back as it was. */
const restore = () => {
	if (rolls.length) {
		rolls = [];
		stateTumble.cells = cleared.map((cell) => ({ ...cell, clip: 'idle' }));
	}
	if (!stateTumble.cells.length && cleared.length) stateTumble.cells = cleared.map((cell) => ({ ...cell, clip: 'idle' }));
	cleared = [];
};

// ---- board.roll: reels that never stop turning until they land (Gear Jammer; Dylan, Dec 2026: "I can see behind it") ----
// From the press every column rolls down in a loop, always full, blurred by its speed (symbols/blur); when the result is in the
// columns stop one after the other, each on its own symbols. The Big Rig is not on the reels: it slides over them.
type Roll = { reel: number; cells: Cell[]; from: number; left: RawSymbol[] | null; placed: Cell[]; bounce: number; done: boolean };
let rolls: Roll[] = [];
let rolledAt = 0;
const ROW_MS = 40;
const weighted = (free: boolean) => {
	const strip = (free ? paddingReels.freegame : paddingReels.basegame).flat().map((symbol) => symbol.name).filter((name) => /^[HL]/.test(name));
	return strip.length ? strip : ['L1', 'L2', 'L3', 'L4', 'L5'];
};
let fillers: Record<string, string[]> = {};
/** what rolls by before the result: this mode's own symbols, never a bonus symbol (it would promise one) */
const filler = (above?: string): RawSymbol => {
	if (stateShell.armedMode === game.board?.roll?.blanksIn) return Math.random() < 0.34 ? { name: 'P', wild: true } : { name: 'X' };
	const free = stateShell.scene === 'bonus';
	const names = (fillers[String(free)] ??= weighted(free));
	let name = names[Math.floor(Math.random() * names.length)];
	if (name === above) name = names[Math.floor(Math.random() * names.length)];
	if (Math.random() < 0.05) name = 'P';
	return { name };
};
/** Moves a column on by `rows`; what leaves at the bottom comes back in at the top as the next symbol. True once it stands on its result. */
const turn = (roll: Roll, rows: number): boolean => {
	// never more than most of a row at once: a slow frame (Engine's hidden pane, 26 Dec 2026) moved a column 3 rows in one go and
	// what had just landed left again at the bottom and came back as a filler, so the board showed symbols the round did not have
	for (; rows > 0.8; rows -= 0.8) if (turn(roll, 0.8)) return true;
	let step = rows * SYMBOL_SIZE;
	const first = roll.placed.at(-1);
	if (roll.left && !roll.left.length && first) step = Math.min(step, cellY(1) - first.y);
	for (const cell of roll.cells) cell.y += step;
	if (roll.left && !roll.left.length && first && first.y >= cellY(1) - 0.5) return true;
	const below = cellY(numRows + 1);
	for (const cell of [...roll.cells].sort((a, b) => b.y - a.y)) {
		if (cell.y < below) break;
		const top = roll.cells.reduce((high, each) => (each.y < high.y ? each : high));
		cell.y = top.y - SYMBOL_SIZE;
		const next = roll.left?.shift();
		cell.symbol = next ?? filler(top.symbol.name);
		cell.row = 0;
		if (next) roll.placed.push(cell);
	}
	return false;
};
let turning = 0;
const keepTurning = async () => {
	const run = ++turning;
	let last = performance.now();
	while (rolls.length && run === turning) {
		const now = await frame();
		const dt = Math.min(90, now - last);
		last = now;
		const pressed = stateShell.hurry ? 0.62 : 1;
		for (const roll of rolls) {
			if (roll.done) continue;
			// a small pull up, then away
			const age = now - roll.from;
			const pull = age < 90 ? -1.2 : Math.min(1, (age - 90) / 150);
			if (age > 90 && roll.cells[0].clip !== 'roll') for (const cell of roll.cells) cell.clip = 'roll';
			if (age > 0 && turn(roll, (dt / (ROW_MS * pressed)) * (pull < 0 ? pull * 0.12 : pull))) roll.done = true;
		}
	}
};
const startRoll = () => {
	if (rolls.length) return;
	cleared = stateTumble.cells.map((cell) => ({ ...cell }));
	const free = stateShell.scene === 'bonus';
	// in the main game the Big Rig of the last spin goes round with the reels; in a bonus it stays and they turn under it
	const kept = free ? rigCells() : [];
	const keepIds = new Set(kept.map((cell) => cell.id));
	const now = performance.now();
	rolledAt = now;
	const all: Cell[] = [];
	const plan: { reel: number; ids: number[] }[] = [];
	for (let reel = 0; reel < numReels; reel += 1) {
		const column = Array.from({ length: numRows + 1 }, (_, row) => {
			const old = stateTumble.cells.find((cell) => cell.reel === reel && cell.row === row && !keepIds.has(cell.id));
			const cell = make(old && old.symbol.name !== 'R' ? old.symbol : filler(), reel, row, cellY(row));
			return cell;
		});
		plan.push({ reel, ids: column.map((cell) => cell.id) });
		all.push(...column);
	}
	stateTumble.cells = [...all, ...kept.map((cell) => ({ ...cell, clip: 'idle' }))];
	Object.assign(stateTumble, { dim: 0, amount: null });
	rolls = plan.map(({ reel, ids }) => ({ reel, cells: stateTumble.cells.filter((cell) => ids.includes(cell.id)), from: now + reel * 22, left: null, placed: [], bounce: 0, done: false }));
	keepTurning();
};

/** The Big Rig drives over the turning reels to its next place: straight at it, leaning into the move, sparks off its wheels. */
const drive = async (id: number) => {
	const cell = stateTumble.cells.find((each) => each.id === id);
	if (!cell) return;
	const [dx, y, scale, home] = [cell.dx ?? 0, cell.y, cell.scaleX, cellY(cell.row)];
	const far = Math.hypot(dx, home - y) / SYMBOL_SIZE;
	let spark = 0;
	await animate(420 + Math.min(260, far * 70), (t) => {
		const e = t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
		cell.dx = dx * (1 - e);
		cell.y = y + (home - y) * e;
		cell.scaleX = cell.scaleY = scale + (1 - scale) * e + 0.08 * Math.sin(e * Math.PI);
		cell.rotation = -Math.sign(dx) * 0.13 * Math.sin(e * Math.PI);
		if (sparks && far > 0.4 && t > spark && t < 0.9) {
			spark = t + 0.09;
			const at = rigAt(cell);
			roadFx.sparks(at.x, at.y + SYMBOL_SIZE * 0.4 * (cell.span ?? 1), 4, SYMBOL_SIZE);
		}
	});
	Object.assign(cell, { dx: 0, y: home, scaleX: 1, scaleY: 1, rotation: 0 });
};

/** The result is in: the columns stop on it one after the other, and the Big Rigs slide over them to their places. */
const land = async (board: RawSymbol[][]) => {
	if (!rolls.length) startRoll();
	const mine = rolls;
	topPad = board.map((column) => column[0]);
	const target = board.flatMap((column, reel) => column.slice(1, numRows + 1).map((symbol, index) => make(symbol, reel, index + 1, cellY(index + 1), 'idle')));
	joinRigs(target);
	// the Big Rigs of this board stand in at once where the last ones stood (or come up from the cab, below) and drive over
	const before = rigCells().map((cell) => ({ id: cell.id, rig: cell.rig, at: rigAt(cell), span: cell.span ?? 1 }));
	const heads = target.filter((cell) => cell.symbol.name === 'R' && !cell.ghost);
	for (const head of heads) {
		const old = before.find((each) => each.rig === head.rig);
		const to = rigAt(head);
		const from = old?.at ?? { x: to.x + (boardMarks.cab.x - to.x) * 0.4, y: cellY(numRows + 2) };
		Object.assign(head, { dx: from.x - to.x, y: head.y + from.y - to.y });
		if (old) head.scaleX = head.scaleY = old.span / (head.span ?? 1);
	}
	const olds = new Set(before.map((each) => each.id));
	stateTumble.cells = [...stateTumble.cells.filter((cell) => !olds.has(cell.id)), ...heads];
	const quick = () => (stateShell.hurry ? 0.25 : pace());
	// the reels are seen to turn, however fast the result came
	while (performance.now() - rolledAt < 430 * quick()) await frame();
	const driving = (async () => {
		await Promise.all(heads.map((head) => drive(head.id)));
	})();
	if (heads.length && !stateShell.skipping) audio.fx('drive');
	// one bonus symbol short of the trigger with columns still to come (board.tease): the rest hold out, turning
	const bonusIn = (reel: number) => board[reel].slice(1, numRows + 1).filter((symbol) => symbol.name === game.bonus.triggerSymbol).length;
	let count = 0;
	let coming = 0;
	let teasing = false;
	let hush: (() => void) | undefined;
	const landed: Promise<unknown>[] = [];
	/** one column has stopped: it runs a little past and settles back; its bonus symbols and loaded wilds pop */
	const stopped = async (roll: Roll) => {
		while (!roll.done && rolls === mine) await frame();
		if (rolls !== mine) return;
		roll.placed.forEach((cell, i) => Object.assign(cell, { row: numRows - i, y: cellY(numRows - i), clip: 'land' }));
		const keep = new Set(roll.placed.map((cell) => cell.id));
		const gone = new Set(roll.cells.filter((cell) => !keep.has(cell.id)).map((cell) => cell.id));
		stateTumble.cells = stateTumble.cells.filter((cell) => !gone.has(cell.id));
		if (!stateShell.skipping && !audio.fx('land', 0.94 + Math.random() * 0.12)) audio.play('sfx.reelstop', 0.94 + Math.random() * 0.12);
		const bonus = roll.placed.filter(isBonus);
		count += bonus.length;
		const now = count;
		if (bonus.length && !stateShell.skipping) {
			if (!audio.fxAt('scatter', now)) audio.play('sfx.bonusland', 1 + 0.12 * (now - 1));
			if (now === game.bonus.triggerCount - 1) audio.fx('anticipation');
			if (looksUp && !teasing && now === game.bonus.triggerCount - 2) stateShellDerived.react('anticipate');
		}
		// loaded wilds clank down as they land (one clank a column)
		if (!bonus.length && !stateShell.skipping && roll.placed.some((cell) => cell.symbol.name === 'W')) audio.play('sfx.wildland', 0.96 + Math.random() * 0.08);
		if (sparks) for (const cell of roll.placed) if (cell.symbol.name === 'W') roadFx.sparks(cellX(cell.reel), cellY(cell.row), 7, SYMBOL_SIZE);
		await animate(bonus.length ? 380 : 230, (t) => {
			const over = Math.sin(Math.min(1, t * (bonus.length ? 1.6 : 1)) * Math.PI) * (1 - t) * SYMBOL_SIZE * 0.13;
			for (const cell of roll.placed) {
				cell.y = cellY(cell.row) + over;
				if (isBonus(cell)) cell.scaleX = cell.scaleY = 1 + Math.sin(t * Math.PI) * (0.3 + 0.06 * now);
				else if (cell.symbol.name === 'W') cell.scaleX = cell.scaleY = 1 + Math.sin(t * Math.PI) * 0.16;
			}
			if (bonus.length) stateTumble.shake = (1 - t) * 10 * Math.min(3, now);
		});
	};
	for (const [index, roll] of mine.entries()) {
		if (game.board?.tease && stateShell.scene !== 'bonus' && (teasing || heldFor(coming, mine.length - index)) && coming < game.bonus.triggerCount && game.bonus.triggerCount - coming <= mine.length - index && !stateShell.skipping) {
			await Promise.all(landed);
			if (!teasing) {
				teasing = true;
				stateShell.zoom = true;
				// it runs until the last column is down
				hush = audio.fxLoop('tease');
				stateShellDerived.react('tease');
			}
			stateTumble.frost = mine.filter((each) => each.reel >= roll.reel).map((each) => each.reel);
			const until = performance.now() + 1050;
			while (performance.now() < until && !stateShell.hurry) await frame();
		}
		coming += bonusIn(roll.reel);
		// a Big Rig's place on this column rolls in as an ordinary symbol: the truck covers it
		roll.left = Array.from({ length: numRows }, (_, i) => board[roll.reel][numRows - i]).map((symbol) => (symbol.name === 'R' ? { name: 'L5' } : symbol));
		landed.push(stopped(roll));
		// (a press stops them all together)
		const from = performance.now();
		while (!stateShell.hurry && performance.now() < from + 120 * pace()) await frame();
	}
	await Promise.all([...landed, driving]);
	hush?.();
	if (rolls !== mine) return;
	rolls = [];
	Object.assign(stateTumble, { shake: 0, frost: null });
	if (teasing && count < game.bonus.triggerCount) {
		stateShell.zoom = false;
		stateShellDerived.endTeaseClip();
	}
	// the truck stands on its own cells now
	const under = target.filter((cell) => cell.symbol.name === 'R' && cell.ghost);
	const covered = (cell: Cell) => cell.symbol.name !== 'R' && target.some((each) => each.symbol.name === 'R' && each.reel === cell.reel && each.row === cell.row);
	stateTumble.cells = [...stateTumble.cells.filter((cell) => !covered(cell)), ...under];
	for (const cell of stateTumble.cells) if (cell.symbol.name !== 'R') Object.assign(cell, { y: cellY(cell.row), scaleX: 1, scaleY: 1 });
	cleared = [];
};

/** A new spin: what is on the board (if still there) drops out of the bottom and the new board drops in. */
const drop = async (board: RawSymbol[][]) => {
	if (game.board?.roll) return land(board);
	fx.fadeOut(['glaze', 'crack', 'halo'], 120);
	if (!stateShell.skipping) audio.fx('drop', 1, 0.7);
	const height = SYMBOL_SIZE * (numRows + 1);
	// the old board drops out and, a beat later, the new one follows it in, so the reels never stand empty
	const clearing = clear();
	if (stateTumble.cells.length) await wait(110);
	topPad = board.map((column) => column[0]);
	const fresh = board.flatMap((column, reel) =>
		column.slice(1, numRows + 1).map((symbol, index) => make(symbol, reel, index + 1, cellY(index + 1) - height)),
	);
	const freshIds = new Set(fresh.map((cell) => cell.id));
	stateTumble.cells = [...stateTumble.cells, ...fresh];
	// the cells are read back through the state so the moves below are seen by the canvas
	await Promise.all([clearing, fall(stateTumble.cells.filter((cell) => freshIds.has(cell.id)), 55)]);
	cleared = [];
};

/** Dims the board, swells the winning symbols and shows the amount on them. */
const win = async (positions: Position[], amount: number) => {
	// the Big Rig's hidden cells stand for the truck itself, which lights up with the win but keeps still
	const winners = [...new Set(positions.map(find).flatMap((cell) => cell ?? []))].filter((cell) => cell.symbol.name !== 'R');
	if (positions.some((position) => find(position)?.symbol.name === 'R')) for (const rig of rigCells()) rig.lit = true;
	// an animated symbol's own win clip swells it; the cell is held a little smaller so a winner never
	// grows over its neighbours or the amount
	const quiet = game.board?.calmWin;
	stateTumble.strong = Boolean(quiet?.strong && amount >= quiet.below);
	stateTumble.calm = Boolean(quiet && (amount < quiet.below || quiet.strong));
	const dimTo = stateTumble.strong ? (quiet!.strong!.dim ?? 0.8) : stateTumble.calm ? (quiet!.dim ?? 0.4) : 1;
	for (const cell of winners) Object.assign(cell, { lit: true, clip: stateTumble.calm ? 'calm' : 'win', wonAt: performance.now() / 1000 + (stateTumble.calm ? cell.reel * 0.03 : 0) }, stateTumble.animated ? { scaleX: 0.86, scaleY: 0.86 } : {});
	// a connection worth 5x the bet or more puts his foot down (amounts are in hundredths of the bet)
	if (game.road && amount >= 500) rush(amount >= 5000 ? 3 : amount >= 2000 ? 2 : 1, 1500);
	stateTumble.amount = amount;
	stateTumble.amountAt = {
		x: winners.reduce((sum, cell) => sum + cellX(cell.reel), 0) / Math.max(1, winners.length),
		// never lower than the middle of the bottom row, so the amount stays clear of the multiplier sign under the board
		y: Math.min(cellY(numRows) - SYMBOL_SIZE * 0.25, winners.reduce((sum, cell) => sum + cell.y, 0) / Math.max(1, winners.length)),
	};
	// the freeze (vfx/cluster-win): frost glazes over each winner a little apart, a frost ring spreads off it, the ice
	// cracks and a few glints catch; the amount pops in with an overshoot. All of it holds until the burst.
	if (snowFx)
		winners.forEach((cell, i) => {
			const [x, y] = [cellX(cell.reel), cell.y];
			// held by the game, not a timer: the burst (or a new board) takes the frost away
			fx.glaze(x, y, SYMBOL_SIZE * 0.98, i * 18, 6000);
			fx.ring(x, y, SYMBOL_SIZE, i * 25, 650);
			fx.crack(x, y, SYMBOL_SIZE * 0.9, 200 + i * 18, 6000);
			fx.glitter(x, y, 2, SYMBOL_SIZE, 240 + i * 18);
		});
	if (sparks) winners.forEach((cell, i) => roadFx.fire(cellX(cell.reel), cell.y, SYMBOL_SIZE, i * 14));
	const homes = new Map(winners.map((cell) => [cell.id, cell.y]));
	await animate(snowFx ? 260 : 180, (t) => {
		stateTumble.dim = dimTo * easeOut(t);
		stateTumble.amountPop = snowFx || sparks ? easeBack(t) : easeOut(t);
		// the winners hop up and land (board.winFx)
		if (snowFx || sparks) for (const cell of winners) cell.y = homes.get(cell.id)! - Math.sin(t * Math.PI) * SYMBOL_SIZE * 0.14;
		if (!stateTumble.animated) for (const cell of winners) cell.scaleX = cell.scaleY = 1 + (game.liveSymbols ? 0.06 : 0.2) * easeOut(t);
	});
	await animate(stateTumble.strong ? quiet!.strong!.hold : stateTumble.calm ? quiet!.hold : (game.board?.winHold ?? 520), (t) => {
		if (stateTumble.animated || game.liveSymbols) return;
		const beat = Math.sin(t * Math.PI * 2);
		for (const cell of winners) {
			cell.scaleX = cell.scaleY = 1.16 + 0.05 * beat;
			cell.rotation = 0.05 * Math.sin(t * Math.PI * 4 + cell.reel);
		}
	});
	for (const cell of winners) cell.rotation = 0;
};

/** The money leaves the board before the banner counts it, so the board never gives the total away; the winners stay. */
const hush = async () => {
	if (stateTumble.amount === null) return;
	await animate(200, (t) => (stateTumble.amountPop = 1 - t));
	Object.assign(stateTumble, { dim: 0, amount: null });
	for (const cell of stateTumble.cells) if (cell.lit) Object.assign(cell, { lit: false, scaleX: 1, scaleY: 1 });
};

/** board.calmWin.blast: the winners swell, glow and go off one after the other from the middle of the win outwards. */
const blowUp = async (winners: Cell[], bits: NonNullable<NonNullable<NonNullable<typeof game.board>['calmWin']>['blast']>, colors: Record<string, number>, dimmed: number) => {
	let popped = false;
	const FUSE = 130;
	const CHAIN = 110;
	const total = FUSE + CHAIN + 170;
	const middle = { x: winners.reduce((sum, cell) => sum + cellX(cell.reel), 0) / winners.length, y: winners.reduce((sum, cell) => sum + cell.y, 0) / winners.length };
	const far = (cell: Cell) => Math.hypot(cellX(cell.reel) - middle.x, cell.y - middle.y);
	const most = Math.max(1, ...winners.map(far));
	const due = new Map(winners.map((cell) => [cell.id, FUSE + (CHAIN * far(cell)) / most]));
	const busy = winners.length > 12;
	const jolt = stateTumble.strong ? 9 : 4;
	const y0 = new Map(winners.map((cell) => [cell.id, cell.y]));
	await animate(total, (t) => {
		const now = t * total;
		stateTumble.dim = dimmed * (1 - t);
		stateTumble.amountPop = Math.max(0, 1 - t * 1.6);
		for (const cell of winners) {
			const at = due.get(cell.id)!;
			if (cell.alpha === 0) continue;
			if (now < at) {
				// the fuse: it swells and shivers
				const k = now / at;
				cell.scaleX = cell.scaleY = 1.06 + 0.24 * k * k;
				cell.rotation = Math.sin(now / 9 + cell.id) * 0.09 * k;
				continue;
			}
			cell.alpha = 0;
			// the pop sound goes with the first one
			if (!popped) audio.fx('pop');
			popped = true;
			explode(cell.symbol.name, bits[cell.symbol.name] ?? 'drop', colors[cell.symbol.name] ?? 0xffffff, cellX(cell.reel), y0.get(cell.id)!, SYMBOL_SIZE, SYMBOL_SIZE * (game.board?.symbolScale?.[cell.symbol.name] ?? 1) * 1.15, busy, pace(), game.board?.calmWin?.ground ?? game.board?.winBlast?.ground);
		}
		stateTumble.shake = now < FUSE ? 0 : jolt * (1 - (now - FUSE) / (total - FUSE));
	});
	stateTumble.shake = 0;
	const gone = new Set(winners.map((cell) => cell.id));
	stateTumble.cells = stateTumble.cells.filter((cell) => !gone.has(cell.id));
	Object.assign(stateTumble, { dim: 0, amount: null });
};

/** The winners burst and are gone; the board lights up again. */
const burst = async (positions: Position[]) => {
	// (Gear Jammer: the Big Rig is part of the win but never cleared by it)
	const winners = positions.map(find).filter((cell): cell is Cell => Boolean(cell) && cell!.symbol.name !== 'R');
	for (const rig of rigCells()) rig.lit = false;
	if (sparks) for (const cell of winners) roadFx.burst(cellX(cell.reel), cell.y, SYMBOL_SIZE);
	// the shatter (vfx/cluster-win): the frost goes and each frozen winner breaks into its own pieces of ice, which
	// spin out and fall (game/iceShatter.ts), with a flash, a few lumps of snow and glitter drifting down after. A big
	// cluster breaks into fewer, bigger pieces and throws fewer lumps so the board stays readable. A symbol that cannot
	// break (its picture not ready, "reduce motion") swells and fades the old way.
	const broken = new Set<number>();
	if (snowFx) {
		fx.fadeOut(['glaze', 'crack'], 120);
		const big = winners.length > 8;
		for (const cell of winners) {
			const [x, y] = [cellX(cell.reel), cell.y];
			const size = SYMBOL_SIZE * (game.board?.symbolScale?.[cell.symbol.name] ?? 1) * cell.scaleX;
			fx.flash(x, y, SYMBOL_SIZE * (big ? 0.9 : 1.05), 200);
			if (fx.shatter(cell.symbol.name, x, y, size, big ? 12 : 24)) {
				broken.add(cell.id);
				cell.alpha = 0;
				fx.lumps(x, y, big ? 2 : 4, SYMBOL_SIZE, 0.8);
			} else fx.lumps(x, y, big ? 6 : 10, SYMBOL_SIZE);
			fx.glitter(x, y, 3, SYMBOL_SIZE, 120);
		}
	}
	const dimmed = stateTumble.dim;
	const puff = game.board?.calmWin;
	const free = game.board?.winBlast?.symbols;
	const bits = puff?.blast ?? (free && Object.fromEntries(Object.entries(free).map(([name, [bit]]) => [name, bit])));
	if (bits && canBlast() && !stateShell.skipping && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
		await blowUp(winners, bits, puff?.pop ?? (free ? Object.fromEntries(Object.entries(free).map(([name, [, color]]) => [name, color])) : {}), dimmed);
		return;
	}
	if (bits) audio.fx('pop');
	if (puff) stateTumble.puffs = { t: 0, at: winners.map((cell) => ({ x: cellX(cell.reel), y: cell.y, color: puff.pop?.[cell.symbol.name] ?? 0xffffff, seed: cell.id })) };
	await animate(puff ? 320 : 200, (t) => {
		stateTumble.dim = dimmed * (1 - t);
		stateTumble.amountPop = 1 - t;
		if (stateTumble.puffs) stateTumble.puffs.t = t;
		for (const cell of winners) {
			// a small swell, then it shrinks away inside its puff
			if (puff) {
				cell.scaleX = cell.scaleY = t < 0.3 ? 1.06 + 0.1 * (t / 0.3) : 1.16 * (1 - easeIn((t - 0.3) / 0.7));
				continue;
			}
			if (broken.has(cell.id)) continue;
			cell.scaleX = cell.scaleY = 1.2 + 0.5 * easeOut(t);
			cell.alpha = 1 - easeIn(t);
		}
	});
	stateTumble.puffs = null;
	const gone = new Set(winners.map((cell) => cell.id));
	stateTumble.cells = stateTumble.cells.filter((cell) => !gone.has(cell.id));
	Object.assign(stateTumble, { dim: 0, amount: null });
};

/**
 * After a burst: in each column the symbols left fall to the bottom, the one that waited above
 * falls in first, and the rest of `newSymbols` follow it. `newSymbols[reel][0]` becomes the new
 * symbol waiting above (the Math SDK's order, checked against its books).
 */
const tumble = async (newSymbols: RawSymbol[][]) => {
	const moving: Cell[] = [];
	const moved = new Set<number>();
	for (let reel = 0; reel < numReels; reel += 1) {
		const incoming = newSymbols[reel] ?? [];
		if (!incoming.length) continue;
		const survivors = stateTumble.cells.filter((cell) => cell.reel === reel && cell.symbol.name !== 'R').sort((a, b) => a.row - b.row);
		// (the Big Rigs stand still: the others fall past behind them)
		const slots = Array.from({ length: numRows }, (_, i) => i + 1).filter((row) => !stateTumble.cells.some((cell) => cell.reel === reel && cell.row === row && cell.symbol.name === 'R'));
		const entering = [...incoming.slice(1), topPad[reel]];
		topPad[reel] = incoming[0];
		const fresh = entering.map((symbol, index) => make(symbol, reel, slots[index] ?? index + 1, cellY(index + 1 - entering.length)));
		survivors.forEach((cell, index) => (cell.row = slots[entering.length + index] ?? cell.row));
		for (const cell of survivors) moved.add(cell.id);
		stateTumble.cells.push(...fresh);
	}
	for (const cell of stateTumble.cells)
		if (Math.abs(cell.y - cellY(cell.row)) > 0.5) {
			cell.clip = 'static';
			moving.push(cell);
		}
	await fall(moving, 30, moved);
};

/** The fire multiplier changes: the number jumps. */
/** The music builds with the fire: level 0 at x1 up to level 3 from x25. */
export const musicLevelFor = (mult: number) => (mult >= 25 ? 3 : mult >= 10 ? 2 : mult >= 3 ? 1 : 0);

const setMult = async (value: number, quiet = false) => {
	const rising = value > stateTumble.mult;
	stateTumble.mult = value;
	audio.level(musicLevelFor(value));
	if (rising && !quiet && !stateShell.skipping) audio.fx('multup', Math.min(1.5, 1 + 0.04 * Math.log2(Math.max(1, value))));
	if (quiet || stateShell.skipping) return;
	await animate(220, (t) => (stateTumble.multPulse = Math.sin(t * Math.PI)));
	stateTumble.multPulse = 0;
};

/** Petrol cans shake and their values fly to the fire multiplier. */
const boost = async (cans: (Position & { value: number })[], to: number) => {
	const cells = cans.map((can) => ({ can, cell: find(can) })).filter((entry) => entry.cell);
	for (const { cell } of cells) Object.assign(cell!, { lit: true, clip: 'boost' });
	if (cells.length && !stateShell.skipping) audio.fx('petrol');
	// the can's own clip: its value leaves on the clip's "fire" moment (frame 34 of 60)
	if (stateTumble.animated) await hold(1130);
	else await animate(320, (t) => {
		for (const { cell } of cells) {
			cell!.rotation = 0.16 * Math.sin(t * Math.PI * 6) * (1 - t * 0.3);
			cell!.scaleX = cell!.scaleY = 1 + 0.35 * Math.sin(t * Math.PI);
		}
	});
	stateTumble.boosts = cells.map(({ can, cell }) => ({ id: nextId++, x: cellX(cell!.reel), y: cell!.y, value: can.value, t: 0 }));
	await animate(380, (t) => {
		for (const flying of stateTumble.boosts) flying.t = easeOut(t);
	});
	stateTumble.boosts = [];
	for (const { cell } of cells) Object.assign(cell!, { rotation: 0, scaleX: 1, scaleY: 1, lit: false, clip: 'idle' });
	await setMult(to);
};

/** God of Dice, in the bonus: the bonus dice jump out of their cells, one after the other, into the sign that counts them. */
const grab = async (positions: Position[], count: number) => {
	const cells = positions.map(find).filter((cell): cell is Cell => Boolean(cell));
	const homes = cells.map((cell) => ({ y: cell.y, dx: cell.dx ?? 0 }));
	for (const cell of cells) Object.assign(cell, { lit: true, clip: 'win', wonAt: performance.now() / 1000 });
	audio.fx('grab');
	await animate(340, (t) => {
		cells.forEach((cell, i) => {
			cell.scaleX = cell.scaleY = 1 + 0.4 * easeBack(t);
			cell.rotation = 0.12 * Math.sin(t * Math.PI * 4 + i);
		});
	});
	// "+1 SPIN" is left where each one stood
	stateTumble.gains = cells.map((cell) => ({ id: cell.id, x: cellX(cell.reel), y: cell.y, t: 0 }));
	const LAG = 0.22;
	const whole = 420 + 420 * LAG * (cells.length - 1);
	let counted = 0;
	await animate(whole + 420, (t) => {
		const now = t * (whole + 420);
		cells.forEach((cell, i) => {
			const k = Math.min(1, Math.max(0, (now - i * 420 * LAG) / 420));
			const e = easeIn(k);
			cell.dx = homes[i].dx + (boardMarks.multAt.x - cellX(cell.reel)) * e;
			cell.y = homes[i].y + (boardMarks.multAt.y - homes[i].y) * e - Math.sin(k * Math.PI) * SYMBOL_SIZE * 0.35;
			cell.rotation = e * 9;
			cell.scaleX = cell.scaleY = 1.4 - 1.05 * e;
			cell.alpha = k >= 1 ? 0 : 1;
			if (k >= 1 && counted <= i) {
				counted = i + 1;
				setMult(count - cells.length + counted);
			}
		});
		for (const gain of stateTumble.gains) gain.t = Math.min(1, now / (whole + 420));
	});
	stateTumble.gains = [];
	const gone = new Set(cells.map((cell) => cell.id));
	stateTumble.cells = stateTumble.cells.filter((cell) => !gone.has(cell.id));
};

/** Lights the given cells (scatters on a trigger) and pulses them. */
const flash = async (positions: Position[]) => {
	const cells = positions.map(find).filter((cell): cell is Cell => Boolean(cell));
	// held smaller for the same reason: three to six bonus symbols swelling at once must stay apart and inside the frame
	const strong = game.board?.calmWin?.strong;
	if (strong) Object.assign(stateTumble, { calm: true, strong: true });
	for (const cell of cells) Object.assign(cell, strong ? { lit: true, clip: 'calm', wonAt: performance.now() / 1000 + cell.reel * 0.05 } : { lit: true, clip: 'trigger' }, stateTumble.animated ? { scaleX: 0.7, scaleY: 0.7 } : {});
	await animate(160, (t) => (stateTumble.dim = easeOut(t)));
	// the presents (vfx/bonus-trigger): they shake with a warm glow building behind them, then burst open in a flash
	// with ribbons and a gust of snow, a beat before the bonus card
	const presents = snowFx && !stateShell.skipping;
	if (presents) for (const cell of cells) fx.halo(cellX(cell.reel), cell.y, SYMBOL_SIZE * 1.6, 1500);
	let opened = false;
	const open = () => {
		if (opened || !presents) return;
		opened = true;
		for (const cell of cells) {
			const [x, y] = [cellX(cell.reel), cell.y];
			fx.flash(x, y, SYMBOL_SIZE * 1.8, 300);
			fx.ring(x, y, SYMBOL_SIZE * 1.2, 0, 600);
			fx.ribbons(x, y, 22, SYMBOL_SIZE);
			fx.lumps(x, y, 8, SYMBOL_SIZE, 0.9);
			fx.glitter(x, y, 5, SYMBOL_SIZE, 60);
		}
	};
	if (strong) await animate(strong.trigger ?? 1500, () => {});
	else if (stateTumble.animated) {
		await hold(1300);
		open();
		await hold(1040);
	} else if (presents)
		await animate(1500, (t) => {
			// shake harder as it builds, open at 70%, then settle
			const build = Math.min(1, t / 0.7);
			for (const cell of cells) {
				cell.rotation = t < 0.7 ? 0.05 * build * Math.sin(t * Math.PI * 22 + cell.reel) : 0;
				cell.scaleX = cell.scaleY = t < 0.7 ? 1 + 0.12 * build : 1 + 0.35 * Math.sin(((t - 0.7) / 0.3) * Math.PI) * (1 - (t - 0.7));
			}
			if (t >= 0.7) open();
		});
	else await animate(900, (t) => {
		for (const cell of cells) cell.scaleX = cell.scaleY = 1 + 0.3 * Math.abs(Math.sin(t * Math.PI * 3)) * (1 - t * 0.3);
	});
	for (const cell of cells) cell.rotation = 0;
	await animate(160, (t) => (stateTumble.dim = 1 - t));
	for (const cell of cells) Object.assign(cell, { lit: false, scaleX: 1, scaleY: 1, clip: 'idle' });
	stateTumble.dim = 0;
	if (strong) Object.assign(stateTumble, { calm: false, strong: false });
};

/**
 * The scatter template's bombs: a winning sequence has ended with bombs on the board. They light up and their values
 * fly into the win in the middle of the board, which jumps from `from` to `to`. In free spins the values fly to the
 * bomb total on the sign first, and the total multiplies the win.
 */
/**
 * He throws at the board (game.character.throw): a snowball arcs from his hand to each cell, a beat apart, and `onHit`
 * runs as each one lands. Board places come from the board's box on the screen (--board-* on the shell).
 */
const throwAt = async (cells: Cell[], onHit: (cell: Cell) => void) => {
	const aim = game.character.throw;
	const clip = document.querySelector<HTMLElement>('.character video, .character img');
	const root = document.querySelector<HTMLElement>('.stage');
	const shell = document.querySelector<HTMLElement>('.dnl');
	const hand = clip?.getBoundingClientRect();
	if (!aim || !root || !shell || !hand?.width) {
		cells.forEach(onHit);
		return;
	}
	const origin = root.getBoundingClientRect();
	const css = getComputedStyle(shell);
	const px = (name: string) => parseFloat(css.getPropertyValue(name)) || 0;
	const [left, top, width, height] = [px('--board-left'), px('--board-top'), px('--board-width'), px('--board-height')];
	const x0 = hand.left - origin.left + aim.from[0] * hand.width;
	const y0 = hand.top - origin.top + aim.from[1] * hand.height;
	const ms = Math.round(420 * stateShellDerived.pace());
	const gap = Math.round(150 * stateShellDerived.pace());
	// with a throw clip he winds up and throws overhand: the first ball leaves his hand on the clip's release moment,
	// any others follow in a quick flurry
	if (aim.clip && aim.releaseMs && !stateShell.skipping) {
		if (characterThrow.run) await characterThrow.run(aim.releaseMs);
		else {
			// the iPhone pictures: his throw picture, the release on a timer
			stateShellDerived.react('throw');
			await new Promise((resolve) => setTimeout(resolve, aim.releaseMs));
		}
	}
	await Promise.all(
		cells.map(
			(cell, i) =>
				new Promise<void>((resolve) =>
					setTimeout(() => {
						const id = nextId++;
						const x1 = left + ((cell.reel + 0.5) / numReels) * width;
						const y1 = top + ((cell.row - 0.5) / numRows) * height;
						let done = false;
						const hit = () => {
							if (done) return;
							done = true;
							throwHits.delete(id);
							stateShell.throws = stateShell.throws.filter((other) => other.id !== id);
							onHit(cell);
							resolve();
						};
						// the throw's animation calls it as it lands; a long backstop in case it never runs
						throwHits.set(id, hit);
						stateShell.throws = [...stateShell.throws, { id, x0, y0, x1, y1, ms }];
						setTimeout(hit, ms + 2500);
					}, i * gap),
				),
		),
	);
};

/**
 * The flying values go on their way (vfx/multi-collect): with board.winFx 'snow' each leaves a trail of snow puffs,
 * and where they land the snow bursts with a frost ring. The path is the one the board draws (TumbleBoard).
 */
const flyWithTrail = async (ms: number) => {
	const where = (flying: (typeof stateTumble.boosts)[number]) => {
		const from = flying.fromSign ? boardMarks.multAt : flying;
		const to = flying.to ?? boardMarks.multAt;
		return { x: from.x + (to.x - from.x) * flying.t, y: from.y + (to.y - from.y) * flying.t - Math.sin(flying.t * Math.PI) * SYMBOL_SIZE * 0.5, to };
	};
	let lastPuff = 0;
	await animate(ms, (t) => {
		for (const flying of stateTumble.boosts) flying.t = easeOut(t);
		if (!snowFx || t - lastPuff < 0.06) return;
		lastPuff = t;
		for (const flying of stateTumble.boosts) {
			const at = where(flying);
			fx.trail(at.x, at.y, SYMBOL_SIZE);
		}
	});
	if (snowFx) {
		// several values land on one spot: one burst there, a little bigger for each
		const landed = new Map<string, { x: number; y: number; n: number }>();
		for (const flying of stateTumble.boosts) {
			const { to } = where(flying);
			const key = `${Math.round(to.x)},${Math.round(to.y)}`;
			const spot = landed.get(key) ?? { x: to.x, y: to.y, n: 0 };
			spot.n += 1;
			landed.set(key, spot);
		}
		for (const { x, y, n } of landed.values()) {
			fx.flash(x, y, SYMBOL_SIZE * (1.2 + 0.1 * Math.min(6, n)), 220);
			fx.ring(x, y, SYMBOL_SIZE * 1.3, 0, 560);
			fx.lumps(x, y, Math.min(14, 6 + n * 2), SYMBOL_SIZE, 0.7);
		}
	}
	stateTumble.boosts = [];
};

const blast = async (bombs: (Position & { value: number })[], from: number, to: number, total: number | null) => {
	const cells = bombs.map((bomb) => ({ bomb, cell: find(bomb) })).filter((entry) => entry.cell);
	const middle = { x: (SYMBOL_SIZE * numReels) / 2, y: (SYMBOL_SIZE * numRows) / 2 };
	if (stateShell.skipping) {
		if (total !== null) stateTumble.mult = total;
		return;
	}
	for (const { cell } of cells) Object.assign(cell!, { lit: true, clip: 'boost' });
	Object.assign(stateTumble, { calm: false, strong: false });
	stateTumble.amount = from;
	stateTumble.amountAt = middle;
	// a game without its own bomb sound bursts them on the wild slot (Snowball Brawl: a snowball smash)
	if (!audio.fx('petrol')) audio.play('sfx.wildland');
	await animate(200, (t) => {
		stateTumble.dim = easeOut(t);
		stateTumble.amountPop = easeOut(t);
	});
	if (stateTumble.animated) await hold(700);
	else await animate(420, (t) => {
		for (const { cell } of cells) {
			cell!.rotation = 0.14 * Math.sin(t * Math.PI * 6) * (1 - t * 0.3);
			cell!.scaleX = cell!.scaleY = 1 + 0.32 * Math.sin(t * Math.PI);
		}
	});
	stateTumble.boosts = cells.map(({ bomb, cell }) => ({
		id: nextId++, x: cellX(cell!.reel), y: cell!.y, value: bomb.value, t: 0, text: `x${bomb.value}`, to: total === null ? middle : undefined,
	}));
	await flyWithTrail(420);
	for (const { cell } of cells) Object.assign(cell!, { rotation: 0, scaleX: 1, scaleY: 1, lit: false, clip: 'idle' });
	if (total !== null) {
		await setMult(total);
		// the total leaves the sign for the win
		stateTumble.boosts = [{ id: nextId++, x: MULT_AT.x, y: MULT_AT.y, value: total, t: 0, text: `x${total}`, to: middle, fromSign: true }];
		await flyWithTrail(360);
	}
	audio.fx('multup', 1.1);
	stateTumble.amount = to;
	await animate(260, (t) => (stateTumble.amountPop = 1 + 0.35 * Math.sin(t * Math.PI)));
	stateTumble.amountPop = 1;
	await wait(650);
	await animate(200, (t) => {
		stateTumble.dim = 1 - t;
		stateTumble.amountPop = 1 - t;
	});
	Object.assign(stateTumble, { dim: 0, amount: null });
};

// ---- Gear Jammer (board.hitch) ----
/** The number slams up big over the darkened board. */
const slam = async (text: string, blue = false) => {
	if (stateShell.skipping) return;
	stateTumble.slam = { text, t: 0, blue };
	await animate(780, (t) => {
		if (stateTumble.slam) stateTumble.slam.t = t;
		stateTumble.dim = Math.min(1, t * 8, (1 - t) * 6);
	});
	Object.assign(stateTumble, { slam: null, dim: 0 });
};

type HitchEvent = { loads: (Position & { value: number; rig: number })[]; rigs: { id: number; start: number; total: number; cells: Position[] }[]; nitro: boolean };
/** A Big Rig that has reached 2x2 swells up where it stands, over its neighbours (its number stays on it). */
const grow = async (cell: Cell, spots: Position[]) => {
	const from = rigAt(cell);
	const [reel, row] = [Math.min(...spots.map((spot) => spot.reel)), Math.min(...spots.map((spot) => spot.row))];
	const inside = (each: Cell) => spots.some((spot) => spot.reel === each.reel && spot.row === each.row);
	const under = stateTumble.cells.filter((each) => each.symbol.name !== 'R' && inside(each));
	Object.assign(cell, { reel, row, span: 2, dx: 0, y: cellY(row) });
	const to = rigAt(cell);
	const quiet = stateShell.skipping;
	if (!quiet) {
		if (!audio.fx('grow')) audio.play('sfx.wildland', 0.8);
		await animate(380, (t) => {
			const e = Math.max(0, easeBack(t));
			cell.dx = (from.x - to.x) * (1 - Math.min(1, e));
			cell.y = cellY(row) + (from.y - to.y) * (1 - Math.min(1, e));
			cell.scaleX = cell.scaleY = 0.5 + 0.5 * e;
			for (const each of under) each.scaleX = each.scaleY = 1 - 0.7 * Math.min(1, t * 1.4);
			stateTumble.shake = 16 * Math.sin(t * Math.PI);
		});
		if (sparks) {
			roadFx.flash(to.x, to.y, SYMBOL_SIZE * 2.4);
			roadFx.sparks(to.x, to.y, 22, SYMBOL_SIZE * 1.4);
		}
	}
	stateTumble.shake = 0;
	Object.assign(cell, { dx: 0, y: cellY(row), scaleX: 1, scaleY: 1 });
	const gone = new Set(under.map((each) => each.id));
	const ghosts = spots.filter((spot) => spot.reel !== reel || spot.row !== row).map((spot) => ({ ...make({ name: 'R', wild: true }, spot.reel, spot.row, cellY(spot.row), 'idle'), ghost: true, span: 2, rig: cell.rig }));
	stateTumble.cells = [...stateTumble.cells.filter((each) => !gone.has(each.id)), ...ghosts];
};

/** Each Big Rig throws a chain to the loaded wilds nearest to it, their numbers ride back along the chains and add up on it,
 *  and NITRO then doubles it. The loaded wilds stay behind as plain wilds; a rig that reaches x20 takes up 2x2 at once. */
const hitch = async (event: HitchEvent, tick: (total: number) => void) => {
	const rigs = event.rigs.map((rig) => ({ rig, total: rig.start, cell: rigCells().find((cell) => cell.rig === rig.id) })).filter((entry): entry is { rig: HitchEvent['rigs'][number]; total: number; cell: Cell } => Boolean(entry.cell));
	const cells = event.loads.map((load) => ({ load, cell: find(load) })).filter((entry): entry is { load: HitchEvent['loads'][number]; cell: Cell } => Boolean(entry.cell));
	const show = () => {
		for (const { cell, total } of rigs) cell.symbol = { ...cell.symbol, multiplier: total };
		tick(rigs.reduce((sum, { total }) => sum + total, 0));
	};
	const finish = async () => {
		for (const entry of rigs) entry.total = entry.rig.total;
		show();
		for (const { cell, rig } of rigs) if (rig.cells.length === 4 && (cell.span ?? 1) === 1) {
			await grow(cell, rig.cells);
			// he laughs at the size of it
			if (!stateShell.skipping && audio.fx('laugh')) stateShellDerived.react('win');
		}
	};
	// (a press this spin goes straight to the sum: the chains are not thrown)
	if (!rigs.length || stateShell.skipping || stateShell.hurry) {
		for (const { cell } of cells) cell.symbol = { name: 'P', wild: true };
		return finish();
	}
	// it revs while it pulls (its own clip)
	for (const { cell } of rigs) Object.assign(cell, { lit: true, clip: 'boost' });
	if (cells.length) {
		for (const { cell } of cells) cell.lit = true;
		stateTumble.hitch = {
			links: cells.map(({ load, cell }) => {
				const home = rigAt(rigs.find(({ rig }) => rig.id === load.rig)!.cell);
				return { id: cell.id, rx: home.x, ry: home.y, x: cellX(cell.reel), y: cell.y, value: load.value, reach: 0, ride: 0 };
			}),
		};
		if (!stateShell.skipping) audio.fx('chain');
		await animate(260, (t) => {
			stateTumble.dim = easeOut(t);
			for (const link of stateTumble.hitch!.links) link.reach = easeOut(t);
		});
		if (sparks) for (const { cell } of cells) roadFx.sparks(cellX(cell.reel), cell.y, 5, SYMBOL_SIZE);
		// one after another, closer together the more there are, so a full board never drags
		const [ride, gap] = [300, Math.min(230, 900 / cells.length)];
		const home = new Set<number>();
		const length = ride + gap * (cells.length - 1) + 260;
		const bumps = new Map<number, number>();
		await animate(length, (t) => {
			const now = t * length;
			stateTumble.hitch!.links.forEach((link, i) => {
				link.ride = Math.min(1, Math.max(0, (now - i * gap) / ride)) ** 1.4;
				if (link.ride > 0 && cells[i].cell.symbol.name === 'W') cells[i].cell.symbol = { name: 'P', wild: true };
				if (link.ride < 1 || home.has(link.id)) return;
				home.add(link.id);
				const mine = rigs.find(({ rig }) => rig.id === cells[i].load.rig)!;
				bumps.set(mine.rig.id, now);
				mine.total += link.value;
				show();
				if (sparks) roadFx.sparks(link.rx, link.ry, 6, SYMBOL_SIZE);
				const step = Math.min(1.7, 1 + 0.08 * home.size);
				if (!audio.fx('climb', step)) audio.play('sfx.click', step);
			});
			for (const { rig, cell } of rigs) cell.scaleX = cell.scaleY = 1 + 0.16 * Math.max(0, 1 - (now - (bumps.get(rig.id) ?? -1e4)) / 220);
		});
		for (const { cell } of cells) Object.assign(cell, { lit: false, symbol: { name: 'P', wild: true } });
		stateTumble.hitch = null;
	}
	if (event.nitro) {
		audio.fx('nitro');
		await animate(420, (t) => {
			for (const { cell } of rigs) {
				cell.rotation = 0.07 * Math.sin(t * Math.PI * 10) * (1 - t * 0.4);
				cell.scaleX = cell.scaleY = 1 + 0.3 * t;
			}
		});
		for (const entry of rigs) entry.total = entry.rig.total;
		show();
		await animate(180, (t) => {
			for (const { cell } of rigs) cell.scaleX = cell.scaleY = 1.3 - 0.3 * easeOut(t);
		});
	}
	for (const { cell } of rigs) Object.assign(cell, { lit: false, clip: 'idle', scaleX: 1, scaleY: 1, rotation: 0 });
	stateTumble.dim = 0;
	await finish();
	const total = rigs.reduce((sum, entry) => sum + entry.total, 0);
	// the bigger the number, the harder the foot goes down (game.road)
	if (game.road && total >= 10) rush(total >= 30 ? 3 : total >= 15 ? 2 : 1, total >= 30 ? 2200 : 1300);
	if (total >= 10) await slam(`x${total}`, event.nitro);
};

/** TOW HOOK: chains fly up out of the cab to these cells, each turns into a loaded wild as the hook bites, and the chains reel back in. */
const tow = async (loads: (Position & { value: number })[]) => {
	const as = (value: number): RawSymbol => ({ name: 'W', wild: true, multiplier: value });
	const cells = loads.map((load) => ({ load, cell: find(load) })).filter((entry) => entry.cell);
	if (stateShell.skipping || stateShell.hurry) return cells.forEach(({ load, cell }) => (cell!.symbol = as(load.value)));
	const { x, y } = boardMarks.cab;
	audio.fx('chain');
	stateTumble.hitch = { links: cells.map(({ load, cell }) => ({ id: cell!.id, rx: x, ry: y, x: cellX(cell!.reel), y: cell!.y, value: load.value, reach: 0, ride: 0 })) };
	await animate(300, (t) => {
		for (const link of stateTumble.hitch!.links) link.reach = easeOut(t);
	});
	audio.play('sfx.wildland');
	for (const { load, cell } of cells) {
		cell!.symbol = as(load.value);
		if (sparks) roadFx.flash(cellX(cell!.reel), cell!.y, SYMBOL_SIZE * 1.3), roadFx.sparks(cellX(cell!.reel), cell!.y, 10, SYMBOL_SIZE);
	}
	await animate(320, (t) => {
		for (const link of stateTumble.hitch!.links) link.reach = 1 - easeIn(t);
		for (const { cell } of cells) cell!.scaleX = cell!.scaleY = 1 + 0.35 * Math.sin(t * Math.PI);
	});
	for (const { cell } of cells) cell!.scaleX = cell!.scaleY = 1;
	stateTumble.hitch = null;
};

/** The blast of the horn runs out from the cab across the board. */
const honkWaves = () => {
	if (!sparks) return;
	const { x, y } = boardMarks.cab;
	for (let i = 0; i < 4; i += 1) roadFx.wave(x, y, SYMBOL_SIZE * numReels * 2.1, i * 130);
};

/** TOW HOOK and FULL LOAD: these cells become something else, one after the other. */
const change = async (positions: Position[], to: (position: Position, index: number) => RawSymbol, sound?: string) => {
	const cells = positions.map((position, index) => ({ cell: find(position), symbol: to(position, index) })).filter((entry) => entry.cell);
	if (stateShell.skipping) return cells.forEach(({ cell, symbol }) => (cell!.symbol = symbol));
	const own = sound ? audio.fx(sound) : false;
	const [each, gap] = [260, Math.min(120, 520 / Math.max(1, cells.length))];
	const length = each + gap * (cells.length - 1);
	const done = new Set<number>();
	await animate(length, (t) =>
		cells.forEach(({ cell, symbol }, i) => {
			const k = Math.min(1, Math.max(0, (t * length - i * gap) / each));
			if (k > 0.35 && !done.has(i)) {
				done.add(i);
				cell!.symbol = symbol;
				if (!own && i % 2 === 0) audio.play('sfx.reelstop', 0.9 + 0.05 * i);
			}
			// the old one is knocked flat, the new one drops in from above it with a squash
			cell!.scaleX = k < 0.35 ? 1 + k * 0.7 : 1.25 - 0.25 * easeOut((k - 0.35) / 0.65);
			cell!.scaleY = k < 0.35 ? 1 - k * 2.2 : 0.7 + 0.3 * easeBack((k - 0.35) / 0.65);
			cell!.y = cellY(cell!.row) - (k < 0.35 ? 0 : SYMBOL_SIZE * 0.45 * (1 - easeOut((k - 0.35) / 0.65)));
		}),
	);
	for (const { cell } of cells) Object.assign(cell!, { scaleX: 1, scaleY: 1, y: cellY(cell!.row) });
};

/** AIR HORN: the whole board shakes and these symbols rattle, then the tumble that follows throws them off. */
const rattle = async (positions: Position[]) => {
	const cells = positions.map(find).filter((cell): cell is Cell => Boolean(cell));
	if (stateShell.skipping) return;
	await animate(620, (t) => {
		stateTumble.shake = 9 * Math.sin(t * Math.PI);
		for (const cell of cells) {
			cell.rotation = 0.16 * Math.sin(t * Math.PI * 14 + cell.reel * 2 + cell.row) * Math.min(1, t * 3);
			cell.scaleX = cell.scaleY = 1 + 0.12 * t;
		}
	});
	stateTumble.shake = 0;
	for (const cell of cells) cell.rotation = 0;
};

/** The super bonus symbols light up on their own before their prize is shown. */
const superFlash = (positions: Position[]) => flash(positions);

export const tumbleBoard = { settle, clear, restore, drop, win, burst, tumble, hush, setMult, boost, grab, flash, wait, blast, superFlash, hitch, change, rattle, slam, park, tow, honk: honkWaves };
