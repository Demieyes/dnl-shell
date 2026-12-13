// The .l2d format, binary form (.l2db): the same object tree as the JSON form, packed.
//
// Layout: the magic "L2DB", a format version byte, then one value. Values are tagged:
//   0 null · 1 false · 2 true · 3 integer (zigzag varint) · 4 float32 · 5 float64
//   6 new string (varint byte length + UTF-8; it gets the next string id) · 7 string by id (varint)
//   8 array (varint length, values) · 9 object (varint field count, then key as a string value + value)
//   10 float32 array (varint length, raw little-endian floats) · 11 integer array (varint length, zigzag varints)
//   12 key table: an array of keys [time, v1..vc, curve?] stored by columns (see writeKeyTable)
// Strings are interned in order of first appearance, so every repeated key and name costs a varint.
// Numbers that a float32 would change by more than 1e-6 relative are stored as float64.

import type { L2dJson } from './json';
import type { CurveTimeline } from '../core/animation';

const MAGIC = [0x4c, 0x32, 0x44, 0x42]; // "L2DB"
export const BINARY_VERSION = 1;

class Writer {
	private buf = new Uint8Array(1 << 16);
	private view = new DataView(this.buf.buffer);
	length = 0;
	private readonly strings = new Map<string, number>();
	private readonly enc = new TextEncoder();

	private ensure(n: number): void {
		if (this.length + n <= this.buf.length) return;
		let size = this.buf.length * 2;
		while (size < this.length + n) size *= 2;
		const b = new Uint8Array(size);
		b.set(this.buf.subarray(0, this.length));
		this.buf = b;
		this.view = new DataView(b.buffer);
	}

	byte(v: number): void {
		this.ensure(1);
		this.buf[this.length++] = v;
	}

	varint(v: number): void {
		// Unsigned, up to 2^53.
		this.ensure(10);
		while (v >= 0x80) {
			this.buf[this.length++] = (v % 0x80) | 0x80;
			v = Math.floor(v / 0x80);
		}
		this.buf[this.length++] = v;
	}

	zigzag(v: number): void {
		this.varint(v >= 0 ? v * 2 : -v * 2 - 1);
	}

	f32(v: number): void {
		this.ensure(4);
		this.view.setFloat32(this.length, v, true);
		this.length += 4;
	}

	f64(v: number): void {
		this.ensure(8);
		this.view.setFloat64(this.length, v, true);
		this.length += 8;
	}

	string(s: string): void {
		const id = this.strings.get(s);
		if (id !== undefined) {
			this.byte(7);
			this.varint(id);
			return;
		}
		this.strings.set(s, this.strings.size);
		const bytes = this.enc.encode(s);
		this.byte(6);
		this.varint(bytes.length);
		this.ensure(bytes.length);
		this.buf.set(bytes, this.length);
		this.length += bytes.length;
	}

	number(v: number): void {
		if (Number.isInteger(v) && Math.abs(v) <= Number.MAX_SAFE_INTEGER) {
			this.byte(3);
			this.zigzag(v);
		} else if (fitsF32(v)) {
			this.byte(4);
			this.f32(v);
		} else {
			this.byte(5);
			this.f64(v);
		}
	}

	value(v: unknown): void {
		if (v === null || v === undefined) this.byte(0);
		else if (v === false) this.byte(1);
		else if (v === true) this.byte(2);
		else if (typeof v === 'number') this.number(v);
		else if (typeof v === 'string') this.string(v);
		else if (Array.isArray(v)) this.array(v);
		else if (typeof v === 'object') {
			const entries = Object.entries(v as Record<string, unknown>).filter(([, x]) => x !== undefined);
			this.byte(9);
			this.varint(entries.length);
			for (const [k, x] of entries) {
				this.string(k);
				this.value(x);
			}
		} else throw new Error(`l2db: cannot encode ${typeof v}`);
	}

	private array(a: unknown[]): void {
		const c = keyTableChannels(a);
		if (c >= 0) {
			this.keyTable(a as KeyRow[], c);
			return;
		}
		if (a.length >= 4 && a.every((x) => typeof x === 'number')) {
			const nums = a as number[];
			if (nums.every((x) => Number.isInteger(x) && Math.abs(x) < 2 ** 31)) {
				this.byte(11);
				this.varint(nums.length);
				for (const x of nums) this.zigzag(x);
				return;
			}
			if (nums.every(fitsF32)) {
				this.byte(10);
				this.varint(nums.length);
				this.ensure(nums.length * 4);
				for (const x of nums) this.f32(x);
				return;
			}
		}
		this.byte(8);
		this.varint(a.length);
		for (const x of a) this.value(x);
	}

	u16(v: number): void {
		this.ensure(2);
		this.view.setUint16(this.length, v, true);
		this.length += 2;
	}

	/**
	 * Keys by columns: count, channels, a time mode and the times (0: whole frames at 30 fps as varints;
	 * 1: multiples of 1/10000 s as varints; 2: float64), the values as float32, one curve byte per key
	 * (0 linear, 1 stepped, 2 bezier), then per bezier channel a flag byte and the handles:
	 *   bit 0: y1 equals the key's value · bit 1: y2 equals the next key's value (else float32)
	 *   bit 2: x1 is 1/3 · bit 3: x1 is a varint of 1/10000 s into the segment (else float32)
	 *   bit 4: x2 is 2/3 · bit 5: x2 is a varint of 1/10000 s into the segment (else float32)
	 */
	private keyTable(rows: KeyRow[], c: number): void {
		const n = rows.length;
		this.byte(12);
		this.varint(n);
		this.varint(c);
		const times = rows.map((r) => r[0] as number);
		const mode = times.every((t) => isMultiple(t, 30)) ? 0 : times.every((t) => isMultiple(t, 10000)) ? 1 : 2;
		this.byte(mode);
		for (const t of times) {
			if (mode === 0) this.varint(Math.round(t * 30));
			else if (mode === 1) this.varint(Math.round(t * 10000));
			else this.f64(t);
		}
		this.ensure(n * c * 4);
		for (const r of rows) for (let k = 1; k <= c; k++) this.f32(r[k] as number);
		for (const r of rows) {
			const curve = r[c + 1];
			this.byte(curve === undefined ? 0 : curve === 's' ? 1 : 2);
		}
		rows.forEach((r, i) => {
			const curve = r[c + 1];
			if (!Array.isArray(curve)) return;
			for (let ch = 0; ch < c; ch++) {
				const x1 = curve[ch * 4];
				const y1 = curve[ch * 4 + 1];
				const x2 = curve[ch * 4 + 2];
				const y2 = curve[ch * 4 + 3];
				const v0 = r[1 + ch] as number;
				const v1 = rows[i + 1][1 + ch] as number;
				const dt = (rows[i + 1][0] as number) - (r[0] as number);
				const k1 = tenThousandths(x1, dt);
				const k2 = tenThousandths(x2, dt);
				const third1 = Math.abs(x1 - 1 / 3) < 1e-6;
				const third2 = Math.abs(x2 - 2 / 3) < 1e-6;
				const f =
					(sameF32(y1, v0) ? 1 : 0) |
					(sameF32(y2, v1) ? 2 : 0) |
					(third1 ? 4 : k1 >= 0 ? 8 : 0) |
					(third2 ? 16 : k2 >= 0 ? 32 : 0);
				this.byte(f);
				if (f & 4) {
					// x1 is 1/3
				} else if (f & 8) this.varint(k1);
				else this.f32(x1);
				if (f & 16) {
					// x2 is 2/3
				} else if (f & 32) this.varint(k2);
				else this.f32(x2);
				if (!(f & 1)) this.f32(y1);
				if (!(f & 2)) this.f32(y2);
			}
		});
	}

	bytes(): Uint8Array {
		return this.buf.slice(0, this.length);
	}
}

type KeyRow = (number | string | number[])[];

/** Channels if `a` is a key table ([time, v1..vc, curve?] rows, curve "s" or 4c numbers), else -1. */
function keyTableChannels(a: unknown[]): number {
	if (a.length < 2 || !Array.isArray(a[0])) return -1;
	const first = a[0] as unknown[];
	let c = 0;
	while (c + 1 < first.length && typeof first[c + 1] === 'number') c++;
	if (c === 0) return -1;
	for (let i = 0; i < a.length; i++) {
		const r = a[i];
		if (!Array.isArray(r) || (r.length !== c + 1 && r.length !== c + 2)) return -1;
		for (let k = 0; k <= c; k++) if (typeof r[k] !== 'number') return -1;
		if (r.length === c + 2) {
			const curve = r[c + 1];
			if (i === a.length - 1) return -1;
			if (curve !== 's' && !(Array.isArray(curve) && curve.length === c * 4 && curve.every((x) => typeof x === 'number'))) return -1;
		}
	}
	return c;
}

function isMultiple(t: number, per: number): boolean {
	const k = Math.round(t * per);
	return k >= 0 && k / per === t;
}

/**
 * A normalised handle x as a whole number of 1/10000 s into its segment (how many tools round
 * handle times), or -1 when that would move it by more than float rounding.
 */
function tenThousandths(x: number, dt: number): number {
	if (!(dt > 0) || x < 0 || x > 1) return -1;
	const k = Math.round(x * dt * 10000);
	return Math.abs(k / 10000 / dt - x) <= 2e-6 ? k : -1;
}

function sameF32(a: number, b: number): boolean {
	return Math.fround(a) === Math.fround(b);
}

function fitsF32(v: number): boolean {
	const f = Math.fround(v);
	return f === v || Math.abs(f - v) <= Math.abs(v) * 1e-6;
}

/**
 * Where the first number that is not finite (NaN, ±Infinity) sits in a document ("skins[0].attachments.a.b.x"),
 * or null. JSON has no such numbers (JSON.stringify writes null, which reads back as 0 or a default), so a
 * document holding one would draw differently from its .l2d: a NaN vertex draws nothing.
 */
export function nonFinite(v: unknown, path = ''): string | null {
	if (typeof v === 'number') return Number.isFinite(v) ? null : `${path || '(root)'} is ${v}`;
	if (v === null || typeof v !== 'object') return null;
	if (Array.isArray(v) || ArrayBuffer.isView(v)) {
		const a = v as ArrayLike<unknown>;
		for (let i = 0; i < a.length; i++) {
			const f = nonFinite(a[i], `${path}[${i}]`);
			if (f) return f;
		}
		return null;
	}
	for (const [k, x] of Object.entries(v as Record<string, unknown>)) {
		const f = nonFinite(x, path ? `${path}.${k}` : k);
		if (f) return f;
	}
	return null;
}

/** Encode a document; throws on a number that is not finite (see nonFinite), naming where it is. */
export function encodeL2db(json: L2dJson): Uint8Array {
	const bad = nonFinite(json);
	if (bad) throw new Error(`l2db: ${bad} (a number must be finite; the .l2d would write it as null)`);
	const w = new Writer();
	for (const b of MAGIC) w.byte(b);
	w.byte(BINARY_VERSION);
	w.value(json);
	return w.bytes();
}

export function isL2db(bytes: Uint8Array): boolean {
	return bytes.length >= 5 && MAGIC.every((b, i) => bytes[i] === b);
}

/**
 * Key rows stored by columns, as the binary keeps them (binary.ts, tag 12), not yet decoded: the
 * reader fills a timeline's arrays straight from the bytes (fillTimeline), with nothing in between.
 */
export class KeyTable {
	constructor(
		readonly bytes: Uint8Array,
		readonly view: DataView,
		/** Offset of the times, after the count, channel count and time mode. */
		readonly offset: number,
		readonly length: number,
		readonly channels: number,
		readonly mode: number,
	) {}

	/**
	 * Decode into arrays: key times, values (key * channels + channel), curve per key (0 linear, 1
	 * stepped, 2 bezier) and handles (x1, y1, x2, y2 per key and channel, x normalised to the segment).
	 * With a timeline, its own arrays are filled and bezier handles written in its absolute units.
	 */
	decode(times: Float64Array, values: Float32Array, curves: Uint8Array, handles: Float64Array | null, timeline: CurveTimeline | null = null): void {
		const bytes = this.bytes;
		const view = this.view;
		const n = this.length;
		const c = this.channels;
		let p = this.offset;
		const varint = (): number => {
			let v = 0;
			let mul = 1;
			for (;;) {
				const b = bytes[p++];
				v += (b & 0x7f) * mul;
				if (b < 0x80) return v;
				mul *= 0x80;
			}
		};
		const mode = this.mode;
		for (let i = 0; i < n; i++) {
			if (mode === 0) times[i] = varint() / 30;
			else if (mode === 1) times[i] = varint() / 10000;
			else {
				times[i] = view.getFloat64(p, true);
				p += 8;
			}
		}
		for (let i = 0; i < n * c; i++) {
			values[i] = view.getFloat32(p, true);
			p += 4;
		}
		const curveStart = p;
		p += n;
		for (let i = 0; i < n; i++) {
			const curve = bytes[curveStart + i];
			curves[i] = i === n - 1 && timeline ? 0 : curve;
			if (curve !== 2) continue;
			const t0 = times[i];
			const dt = times[i + 1] - t0;
			for (let ch = 0; ch < c; ch++) {
				const f = bytes[p++];
				let x1: number;
				let x2: number;
				let y1 = values[i * c + ch];
				let y2 = values[(i + 1) * c + ch];
				if (f & 4) x1 = 1 / 3;
				else if (f & 8) x1 = varint() / 10000 / dt;
				else {
					x1 = view.getFloat32(p, true);
					p += 4;
				}
				if (f & 16) x2 = 2 / 3;
				else if (f & 32) x2 = varint() / 10000 / dt;
				else {
					x2 = view.getFloat32(p, true);
					p += 4;
				}
				if (!(f & 1)) {
					y1 = view.getFloat32(p, true);
					p += 4;
				}
				if (!(f & 2)) {
					y2 = view.getFloat32(p, true);
					p += 4;
				}
				if (timeline) {
					if (i < n - 1) timeline.setBezier(i, ch, t0 + x1 * dt, y1, t0 + x2 * dt, y2);
				} else if (handles) {
					const z = (i * c + ch) * 4;
					handles[z] = x1;
					handles[z + 1] = y1;
					handles[z + 2] = x2;
					handles[z + 3] = y2;
				}
			}
		}
	}

	/** The same keys as rows [time, v1..vc, curve?]. */
	rows(): unknown[][] {
		const n = this.length;
		const c = this.channels;
		const times = new Float64Array(n);
		const values = new Float32Array(n * c);
		const curves = new Uint8Array(n);
		const handles = new Float64Array(n * c * 4);
		this.decode(times, values, curves, handles);
		const out: unknown[][] = [];
		for (let k = 0; k < n; k++) {
			const row: unknown[] = [times[k]];
			for (let ch = 0; ch < c; ch++) row.push(values[k * c + ch]);
			if (curves[k] === 1) row.push('s');
			else if (curves[k] === 2) row.push(Array.from(handles.subarray(k * c * 4, (k + 1) * c * 4)));
			out.push(row);
		}
		return out;
	}
}

const LITTLE_ENDIAN = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1;

export interface DecodeOptions {
	/**
	 * Return number arrays as typed arrays (Float32Array, Int32Array), key tables as KeyTable
	 * (columns left in the bytes) and each animation's timelines as a LazyValue: what the runtime's
	 * reader takes, and much faster to make.
	 */
	typed?: boolean;
}

/**
 * A value left in the bytes, decoded when asked for (typed decoding leaves each animation's timelines
 * this way). Strings first seen inside it were already given their ids when it was skipped.
 */
export class LazyValue {
	constructor(
		private readonly decoder: Decoder,
		private readonly offset: number,
		private readonly stringBase: number,
		/** For an animation's timelines: the time of the last key (an animation is never shorter). */
		readonly lastKey = 0,
	) {}

	decode(): unknown {
		return this.decoder.replay(this.offset, this.stringBase);
	}
}

class Decoder {
	p = 5;
	readonly view: DataView;
	readonly dec = new TextDecoder();
	readonly strings: string[] = [];
	/** While replaying a lazy value: the id the next new string takes (-1 when decoding normally). */
	private replayId = -1;
	private depth = 0;

	constructor(
		readonly bytes: Uint8Array,
		readonly typed: boolean,
	) {
		this.view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
	}

	varint(): number {
		const bytes = this.bytes;
		let v = 0;
		let mul = 1;
		for (;;) {
			const b = bytes[this.p++];
			v += (b & 0x7f) * mul;
			if (b < 0x80) return v;
			mul *= 0x80;
		}
	}

	zigzag(): number {
		const u = this.varint();
		return u % 2 === 0 ? u / 2 : -(u + 1) / 2;
	}

	/** Decode the value at `offset` again (see LazyValue), with the strings it introduced. */
	replay(offset: number, stringBase: number): unknown {
		const p = this.p;
		const id = this.replayId;
		this.p = offset;
		this.replayId = stringBase;
		try {
			return this.value();
		} finally {
			this.p = p;
			this.replayId = id;
		}
	}

	value(): unknown {
		const bytes = this.bytes;
		const view = this.view;
		const tag = bytes[this.p++];
		switch (tag) {
			case 0:
				return null;
			case 1:
				return false;
			case 2:
				return true;
			case 3:
				return this.zigzag();
			case 4: {
				const v = view.getFloat32(this.p, true);
				this.p += 4;
				return v;
			}
			case 5: {
				const v = view.getFloat64(this.p, true);
				this.p += 8;
				return v;
			}
			case 6: {
				const n = this.varint();
				if (this.replayId >= 0) {
					this.p += n;
					return this.strings[this.replayId++];
				}
				const s = this.dec.decode(bytes.subarray(this.p, this.p + n));
				this.p += n;
				this.strings.push(s);
				return s;
			}
			case 7:
				return this.strings[this.varint()];
			case 8: {
				const n = this.varint();
				const a = new Array(n);
				this.depth++;
				for (let i = 0; i < n; i++) a[i] = this.value();
				this.depth--;
				return a;
			}
			case 9: {
				const n = this.varint();
				const o: Record<string, unknown> = {};
				this.depth++;
				for (let i = 0; i < n; i++) {
					const k = this.value() as string;
					// An animation's timelines (depth 3: document, animations, animation) are left lazy.
					if (this.typed && this.depth === 3 && k === 'timelines' && this.replayId < 0 && bytes[this.p] === 8) {
						const at = this.p;
						const base = this.strings.length;
						o[k] = new LazyValue(this, at, base, this.skipTimelines());
					} else o[k] = this.value();
				}
				this.depth--;
				return o;
			}
			case 10: {
				const n = this.varint();
				if (this.typed) {
					let a: Float32Array;
					if (LITTLE_ENDIAN) a = new Float32Array(bytes.slice(this.p, this.p + n * 4).buffer);
					else {
						a = new Float32Array(n);
						for (let i = 0; i < n; i++) a[i] = view.getFloat32(this.p + i * 4, true);
					}
					this.p += n * 4;
					return a;
				}
				const a = new Array<number>(n);
				for (let i = 0; i < n; i++) {
					a[i] = view.getFloat32(this.p, true);
					this.p += 4;
				}
				return a;
			}
			case 11: {
				const n = this.varint();
				const a = this.typed ? new Int32Array(n) : new Array<number>(n);
				// Mesh indices and weights' bone lists are long: the varints are read in place.
				let p = this.p;
				for (let i = 0; i < n; i++) {
					let v = 0;
					let mul = 1;
					let b: number;
					do {
						b = bytes[p++];
						v += (b & 0x7f) * mul;
						mul *= 0x80;
					} while (b >= 0x80);
					a[i] = v % 2 === 0 ? v / 2 : -(v + 1) / 2;
				}
				this.p = p;
				return a;
			}
			case 12: {
				const n = this.varint();
				const c = this.varint();
				const mode = bytes[this.p++];
				const at = this.p;
				this.skipKeyTable(n, c, mode);
				const table = new KeyTable(bytes, view, at, n, c, mode);
				return this.typed ? table : table.rows();
			}
		}
		throw new Error(`l2db: bad tag ${tag} at ${this.p - 1}`);
	}

	/** Step over a value without building it (new strings still get their ids). */
	skip(): void {
		const bytes = this.bytes;
		const tag = bytes[this.p++];
		switch (tag) {
			case 0:
			case 1:
			case 2:
				return;
			case 3:
			case 7:
				this.varint();
				return;
			case 4:
				this.p += 4;
				return;
			case 5:
				this.p += 8;
				return;
			case 6: {
				const n = this.varint();
				this.strings.push(this.dec.decode(bytes.subarray(this.p, this.p + n)));
				this.p += n;
				return;
			}
			case 8: {
				const n = this.varint();
				for (let i = 0; i < n; i++) this.skip();
				return;
			}
			case 9: {
				const n = this.varint();
				for (let i = 0; i < n * 2; i++) this.skip();
				return;
			}
			case 10: {
				const n = this.varint();
				this.p += n * 4;
				return;
			}
			case 11: {
				const n = this.varint();
				for (let i = 0; i < n; i++) while (bytes[this.p++] >= 0x80);
				return;
			}
			case 12: {
				const n = this.varint();
				const c = this.varint();
				const mode = bytes[this.p++];
				this.skipKeyTable(n, c, mode);
				return;
			}
		}
		throw new Error(`l2db: bad tag ${tag} at ${this.p - 1}`);
	}

	/** Step over a list of timelines; returns the time of the last key in any of them. */
	private skipTimelines(): number {
		const bytes = this.bytes;
		let last = 0;
		this.p++; // array
		const n = this.varint();
		for (let i = 0; i < n; i++) {
			if (bytes[this.p] !== 9) {
				this.skip();
				continue;
			}
			this.p++;
			const fields = this.varint();
			for (let f = 0; f < fields; f++) {
				const k = this.value();
				if (k === 'keys') last = Math.max(last, this.skipKeys());
				else this.skip();
			}
		}
		return last;
	}

	/** Step over a timeline's keys (a key table, rows [time, ...], or a list of times); returns the last time. */
	private skipKeys(): number {
		const bytes = this.bytes;
		const tag = bytes[this.p];
		let last = 0;
		if (tag === 12) {
			this.p++;
			const n = this.varint();
			const c = this.varint();
			const mode = bytes[this.p++];
			const times = this.p;
			if (mode === 2) last = n > 0 ? this.view.getFloat64(times + (n - 1) * 8, true) : 0;
			else for (let i = 0; i < n; i++) last = this.varint() / (mode === 0 ? 30 : 10000);
			this.p = times;
			this.skipKeyTable(n, c, mode);
			return last;
		}
		if (tag === 8) {
			this.p++;
			const n = this.varint();
			for (let i = 0; i < n; i++) {
				if (bytes[this.p] === 8) {
					// A row: its first value is the key's time.
					this.p++;
					const m = this.varint();
					if (m > 0) {
						const t = this.value();
						if (typeof t === 'number' && t > last) last = t;
						for (let k = 1; k < m; k++) this.skip();
					}
				} else {
					const t = this.value();
					if (typeof t === 'number' && t > last) last = t;
				}
			}
			return last;
		}
		const v = this.value();
		if (v && typeof v === 'object' && 'length' in v) {
			const a = v as ArrayLike<number>;
			for (let i = 0; i < a.length; i++) if (a[i] > last) last = a[i];
		}
		return last;
	}

	/** Step over a key table's columns (see Writer.keyTable), from its times. */
	private skipKeyTable(n: number, c: number, mode: number): void {
		const bytes = this.bytes;
		let p = this.p;
		if (mode === 2) p += n * 8;
		else for (let i = 0; i < n; i++) while (bytes[p++] >= 0x80);
		p += n * c * 4;
		const curves = p;
		p += n;
		for (let i = 0; i < n; i++) {
			if (bytes[curves + i] !== 2) continue;
			for (let ch = 0; ch < c; ch++) {
				const f = bytes[p++];
				if (f & 8) while (bytes[p++] >= 0x80);
				else if (!(f & 4)) p += 4;
				if (f & 32) while (bytes[p++] >= 0x80);
				else if (!(f & 16)) p += 4;
				if (!(f & 1)) p += 4;
				if (!(f & 2)) p += 4;
			}
		}
		this.p = p;
	}
}

export function decodeL2db(bytes: Uint8Array, options: DecodeOptions = {}): L2dJson {
	if (!isL2db(bytes)) throw new Error('l2db: bad magic');
	if (bytes[4] > BINARY_VERSION) throw new Error(`l2db: version ${bytes[4]} is newer than this runtime`);
	// Typed decoding leaves animations in the bytes until first used: it keeps its own copy, so a caller
	// may reuse its buffer.
	const typed = options.typed === true;
	return new Decoder(typed ? bytes.slice() : bytes, typed).value() as L2dJson;
}
