// Copied from LLM2D runtime/flipstage/blockstream.ts at 9f66df9 by tools/flipstage/install.py. Do not edit here:
// change it in LLM2D and run the installer again.
// BlockStream: FlipStage frames as GPU blocks (ASTC 4x4 on phones, BC7 on desktops) coded across time (docs/BLOCKSTREAM.md; files made by
// tools/flipstage/blockstream/encode.py). The device does no encoder search and runs no transcoder: a clip's file is
// inflated once by the browser (DecompressionStream, native), and each frame is rebuilt from the frames before it by
// copying 16-byte blocks, then cropped to the frame's rect: GPU frames of the packs' rects, in the file's format.
//
// It is a frame source for CharacterPlayer (the same `prepare(url)` PackSource answers): use it on a device whose GPU
// takes the files' format (ASTC 4x4 or BC7), and keep PackSource for the others (RGBA). The character's set is the packs' set with each
// clip's pack swapped for its BlockStream file and each frame's byte offset for its index (`blockStreamSet`).
//
// File (little endian): 'BST1' (ASTC 4x4) or 'BST7' (BC7) u8 version (2) u8 refs u16 bx u16 by u16 frames i16 x0 i16 y0 u32 nNew u32 nMove,
// 16 bytes: the empty block, frames x 4 i16: each frame's rect (x, y, w, h), u32 compressed length, then deflate-raw
// of: maps (frames x by x bx bytes: 0 empty, 1..refs copy from frame t-k at the same place, 254 move, 255 new), moves
// (int8 dy, dx in blocks per MOVE block, from frame t-1), news (the NEW blocks as 16 byte planes). A file may hold
// several such segments back to back (frames on two 4 px grid phases); each decodes on its own.
//
// No imports: this file is copied as-is into games (their `src/flipstage/`).

/** a frame ready for the GPU, as CharacterPlayer's sources give it */
export interface BlockFrame {
	t: 'compressed';
	data: Uint8Array;
	w: number;
	h: number;
	format: BlockFormat;
	ms: number;
}

/** the GPU block format of a BlockStream file */
export type BlockFormat = 'astc' | 'bc7';
const MAGIC = { astc: 0x31545342 /* 'BST1' */, bc7: 0x37545342 /* 'BST7' */ } as const;
const formatOf = (v: DataView): BlockFormat | null => {
	if (v.byteLength < 5 || v.getUint8(4) !== 2) return null;
	const m = v.getUint32(0, true);
	return m === MAGIC.astc ? 'astc' : m === MAGIC.bc7 ? 'bc7' : null;
};

const MOVE = 254;
const NEW = 255;

/** one clip's file, inflated, and the decoder's state */
class Clip {
	readonly refs: number;
	readonly bx: number;
	readonly by: number;
	readonly frames: number;
	readonly x0: number;
	readonly y0: number;
	readonly rects: Int16Array;
	private maps: Uint8Array;
	private moves: Int8Array;
	private planes: Uint8Array;
	private nNew: number;
	private empty: Uint32Array;
	/** per frame: where its moves and new blocks start */
	private moveAt: Uint32Array;
	private newAt: Uint32Array;
	/** the last `refs` frames' blocks, a ring (frame i in slot i % refs): made when the clip decodes, given back
	 * `idleMs` after its last frame (a clip's played frames stay on the GPU or are asked again from frame 0) */
	private ring: Uint32Array[] | null = null;
	private idle: ReturnType<typeof setTimeout> | null = null;
	idleMs = 2000;
	/** the next frame the decoder makes (frames below it, down to next - refs, are in the ring) */
	private next = 0;
	/** frames decoded (QA) */
	decoded = 0;

	constructor(
		head: DataView,
		payload: Uint8Array,
		readonly format: BlockFormat = 'astc',
	) {
		this.refs = head.getUint8(5);
		this.bx = head.getUint16(6, true);
		this.by = head.getUint16(8, true);
		this.frames = head.getUint16(10, true);
		this.x0 = head.getInt16(12, true);
		this.y0 = head.getInt16(14, true);
		this.nNew = head.getUint32(16, true);
		const nMove = head.getUint32(20, true);
		this.empty = new Uint32Array(head.buffer.slice(head.byteOffset + 24, head.byteOffset + 40));
		this.rects = new Int16Array(head.buffer.slice(head.byteOffset + 40, head.byteOffset + 40 + this.frames * 8));
		const n = this.bx * this.by;
		this.maps = payload.subarray(0, this.frames * n);
		this.moves = new Int8Array(payload.buffer, payload.byteOffset + this.frames * n, nMove * 2);
		this.planes = payload.subarray(this.frames * n + nMove * 2, this.frames * n + nMove * 2 + this.nNew * 16);
		if (this.planes.length !== this.nNew * 16) throw new Error('BlockStream: payload too short');
		this.moveAt = new Uint32Array(this.frames + 1);
		this.newAt = new Uint32Array(this.frames + 1);
		for (let i = 0, mv = 0, nw = 0; i < this.frames; i++) {
			this.moveAt[i] = mv;
			this.newAt[i] = nw;
			const m = this.maps.subarray(i * n, i * n + n);
			for (let b = 0; b < n; b++) {
				if (m[b] === MOVE) mv++;
				else if (m[b] === NEW) nw++;
			}
			this.moveAt[i + 1] = mv;
			this.newAt[i + 1] = nw;
		}
		if (this.moveAt[this.frames] !== nMove || this.newAt[this.frames] !== this.nNew) throw new Error('BlockStream: counts differ');
	}

	/** the ring, made if it was given back (the decoder then starts again at frame 0) */
	private rings(): Uint32Array[] {
		if (this.idle) clearTimeout(this.idle);
		this.idle = setTimeout(() => {
			this.ring = null;
			this.next = 0;
			this.idle = null;
		}, this.idleMs);
		if (!this.ring) {
			const n = this.bx * this.by;
			this.ring = Array.from({ length: this.refs }, () => new Uint32Array(n * 4));
			this.next = 0;
		}
		return this.ring;
	}

	/** the bytes this clip holds now: its inflated data and, while it decodes, its ring (QA) */
	get bytes() {
		return this.maps.byteLength + this.moves.byteLength + this.planes.byteLength + (this.ring ? this.ring.length * this.ring[0]!.byteLength : 0);
	}

	/** frame i's blocks (the whole canvas): from the ring, or decoded forward (from frame 0 when it is behind) */
	private blocksOf(i: number): Uint32Array {
		const ring = this.rings();
		if (i < this.next && i >= this.next - this.refs) return ring[i % this.refs]!;
		if (i < this.next) this.next = 0; // frame 0 refers to nothing: a clip starts there
		while (this.next <= i) this.decode(ring, this.next++);
		return ring[i % this.refs]!;
	}

	private decode(ring: Uint32Array[], i: number) {
		const n = this.bx * this.by;
		const bx = this.bx;
		const map = this.maps.subarray(i * n, i * n + n);
		const cur = ring[i % this.refs]!;
		const prev = i > 0 ? ring[(i - 1) % this.refs]! : cur;
		const e0 = this.empty[0]!, e1 = this.empty[1]!, e2 = this.empty[2]!, e3 = this.empty[3]!;
		const pl = this.planes;
		const nNew = this.nNew;
		const out8 = new Uint8Array(cur.buffer, cur.byteOffset, cur.byteLength);
		let mv = this.moveAt[i]! * 2;
		let nw = this.newAt[i]!;
		for (let b = 0; b < n; b++) {
			const c = map[b]!;
			const o = b * 4;
			if (c === 0) {
				cur[o] = e0;
				cur[o + 1] = e1;
				cur[o + 2] = e2;
				cur[o + 3] = e3;
			} else if (c === NEW) {
				const o8 = b * 16;
				for (let p = 0; p < 16; p++) out8[o8 + p] = pl[p * nNew + nw]!;
				nw++;
			} else if (c === MOVE) {
				const s = (b + this.moves[mv]! * bx + this.moves[mv + 1]!) * 4;
				mv += 2;
				cur[o] = prev[s]!;
				cur[o + 1] = prev[s + 1]!;
				cur[o + 2] = prev[s + 2]!;
				cur[o + 3] = prev[s + 3]!;
			} else {
				const src = ring[(i - c) % this.refs]!;
				cur[o] = src[o]!;
				cur[o + 1] = src[o + 1]!;
				cur[o + 2] = src[o + 2]!;
				cur[o + 3] = src[o + 3]!;
			}
		}
		this.decoded++;
	}

	/** frame i cropped to its rect: ASTC 4x4 blocks, row by row (into `into` when it is large enough) */
	frame(i: number, into?: ArrayBuffer): { data: Uint8Array; w: number; h: number } {
		const r = this.rects;
		const x = r[i * 4]!, y = r[i * 4 + 1]!, w = r[i * 4 + 2]!, h = r[i * 4 + 3]!;
		const all = this.blocksOf(i);
		const all8 = new Uint8Array(all.buffer, all.byteOffset, all.byteLength);
		const cw = w >> 2, ch = h >> 2, cx = (x - this.x0) >> 2, cy = (y - this.y0) >> 2;
		const size = cw * ch * 16;
		const data = into && into.byteLength >= size ? new Uint8Array(into, 0, size) : new Uint8Array(size);
		for (let row = 0; row < ch; row++) {
			const s = ((cy + row) * this.bx + cx) * 16;
			data.set(all8.subarray(s, s + cw * 16), row * cw * 16);
		}
		return { data, w, h };
	}
}

const inflate = async (bytes: Uint8Array): Promise<Uint8Array> => {
	const ds = new DecompressionStream('deflate-raw');
	const out = new Response(new Blob([bytes as BlobPart]).stream().pipeThrough(ds));
	return new Uint8Array(await out.arrayBuffer());
};

/** this browser can inflate BlockStream files natively (DecompressionStream 'deflate-raw': Chrome 103+, Safari 16.4+,
 * Firefox 113+); where it cannot (an iPhone 6s or 7 on iOS 15), keep the packs */
export const blockStreamSupported = (): boolean => {
	try {
		return typeof DecompressionStream !== 'undefined' && !!new DecompressionStream('deflate-raw');
	} catch {
		return false;
	}
};

/** what a BlockStream file opens to: one segment's clip, or several back to back */
export interface BlockClip {
	readonly frames: number;
	readonly format: BlockFormat;
	readonly bytes: number;
	readonly decoded: number;
	frame(i: number, into?: ArrayBuffer): { data: Uint8Array; w: number; h: number };
}

/** a file's segments (a clip whose frames sit on two 4 px grid phases has one per run): each decodes on its own, frame
 * indexes run on across them */
class Segments implements BlockClip {
	readonly frames: number;
	readonly format: BlockFormat;
	constructor(private parts: Clip[]) {
		this.frames = parts.reduce((a, c) => a + c.frames, 0);
		this.format = parts[0]!.format;
	}
	get bytes() {
		return this.parts.reduce((a, c) => a + c.bytes, 0);
	}
	get decoded() {
		return this.parts.reduce((a, c) => a + c.decoded, 0);
	}
	frame(i: number, into?: ArrayBuffer) {
		for (const c of this.parts) {
			if (i < c.frames) return c.frame(i, into);
			i -= c.frames;
		}
		throw new Error(`frame ${i} past the clip's end`);
	}
}

/** parse a BlockStream file, all its segments (exported for tests and tools) */
export const openBlockStream = async (buf: ArrayBuffer): Promise<BlockClip> => {
	const parts: Clip[] = [];
	for (let off = 0; off < buf.byteLength; ) {
		const v = new DataView(buf, off);
		const format = formatOf(v);
		if (!format || (parts[0] && parts[0].format !== format)) throw new Error('not a BlockStream v2 file');
		const frames = v.getUint16(10, true);
		const at = 40 + frames * 8;
		const len = v.getUint32(at, true);
		const payload = await inflate(new Uint8Array(buf, off + at + 4, len));
		parts.push(new Clip(new DataView(buf, off, at), payload, format));
		off += at + 4 + len;
	}
	return parts.length === 1 ? parts[0]! : new Segments(parts);
};

/**
 * Frames from BlockStream files of one format (`format`: ASTC 4x4 on phones, BC7 on desktops). The same calls as PackSource: `pack(file)` downloads a file (a
 * BlockStream clip, or any other file of the character such as `morphs.bin`), `prepare(url)` gives a frame, `url` =
 * `<file>#<frame index>:0[:w:h]`, as `blockStreamSet` writes the clip table.
 */
export class BlockStreamSource {
	downloaded = 0;
	/** a clip opened (inflated and indexed) and not used for this long is closed again, ms: its compressed file stays,
	 * so it opens again when next asked (default 30 s; Infinity keeps every clip open once opened) */
	closeIdleMs = 30000;
	private files = new Map<string, Promise<ArrayBuffer>>();
	/** BlockStream files as downloaded (compressed): kept, opened on first use */
	private raw = new Map<string, ArrayBuffer>();
	private clips = new Map<string, Promise<BlockClip>>();
	private used = new Map<string, number>();
	private inflight = new Map<string, AbortController>();
	private sweeper: ReturnType<typeof setInterval> | null = null;
	private pool: ArrayBuffer[] = [];

	/** `url(file)`: a file in the character's asset folder as the game serves it */
	constructor(
		private url: (file: string) => string,
		readonly format: BlockFormat = 'astc',
	) {}

	warm() {
		return Promise.resolve();
	}

	/** a file of the character, downloaded. A BlockStream file is kept compressed (the promise then holds an empty
	 * buffer: the player only waits on it) and opened when its first frame is asked for; any other file (`morphs.bin`)
	 * is returned as it came */
	pack(file: string): Promise<ArrayBuffer> {
		let p = this.files.get(file);
		if (!p) {
			const ac = typeof AbortController === 'undefined' ? null : new AbortController();
			if (ac) this.inflight.set(file, ac);
			const got = fetch(this.url(file), ac ? { signal: ac.signal } : undefined).then((r) => {
				if (!r.ok) throw new Error(`${file}: ${r.status}`);
				return r.arrayBuffer();
			});
			p = got.then((b) => {
				this.inflight.delete(file);
				this.downloaded += b.byteLength;
				const f = formatOf(new DataView(b, 0, Math.min(8, b.byteLength)));
				if (!f) return b;
				if (f !== this.format) throw new Error(`${file}: a ${f} BlockStream file, this source plays ${this.format}`);
				this.raw.set(file, b);
				return new ArrayBuffer(0);
			});
			p.catch(() => this.drop(file));
			this.files.set(file, p);
		}
		return p;
	}

	/** forget a file (a clip that will not play again): its blocks go to the garbage collector, a download still under
	 * way stops (the line is left to what the game loads instead); asked again, it downloads again */
	drop(file: string) {
		this.inflight.get(file)?.abort();
		this.inflight.delete(file);
		this.files.delete(file);
		this.raw.delete(file);
		this.clips.delete(file);
		this.used.delete(file);
	}

	/** the clip of a file, opened now if it is not (inflated natively, then indexed: about 30 ms for a 3 MB file on a
	 * desktop core) */
	private async clip(file: string): Promise<BlockClip> {
		await this.pack(file);
		this.used.set(file, performance.now());
		let c = this.clips.get(file);
		if (!c) {
			const b = this.raw.get(file);
			if (!b) throw new Error(`${file}: not a BlockStream file`);
			const t0 = performance.now();
			c = openBlockStream(b);
			this.clips.set(file, c);
			void c.then(
				() => (this.openMs[file] = Math.round(performance.now() - t0)),
				() => this.clips.delete(file),
			);
			this.sweep();
		}
		return c;
	}

	/** close the clips not used for `closeIdleMs` (their compressed files stay) */
	private sweep() {
		if (this.sweeper || !Number.isFinite(this.closeIdleMs)) return;
		this.sweeper = setInterval(
			() => {
				const now = performance.now();
				for (const [f, t] of this.used) if (now - t > this.closeIdleMs && this.clips.has(f)) this.clips.delete(f);
				if (!this.clips.size && this.sweeper) {
					clearInterval(this.sweeper);
					this.sweeper = null;
				}
			},
			Math.min(5000, Math.max(50, this.closeIdleMs / 2)),
		);
	}

	/** the last 256 frames' work in prepare(), ms (QA: PackSource's transcodeMs counterpart) */
	readonly prepareMs: number[] = [];

	/** per BlockStream file, the time to inflate and index it when it was last opened (ms, QA) */
	readonly openMs: Record<string, number> = {};

	/** the bytes held now: every file compressed, plus the opened clips' blocks (QA) */
	async heldBytes() {
		let n = 0;
		for (const b of this.raw.values()) n += b.byteLength;
		for (const c of this.clips.values()) n += (await c).bytes;
		return n;
	}

	/** clips open now (QA) */
	get openClips() {
		return this.clips.size;
	}

	/** a buffer the GPU has finished with: reused for a later frame of about its size */
	recycle(buf: ArrayBuffer) {
		if (this.pool.length < 16) this.pool.push(buf);
	}

	async prepare(url: string): Promise<BlockFrame> {
		const [file, range] = url.split('#');
		const [index, , fw, fh] = range!.split(':').map(Number);
		const c = await this.clip(file!);
		// the work for this frame alone: the decode (forward from the frames before it) and the crop
		const t0 = performance.now();
		const size = fw && fh ? (fw >> 2) * (fh >> 2) * 16 : 0;
		let into: ArrayBuffer | undefined;
		if (size) {
			const k = this.pool.findIndex((b) => b.byteLength >= size && b.byteLength <= size * 1.5);
			if (k >= 0) into = this.pool.splice(k, 1)[0];
		}
		const f = c.frame(index!, into);
		const ms = performance.now() - t0;
		this.prepareMs.push(+ms.toFixed(2));
		if (this.prepareMs.length > 256) this.prepareMs.shift();
		return { t: 'compressed', data: f.data, w: f.w, h: f.h, format: this.format, ms };
	}

	/** frames decoded so far, every clip (QA) */
	async decodedFrames() {
		let n = 0;
		for (const c of this.clips.values()) n += (await c).decoded;
		return n;
	}
}

/** the clip table of a character's set with every pack named in `files` (pack -> BlockStream file) swapped for its
 * BlockStream file, and each frame's byte range for its index; packs not named stay */
export const blockStreamSet = <S extends { clips: Record<string, { tiers: Record<string, { pack: string; f: number[] }> }> }>(set: S, files: Record<string, string>): S => {
	const clips: Record<string, unknown> = {};
	for (const [name, clip] of Object.entries(set.clips)) {
		const tiers: Record<string, { pack: string; f: number[] }> = {};
		for (const [t, v] of Object.entries(clip.tiers)) {
			const bs = files[v.pack];
			if (!bs) {
				tiers[t] = v;
				continue;
			}
			const f = v.f.slice();
			for (let i = 0; i < f.length; i += 6) {
				f[i + 4] = i / 6;
				f[i + 5] = 0;
			}
			tiers[t] = { pack: bs, f };
		}
		clips[name] = { ...clip, tiers };
	}
	return { ...set, clips } as S;
};
