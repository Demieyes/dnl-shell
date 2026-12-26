// Gear Jammer's road (game.road): how fast it runs, and what the truck is up to. The road never stops; it speeds up as
// the reels spin and as the Big Rig's number grows (stateTumble.mult), and in the bonus. Drawn by shell/Road.svelte.
import { stateTumble } from './stateTumble.svelte';
import { stateShell } from '../shell/stateShell.svelte';

export type SpecialKind = 'horn' | 'nitro' | 'hook' | 'load' | 'convoy';

export const stateRoad = $state({
	/** the special spin that is starting: the truck acts it out (shell/Road.svelte) */
	act: null as null | { kind: SpecialKind; at: number },
	/** counts the bumps: the cab jumps on each one */
	kick: 0,
	/** blue flame from the stacks and a rush of speed until this time (performance.now) */
	nitroUntil: 0,
	/** the horn is blowing until this time */
	hornUntil: 0,
	/** where the cab stands on the screen, in pixels: the change of scene starts from there (shell/Wipe.svelte) */
	cab: { left: 0, top: 0, width: 0, height: 0 },
	/** the truck puts its foot down (Dylan, 25 Dec 2026: "the truck moving faster at times too with the big hits"): from, until, how hard 1 to 3 */
	rush: { at: -1e6, until: -1e6, power: 0 },
});

/** Foot down for a while. A harder or longer one takes over from what is running; a weaker one never cuts it short. */
export const rush = (power: number, ms: number) => {
	if (stateShell.skipping) return;
	const now = performance.now();
	const { until, power: running, at } = stateRoad.rush;
	const on = now < until;
	stateRoad.rush = { at: on ? at : now, until: Math.max(on ? until : 0, now + ms), power: on ? Math.max(running, power) : power };
	if (!on || power > running) stateRoad.kick += 1;
};
/** 0 to 1: how far the foot is down now (quick on, slower off), times the power it was asked with */
export const rushing = (now: number) => {
	const { at, until, power } = stateRoad.rush;
	const on = Math.min(1, Math.max(0, (now - at) / 260));
	const off = Math.min(1, Math.max(0, (until + 500 - now) / 500));
	return on * (2 - on) * off * off * (3 - 2 * off) * (power / 3);
};

/** The speed the road is heading for, in road units a frame at 30 frames a second. */
export const roadGoal = (now: number) => {
	const spinning = stateShell.canStop ? 4 : 0;
	const number = stateTumble.mult > 1 ? Math.min(28, 6 * Math.log2(stateTumble.mult)) : 0;
	return 9 + spinning + number + (stateShell.scene === 'bonus' ? 9 : 0) + (now < stateRoad.nitroUntil ? 34 : 0) + 62 * rushing(now);
};
