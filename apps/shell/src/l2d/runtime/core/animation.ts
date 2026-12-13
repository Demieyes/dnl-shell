// Animations: timelines of keys that pose a skeleton at a given time.
//
// Values follow one convention throughout: bone keys are relative to the setup pose (rotation,
// translation and shear are added to it, scale multiplies it); slot colours, attachments, constraint
// mixes and positions are absolute. Deform keys are offsets from the attachment's setup vertices.
// Every apply() blends toward the keyed value by `alpha` (1 = fully keyed), from whatever the pose
// currently holds, so layered tracks and crossfades compose.

import { bezierValue, wrapDeg } from './math';
import { slabF32, slabF64, slabU8 } from './slab';
import { INHERITS, type EventData, type Inherit } from './data';
import { type Sequence, type VertexAttachment } from './attachments';
import type { Skeleton, Slot } from './skeleton';
import type { IkConstraint, PathConstraint, PhysicsConstraint, TransformConstraint } from './constraints';

export const LINEAR = 0;
export const STEPPED = 1;
export const BEZIER = 2;

export interface SkeletonEvent {
	data: EventData;
	time: number;
	int: number;
	float: number;
	string: string;
	volume: number;
	balance: number;
}

export abstract class Timeline {
	/** Key times in seconds, one per key (double precision: a key exactly at the end must stay there). */
	readonly times: Float64Array;
	constructor(keyCount: number) {
		this.times = slabF64(keyCount);
	}

	get keyCount(): number {
		return this.times.length;
	}

	get duration(): number {
		return this.times.length ? this.times[this.times.length - 1] : 0;
	}

	/** Index of the last key at or before `time`, or -1 when `time` is before the first key. */
	keyAt(time: number): number {
		const t = this.times;
		if (time < t[0]) return -1;
		let lo = 0;
		let hi = t.length - 1;
		if (time >= t[hi]) return hi;
		while (hi - lo > 1) {
			const mid = (lo + hi) >> 1;
			if (t[mid] <= time) lo = mid;
			else hi = mid;
		}
		return lo;
	}

	/** Discrete timelines (attachments, draw order, sequences) switch rather than blend. */
	readonly discrete: boolean = false;

	/** Pose `skeleton` at `time` (events between lastTime and time are collected), blending by alpha. */
	apply(skeleton: Skeleton, lastTime: number, time: number, events: SkeletonEvent[] | null, alpha: number): void {
		clock.last = lastTime;
		clock.time = time;
		clock.alpha = alpha;
		this.run(skeleton, events);
	}

	/** apply() with its times and alpha read from `clock`. */
	abstract run(skeleton: Skeleton, events: SkeletonEvent[] | null): void;

	/** keyAt(clock.time). */
	protected key(): number {
		const time = clock.time;
		const t = this.times;
		if (time < t[0]) return -1;
		let lo = 0;
		let hi = t.length - 1;
		if (time >= t[hi]) return hi;
		while (hi - lo > 1) {
			const mid = (lo + hi) >> 1;
			if (t[mid] <= time) lo = mid;
			else hi = mid;
		}
		return lo;
	}
}

/**
 * The times and weight a timeline is applied with. Timelines read them here rather than as arguments:
 * the engine boxes a computed float passed to (or returned from) a call it does not inline, and
 * timelines are called through one site for every kind, so arguments would allocate every frame.
 * Writing these fields stores the floats in place. Set by Timeline.apply, Animation.apply and the
 * animation state.
 */
export const clock = { last: 0.5, time: 0.5, alpha: 0.5 };

/** A timeline of numeric channels with per-key interpolation: linear, stepped or bezier. */
export abstract class CurveTimeline extends Timeline {
	/** values[key * channels + channel] */
	readonly values: Float32Array;
	readonly curveTypes: Uint8Array;
	/** For bezier keys: 4 numbers per channel (cx1, cy1, cx2, cy2) in absolute time and value. */
	readonly beziers: Float32Array;

	constructor(
		keyCount: number,
		readonly channels: number,
	) {
		super(keyCount);
		this.values = slabF32(keyCount * channels);
		this.curveTypes = slabU8(keyCount);
		this.beziers = slabF32(keyCount * channels * 4);
	}

	setKey(key: number, time: number, ...values: number[]): void {
		this.times[key] = time;
		this.values.set(values, key * this.channels);
	}

	setLinear(key: number): void {
		this.curveTypes[key] = LINEAR;
	}

	setStepped(key: number): void {
		this.curveTypes[key] = STEPPED;
	}

	/** Bezier handles for the segment from `key` to the next key, per channel. */
	setBezier(key: number, channel: number, cx1: number, cy1: number, cx2: number, cy2: number): void {
		this.curveTypes[key] = BEZIER;
		const i = (key * this.channels + channel) * 4;
		this.beziers[i] = cx1;
		this.beziers[i + 1] = cy1;
		this.beziers[i + 2] = cx2;
		this.beziers[i + 3] = cy2;
	}

	/** Value of a channel at `time`, given the key at or before it (`key >= 0`). */
	valueAt(time: number, key: number, channel: number): number {
		const ch = this.channels;
		const v0 = this.values[key * ch + channel];
		if (key === this.times.length - 1) return v0;
		const type = this.curveTypes[key];
		if (type === STEPPED) return v0;
		const t0 = this.times[key];
		const t1 = this.times[key + 1];
		const v1 = this.values[(key + 1) * ch + channel];
		if (type === LINEAR) return t1 > t0 ? v0 + ((v1 - v0) * (time - t0)) / (t1 - t0) : v1;
		const b = (key * ch + channel) * 4;
		const z = this.beziers;
		return bezierValue(time, t0, v0, z[b], z[b + 1], z[b + 2], z[b + 3], t1, v1);
	}

	/**
	 * Every channel's value at `time`, given the key at or before it (`key >= 0`), written to SAMPLE.
	 * The same numbers as valueAt, in one leaf function: a call that takes or returns a computed float
	 * makes the engine allocate a box for it unless the call is inlined, and this runs for every
	 * timeline every frame.
	 */
	sampleInto(time: number, key: number): void {
		clock.time = time;
		this.sample(key);
	}

	/** sampleInto at clock.time. */
	protected sample(key: number): void {
		const time = clock.time;
		const ch = this.channels;
		const v = this.values;
		const out = SAMPLE;
		const base = key * ch;
		const type = key === this.times.length - 1 ? STEPPED : this.curveTypes[key];
		if (type === STEPPED) {
			for (let c = 0; c < ch; c++) out[c] = v[base + c];
			return;
		}
		const t0 = this.times[key];
		const t1 = this.times[key + 1];
		if (type === LINEAR) {
			for (let c = 0; c < ch; c++) {
				const v0 = v[base + c];
				const v1 = v[base + ch + c];
				out[c] = t1 > t0 ? v0 + ((v1 - v0) * (time - t0)) / (t1 - t0) : v1;
			}
			return;
		}
		const z = this.beziers;
		// Channels keyed together usually share their easing's time handles; then they share u too.
		let px1 = NaN;
		let px2 = NaN;
		let u = 0;
		for (let c = 0; c < ch; c++) {
			const v0 = v[base + c];
			const v1 = v[base + ch + c];
			if (time <= t0) {
				out[c] = v0;
				continue;
			}
			if (time >= t1) {
				out[c] = v1;
				continue;
			}
			const b = (base + c) * 4;
			const cx1 = z[b];
			const cy1 = z[b + 1];
			const cx2 = z[b + 2];
			const cy2 = z[b + 3];
			if (cx1 !== px1 || cx2 !== px2) {
				px1 = cx1;
				px2 = cx2;
				// Solve x(u) = time (bezierValue in math.ts), with x(u) - t0 = ((a u + b) u + c) u.
				const xa = t1 - t0 + 3 * (cx1 - cx2);
				const xb = 3 * (cx2 - 2 * cx1 + t0);
				const xc = 3 * (cx1 - t0);
				const target = time - t0;
				let lo = 0;
				let hi = 1;
				u = target / (t1 - t0);
				for (let i = 0; i < 12; i++) {
					const x = ((xa * u + xb) * u + xc) * u - target;
					if (x < 1e-7 && x > -1e-7) break;
					if (x > 0) hi = u;
					else lo = u;
					const dx = (3 * xa * u + 2 * xb) * u + xc;
					let next = dx !== 0 ? u - x / dx : (lo + hi) / 2;
					if (!(next > lo && next < hi)) next = (lo + hi) / 2;
					u = next;
				}
			}
			const m = 1 - u;
			out[c] = m * m * m * v0 + 3 * m * m * u * cy1 + 3 * m * u * u * cy2 + u * u * u * v1;
		}
	}
}

/** Output of CurveTimeline.sampleInto (the most channels a timeline has is 7). */
export const SAMPLE = new Float64Array(8);

// ---------------------------------------------------------------------------------------------
// Bones

export class RotateTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly bone: number,
	) {
		super(keyCount, 1);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const bone = sk.bones[this.bone];
		if (!bone.active) return;
		const k = this.key();
		const setup = bone.data.rotation;
		let target = setup;
		if (k >= 0) {
			this.sample(k);
			target = setup + SAMPLE[0];
		}
		bone.rotation += (target - bone.rotation) * alpha;
	}
}

export type Axis = 'xy' | 'x' | 'y';

abstract class BoneVectorTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly bone: number,
		readonly axis: Axis,
	) {
		super(keyCount, axis === 'xy' ? 2 : 1);
	}

	/** Sample into SAMPLE as [x, y] (an axis it does not key keeps `fallback`); false before the first key. */
	protected read(fallback: number): boolean {
		const k = this.key();
		if (k < 0) {
			SAMPLE[0] = SAMPLE[1] = fallback;
			return false;
		}
		this.sample(k);
		if (this.axis === 'x') SAMPLE[1] = fallback;
		else if (this.axis === 'y') {
			SAMPLE[1] = SAMPLE[0];
			SAMPLE[0] = fallback;
		}
		return true;
	}
}

export class TranslateTimeline extends BoneVectorTimeline {
	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const bone = sk.bones[this.bone];
		if (!bone.active) return;
		this.read(0);
		const d = bone.data;
		if (this.axis !== 'y') bone.x += (d.x + SAMPLE[0] - bone.x) * alpha;
		if (this.axis !== 'x') bone.y += (d.y + SAMPLE[1] - bone.y) * alpha;
	}
}

export class ScaleTimeline extends BoneVectorTimeline {
	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const bone = sk.bones[this.bone];
		if (!bone.active) return;
		this.read(1);
		const d = bone.data;
		if (this.axis !== 'y') bone.scaleX += (d.scaleX * SAMPLE[0] - bone.scaleX) * alpha;
		if (this.axis !== 'x') bone.scaleY += (d.scaleY * SAMPLE[1] - bone.scaleY) * alpha;
	}
}

export class ShearTimeline extends BoneVectorTimeline {
	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const bone = sk.bones[this.bone];
		if (!bone.active) return;
		this.read(0);
		const d = bone.data;
		if (this.axis !== 'y') bone.shearX += (d.shearX + SAMPLE[0] - bone.shearX) * alpha;
		if (this.axis !== 'x') bone.shearY += (d.shearY + SAMPLE[1] - bone.shearY) * alpha;
	}
}

export class InheritTimeline extends Timeline {
	override readonly discrete = true;
	readonly modes: Inherit[];
	constructor(
		keyCount: number,
		readonly bone: number,
	) {
		super(keyCount);
		this.modes = new Array(keyCount).fill('normal');
	}

	run(sk: Skeleton): void {
		const bone = sk.bones[this.bone];
		const k = this.key();
		bone.inherit = k < 0 ? bone.data.inherit : this.modes[k];
	}

	static modeIndex(m: Inherit): number {
		return INHERITS.indexOf(m);
	}
}

// ---------------------------------------------------------------------------------------------
// Slots

/** Slot colour: 'rgba', 'rgb', 'alpha', and two-colour tint 'rgba2' (light RGBA + dark RGB), 'rgb2'. */
export type ColorKind = 'rgba' | 'rgb' | 'alpha' | 'rgba2' | 'rgb2';
const COLOR_CHANNELS: Record<ColorKind, number> = { rgba: 4, rgb: 3, alpha: 1, rgba2: 7, rgb2: 6 };

export class ColorTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly slot: number,
		readonly kind: ColorKind,
	) {
		super(keyCount, COLOR_CHANNELS[kind]);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const slot = sk.slots[this.slot];
		if (!slot.bone.active) return;
		const k = this.key();
		const c = slot.color;
		const sc = slot.data.color;
		const dark = slot.darkColor;
		const sd = slot.data.dark;
		// Light channels first (rgb or rgba), then dark rgb; no closures: this runs for every slot every frame.
		const kind = this.kind;
		if (k >= 0) this.sample(k);
		if (kind === 'alpha') {
			const target = k < 0 ? sc[3] : SAMPLE[0];
			c[3] += (target - c[3]) * alpha;
			return;
		}
		const light = kind === 'rgba' || kind === 'rgba2' ? 4 : 3;
		for (let i = 0; i < light; i++) {
			const target = k < 0 ? sc[i] : SAMPLE[i];
			c[i] += (target - c[i]) * alpha;
		}
		if (dark && (kind === 'rgba2' || kind === 'rgb2')) {
			for (let i = 0; i < 3; i++) {
				const target = k < 0 ? (sd ? sd[i] : 0) : SAMPLE[light + i];
				dark[i] += (target - dark[i]) * alpha;
			}
		}
	}
}

/** How far a slot's texture has scrolled, in tiles (texture flow; docs/FORMAT.md). */
export class UvTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly slot: number,
	) {
		super(keyCount, 2);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const slot = sk.slots[this.slot];
		if (!slot.bone.active) return;
		const k = this.key();
		let u = 0;
		let v = 0;
		if (k >= 0) {
			this.sample(k);
			u = SAMPLE[0];
			v = SAMPLE[1];
		}
		slot.uvU += (u - slot.uvU) * alpha;
		slot.uvV += (v - slot.uvV) * alpha;
	}
}

/**
 * An emitter's clock on a slot, seconds (docs/FORMAT.md, "The clock"): keyed by a clip so its bursts and
 * stream run on the clip's own time and start again with it. Not blended: a mix takes the clock of the
 * clip with the larger share.
 */
export class ClockTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly slot: number,
	) {
		super(keyCount, 1);
	}

	run(sk: Skeleton): void {
		const slot = sk.slots[this.slot];
		if (!slot.bone.active || clock.alpha < 0.5) return;
		const k = this.key();
		if (k < 0) return;
		this.sample(k);
		slot.clock = SAMPLE[0];
	}
}

export class AttachmentTimeline extends Timeline {
	override readonly discrete = true;
	readonly names: (string | null)[];
	constructor(
		keyCount: number,
		readonly slot: number,
	) {
		super(keyCount);
		this.names = new Array(keyCount).fill(null);
	}

	run(sk: Skeleton): void {
		const slot = sk.slots[this.slot];
		if (!slot.bone.active) return;
		const k = this.key();
		const name = k < 0 ? slot.data.attachment : this.names[k];
		slot.setAttachment(name ? slot.find(name) : null);
	}
}

/** Mesh vertex offsets over time, for one attachment on one slot. */
export class DeformTimeline extends CurveTimeline {
	/** Offsets per key (x, y per vertex or influence); a zero-length array means "no offsets". */
	readonly frames: Float32Array[];

	constructor(
		keyCount: number,
		readonly slot: number,
		readonly attachment: VertexAttachment,
	) {
		// One channel running 0 -> 1 between keys; the curve shapes that blend.
		super(keyCount, 1);
		this.frames = new Array(keyCount);
		for (let i = 0; i < keyCount; i++) this.values[i] = 0;
	}

	setFrame(key: number, time: number, offsets: Float32Array): void {
		this.times[key] = time;
		this.frames[key] = offsets;
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const slot = sk.slots[this.slot];
		if (!slot.bone.active) return;
		const att = slot.attachment as VertexAttachment | null;
		if (!att || (att as VertexAttachment).timelineAttachment !== this.attachment) return;
		const n = this.attachment.deformLength;
		const had = slot.deformCount === n;
		const k = this.key();
		if (k < 0) {
			if (had) {
				const d = slot.deform;
				for (let i = 0; i < n; i++) d[i] -= d[i] * alpha;
			}
			return;
		}
		const d = had ? slot.deform : slot.ensureDeform(n);
		if (!had) d.fill(0, 0, n);
		const a = this.frames[k];
		let p = 0;
		let b: Float32Array | null = null;
		if (k < this.times.length - 1 && this.curveTypes[k] !== STEPPED) {
			b = this.frames[k + 1];
			const t0 = this.times[k];
			const t1 = this.times[k + 1];
			if (this.curveTypes[k] === LINEAR) p = (clock.time - t0) / (t1 - t0);
			else {
				this.progressInto(k);
				p = SAMPLE[0];
			}
		}
		for (let i = 0; i < n; i++) {
			const va = a.length ? a[i] : 0;
			const target = b ? va + ((b.length ? b[i] : 0) - va) * p : va;
			d[i] += (target - d[i]) * alpha;
		}
	}

	/** The bezier's 0..1 progress from `key` to the next at `time`, in SAMPLE[0] (sampleInto with values 0 and 1). */
	private progressInto(k: number): void {
		const time = clock.time;
		const t0 = this.times[k];
		const t1 = this.times[k + 1];
		if (time <= t0 || time >= t1) {
			SAMPLE[0] = time <= t0 ? 0 : 1;
			return;
		}
		const z = this.beziers;
		const b = k * 4;
		const cx1 = z[b];
		const cy1 = z[b + 1];
		const cx2 = z[b + 2];
		const cy2 = z[b + 3];
		let lo = 0;
		let hi = 1;
		let u = (time - t0) / (t1 - t0);
		for (let i = 0; i < 12; i++) {
			const m = 1 - u;
			const x = m * m * m * t0 + 3 * m * m * u * cx1 + 3 * m * u * u * cx2 + u * u * u * t1 - time;
			if (x < 1e-7 && x > -1e-7) break;
			if (x > 0) hi = u;
			else lo = u;
			const dx = 3 * m * m * (cx1 - t0) + 6 * m * u * (cx2 - cx1) + 3 * u * u * (t1 - cx2);
			let next = dx !== 0 ? u - x / dx : (lo + hi) / 2;
			if (!(next > lo && next < hi)) next = (lo + hi) / 2;
			u = next;
		}
		const m = 1 - u;
		SAMPLE[0] = 3 * m * m * u * cy1 + 3 * m * u * u * cy2 + u * u * u;
	}

	/** Bezier for the 0..1 blend between `key` and the next. */
	setPercentBezier(key: number, cx1: number, cy1: number, cx2: number, cy2: number): void {
		this.setBezier(key, 0, cx1, cy1, cx2, cy2);
	}
}

export type SequenceMode = 'hold' | 'once' | 'loop' | 'pingpong' | 'onceReverse' | 'loopReverse' | 'pingpongReverse';
export const SEQUENCE_MODES: readonly SequenceMode[] = ['hold', 'once', 'loop', 'pingpong', 'onceReverse', 'loopReverse', 'pingpongReverse'];

/** Which frame of a sequence (flipbook) a slot shows. */
export class SequenceTimeline extends Timeline {
	override readonly discrete = true;
	readonly modes: SequenceMode[];
	readonly indices: Int32Array;
	readonly delays: Float32Array;

	constructor(
		keyCount: number,
		readonly slot: number,
		readonly attachment: { sequence: Sequence | null; timelineAttachment?: unknown },
	) {
		super(keyCount);
		this.modes = new Array(keyCount).fill('hold');
		this.indices = new Int32Array(keyCount);
		this.delays = new Float32Array(keyCount);
	}

	run(sk: Skeleton): void {
		const slot = sk.slots[this.slot];
		if (!slot.bone.active) return;
		const att = slot.attachment as unknown as { sequence?: Sequence | null; timelineAttachment?: unknown } | null;
		if (!att) return;
		const same = att === this.attachment || (att.timelineAttachment !== undefined && att.timelineAttachment === this.attachment.timelineAttachment);
		if (!same || !att.sequence) return;
		const k = this.key();
		if (k < 0) {
			slot.sequenceIndex = -1;
			return;
		}
		const mode = this.modes[k];
		const start = this.indices[k];
		const delay = this.delays[k];
		const count = att.sequence.count;
		let index = start;
		if (mode !== 'hold' && delay > 0) {
			let f = Math.floor((clock.time - this.times[k]) / delay + 1e-5);
			switch (mode) {
				case 'once':
					index = Math.min(count - 1, start + f);
					break;
				case 'loop':
					index = (start + f) % count;
					break;
				case 'pingpong': {
					const n = (count << 1) - 2;
					f = n > 0 ? (start + f) % n : 0;
					index = f >= count ? n - f : f;
					break;
				}
				case 'onceReverse':
					index = Math.max(0, start - f);
					break;
				case 'loopReverse':
					index = (((start - f) % count) + count) % count;
					break;
				case 'pingpongReverse': {
					const n = (count << 1) - 2;
					f = n > 0 ? (((start - f) % n) + n) % n : 0;
					index = f >= count ? n - f : f;
					break;
				}
			}
		}
		slot.sequenceIndex = index;
	}
}

export class DrawOrderTimeline extends Timeline {
	override readonly discrete = true;
	/** For each key: slot indices in draw order, or null for the setup order. */
	readonly orders: (Int32Array | null)[];
	constructor(keyCount: number) {
		super(keyCount);
		this.orders = new Array(keyCount).fill(null);
	}

	run(sk: Skeleton): void {
		const k = this.key();
		const order = k < 0 ? null : this.orders[k];
		const dst = sk.drawOrder;
		const slots = sk.slots;
		if (!order) {
			for (let i = 0; i < slots.length; i++) dst[i] = slots[i];
		} else {
			for (let i = 0; i < order.length; i++) dst[i] = slots[order[i]];
		}
	}
}

export class EventTimeline extends Timeline {
	override readonly discrete = true;
	readonly events: SkeletonEvent[];
	constructor(keyCount: number) {
		super(keyCount);
		this.events = new Array(keyCount);
	}

	setEvent(key: number, ev: SkeletonEvent): void {
		this.times[key] = ev.time;
		this.events[key] = ev;
	}

	/** Collect events with lastTime < time <= `time`. When the time wrapped (a loop), the caller splits the range. */
	run(_sk: Skeleton, events: SkeletonEvent[] | null): void {
		if (!events) return;
		const lastTime = clock.last;
		const time = clock.time;
		const t = this.times;
		for (let i = 0; i < t.length; i++) {
			// Starting entries pass lastTime -1, so a key at 0 fires once when an animation starts.
			if (t[i] > lastTime && t[i] <= time) events.push(this.events[i]);
		}
	}
}

// ---------------------------------------------------------------------------------------------
// Constraints

export class IkTimeline extends CurveTimeline {
	/** Stepped per key: bend direction, compress, stretch. */
	readonly bend: Int8Array;
	readonly compress: Uint8Array;
	readonly stretch: Uint8Array;
	constructor(
		keyCount: number,
		readonly constraint: number,
	) {
		super(keyCount, 2); // mix, softness
		this.bend = new Int8Array(keyCount).fill(1);
		this.compress = new Uint8Array(keyCount);
		this.stretch = new Uint8Array(keyCount);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const c = sk.constraints[this.constraint] as IkConstraint;
		const k = this.key();
		const d = c.data;
		if (k >= 0) this.sample(k);
		const mix = k < 0 ? d.mix : SAMPLE[0];
		const soft = k < 0 ? d.softness : SAMPLE[1];
		c.mix += (mix - c.mix) * alpha;
		c.softness += (soft - c.softness) * alpha;
		if (alpha >= 0.5) {
			c.bendDirection = k < 0 ? d.bendDirection : this.bend[k];
			c.compress = k < 0 ? d.compress : this.compress[k] === 1;
			c.stretch = k < 0 ? d.stretch : this.stretch[k] === 1;
		}
	}
}

export class TransformConstraintTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly constraint: number,
	) {
		super(keyCount, 6); // rotate, x, y, scaleX, scaleY, shearY
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const c = sk.constraints[this.constraint] as TransformConstraint;
		const k = this.key();
		const d = c.data;
		if (k < 0) {
			c.mixRotate += (d.mixRotate - c.mixRotate) * alpha;
			c.mixX += (d.mixX - c.mixX) * alpha;
			c.mixY += (d.mixY - c.mixY) * alpha;
			c.mixScaleX += (d.mixScaleX - c.mixScaleX) * alpha;
			c.mixScaleY += (d.mixScaleY - c.mixScaleY) * alpha;
			c.mixShearY += (d.mixShearY - c.mixShearY) * alpha;
			return;
		}
		this.sample(k);
		c.mixRotate += (SAMPLE[0] - c.mixRotate) * alpha;
		c.mixX += (SAMPLE[1] - c.mixX) * alpha;
		c.mixY += (SAMPLE[2] - c.mixY) * alpha;
		c.mixScaleX += (SAMPLE[3] - c.mixScaleX) * alpha;
		c.mixScaleY += (SAMPLE[4] - c.mixScaleY) * alpha;
		c.mixShearY += (SAMPLE[5] - c.mixShearY) * alpha;
	}
}

export type PathProperty = 'position' | 'spacing' | 'mix';

export class PathConstraintTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		readonly constraint: number,
		readonly property: PathProperty,
	) {
		super(keyCount, property === 'mix' ? 3 : 1);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const c = sk.constraints[this.constraint] as PathConstraint;
		const k = this.key();
		const d = c.data;
		if (k >= 0) this.sample(k);
		if (this.property === 'position') {
			c.position += ((k < 0 ? d.position : SAMPLE[0]) - c.position) * alpha;
		} else if (this.property === 'spacing') {
			c.spacing += ((k < 0 ? d.spacing : SAMPLE[0]) - c.spacing) * alpha;
		} else {
			c.mixRotate += ((k < 0 ? d.mixRotate : SAMPLE[0]) - c.mixRotate) * alpha;
			c.mixX += ((k < 0 ? d.mixX : SAMPLE[1]) - c.mixX) * alpha;
			c.mixY += ((k < 0 ? d.mixY : SAMPLE[2]) - c.mixY) * alpha;
		}
	}
}

export type PhysicsProperty = 'inertia' | 'strength' | 'damping' | 'mass' | 'wind' | 'gravity' | 'mix';

export class PhysicsTimeline extends CurveTimeline {
	constructor(
		keyCount: number,
		/** Constraint index, or -1 for every physics constraint. */
		readonly constraint: number,
		readonly property: PhysicsProperty,
	) {
		super(keyCount, 1);
	}

	run(sk: Skeleton): void {
		const alpha = clock.alpha;
		const k = this.key();
		if (k >= 0) this.sample(k);
		const p = this.property;
		const cs = sk.constraints;
		for (let i = this.constraint >= 0 ? this.constraint : 0, n = this.constraint >= 0 ? i + 1 : cs.length; i < n; i++) {
			const c = cs[i] as PhysicsConstraint;
			if (c.data.kind !== 'physics') continue;
			const v = k < 0 ? c.data[p] : SAMPLE[0];
			c[p] += (v - c[p]) * alpha;
		}
	}
}

/** Keys that reset physics simulations (for cuts and teleports). */
export class PhysicsResetTimeline extends Timeline {
	override readonly discrete = true;
	constructor(
		keyCount: number,
		readonly constraint: number,
	) {
		super(keyCount);
	}

	run(sk: Skeleton): void {
		const lastTime = clock.last;
		const time = clock.time;
		const t = this.times;
		for (let i = 0; i < t.length; i++) {
			if (!(t[i] > lastTime && t[i] <= time)) continue;
			const cs = sk.constraints;
			if (this.constraint >= 0) (cs[this.constraint] as PhysicsConstraint).resetState();
			else for (let j = 0; j < cs.length; j++) if (cs[j].data.kind === 'physics') (cs[j] as PhysicsConstraint).resetState();
		}
	}
}

// ---------------------------------------------------------------------------------------------

export class Animation {
	/**
	 * The clips that may follow this one (a host's chains; null: unknown, any). Paged atlas pages
	 * (residency.ts) load what those clips open on before this one ends.
	 */
	next: string[] | null = null;
	private list: Timeline[] | null = null;
	private build: (() => Timeline[]) | null = null;
	private length: number;

	constructor(
		readonly name: string,
		timelines: Timeline[],
		duration: number,
	) {
		this.length = duration;
		this.setTimelines(timelines);
	}

	/**
	 * An animation whose timelines are made the first time they are asked for (a loader reads a clip's
	 * keys when it first plays, not when the file loads). `duration` must not be shorter than the last
	 * key, as the format requires.
	 */
	static lazy(name: string, duration: number, build: () => Timeline[]): Animation {
		const a = new Animation(name, [], duration);
		a.list = null;
		a.build = build;
		return a;
	}

	/** Discrete timelines are applied first, so continuous ones (deform) see the right attachment. */
	get timelines(): Timeline[] {
		if (!this.list) {
			const build = this.build!;
			this.build = null;
			this.setTimelines(build());
		}
		return this.list!;
	}

	/** Seconds; never shorter than the last key, so a key at the very end always plays. */
	get duration(): number {
		return this.length;
	}

	/** True until a lazy animation's timelines are made. */
	get pending(): boolean {
		return this.list === null;
	}

	private setTimelines(timelines: Timeline[]): void {
		let last = 0;
		for (const t of timelines) last = Math.max(last, t.duration);
		this.length = Math.max(this.length, last);
		this.list = [...timelines.filter((t) => t.discrete && !(t instanceof EventTimeline)), ...timelines.filter((t) => !t.discrete), ...timelines.filter((t) => t instanceof EventTimeline)];
	}

	/**
	 * Pose the skeleton at `time` (seconds), blending by alpha. With `loop`, time wraps by the duration
	 * and events crossing the loop point are collected in order.
	 */
	apply(skeleton: Skeleton, lastTime: number, time: number, loop: boolean, events: SkeletonEvent[] | null, alpha = 1): void {
		clock.last = lastTime;
		clock.time = time;
		clock.alpha = alpha;
		this.applyClock(skeleton, loop, events);
	}

	/** apply() with lastTime, time and alpha taken from `clock` (which a loop's wrap changes). */
	applyClock(skeleton: Skeleton, loop: boolean, events: SkeletonEvent[] | null): void {
		const dur = this.duration;
		if (loop && dur > 0) {
			clock.time %= dur;
			if (clock.last > 0) clock.last %= dur;
		}
		const skipDiscrete = clock.alpha < 0.5;
		const timelines = this.timelines;
		for (let i = 0, n = timelines.length; i < n; i++) {
			const tl = timelines[i];
			if (tl instanceof EventTimeline) {
				if (!events) continue;
				if (loop && dur > 0 && clock.last > clock.time) {
					// Crossed the loop point: the tail of the last loop, then the head of this one.
					const last = clock.last;
					const time = clock.time;
					clock.time = dur;
					tl.run(skeleton, events);
					clock.last = -1;
					clock.time = time;
					tl.run(skeleton, events);
					clock.last = last;
				} else tl.run(skeleton, events);
				continue;
			}
			if (tl.discrete && skipDiscrete) continue;
			tl.run(skeleton, null);
		}
	}
}

/** Rotation lerp along the shorter way round, for crossfades. */
export function mixAngle(from: number, to: number, t: number): number {
	return from + wrapDeg(to - from) * t;
}

export type { Slot };
