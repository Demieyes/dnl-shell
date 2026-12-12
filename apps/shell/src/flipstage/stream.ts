// Copied from LLM2D runtime/flipstage/stream.ts at 9f66df9 by tools/flipstage/install.py. Do not edit here:
// change it in LLM2D and run the installer again.
// FlipStage streamed clips: a long picture-swap clip (frames cut from a generated video, docs/research/04_FLIPSTAGE.md
// §9) played from a moving window of frames on the GPU instead of every frame at once.
//
// The downloaded frames stay in memory as their small files. A frame is transcoded (KTX2 -> ASTC/BC7) or decoded
// (WebP) off the main thread shortly before it is due, uploaded into a texture reused from a frame already shown, and
// handed back once shown. GPU memory is the window (about `aheadSeconds` of frames) plus the clip's first
// `headSeconds`, kept so the clip starts the moment it is called, whatever the clip's length.
//
// When the device falls behind (frames due but not ready), the frame before stays on screen (never a blank) and,
// after `lateLimit` such frames within a second, the clip steps down for the rest of the play: first to every other
// frame at the same size (12 fps from 24: half the work, full sharpness), then to its next tier (half size) at the
// full rate, then that tier at every other frame. The next play starts at the level this device needed (no change of
// rate mid-clip on every play), and tries one level better after two plays with nothing late and no step. A loop is
// one play that never ends, so it recovers within the play: one level better after two whole passes with nothing late
// (a stutter while the page loads left a character's idle at 12 fps for the session), and a loop kept whole on the
// GPU (`keepAll`) goes straight back to the top once every frame is resident (nothing can be late any more).
import { BindGroup, BufferImageSource, CompressedSource, ImageSource, Texture, TextureSource, type Renderer } from 'pixi.js';
import type { Prepared } from './prepared';

export interface StreamFrame {
	url: string;
	/** where the trimmed frame sits on the clip's canvas, in this tier's pixels */
	x: number;
	y: number;
	w: number;
	h: number;
}
export interface StreamTier {
	/** this tier's pixel size relative to tier 0 (1, 0.5) */
	scale: number;
	kind: 'ktx2' | 'webp';
	frames: StreamFrame[];
}
export interface StreamClipData {
	name: string;
	fps: number;
	loop: boolean;
	/** tier 0 canvas size, px */
	canvas: [number, number];
	/** best first; later tiers are the step-down */
	tiers: StreamTier[];
}

/** what makes a frame ready for the GPU (TextureStore.prepare) */
export interface FrameSource {
	prepare(url: string, kind: StreamTier['kind'], priority?: 'high' | 'low' | 'auto'): Promise<Prepared>;
}
/** what puts a ready frame on the GPU, reusing a released slot when it can */
export interface FrameGpu<S> {
	put(p: Prepared, reuse: S | null): S;
	bytes(s: S): number;
	free(s: S): void;
}

export interface StreamOptions {
	/** frames kept ahead of the playhead, seconds (default 1) */
	aheadSeconds?: number;
	/** the clip's first seconds, kept resident between plays so it starts at once (default 0.5) */
	headSeconds?: number;
	/** most frames uploaded per tick, to keep uploads from bunching on one display frame (default 2) */
	uploadsPerTick?: number;
	/** most frames being transcoded or decoded at once (default 3) */
	inflight?: number;
	/** frames late within one second before stepping down a tier (default 3) */
	lateLimit?: number;
	/** released textures kept for reuse (default 4) */
	spare?: number;
	/** a display frame longer than this (ms) is a freeze of the whole page, not the stream falling behind (default 250) */
	stallMs?: number;
	/** keep every frame once it is on the GPU (default false): a short loop that plays for minutes (a character's rest
	 * loop) then costs no transcoding and makes no garbage after its first pass. Only for a clip whose whole GPU size
	 * is affordable. */
	keepAll?: boolean;
}

interface Resident<S> {
	slot: S;
	tier: number;
	head: boolean;
}

export interface StreamView<S> {
	slot: S;
	frame: StreamFrame;
	/** tier scale: draw at (x, y, w, h) / scale on the tier 0 canvas */
	scale: number;
	index: number;
}

export class StreamClip<S> {
	readonly stats = { late: 0, lateFrames: [] as number[], stalls: 0, stepDowns: 0, stepUps: 0, earlySteps: 0, lowest: 0, prepareMs: [] as number[], uploadMs: [] as number[], peakBytes: 0, peakFrames: 0, shown: 0 };
	private resident = new Map<number, Resident<S>>();
	private pending = new Set<string>(); // `${tier}:${index}`
	private ready: { i: number; tier: number; p: Prepared; asked: number }[] = [];
	private clock = 0;
	private stalled = false;
	private spare: S[] = [];
	private tier = 0;
	private stride = 1;
	private level = 0;
	private t = 0;
	private wanted = -1;
	private shownIndex = -1;
	private playing = false;
	private ended = false;
	private lateTimes: number[] = [];
	private steppedAt = -1e9;
	/** a loop's passes: the pass the playhead is in, late frames when it began, clean passes in a row */
	private pass = 0;
	private lateAtPass = 0;
	private cleanPasses = 0;
	private startedAt = 0;
	/** the level the next play starts at, learnt from this device's last plays */
	private startLevel = 0;
	/** the best level allowed now: a tier whose file has not arrived is never asked for (`setFloor`) */
	private floor = 0;
	private cleanPlays = 0;
	private playedOnce = false;
	private lateAtStart = 0;
	/** tick-clock times of frames made resident in the last second (the device's real rate) */
	private arrivals: number[] = [];
	/** how long a frame takes from request to ready, ms (moving average) */
	private latency = 0;
	private readonly ahead: number;
	private readonly head: number;
	private readonly o: Required<StreamOptions>;
	private generation = 0;

	constructor(
		readonly clip: StreamClipData,
		private src: FrameSource,
		private gpu: FrameGpu<S>,
		opts: StreamOptions = {},
	) {
		this.o = { aheadSeconds: 1, headSeconds: 0.5, uploadsPerTick: 2, inflight: 3, lateLimit: 3, spare: 4, stallMs: 250, keepAll: false, ...opts };
		this.ahead = Math.max(2, Math.ceil(this.o.aheadSeconds * clip.fps));
		this.head = Math.min(this.n, Math.ceil(this.o.headSeconds * clip.fps));
	}

	get n() {
		return this.clip.tiers[0]!.frames.length;
	}
	get tierIndex() {
		return this.tier;
	}
	/** 1: every frame; 2: every other frame (stepped down) */
	get frameStride() {
		return this.stride;
	}
	get isPlaying() {
		return this.playing;
	}
	get isEnded() {
		return this.ended;
	}
	/**
	 * The best level the clip may play at (0: all; 2: the second tier, every frame): a tier whose file has not arrived
	 * yet is never asked for. Lowering it (the better file arrived) moves a playing clip up at once.
	 */
	setFloor(level: number) {
		const was = this.floor;
		this.floor = Math.max(0, level);
		if (this.floor < was && this.playing && this.level > this.floor && this.level <= was) this.stepUp(this.clock, Math.max(this.floor, this.startLevel));
		else if (this.floor > this.level) this.setLevel(this.floor);
	}
	get floorLevel() {
		return this.floor;
	}

	/** the playhead in frames since play() (fractional; a loop's is not wrapped) */
	get position() {
		return this.t * this.clip.fps;
	}

	/**
	 * Make the clip's head resident (kept between plays) and fill its first window (call when the book says the clip
	 * will play: it then starts at once, with its first second already on the GPU).
	 */
	async cue() {
		// the last play's frames (its end) are no use to the next, which starts at frame 0
		// (the frame on screen stays: the caller is still drawing it)
		if (!this.playing) for (const [i, r] of this.resident) if (!r.head && i >= this.ahead && i !== this.shownIndex) this.drop(i);
		const need: Promise<void>[] = [];
		const tier = Math.min(this.clip.tiers.length - 1, Math.floor(Math.max(this.startLevel, this.floor) / 2));
		for (let i = 0; i < Math.min(this.n, Math.max(this.head, this.ahead)); i++) if (!this.resident.has(i)) need.push(this.fetchNow(i, tier, i < this.head || this.o.keepAll));
		await Promise.all(need);
	}

	/** start from frame 0, at the level this device needed last time (the top on a first play); the next tick shows it */
	play() {
		this.learn();
		this.setLevel(Math.max(this.startLevel, this.floor));
		this.playedOnce = true;
		this.lateAtStart = this.stats.late;
		this.steppedAt = -1e9;
		this.stats.lowest = this.level;
		this.t = 0;
		this.wanted = -1;
		this.shownIndex = -1;
		this.playing = true;
		this.ended = false;
		this.lateTimes = [];
		this.arrivals = [];
		this.pass = 0;
		this.lateAtPass = this.stats.late;
		this.cleanPasses = 0;
		this.startedAt = NaN; // set by the first tick: the tick clock is the caller's
	}

	/** stop and give the window back; the head and the frame on screen stay (destroy() frees everything) */
	stop() {
		this.playing = false;
		this.generation++;
		for (const r of this.ready) closePrepared(r.p);
		this.ready = [];
		for (const [i, r] of this.resident) if (!r.head && i !== this.shownIndex) this.drop(i);
	}

	/**
	 * Advance by dt ms (now = a clock in ms, for the late window). Returns the frame to draw: the one due, or when it
	 * is not ready the nearest earlier one in the window.
	 */
	tick(dt: number, now: number): StreamView<S> | null {
		if (!this.playing) return this.view(this.shownIndex);
		this.clock = now;
		if (Number.isNaN(this.startedAt)) this.startedAt = now;
		this.stalled = dt > this.o.stallMs;
		this.t += dt / 1000;
		let want = Math.floor(this.t * this.clip.fps + 1e-6);
		if (!this.clip.loop && want >= this.n) {
			want = this.n - 1;
			this.ended = true;
		}
		const idx = this.clip.loop ? want % this.n : want;
		if (this.clip.loop && Math.floor(want / this.n) !== this.pass) this.passDone(Math.floor(want / this.n), now);

		this.upload(idx);

		if (want !== this.wanted) {
			// the frame due now is late when it is not on the GPU. Frames passed between two ticks (a long display
			// frame) are skipped, not late: no engine could have shown them. After a freeze of the whole page (a display
			// frame longer than `stallMs`) the frame due is counted as a stall, not as the stream falling behind.
			if (dt > this.o.stallMs) this.stats.stalls++;
			else if (!this.resident.has(idx - (idx % this.stride))) {
				this.stats.late++;
				if (this.stats.lateFrames.length < 64) this.stats.lateFrames.push(idx);
				// frames late while a step takes effect don't count toward the next step
				if (now - this.steppedAt > 1000) this.lateTimes.push(now);
			}
			this.wanted = want;
		}
		if (this.resident.has(idx)) this.shownIndex = idx;
		else {
			for (let k = 1; k < this.ahead + this.head; k++) {
				const j = this.clip.loop ? (idx - k + this.n) % this.n : idx - k;
				if (j < 0) break;
				if (this.resident.has(j)) {
					this.shownIndex = j;
					break;
				}
			}
		}
		this.stats.shown++;

		while (this.lateTimes.length && now - this.lateTimes[0]! > 1000) this.lateTimes.shift();
		while (this.arrivals.length && now - this.arrivals[0]! > 1000) this.arrivals.shift();
		const canStep = this.level < this.clip.tiers.length * 2 - 1;
		if (canStep && this.lateTimes.length >= this.o.lateLimit) this.step(now);
		else if (canStep && !this.ended && now - Math.max(this.startedAt, this.steppedAt) > 1000) {
			// before any frame is late: the frames ready ahead are under half of what this level needs, and in the last
			// second the device made fewer than this level shows. The window is draining: step now.
			const need = Math.ceil(Math.min(this.ahead, this.n - idx) / this.stride);
			if (this.lead(idx) < need / 2 && this.arrivals.length < (this.clip.fps / this.stride) * 0.95) {
				this.stats.earlySteps++;
				this.step(now);
			}
		}

		if (this.ended) {
			// the last frame stays; what is resident stays too (a cue() for the next play may be filling the first window)
			if (this.resident.has(idx) || this.ready.length === 0) this.playing = false;
			return this.view(this.shownIndex);
		}
		// give back what the playhead has passed
		for (const [i, r] of this.resident) if (!r.head && i !== this.shownIndex && !this.inWindow(i, idx)) this.drop(i);

		// ask for the window, nearest first; a frame due sooner than one can come back is skipped (when behind, asking
		// for the frame due now only wastes the time the next one needs)
		const reach = Math.min(this.ahead - 1, Math.floor((this.latency / 1000) * this.clip.fps));
		// then, with slots to spare, frames held at a worse tier, asked for again (they stay on screen meanwhile)
		for (const upgrade of [false, true]) {
			for (let k = 0; k < this.ahead && this.pending.size < this.o.inflight; k++) {
				const w = want + k;
				if (!this.clip.loop && w >= this.n) break;
				const i = this.clip.loop ? w % this.n : w;
				const r = this.resident.get(i);
				if (i % this.stride || (r && (!upgrade || r.tier <= this.tier)) || (!r && upgrade) || this.isPending(i) || this.ready.some((q) => q.i === i)) continue;
				if (k < reach && i >= this.head && !r) continue;
				this.request(i, this.tier, k < 3 && !upgrade ? 'high' : 'auto');
			}
		}
		return this.view(this.shownIndex);
	}

	gpuBytes() {
		let n = 0;
		for (const r of this.resident.values()) n += this.gpu.bytes(r.slot);
		for (const s of this.spare) n += this.gpu.bytes(s);
		return n;
	}
	residentFrames() {
		return this.resident.size;
	}

	destroy() {
		this.stop();
		for (const i of [...this.resident.keys()]) this.drop(i, true);
		for (const s of this.spare) this.gpu.free(s);
		this.spare = [];
	}

	// ---

	/** a loop wrapped: back to the top when kept whole and all resident, else one level better after two clean passes */
	private passDone(pass: number, now: number) {
		this.pass = pass;
		const late = this.stats.late - this.lateAtPass;
		this.lateAtPass = this.stats.late;
		if (this.level <= this.floor) return;
		if (this.o.keepAll && this.allResident()) {
			this.stepUp(now, this.floor);
			return;
		}
		if (late > 0 || now - this.steppedAt < 1000) {
			this.cleanPasses = 0;
			return;
		}
		if (++this.cleanPasses >= 2) this.stepUp(now, this.level - 1);
	}
	/** a better level, with the second a step down gets: the window fills at the new rate before lateness counts */
	private stepUp(now: number, level: number) {
		this.setLevel(Math.max(level, this.floor));
		this.stats.stepUps++;
		this.cleanPasses = 0;
		this.steppedAt = now;
		this.lateTimes = [];
		this.arrivals = [];
	}
	/** every frame of the top tier on the GPU */
	private allResident() {
		for (let i = 0; i < this.n; i++) if (this.resident.get(i)?.tier !== 0) return false;
		return true;
	}

	/** after a play: start the next where this one ended up; after two clean plays, try one level better */
	private learn() {
		if (!this.playedOnce) return;
		const late = this.stats.late - this.lateAtStart;
		// a level the floor imposed (a file not yet arrived) is not something this device needed
		if (this.level > Math.max(this.startLevel, this.floor)) {
			this.startLevel = this.level;
			this.cleanPlays = 0;
		} else if (late === 0 && ++this.cleanPlays >= 2 && this.startLevel > 0) {
			this.startLevel--;
			this.cleanPlays = 0;
		}
	}
	/** the level a play starts at: 0 the top; see setLevel */
	get startingLevel() {
		return this.startLevel;
	}

	private step(now: number) {
		this.steppedAt = now;
		this.setLevel(this.level + 1);
		this.stats.stepDowns++;
		this.stats.lowest = Math.max(this.stats.lowest, this.level);
		this.lateTimes = [];
		this.arrivals = [];
	}

	/** frames this level shows from the playhead on that are already resident, in a row */
	private lead(idx: number) {
		let n = 0;
		for (let w = idx - (idx % this.stride); w < this.n || this.clip.loop; w += this.stride) {
			if (!this.resident.has(this.clip.loop ? w % this.n : w) || n >= this.ahead) break;
			n++;
		}
		return n;
	}

	/** level 0: tier 0 every frame; 1: tier 0 every other frame; 2: tier 1 every frame; 3: tier 1 every other frame… */
	private setLevel(l: number) {
		this.level = l;
		this.tier = Math.floor(l / 2);
		this.stride = 1 + (l % 2);
	}

	private view(i: number): StreamView<S> | null {
		const r = this.resident.get(i);
		if (!r) return null;
		const t = this.clip.tiers[r.tier]!;
		return { slot: r.slot, frame: t.frames[i]!, scale: t.scale, index: i };
	}

	private inWindow(i: number, idx: number) {
		const d = this.clip.loop ? (i - idx + this.n) % this.n : i - idx;
		return d >= 0 && d < this.ahead;
	}

	private isPending(i: number) {
		for (let t = 0; t < this.clip.tiers.length; t++) if (this.pending.has(`${t}:${i}`)) return true;
		return false;
	}

	private request(i: number, tier: number, priority: 'high' | 'auto') {
		const key = `${tier}:${i}`;
		this.pending.add(key);
		const gen = this.generation;
		const f = this.clip.tiers[tier]!.frames[i]!;
		const asked = this.clock;
		this.src
			.prepare(f.url, this.clip.tiers[tier]!.kind, priority)
			.then((p) => {
				this.pending.delete(key);
				capped(this.stats.prepareMs, p.ms);
				if (gen !== this.generation) return closePrepared(p);
				this.ready.push({ i, tier, p, asked });
			})
			.catch(() => this.pending.delete(key));
	}

	private async fetchNow(i: number, tier: number, head: boolean) {
		const f = this.clip.tiers[tier]!.frames[i]!;
		const p = await this.src.prepare(f.url, this.clip.tiers[tier]!.kind, 'high');
		capped(this.stats.prepareMs, p.ms);
		// a play that started while cue() was still filling may have placed this frame meanwhile (its window asks for
		// the same frames): keep that one, it can be the frame on screen; placing again would free its texture
		const r = this.resident.get(i);
		if (r) {
			if (head) r.head = true;
			closePrepared(p);
			return;
		}
		this.place(i, tier, p, head);
	}

	private upload(idx: number) {
		// nearest-due first
		this.ready.sort((a, b) => this.dist(a.i, idx) - this.dist(b.i, idx));
		let n = 0;
		// the cap spreads uploads over display frames, but never holds back the frame due now (after a long display
		// frame several are ready at once)
		while (this.ready.length && (n < this.o.uploadsPerTick || this.dist(this.ready[0]!.i, idx) === 0)) {
			const r = this.ready.shift()!;
			// request to ready, on the tick clock (a frame is ready for use at the first tick after it arrives)
			const took = this.clock - r.asked;
			if (!this.stalled) this.latency = this.latency ? this.latency * 0.8 + took * 0.2 : took;
			const had = this.resident.get(r.i);
			// a frame held at a worse tier is replaced by a better one (a light first version moving up in place)
			if ((had && had.tier <= r.tier) || (!had && !this.inWindow(r.i, idx))) {
				closePrepared(r.p);
				continue;
			}
			this.place(r.i, r.tier, r.p, this.o.keepAll || !!had?.head);
			this.arrivals.push(this.clock);
			n++;
		}
	}

	private dist(i: number, idx: number) {
		const d = this.clip.loop ? (i - idx + this.n) % this.n : i - idx;
		return d < 0 ? 1e9 : d;
	}

	private place(i: number, tier: number, p: Prepared, head: boolean) {
		const t0 = performance.now();
		const slot = this.gpu.put(p, this.spare.pop() ?? null);
		capped(this.stats.uploadMs, performance.now() - t0);
		if (this.resident.has(i)) this.drop(i, true);
		this.resident.set(i, { slot, tier, head });
		this.stats.peakFrames = Math.max(this.stats.peakFrames, this.resident.size);
		this.stats.peakBytes = Math.max(this.stats.peakBytes, this.gpuBytes());
	}

	private drop(i: number, all = false) {
		const r = this.resident.get(i);
		if (!r || (r.head && !all)) return;
		this.resident.delete(i);
		if (this.spare.length < this.o.spare && !all) this.spare.push(r.slot);
		else this.gpu.free(r.slot);
	}
}

/** timing samples: the last 256 (a clip can play for the whole session) */
function capped(a: number[], v: number) {
	a.push(v);
	if (a.length > 256) a.shift();
}

function closePrepared(p: Prepared) {
	if (p.t === 'bitmap') p.bmp.close();
}

const PIXI_FORMAT = { astc: 'astc-4x4-unorm', bc7: 'bc7-rgba-unorm' } as const;

/** a streamed frame's GPU home in PixiJS 8: one texture, refilled in place when its frame is released */
export interface PixiSlot {
	tex: Texture;
	kind: 'compressed' | 'other';
	format?: 'astc' | 'bc7';
	bytes: number;
}

/**
 * PixiJS 8 implementation: a compressed frame refills a released compressed texture of the same format in place
 * (compressedTexImage2D on the same GL texture: no texture object made or deleted per frame). Bitmaps and raw RGBA
 * get a fresh texture.
 */
/**
 * PixiJS 8.8.1, the version Stake's web SDK pins, has a bug in `BindGroup.setResource`: when a bind group swaps a
 * resource it unhooks the NEW one (`resource.off`) instead of the one it lets go, so the group keeps listening to every
 * texture it ever held (fixed upstream between 8.16 and 8.20). With FlipStage that froze the game, rarely: a morph
 * mesh's group still listened to an older frame texture; the reaction ended and the texture the hidden mesh last held
 * was freed (Pixi blanks it in the group); later the older texture was refilled with a frame of another size, its
 * `change` made the group rebuild its key over the blank entry, and the TypeError, thrown inside the ticker, stopped it.
 *
 * This unhooks the old resource first. It probes first and changes nothing on a PixiJS without the bug. Runs once per
 * page (every `PixiFrameGpu` calls it; a game may call it at start too, for its other meshes). Returns true when it
 * patched.
 */
let bindGroupChecked = false;
export function fixPixiBindGroupListeners(): boolean {
	if (bindGroupChecked) return false;
	bindGroupChecked = true;
	type Group = { resources: Record<number, { off?: (e: string, f: unknown, c: unknown) => void } | null>; onResourceChange: unknown };
	const proto = BindGroup.prototype as unknown as { setResource: (this: Group, r: unknown, i: number | string) => void };
	try {
		const a = new TextureSource({ width: 1, height: 1 });
		const b = new TextureSource({ width: 1, height: 1 });
		const g = new BindGroup({});
		g.setResource(a, 0);
		g.setResource(b, 0);
		const leaks = a.listeners('change').length > 0;
		a.destroy();
		b.destroy();
		if (!leaks) return false;
	} catch {
		return false;
	}
	const setResource = proto.setResource;
	proto.setResource = function (resource, index) {
		const current = typeof index === 'number' ? this.resources[index] : undefined;
		if (current && current !== resource) current.off?.('change', this.onResourceChange, this);
		setResource.call(this, resource, index);
	};
	return true;
}

export class PixiFrameGpu implements FrameGpu<PixiSlot> {
	/**
	 * The upload is a copy, so no frame's bytes are kept once it is on the GPU: its buffer goes back to `recycle` at
	 * once and the texture's resource becomes a view of one shared, zeroed scratch buffer of the same size (PixiJS
	 * reads `resource` again only to re-upload, which only a lost WebGL context asks for). A streamed character holds
	 * its whole window in RAM otherwise, as much again as on the GPU.
	 *
	 * A lost context takes every texture with it: `remake(url)` makes each frame on the GPU again from its source
	 * (`Prepared.url`), refilled in place in its slot; `lost(true)` while that runs (the owner hides what draws them),
	 * `lost(false)` when done. Without `remake`, frames keep their bytes as before.
	 *
	 * PixiJS 8 does not ask a restored WebGL context for its extensions again, and a context enables a compressed
	 * format only once asked: every ASTC/BC7 upload after the loss would fail (INVALID_ENUM) and the texture stay
	 * blank. This asks again first, for every compressed texture of the renderer.
	 */
	private scratch = new ArrayBuffer(0);
	private scratches = new WeakSet<ArrayBuffer>();
	private live = new Map<PixiSlot, string>();
	private remaking = 0;

	constructor(
		private renderer: Renderer,
		private recycle?: (buf: ArrayBuffer) => void,
		private restore?: { remake: (url: string) => Promise<Prepared>; lost?: (busy: boolean) => void },
	) {
		fixPixiBindGroupListeners();
		renderer.runners.contextChange.add(this);
		// hidden from the moment the context is lost, not only once it is back: drawing the character then (its morph
		// meshes) can make PixiJS build a shader on the dead context, which throws inside the render loop
		const canvas = (renderer as unknown as { canvas?: { addEventListener?: (t: string, f: () => void) => void } }).canvas;
		if (restore?.lost && canvas?.addEventListener) canvas.addEventListener('webglcontextlost', this.onLost);
	}
	private onLost = () => {
		++this.remaking;
		this.restore?.lost?.(true);
	};

	put(p: Prepared, reuse: PixiSlot | null): PixiSlot {
		if (p.t === 'compressed') {
			if (reuse && reuse.kind === 'compressed' && reuse.format === p.format) {
				const src = reuse.tex.source;
				const old = (src.resource as Uint8Array[] | undefined)?.[0];
				src.resource = [p.data];
				// both upload at once (WebGL compressedTexImage2D, WebGPU writeTexture copy the data)
				if (!src.resize(p.w, p.h)) src.update();
				reuse.bytes = p.data.byteLength;
				if (old && old.buffer !== p.data.buffer) this.give(old.buffer as ArrayBuffer);
				this.uploaded(reuse, p);
				return reuse;
			}
			if (reuse) this.free(reuse);
			const source = new CompressedSource({ resource: [p.data], width: p.w, height: p.h, format: PIXI_FORMAT[p.format], alphaMode: 'premultiplied-alpha', mipLevelCount: 1 });
			return this.uploaded(this.init(source, 'compressed', p.data.byteLength, p.format), p);
		}
		if (reuse) this.free(reuse);
		if (p.t === 'rgba') {
			const source = new BufferImageSource({ resource: p.data, width: p.w, height: p.h, format: 'rgba8unorm', alphaMode: 'premultiplied-alpha' });
			return this.uploaded(this.init(source, 'other', p.w * p.h * 4), p);
		}
		const source = new ImageSource({ resource: p.bmp, alphaMode: 'premultiplied-alpha' });
		return this.init(source, 'other', p.bmp.width * p.bmp.height * 4);
	}

	private init(source: TextureSource, kind: PixiSlot['kind'], bytes: number, format?: 'astc' | 'bc7'): PixiSlot {
		const tex = new Texture({ source });
		this.renderer.texture.initSource(source);
		return { tex, kind, format, bytes };
	}

	/** on the GPU now: the frame's bytes go back for reuse, the texture keeps a same-size view of the scratch */
	private uploaded(s: PixiSlot, p: Exclude<Prepared, { t: 'bitmap' }>) {
		if (!this.restore || !p.url) return s;
		const n = p.data.byteLength;
		if (this.scratch.byteLength < n) {
			this.scratch = new ArrayBuffer(Math.ceil(n / 65536) * 65536);
			this.scratches.add(this.scratch);
		}
		const view = new Uint8Array(this.scratch, 0, n);
		const src = s.tex.source;
		src.resource = p.t === 'compressed' ? [view] : view;
		this.give(p.data.buffer as ArrayBuffer);
		this.live.set(s, p.url);
		return s;
	}

	private give(b: ArrayBuffer) {
		if (!this.scratches.has(b)) this.recycle?.(b);
	}

	/** PixiJS runner: the WebGL context was lost and is back (its first context was there before this existed) */
	contextChange() {
		const ctx = (this.renderer as unknown as { context?: { gl?: WebGLRenderingContext; getExtensions?: () => void } }).context;
		if (ctx?.getExtensions && ctx.gl && !ctx.gl.isContextLost()) ctx.getExtensions();
		if (!this.restore) return;
		const gen = ++this.remaking;
		if (!this.live.size) return void this.restore.lost?.(false);
		this.restore.lost?.(true);
		const jobs = [...this.live].map(([slot, url]) =>
			this.restore!.remake(url).then((p) => {
				// the slot was refilled with another frame or freed meanwhile: that frame is already on the new context
				if (this.live.get(slot) !== url || p.t === 'bitmap') return p.t === 'bitmap' ? p.bmp.close() : this.give(p.data.buffer as ArrayBuffer);
				const src = slot.tex.source;
				src.resource = p.t === 'compressed' ? [p.data] : p.data;
				src.update();
				this.uploaded(slot, p);
			}),
		);
		void Promise.allSettled(jobs).then(() => gen === this.remaking && this.restore!.lost?.(false));
	}

	bytes(s: PixiSlot) {
		return s.bytes;
	}

	free(s: PixiSlot) {
		const src = s.tex.source;
		const res = src.resource as { close?: () => void } | Uint8Array[] | Uint8Array | undefined;
		this.live.delete(s);
		s.tex.destroy(false);
		src.destroy();
		if (Array.isArray(res)) {
			if (res[0]) this.give(res[0].buffer as ArrayBuffer);
		} else if (res instanceof Uint8Array) this.give(res.buffer as ArrayBuffer);
		else res?.close?.();
	}

	/** stop listening to the renderer (the character is gone) */
	dispose() {
		this.renderer.runners.contextChange.remove(this);
		(this.renderer as unknown as { canvas?: { removeEventListener?: (t: string, f: () => void) => void } }).canvas?.removeEventListener?.('webglcontextlost', this.onLost);
		this.live.clear();
	}
}

/**
 * A clip.json from tools/flipstage/video_frames.py as StreamClipData. `files(file, tier)` gives a frame's WebP URL
 * and, when build.py made one that passed the gate, its KTX2 URL. A tier streams KTX2 only when every frame has one
 * (one GPU format per window).
 */
export function streamClipFrom(
	clip: { clip: string; fps: number; tiers: Record<string, { canvas: [number, number]; frames: { file: string; x: number; y: number; w: number; h: number }[] }> },
	files: (file: string, tier: string) => { webp: string; ktx2?: string },
	loop = false,
): StreamClipData {
	const names = Object.keys(clip.tiers).sort((a, b) => Number(b) - Number(a));
	const top = Number(names[0]);
	const tiers: StreamTier[] = names.map((t) => {
		const fr = clip.tiers[t]!.frames.map((f) => ({ f, u: files(f.file, t) }));
		const kind: StreamTier['kind'] = fr.every(({ u }) => u.ktx2) ? 'ktx2' : 'webp';
		return { scale: Number(t) / top, kind, frames: fr.map(({ f, u }) => ({ url: kind === 'ktx2' ? u.ktx2! : u.webp, x: f.x, y: f.y, w: f.w, h: f.h })) };
	});
	return { name: clip.clip, fps: clip.fps, loop, canvas: clip.tiers[names[0]!]!.canvas, tiers };
}
