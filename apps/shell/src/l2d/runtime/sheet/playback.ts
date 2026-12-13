// The clock of the sheet player: which clip, which frame, what fires. No drawing here, so it is tested
// on its own and shared by both sheet kinds. MIT, our own code.
//
// - play(clip): start now, from the first frame.
// - handOff(clip): start at the current clip's next rest frame (a frame identical to the rest pose),
//   so nothing pops: a looping idle hands off when it next passes its rest frame, a one-shot when it
//   ends (its last frame is its rest). Nothing playing, or no rest frame at all: at the clip's end.
// - loop or once, speed (time scale), keyed events, complete (each time a clip reaches its end) and
//   start callbacks. Callbacks are synchronous and guarded: a throwing listener never stops playback.

import type { SheetClip, SheetEvent } from './format';

export interface PlayOptions {
	loop?: boolean;
	/** Time scale (1 = as authored). */
	speed?: number;
}

export interface PlaybackListener {
	start?(clip: string): void;
	event?(event: SheetEvent, clip: string): void;
	/** The clip reached its end (once per loop for a looping clip). */
	complete?(clip: string): void;
}

interface Current {
	name: string;
	clip: SheetClip;
	loop: boolean;
	speed: number;
	/** Seconds since the clip started, within one pass. */
	time: number;
	done: boolean;
}

export class SheetPlayback {
	private cur: Current | null = null;
	private pending: { name: string; opts: PlayOptions } | null = null;
	private readonly listeners: PlaybackListener[] = [];
	/** Multiplies every clip's speed. */
	timeScale = 1;

	constructor(
		readonly clips: Readonly<Record<string, SheetClip>>,
		readonly fps: number,
	) {}

	addListener(l: PlaybackListener): void {
		this.listeners.push(l);
	}

	removeListener(l: PlaybackListener): void {
		const i = this.listeners.indexOf(l);
		if (i >= 0) this.listeners.splice(i, 1);
	}

	get clip(): string | null {
		return this.cur?.name ?? null;
	}

	/** The clip waiting for a hand-off, if any. */
	get next(): string | null {
		return this.pending?.name ?? null;
	}

	get playing(): boolean {
		return !!this.cur && !this.cur.done;
	}

	/** The frame shown now (index into the current clip's frames). */
	get frame(): number {
		const c = this.cur;
		if (!c) return 0;
		return frameAt(c, this.fps);
	}

	private clipOf(name: string): SheetClip {
		const clip = this.clips[name];
		if (!clip) throw new Error(`llm2d sheet: no clip "${name}"; have: ${Object.keys(this.clips).join(', ')}`);
		return clip;
	}

	/** Start a clip now. */
	play(name: string, opts: PlayOptions = {}): void {
		this.pending = null;
		this.begin(name, opts, 0);
	}

	/** Start a clip at the current one's next rest frame (now, if nothing is playing). */
	handOff(name: string, opts: PlayOptions = {}): void {
		this.clipOf(name);
		const c = this.cur;
		// Nothing playing, a one-shot finished, or the rest frame showing right now: no need to wait.
		if (!c || c.done || (c.loop && c.clip.rest.includes(frameAt(c, this.fps)))) return this.play(name, opts);
		this.pending = { name, opts };
	}

	/** Change the current clip's loop or speed without restarting it. */
	set(opts: PlayOptions): void {
		if (!this.cur) return;
		if (opts.loop !== undefined) this.cur.loop = opts.loop;
		if (opts.speed !== undefined) this.cur.speed = opts.speed;
	}

	private begin(name: string, opts: PlayOptions, time: number): void {
		this.cur = { name, clip: this.clipOf(name), loop: opts.loop ?? false, speed: opts.speed ?? 1, time: 0, done: false };
		this.emit((l) => l.start?.(name));
		this.fire(this.cur, -1, 0);
		if (time > 0) this.advance(time);
	}

	/** Advance by `delta` seconds of wall time. */
	update(delta: number): void {
		if (!this.cur || delta <= 0) return;
		this.advance(delta * this.timeScale * this.cur.speed);
	}

	private advance(dt: number): void {
		// Bounded: each pass ends at an end, a hand-off or the time left; very large steps loop at most a few times.
		for (let guard = 0; dt > 1e-12 && this.cur && guard < 64; guard++) {
			const c = this.cur;
			if (c.done) {
				if (this.pending) {
					const p = this.pending;
					this.pending = null;
					this.begin(p.name, p.opts, dt);
				}
				return;
			}
			const fps = this.fps;
			const span = c.loop ? (c.clip.seamless ? c.clip.length - 1 : c.clip.length) / fps : (c.clip.length - 1) / fps;
			// A hand-off waits for the next rest frame ahead (a one-shot's end is its rest).
			if (this.pending && c.loop) {
				const at = nextRest(c, fps, span);
				if (at !== null && c.time + dt >= at - 1e-9) {
					this.fire(c, c.time, at);
					const rest = dt - (at - c.time);
					const p = this.pending;
					this.pending = null;
					this.begin(p.name, p.opts, Math.max(0, rest));
					return;
				}
			}
			const end = c.time + dt;
			if (end < span - 1e-9) {
				this.fire(c, c.time, end);
				c.time = end;
				return;
			}
			// Reached the end of a pass.
			this.fire(c, c.time, span + 1e-9);
			dt = end - span;
			this.emit((l) => l.complete?.(c.name));
			if (this.cur !== c) return; // a listener started another clip
			if (c.loop && span > 0) {
				c.time = 0;
				this.fire(c, -1, 0);
				continue;
			}
			c.time = span;
			c.done = true;
			if (this.pending) {
				const p = this.pending;
				this.pending = null;
				this.begin(p.name, p.opts, dt);
			}
			return;
		}
	}

	/** Fire events keyed in (from, to] seconds (from = -1: those at the very start). */
	private fire(c: Current, from: number, to: number): void {
		const f0 = from * this.fps;
		const f1 = to * this.fps;
		for (const e of c.clip.events) if ((from < 0 ? e.frame <= f1 + 1e-9 && e.frame <= 1e-9 : e.frame > f0 + 1e-9 && e.frame <= f1 + 1e-9)) this.emit((l) => l.event?.(e, c.name));
	}

	private emit(fn: (l: PlaybackListener) => void): void {
		for (const l of this.listeners.slice()) {
			try {
				fn(l);
			} catch (e) {
				console.error(e);
			}
		}
	}
}

function frameAt(c: Current, fps: number): number {
	const n = c.clip.length;
	if (c.done) return n - 1;
	const f = Math.floor(c.time * fps + 1e-6);
	return Math.min(f, n - 1);
}

/** Seconds into the pass of the next rest frame strictly after now (or the pass's end), or null. */
function nextRest(c: Current, fps: number, span: number): number | null {
	const now = Math.floor(c.time * fps + 1e-6);
	const passFrames = Math.round(span * fps);
	for (const r of c.clip.rest) if (r > now && r < passFrames) return r / fps;
	// The pass's end is the first frame again: a rest if frame 0 is one.
	if (c.clip.rest.length === 0 || c.clip.rest.includes(0) || (c.clip.seamless && c.clip.rest.includes(c.clip.length - 1))) return span;
	// Rest frames only behind us: the first one in the next pass.
	return span + Math.min(...c.clip.rest) / fps;
}
