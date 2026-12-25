// Gear Jammer's road (game.road): how fast it runs, and what the trucker is calling out. The road never stops; it speeds up as
// the reels spin and as the Big Rig's number grows (stateTumble.mult), and in the bonus. Drawn by shell/Road.svelte.
import { stateTumble } from './stateTumble.svelte';
import { stateShell } from '../shell/stateShell.svelte';

export type SpecialKind = 'horn' | 'nitro' | 'hook' | 'load' | 'convoy';

export const stateRoad = $state({
	/** the special spin being called, while its card is up (shell/RoadCall.svelte) */
	call: null as null | { kind: SpecialKind; key: number },
	/** counts the bumps: the cab jumps on each one */
	kick: 0,
	/** blue flame from the stacks and a rush of speed until this time (performance.now) */
	nitroUntil: 0,
	/** the horn is blowing until this time */
	hornUntil: 0,
});

/** The speed the road is heading for, in road units a frame at 30 frames a second. */
export const roadGoal = (now: number) => {
	const spinning = stateShell.canStop ? 4 : 0;
	const number = stateTumble.mult > 1 ? Math.min(28, 6 * Math.log2(stateTumble.mult)) : 0;
	return 9 + spinning + number + (stateShell.scene === 'bonus' ? 9 : 0) + (now < stateRoad.nitroUntil ? 34 : 0);
};
