// Dumpster Fire: what every symbol's win shares. The template's win is kept for its part swings, waves and
// sparkles; its body move is re-keyed (two pulses and a rock in place of one long hold; no drop below rest
// size), the shine sweep is taken out (it read as a blotch on small flat art) and the glow breathes with the pulses.
import { Clip, ease } from '../../src/author/clip.ts';

type Loose = { tracks: Map<string, unknown>; sequences: { slot: string }[] };
export const drop = (c: Clip, ...ids: string[]) => {
	const l = c as unknown as Loose;
	for (const id of ids) for (const k of [...l.tracks.keys()]) if (k === id || k.startsWith(`${id}:`)) l.tracks.delete(k);
};
export const noShine = (c: Clip) => {
	const l = c as unknown as Loose;
	drop(c, 'slot:shine');
	for (let i = l.sequences.length - 1; i >= 0; i--) if (l.sequences[i].slot === 'shine') l.sequences.splice(i, 1);
};

/** The body of a win: dip, pop past size, settle high, a second and third smaller pulse with a rock, ease home. */
export const winBody = (win: Clip, H: number, rock = 4) => {
	drop(win, 'bone:main:scale', 'bone:main:translate', 'bone:main:rotate', 'slot:glow:alpha');
	noShine(win);
	win.bone('main').s(0, 1).s(3, 0.95, ease.in).s(8, 1.21, ease.out).s(13, 1.12, ease.inOut).s(21, 1.18, ease.inOut).s(29, 1.11, ease.inOut).s(37, 1.15, ease.inOut).s(45, 1.1, ease.inOut).s(54, 1, ease.inOut).s(60, 1);
	win.bone('main').move(0, 0, 0).move(3, 0, -H * 0.01, ease.in).move(8, 0, H * 0.04, ease.out).move(45, 0, H * 0.03, ease.inOut).move(54, 0, 0, ease.inOut).move(60, 0, 0);
	win.bone('main').rotate(0, 0).rotate(8, 0).rotate(14, -rock, ease.inOut).rotate(23, rock, ease.inOut).rotate(32, -rock * 0.7, ease.inOut).rotate(41, rock * 0.45, ease.inOut).rotate(52, 0, ease.inOut).rotate(60, 0);
	win.slot('glow').alpha(0, 0).alpha(8, 0.7, ease.out).alpha(13, 0.35, ease.inOut).alpha(21, 0.6, ease.inOut).alpha(29, 0.3, ease.inOut).alpha(37, 0.5, ease.inOut).alpha(45, 0.25, ease.inOut).alpha(56, 0, ease.inOut).alpha(60, 0);
};
