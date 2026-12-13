// Animation state: what plays on each track, crossfades between animations, queues and events.
//
// Track 0 is the base: every frame it starts from the setup pose. When an animation replaces another
// with a mix duration, both are posed and blended by the mix's progress (rotations the short way
// round); attachments and draw order switch to the new animation at once. Higher tracks layer on top:
// only the properties they key are blended in, by their entry's alpha.

import { Animation, type SkeletonEvent, clock } from './animation';
import { wrapDeg } from './math';
import type { Skeleton } from './skeleton';
import type { IkConstraint, PathConstraint, PhysicsConstraint, TransformConstraint } from './constraints';

export interface StateListener {
	start?(entry: TrackEntry): void;
	interrupt?(entry: TrackEntry): void;
	end?(entry: TrackEntry): void;
	complete?(entry: TrackEntry): void;
	event?(entry: TrackEntry, event: SkeletonEvent): void;
}

const EMPTY = new Animation('<empty>', [], 0);

export class TrackEntry {
	/** Seconds since the entry started playing (unwrapped). */
	trackTime = 0;
	/** trackTime at the last apply, for events; -1 before the first. */
	lastTime = -1;
	timeScale = 1;
	/** Weight on tracks above 0. */
	alpha = 1;
	/** Seconds the queued entry waits after the previous one started. */
	delay = 0;
	mixDuration = 0;
	mixTime = 0;
	mixingFrom: TrackEntry | null = null;
	next: TrackEntry | null = null;
	listener: StateListener | null = null;
	started = false;
	ended = false;

	constructor(
		readonly track: number,
		readonly animation: Animation,
		public loop: boolean,
	) {}

	/** Time inside the animation: wrapped when looping, held at the end otherwise. */
	get animationTime(): number {
		const d = this.animation.duration;
		if (this.loop && d > 0) return this.trackTime % d;
		return Math.min(this.trackTime, d);
	}

	get isComplete(): boolean {
		return !this.loop && this.trackTime >= this.animation.duration;
	}
}

export class AnimationStateData {
	defaultMix = 0;
	private readonly mixes = new Map<string, number>();

	setMix(from: string, to: string, duration: number): void {
		this.mixes.set(from + '\u0000' + to, duration);
	}

	getMix(from: Animation, to: Animation): number {
		return this.mixes.get(from.name + '\u0000' + to.name) ?? this.defaultMix;
	}
}

type NoticeKind = keyof StateListener;

export class AnimationState {
	readonly tracks: (TrackEntry | null)[] = [];
	readonly listeners: StateListener[] = [];
	timeScale = 1;
	/** Counts changes of what plays (an entry set, started from the queue or cleared). */
	version = 0;
	// Pending notices, as parallel lists drained from `noticeHead` (no allocation once grown).
	private readonly noticeKinds: NoticeKind[] = [];
	private readonly noticeEntries: TrackEntry[] = [];
	private readonly noticeEvents: (SkeletonEvent | null)[] = [];
	private noticeCount = 0;
	private noticeHead = 0;
	private readonly events: SkeletonEvent[] = [];
	private readonly poses: Pose[] = [];
	/** Seconds the current update advances by (a field, so it is not boxed on every call). */
	private step = 0.5;

	constructor(
		readonly skeletonData: { findAnimation(name: string): Animation | undefined },
		readonly data = new AnimationStateData(),
	) {}

	addListener(l: StateListener): void {
		this.listeners.push(l);
	}

	removeListener(l: StateListener): void {
		const i = this.listeners.indexOf(l);
		if (i >= 0) this.listeners.splice(i, 1);
	}

	private resolve(anim: Animation | string): Animation {
		if (typeof anim !== 'string') return anim;
		const a = this.skeletonData.findAnimation(anim);
		if (!a) throw new Error(`no animation named "${anim}"`);
		return a;
	}

	/**
	 * Play an animation now on a track, crossfading from what was playing over `mix` seconds (default: the
	 * state data's mix for the pair, else its defaultMix). The mix must be known before the entry becomes
	 * current: setting `entry.mixDuration` afterwards is too late, the change has already cut.
	 */
	setAnimation(track: number, anim: Animation | string, loop = false, mix?: number): TrackEntry {
		const entry = new TrackEntry(track, this.resolve(anim), loop);
		const current = this.tracks[track] ?? null;
		if (current) {
			this.clearQueue(current);
			entry.mixDuration = mix ?? this.data.getMix(current.animation, entry.animation);
		} else if (mix !== undefined) entry.mixDuration = mix;
		this.setCurrent(track, entry);
		this.flush();
		return entry;
	}

	/**
	 * Queue an animation after the last one on a track, crossfading over `mix` seconds (default as
	 * setAnimation). delay <= 0: start when the last one ends, minus the mix, plus delay.
	 */
	addAnimation(track: number, anim: Animation | string, loop = false, delay = 0, mix?: number): TrackEntry {
		let last = this.tracks[track] ?? null;
		if (!last) return this.setAnimation(track, anim, loop, mix);
		while (last.next) last = last.next;
		const entry = new TrackEntry(track, this.resolve(anim), loop);
		entry.mixDuration = mix ?? this.data.getMix(last.animation, entry.animation);
		if (delay <= 0) delay = Math.max(0, last.animation.duration - entry.mixDuration) + delay;
		entry.delay = delay;
		last.next = entry;
		return entry;
	}

	/** Mix a track back to the setup pose over `mixDuration`. */
	setEmptyAnimation(track: number, mixDuration = 0): TrackEntry {
		return this.setAnimation(track, EMPTY, false, mixDuration);
	}

	addEmptyAnimation(track: number, mixDuration = 0, delay = 0): TrackEntry {
		return this.addAnimation(track, EMPTY, false, delay, mixDuration);
	}

	clearTrack(track: number): void {
		const cur = this.tracks[track];
		if (!cur) return;
		this.clearQueue(cur);
		for (let e: TrackEntry | null = cur; e; e = e.mixingFrom) this.notice('end', e);
		this.tracks[track] = null;
		this.version++;
		this.flush();
	}

	clearTracks(): void {
		for (let i = 0; i < this.tracks.length; i++) this.clearTrack(i);
	}

	/**
	 * True when applying again gives the same pose as the last apply: every track is empty, or holds a
	 * finished entry that does not loop (or loops over no time), with nothing mixing in or queued.
	 */
	get settled(): boolean {
		for (let t = 0; t < this.tracks.length; t++) {
			const e = this.tracks[t];
			if (!e) continue;
			if (e.next || e.mixingFrom) return false;
			const d = e.animation.duration;
			if (d > 0 && (e.loop || e.trackTime < d || e.lastTime < d)) return false;
		}
		return true;
	}

	getCurrent(track: number): TrackEntry | null {
		return this.tracks[track] ?? null;
	}

	private clearQueue(e: TrackEntry): void {
		e.next = null;
	}

	private setCurrent(track: number, entry: TrackEntry): void {
		this.version++;
		const current = this.tracks[track] ?? null;
		this.tracks[track] = entry;
		if (current) {
			this.notice('interrupt', current);
			if (entry.mixDuration > 0) {
				entry.mixingFrom = current;
				entry.mixTime = 0;
				// Keep at most one level of nesting so long chains of interruptions stay cheap.
				if (current.mixingFrom && current.mixTime < current.mixDuration) {
					current.mixingFrom.mixingFrom = null;
				} else if (current.mixingFrom) {
					this.notice('end', current.mixingFrom);
					current.mixingFrom = null;
				}
			} else {
				for (let e: TrackEntry | null = current; e; e = e.mixingFrom) this.notice('end', e);
			}
		}
		entry.started = true;
		this.notice('start', entry);
	}

	/** Advance every track by delta seconds. */
	update(delta: number): void {
		this.step = delta * this.timeScale;
		for (let t = 0; t < this.tracks.length; t++) {
			const cur = this.tracks[t];
			if (!cur) continue;
			this.advance(cur);
			// Start the next queued entry when its delay has passed.
			const next = cur.next;
			if (next && cur.trackTime >= next.delay) {
				// The rest of the queue stays on `next`.
				const over = cur.trackTime - next.delay;
				cur.next = null;
				this.setCurrent(t, next);
				next.trackTime = over * next.timeScale;
			}
			// Finish mixes.
			for (let e: TrackEntry | null = this.tracks[t]; e; e = e.mixingFrom) {
				const from = e.mixingFrom;
				if (!from) break;
				if (e.mixTime >= e.mixDuration) {
					for (let f: TrackEntry | null = from; f; f = f.mixingFrom) this.notice('end', f);
					e.mixingFrom = null;
					break;
				}
			}
		}
		this.flush();
	}

	/** Advance an entry (and what it mixes from) by `step`. */
	private advance(e: TrackEntry): void {
		const delta = this.step;
		const d = delta * e.timeScale;
		const dur = e.animation.duration;
		const before = e.trackTime;
		e.trackTime += d;
		if (dur > 0) {
			if (e.loop) {
				if (Math.floor(before / dur) < Math.floor(e.trackTime / dur)) this.notice('complete', e);
			} else if (before < dur && e.trackTime >= dur) this.notice('complete', e);
		} else if (before === 0 && d > 0 && e.animation !== EMPTY) this.notice('complete', e);
		if (e.mixingFrom) {
			e.mixTime += delta;
			this.advance(e.mixingFrom);
		}
	}

	/** Pose the skeleton from every track. Returns false when nothing is playing. */
	apply(skeleton: Skeleton): boolean {
		const base = this.tracks[0];
		skeleton.setToSetupPose();
		let any = false;
		if (base) {
			this.applyMixed(skeleton, base, 0);
			any = true;
		}
		for (let t = 1; t < this.tracks.length; t++) {
			const e = this.tracks[t];
			if (!e) continue;
			any = true;
			if (e.mixingFrom && e.mixDuration > 0) {
				const m = Math.min(1, e.mixTime / e.mixDuration);
				clock.alpha = e.mixingFrom.alpha * (1 - m);
				this.applyEntry(skeleton, e.mixingFrom, false);
				clock.alpha = e.alpha * m;
				this.applyEntry(skeleton, e, true);
			} else {
				clock.alpha = e.alpha;
				this.applyEntry(skeleton, e, true);
			}
		}
		this.flush();
		return any;
	}

	private applyMixed(skeleton: Skeleton, e: TrackEntry, depth: number): void {
		const from = e.mixingFrom;
		if (!from || e.mixDuration <= 0) {
			clock.alpha = 1;
			this.applyEntry(skeleton, e, true);
			return;
		}
		this.applyMixed(skeleton, from, depth + 1);
		const pose = (this.poses[depth] ??= new Pose());
		pose.capture(skeleton);
		skeleton.setToSetupPose();
		clock.alpha = 1;
		this.applyEntry(skeleton, e, true);
		pose.weight = 1 - Math.min(1, e.mixTime / e.mixDuration);
		pose.blendInto(skeleton);
	}

	/** Apply an entry at its current time with weight clock.alpha. */
	private applyEntry(skeleton: Skeleton, e: TrackEntry, withEvents: boolean): void {
		const events = withEvents ? this.events : null;
		// Events collected this call are those past `first`. The list is emptied only once it is long:
		// emptying it every call would drop its storage and allocate again at the next event.
		if (events && events.length > 64) events.length = 0;
		const first = events ? events.length : 0;
		const time = e.trackTime;
		const anim = e.animation;
		const dur = anim.duration;
		const lastTime = e.lastTime;
		let t = time;
		let l = lastTime;
		if (!e.loop) {
			t = Math.min(time, dur);
			l = lastTime < 0 ? -1 : Math.min(lastTime, dur);
			if (l >= t && lastTime >= 0) l = t; // already fired
		} else if (dur > 0) {
			// Several loops in one step: fire the tail of the earlier loop, then this loop's head.
			if (lastTime >= 0 && Math.floor(lastTime / dur) < Math.floor(time / dur)) {
				const alpha = clock.alpha;
				clock.last = lastTime % dur;
				clock.time = dur;
				clock.alpha = 0;
				anim.applyClock(skeleton, false, events);
				clock.alpha = alpha;
				l = -1;
				t = time % dur;
			} else {
				l = lastTime < 0 ? -1 : lastTime % dur;
				t = time % dur;
			}
		}
		clock.last = l;
		clock.time = t;
		anim.applyClock(skeleton, false, events);
		e.lastTime = time;
		if (events) for (let i = first; i < events.length; i++) this.notice('event', e, events[i]);
	}

	private notice(kind: NoticeKind, entry: TrackEntry, event: SkeletonEvent | null = null): void {
		const i = this.noticeCount++;
		this.noticeKinds[i] = kind;
		this.noticeEntries[i] = entry;
		this.noticeEvents[i] = event;
	}

	/** Deliver pending notices in order. A listener may queue more (they are delivered in the same pass). */
	private flush(): void {
		while (this.noticeHead < this.noticeCount) {
			const i = this.noticeHead++;
			const kind = this.noticeKinds[i];
			const entry = this.noticeEntries[i];
			const ev = this.noticeEvents[i] ?? undefined;
			this.noticeEvents[i] = null;
			if (kind === 'end') entry.ended = true;
			const own = entry.listener;
			if (own) deliver(own, kind, entry, ev);
			const ls = this.listeners;
			for (let k = 0; k < ls.length; k++) deliver(ls[k], kind, entry, ev);
		}
		this.noticeHead = this.noticeCount = 0;
	}
}

function deliver(l: StateListener, kind: NoticeKind, entry: TrackEntry, ev: SkeletonEvent | undefined): void {
	const f = l[kind] as ((e: TrackEntry, ev?: SkeletonEvent) => void) | undefined;
	if (f) f.call(l, entry, ev);
}

/** A copy of every blendable value of a pose, for crossfades. */
class Pose {
	/** Weight of this pose in blendInto (0 = keep the skeleton, 1 = this pose). */
	weight = 0.5;
	private bones = new Float32Array(0);
	private colors = new Float32Array(0);
	private constraints = new Float32Array(0);
	private deforms: (Float32Array | null)[] = [];
	private deformCounts: Int32Array = new Int32Array(0);

	capture(sk: Skeleton): void {
		const nb = sk.bones.length * 7;
		if (this.bones.length < nb) this.bones = new Float32Array(nb);
		const a = this.bones;
		const bones = sk.bones;
		let i = 0;
		for (let k = 0; k < bones.length; k++) {
			const b = bones[k];
			a[i++] = b.x;
			a[i++] = b.y;
			a[i++] = b.rotation;
			a[i++] = b.scaleX;
			a[i++] = b.scaleY;
			a[i++] = b.shearX;
			a[i++] = b.shearY;
		}
		const slots = sk.slots;
		// Per slot: light RGBA, dark RGB, and the texture scroll (u, v).
		const nc = slots.length * 9;
		if (this.colors.length < nc) this.colors = new Float32Array(nc);
		i = 0;
		for (let k = 0; k < slots.length; k++) {
			const s = slots[k];
			this.colors.set(s.color, i);
			if (s.darkColor) this.colors.set(s.darkColor, i + 4);
			this.colors[i + 7] = s.uvU;
			this.colors[i + 8] = s.uvV;
			i += 9;
		}
		const cs = sk.constraints;
		const nk = cs.length * 6;
		if (this.constraints.length < nk) this.constraints = new Float32Array(nk);
		for (let k = 0; k < cs.length; k++) readConstraint(cs[k] as AnyConstraint, this.constraints, k * 6);
		if (this.deformCounts.length < slots.length) this.deformCounts = new Int32Array(slots.length);
		for (let k = 0; k < slots.length; k++) {
			const s = slots[k];
			const n = s.deformCount;
			this.deformCounts[k] = n;
			if (n > 0) {
				let d = this.deforms[k];
				if (!d || d.length < n) d = this.deforms[k] = new Float32Array(n);
				const src = s.deform;
				for (let j = 0; j < n; j++) d[j] = src[j];
			}
		}
	}

	/** Move the skeleton's continuous values toward this pose by `weight`. */
	blendInto(sk: Skeleton): void {
		const w = this.weight;
		if (w <= 0) return;
		let i = 0;
		const a = this.bones;
		const bones = sk.bones;
		for (let k = 0; k < bones.length; k++) {
			const b = bones[k];
			b.x += (a[i] - b.x) * w;
			b.y += (a[i + 1] - b.y) * w;
			b.rotation += wrapDeg(a[i + 2] - b.rotation) * w;
			b.scaleX += (a[i + 3] - b.scaleX) * w;
			b.scaleY += (a[i + 4] - b.scaleY) * w;
			b.shearX += wrapDeg(a[i + 5] - b.shearX) * w;
			b.shearY += wrapDeg(a[i + 6] - b.shearY) * w;
			i += 7;
		}
		const slots = sk.slots;
		i = 0;
		for (let j = 0; j < slots.length; j++) {
			const s = slots[j];
			for (let k = 0; k < 4; k++) s.color[k] += (this.colors[i + k] - s.color[k]) * w;
			if (s.darkColor) for (let k = 0; k < 3; k++) s.darkColor[k] += (this.colors[i + 4 + k] - s.darkColor[k]) * w;
			s.uvU += (this.colors[i + 7] - s.uvU) * w;
			s.uvV += (this.colors[i + 8] - s.uvV) * w;
			i += 9;
		}
		const cs = sk.constraints;
		const cur = CURRENT;
		for (let j = 0; j < cs.length; j++) {
			const c = cs[j] as AnyConstraint;
			readConstraint(c, cur, 0);
			for (let k = 0; k < 6; k++) cur[k] += (this.constraints[j * 6 + k] - cur[k]) * w;
			writeConstraint(c, cur);
		}
		for (let j = 0; j < slots.length; j++) {
			const s = slots[j];
			const n = this.deformCounts[j];
			if (n === 0 && s.deformCount === 0) continue;
			const from = n > 0 ? this.deforms[j] : null;
			const len = Math.max(n, s.deformCount);
			const had = s.deformCount;
			const d = s.ensureDeform(len);
			if (had < len) d.fill(0, had, len);
			for (let k = 0; k < len; k++) d[k] += ((from && k < n ? from[k] : 0) - d[k]) * w;
		}
	}
}

const CURRENT = new Float64Array(6);

type AnyConstraint = IkConstraint | TransformConstraint | PathConstraint | PhysicsConstraint;

/** A constraint's blendable values, in a fixed order per kind, into out[at..at+5] (unused ones 0). */
function readConstraint(c: AnyConstraint, out: Float32Array | Float64Array, at: number): void {
	out[at] = out[at + 1] = out[at + 2] = out[at + 3] = out[at + 4] = out[at + 5] = 0;
	switch (c.data.kind) {
		case 'ik': {
			const k = c as IkConstraint;
			out[at] = k.mix;
			out[at + 1] = k.softness;
			return;
		}
		case 'transform': {
			const k = c as TransformConstraint;
			out[at] = k.mixRotate;
			out[at + 1] = k.mixX;
			out[at + 2] = k.mixY;
			out[at + 3] = k.mixScaleX;
			out[at + 4] = k.mixScaleY;
			out[at + 5] = k.mixShearY;
			return;
		}
		case 'path': {
			const k = c as PathConstraint;
			out[at] = k.position;
			out[at + 1] = k.spacing;
			out[at + 2] = k.mixRotate;
			out[at + 3] = k.mixX;
			out[at + 4] = k.mixY;
			return;
		}
		case 'physics': {
			const k = c as PhysicsConstraint;
			out[at] = k.mix;
			out[at + 1] = k.strength;
			out[at + 2] = k.damping;
			out[at + 3] = k.inertia;
			out[at + 4] = k.wind;
			out[at + 5] = k.gravity;
			return;
		}
	}
}

function writeConstraint(c: AnyConstraint, v: Float64Array): void {
	switch (c.data.kind) {
		case 'ik': {
			const k = c as IkConstraint;
			k.mix = v[0];
			k.softness = v[1];
			return;
		}
		case 'transform': {
			const k = c as TransformConstraint;
			k.mixRotate = v[0];
			k.mixX = v[1];
			k.mixY = v[2];
			k.mixScaleX = v[3];
			k.mixScaleY = v[4];
			k.mixShearY = v[5];
			return;
		}
		case 'path': {
			const k = c as PathConstraint;
			k.position = v[0];
			k.spacing = v[1];
			k.mixRotate = v[2];
			k.mixX = v[3];
			k.mixY = v[4];
			return;
		}
		case 'physics': {
			const k = c as PhysicsConstraint;
			k.mix = v[0];
			k.strength = v[1];
			k.damping = v[2];
			k.inertia = v[3];
			k.wind = v[4];
			k.gravity = v[5];
			return;
		}
	}
}
