// Turn a posed skeleton into draw batches: runs of triangles that share an atlas page and a blend
// mode, in draw order. Renderer-independent (the PixiJS renderer uploads these; Node tools rasterise
// them), and allocation-free once its buffers have grown to fit.

import type { AtlasPage } from './atlas';
import { ClippingAttachment, EmitterAttachment, MeshAttachment, RegionAttachment } from './attachments';
import { Clipper } from './clipping';
import type { BlendMode } from './data';
import { type Bone, type Skeleton, type Slot, emitterTime } from './skeleton';

export class DrawBatch {
	page: AtlasPage | null = null;
	blend: BlendMode = 'normal';
	positions: Float32Array = new Float32Array(512);
	uvs: Float32Array = new Float32Array(512);
	/** Light colour per vertex, packed RGBA8 (r in the low byte). Straight (not premultiplied) alpha. */
	colors: Uint32Array = new Uint32Array(256);
	/** Dark colour per vertex for two-colour tint, packed RGBA8; black when unused. */
	darks: Uint32Array = new Uint32Array(256);
	indices: Uint32Array = new Uint32Array(768);
	vertexCount = 0;
	indexCount = 0;

	reset(page: AtlasPage | null, blend: BlendMode): void {
		this.page = page;
		this.blend = blend;
		this.vertexCount = 0;
		this.indexCount = 0;
	}

	reserve(vertices: number, indices: number): void {
		const v = this.vertexCount + vertices;
		if (this.colors.length < v) {
			const n = Math.max(v, this.colors.length * 2);
			this.positions = grow(this.positions, n * 2);
			this.uvs = grow(this.uvs, n * 2);
			this.colors = growU(this.colors, n);
			this.darks = growU(this.darks, n);
		}
		const i = this.indexCount + indices;
		if (this.indices.length < i) this.indices = growU(this.indices, Math.max(i, this.indices.length * 2));
	}
}

function grow(a: Float32Array, n: number): Float32Array {
	const b = new Float32Array(n);
	b.set(a);
	return b;
}

function growU(a: Uint32Array, n: number): Uint32Array {
	const b = new Uint32Array(n);
	b.set(a);
	return b;
}

function byte(v: number): number {
	return v <= 0 ? 0 : v >= 1 ? 255 : (v * 255 + 0.5) | 0;
}

export function packColor(r: number, g: number, b: number, a: number): number {
	return (byte(r) | (byte(g) << 8) | (byte(b) << 16) | (byte(a) << 24)) >>> 0;
}

const QUAD = new Uint32Array([0, 1, 2, 2, 3, 0]);

/** A place in the draw order where something else is drawn: after `afterBatch` batches, for `slot`. */
export interface SlotMarker {
	slot: number;
	afterBatch: number;
	/** Parts drawn before it. */
	afterPart: number;
}

/**
 * One drawn attachment: its run of vertices and indices inside a batch, and its colours. A renderer
 * can draw parts one by one (each with a single colour) and let its own batcher merge them, across
 * skeletons too.
 */
export class DrawPart {
	/** Index of the batch (in SkeletonBatcher.batches) holding its vertices. */
	batch = 0;
	vertexStart = 0;
	vertexCount = 0;
	/** Its indices in the batch's index array (they count from the batch's first vertex). */
	indexStart = 0;
	indexCount = 0;
	/** Packed RGBA8 light colour (r in the low byte), straight alpha. */
	light = 0.5;
	/** Packed dark colour for two-colour tint (black when the slot has none). */
	dark = 0.5;
	/** True when the dark colour is not black (two-colour tint needed). */
	tinted = false;
	/** What was drawn (the attachment), and a hash of clipped indices, for layout changes. */
	key: unknown = null;
	indexHash = 0;
	/** The region it was drawn from, and whether it was clipped (then its UVs and indices vary). */
	region: unknown = null;
	clipped = false;
	/** The texture scroll its UVs were written with (page units subtracted from u and v). */
	shiftU = 0;
	shiftV = 0;
}

export class SkeletonBatcher {
	readonly batches: DrawBatch[] = [];
	batchCount = 0;
	/** Slots after which the caller draws its own objects (each ends the current batch). */
	readonly breakSlots = new Set<number>();
	readonly markers: SlotMarker[] = [];
	markerCount = 0;
	/**
	 * Fill each batch's per-vertex colours (colors, darks). A renderer that takes each part's colour
	 * (DrawPart.light, .dark), as the Pixi view does, turns this off and saves the writes.
	 */
	vertexColors = true;
	readonly parts: DrawPart[] = [];
	partCount = 0;
	/**
	 * Changes whenever the last build's layout differs from the one before: which attachments were
	 * drawn, their vertex and index counts and indices, batches' pages and blends, markers. A frame
	 * with the same layout changes only vertex positions, UVs and colours.
	 */
	layoutVersion = 0;
	private layoutChanged = false;
	/** Totals of the last build, for budgets. */
	triangles = 0;
	vertices = 0;
	/** The attachment being appended, and its region. */
	private partKey: unknown = null;
	private partRegion: unknown = null;
	/** The slot's texture scroll (the `uv` timeline) in page units, subtracted from the part's UVs. */
	private shiftU = 0;
	private shiftV = 0;
	private world: Float32Array = new Float32Array(1024);
	/** Packed light and dark colours of the attachment being appended. */
	private light = 0.5;
	private dark = 0.5;
	private readonly clipper = new Clipper();

	/** Per slot, the region or mesh it last drew from a ready page (a paged page's fallback). */
	private readonly shown: (RegionAttachment | MeshAttachment | null)[] = [];

	/** A mesh's world vertices; a fallback mesh ignores the slot's deform (it belongs to the slot's own attachment). */
	private meshWorld(sk: Skeleton, slot: Slot, m: MeshAttachment, fallback: boolean, n: number, out: Float32Array, at: number): void {
		if (!fallback || slot.deformCount === 0) {
			m.computeWorldVertices(sk, slot, 0, n, out, at, 2);
			return;
		}
		const d = slot.deformCount;
		slot.deformCount = 0;
		m.computeWorldVertices(sk, slot, 0, n, out, at, 2);
		slot.deformCount = d;
	}

	build(sk: Skeleton): void {
		const lastBatches = this.batchCount;
		const lastParts = this.partCount;
		const lastMarkers = this.markerCount;
		this.layoutChanged = false;
		this.batchCount = 0;
		this.partCount = 0;
		this.markerCount = 0;
		this.triangles = 0;
		this.vertices = 0;
		const clipper = this.clipper;
		const sc = sk.color;
		let current: DrawBatch | null = null;
		const order = sk.drawOrder;
		for (let o = 0; o < order.length; o++) {
			const slot = order[o];
			const att = slot.attachment;
			if (slot.bone.active && slot.visible && att) {
				if (att instanceof ClippingAttachment) {
					const n = att.worldVerticesLength;
					this.ensureWorld(n);
					att.computeWorldVertices(sk, slot, 0, n, this.world, 0, 2);
					// A clip on one bone, not deformed, only moves rigidly: its decomposition into pieces is kept.
					clipper.begin(this.world, n >> 1, att.endSlot, !att.bones && slot.deformCount === 0 ? att : null);
				} else if (att instanceof RegionAttachment || att instanceof MeshAttachment) {
					let draw: RegionAttachment | MeshAttachment = att;
					let region = att.currentRegion(slot);
					if (region && region.page.ready === false) {
						// A paged page not loaded yet (residency.ts): the slot keeps drawing what it drew last (its
						// previous state), never a hole; nothing if it drew nothing yet.
						const last = this.shown[slot.index];
						const r = last && last !== att ? last.currentRegion(slot) : null;
						if (last && r && r.page.ready !== false) {
							draw = last;
							region = r;
						} else region = null;
					} else if (region) this.shown[slot.index] = att;
					const ac = draw.color;
					const lc = slot.color;
					const a = sc[3] * lc[3] * ac[3];
					if (region && a > 0) {
						const page = region.page;
						const blend = slot.data.blend;
						if (!current || current.page !== page || current.blend !== blend) current = this.next(page, blend);
						// Packed colours are written out here and passed in fields: a packed RGBA8 is often past the
						// small-integer range, and a float passed to a call that is not inlined is boxed.
						const tn = slot.tint;
						const r = sc[0] * lc[0] * ac[0] * tn[0];
						const g = sc[1] * lc[1] * ac[1] * tn[1];
						const bl = sc[2] * lc[2] * ac[2] * tn[2];
						this.light =
							((r <= 0 ? 0 : r >= 1 ? 255 : (r * 255 + 0.5) | 0) |
								((g <= 0 ? 0 : g >= 1 ? 255 : (g * 255 + 0.5) | 0) << 8) |
								((bl <= 0 ? 0 : bl >= 1 ? 255 : (bl * 255 + 0.5) | 0) << 16) |
								((a >= 1 ? 255 : (a * 255 + 0.5) | 0) << 24)) >>>
							0;
						const dc = slot.darkColor;
						if (dc) {
							const dr = dc[0];
							const dg = dc[1];
							const db = dc[2];
							this.dark =
								((dr <= 0 ? 0 : dr >= 1 ? 255 : (dr * 255 + 0.5) | 0) |
									((dg <= 0 ? 0 : dg >= 1 ? 255 : (dg * 255 + 0.5) | 0) << 8) |
									((db <= 0 ? 0 : db >= 1 ? 255 : (db * 255 + 0.5) | 0) << 16) |
									(255 << 24)) >>>
								0;
						} else this.dark = 0;
						this.partKey = draw;
						this.partRegion = region;
						// The texture scroll, in page units: a tile is the region (a region stored turned a quarter
						// has the image's u along the page's v, reversed).
						if (slot.uvU !== 0 || slot.uvV !== 0) {
							const du = region.u2 - region.u;
							const dv = region.v2 - region.v;
							if (region.degrees === 90) {
								this.shiftU = slot.uvV * du;
								this.shiftV = -slot.uvU * dv;
							} else {
								this.shiftU = slot.uvU * du;
								this.shiftV = slot.uvV * dv;
							}
							// On a repeating page a whole tile changes nothing: keep the shift under one tile, so the
							// float32 UVs stay precise however far the texture has scrolled.
							const rep = region.page.repeat;
							if (rep && region.degrees !== 90) {
								if (rep !== 'y' && du > 0) this.shiftU -= Math.floor(this.shiftU / du) * du;
								if (rep !== 'x' && dv > 0) this.shiftV -= Math.floor(this.shiftV / dv) * dv;
							}
						} else this.shiftU = this.shiftV = 0;
						const isRegion = draw instanceof RegionAttachment;
						const n = isRegion ? 8 : (draw as MeshAttachment).worldVerticesLength;
						const uvs = isRegion ? (draw as RegionAttachment).geometry(region).uvs : (draw as MeshAttachment).uvs(region);
						const tris: ArrayLike<number> = isRegion ? QUAD : (draw as MeshAttachment).triangles;
						const triCount = isRegion ? 6 : (draw as MeshAttachment).triangles.length;
						if (clipper.active) {
							this.ensureWorld(n);
							if (isRegion) (draw as RegionAttachment).computeWorldVertices(slot, this.world, 0, 2);
							else this.meshWorld(sk, slot, draw as MeshAttachment, draw !== att, n, this.world, 0);
							clipper.clipTriangles(this.world, uvs, tris, triCount);
							this.append(current, clipper.outVertices, clipper.outUVs, clipper.outVertexCount, clipper.outIndices, clipper.outIndexCount);
						} else if (triCount > 0) {
							// World vertices go straight into the batch.
							current.reserve(n >> 1, triCount);
							const at = current.vertexCount * 2;
							if (isRegion) (draw as RegionAttachment).computeWorldVertices(slot, current.positions, at, 2);
							else this.meshWorld(sk, slot, draw as MeshAttachment, draw !== att, n, current.positions, at);
							this.append(current, null, uvs, n >> 1, tris, triCount);
						}
					}
				} else if (att instanceof EmitterAttachment) {
					current = this.drawEmitter(sk, slot, att, current);
				}
			}
			if (clipper.active && clipper.endSlot === slot.index) clipper.end();
			if (this.breakSlots.size && this.breakSlots.has(slot.index)) {
				let m = this.markers[this.markerCount];
				if (!m) m = this.markers[this.markerCount] = { slot: -1, afterBatch: -1, afterPart: -1 };
				if (m.slot !== slot.index || m.afterBatch !== this.batchCount || m.afterPart !== this.partCount) this.layoutChanged = true;
				m.slot = slot.index;
				m.afterBatch = this.batchCount;
				m.afterPart = this.partCount;
				this.markerCount++;
				current = null;
			}
		}
		clipper.end();
		// Parts this draw did not reach are stale: their batch ranges may since have been written by other
		// parts, so a later draw must not keep their UVs and indices.
		for (let i = this.partCount; i < lastParts; i++) this.parts[i].key = null;
		if (this.layoutChanged || lastBatches !== this.batchCount || lastParts !== this.partCount || lastMarkers !== this.markerCount) this.layoutVersion++;
	}

	/**
	 * An emitter's particles at the skeleton's clock (docs/FORMAT.md): continuous particles oldest first,
	 * then bursts, up to `max` alive; each a quad part with its own colour, and the parts up to `max` filled
	 * with collapsed, transparent quads, so the layout never changes. Allocates nothing once its UVs are
	 * cached.
	 */
	private drawEmitter(sk: Skeleton, slot: Slot, att: EmitterAttachment, current: DrawBatch | null): DrawBatch | null {
		const first = att.sequence ? att.sequence.region(0) : att.region;
		// Nothing from a paged page that is not loaded yet (residency.ts).
		if (!first || first.page.ready === false) return current;
		const sc = sk.color;
		const lc = slot.color;
		const ac = att.color;
		const base = sc[3] * lc[3];
		if (base <= 0) return current;
		const blend = slot.data.blend;
		if (!current || current.page !== first.page || current.blend !== blend) current = this.next(first.page, blend);
		const tn = slot.tint;
		const r = sc[0] * lc[0] * ac[0] * tn[0];
		const g = sc[1] * lc[1] * ac[1] * tn[1];
		const bl = sc[2] * lc[2] * ac[2] * tn[2];
		const rgb =
			(r <= 0 ? 0 : r >= 1 ? 255 : (r * 255 + 0.5) | 0) |
			((g <= 0 ? 0 : g >= 1 ? 255 : (g * 255 + 0.5) | 0) << 8) |
			((bl <= 0 ? 0 : bl >= 1 ? 255 : (bl * 255 + 0.5) | 0) << 16);
		const dc = slot.darkColor;
		if (dc) {
			const dr = dc[0];
			const dg = dc[1];
			const db = dc[2];
			this.dark =
				((dr <= 0 ? 0 : dr >= 1 ? 255 : (dr * 255 + 0.5) | 0) |
					((dg <= 0 ? 0 : dg >= 1 ? 255 : (dg * 255 + 0.5) | 0) << 8) |
					((db <= 0 ? 0 : db >= 1 ? 255 : (db * 255 + 0.5) | 0) << 16) |
					(255 << 24)) >>>
				0;
		} else this.dark = 0;
		this.shiftU = this.shiftV = 0;
		this.partKey = att;
		const bone = slot.bone;
		const max = att.max;
		const t = emitterTime(sk, slot);
		att.clock = t;
		let drawn = 0;
		// Continuous particles born in the window [t - life max, t].
		const rate = att.effectiveRate;
		if (rate > 0) {
			let kLo = Math.floor((t - att.lifeMax) * rate) - 1;
			const kHi = Math.floor(t * rate) + 1;
			if (!att.prewarm && att.period <= 0 && kLo < 0) kLo = 0;
			for (let k = kLo; k <= kHi && drawn < max; k++) {
				att.birthOf(k);
				if (!att.prewarm && att.period <= 0 && att.birth < 0) continue;
				if (att.particle(k, -1)) {
					current = this.particleQuad(att, bone, base, rgb, current, blend);
					drawn++;
				}
			}
		}
		// Bursts: each burst's particles at its time (every period, with one).
		const bursts = att.bursts;
		const P = att.period;
		for (let b = 0; b < bursts.length && drawn < max; b += 2) {
			const count = bursts[b + 1];
			const mLo = P > 0 ? Math.floor((t - att.lifeMax - bursts[b]) / P) : 0;
			const mHi = P > 0 ? Math.floor((t - bursts[b]) / P) : 0;
			for (let m = mLo; m <= mHi && drawn < max; m++) {
				att.birth = bursts[b] + m * P;
				if (att.birth > t) continue;
				for (let j = 0; j < count && drawn < max; j++) {
					if (att.particle(j, b >> 1)) {
						current = this.particleQuad(att, bone, base, rgb, current, blend);
						drawn++;
					}
				}
			}
		}
		// The rest of the parts, collapsed and transparent.
		for (; drawn < max; drawn++) {
			att.pa = 0;
			att.ps = 0;
			att.px = att.x;
			att.py = att.y;
			att.pr = 0;
			att.pframe = 0;
			current = this.particleQuad(att, bone, base, rgb, current, blend);
		}
		return current;
	}

	/** One particle (the emitter's last evaluated state) as a quad part. */
	private particleQuad(att: EmitterAttachment, bone: Bone, base: number, rgb: number, current: DrawBatch, blend: BlendMode): DrawBatch {
		const region = att.sequence ? att.sequence.region(att.pframe) : att.region;
		if (!region) return current;
		if (current.page !== region.page || current.blend !== blend) current = this.next(region.page, blend);
		const a = base * att.pa;
		this.light = (rgb | ((a <= 0 ? 0 : a >= 1 ? 255 : (a * 255 + 0.5) | 0) << 24)) >>> 0;
		this.partRegion = region;
		// The quad: the particle's size times its scale, the region's trimmed rectangle where its pixels sat.
		const W = (att.width > 0 ? att.width : region.originalWidth) * att.ps;
		const H = (att.height > 0 ? att.height : region.originalHeight) * att.ps;
		const ow = region.originalWidth || 1;
		const oh = region.originalHeight || 1;
		const left = -W / 2 + (region.offsetX / ow) * W;
		const bottom = -H / 2 + (region.offsetY / oh) * H;
		const right = left + (region.width / ow) * W;
		const top = bottom + (region.height / oh) * H;
		const rad = (att.pr * Math.PI) / 180;
		const cos = Math.cos(rad);
		const sin = Math.sin(rad);
		const px = att.px;
		const py = att.py;
		const ba = bone.a;
		const bb = bone.b;
		const bc = bone.c;
		const bd = bone.d;
		const wx = bone.worldX;
		const wy = bone.worldY;
		const q = this.quad;
		// Bottom-left, top-left, top-right, bottom-right (the order of a region's corner UVs).
		q[0] = left;
		q[1] = bottom;
		q[2] = left;
		q[3] = top;
		q[4] = right;
		q[5] = top;
		q[6] = right;
		q[7] = bottom;
		for (let i = 0; i < 8; i += 2) {
			const lx = q[i] * cos - q[i + 1] * sin + px;
			const ly = q[i] * sin + q[i + 1] * cos + py;
			q[i] = lx * ba + ly * bb + wx;
			q[i + 1] = lx * bc + ly * bd + wy;
		}
		const uvs = att.cornerUVs(region);
		const clipper = this.clipper;
		if (clipper.active) {
			clipper.clipTriangles(q, uvs, QUAD, 6);
			this.append(current, clipper.outVertices, clipper.outUVs, clipper.outVertexCount, clipper.outIndices, clipper.outIndexCount);
		} else {
			current.reserve(4, 6);
			this.append(current, q, uvs, 4, QUAD, 6);
		}
		return current;
	}

	/** A particle's corners in world space (reused). */
	private readonly quad = new Float32Array(8);

	private next(page: AtlasPage, blend: BlendMode): DrawBatch {
		let b = this.batches[this.batchCount];
		if (!b) b = this.batches[this.batchCount] = new DrawBatch();
		this.batchCount++;
		if (b.page !== page || b.blend !== blend) this.layoutChanged = true;
		b.reset(page, blend);
		return b;
	}

	private ensureWorld(n: number): void {
		if (this.world.length < n) this.world = new Float32Array(Math.max(n, this.world.length * 2));
	}

	/** Add vertices (null: their positions are already in the batch at its end) and indices to a batch, as one part. */
	private append(
		b: DrawBatch,
		verts: ArrayLike<number> | null,
		uvs: ArrayLike<number>,
		vertexCount: number,
		indices: ArrayLike<number>,
		indexCount: number,
	): void {
		if (vertexCount === 0 || indexCount === 0) return;
		const light = this.light;
		const dark = this.dark;
		b.reserve(vertexCount, indexCount);
		const base = b.vertexCount;
		const p = b.positions;
		const u = b.uvs;
		const clipped = this.clipper.active;
		let part = this.parts[this.partCount];
		const batch = this.batchCount - 1;
		const indexStart = b.indexCount;
		// The same attachment and region in the same place as last frame, unclipped: its UVs and
		// indices are still in the batch.
		const kept =
			part !== undefined &&
			!clipped &&
			!part.clipped &&
			part.key === this.partKey &&
			part.region === this.partRegion &&
			part.batch === batch &&
			part.vertexStart === base &&
			part.vertexCount === vertexCount &&
			part.indexStart === indexStart &&
			part.indexCount === indexCount &&
			part.shiftU === this.shiftU &&
			part.shiftV === this.shiftV;
		if (verts) for (let i = 0, k = base * 2, n = vertexCount * 2; i < n; i++, k++) p[k] = verts[i];
		if (!kept) {
			const su = this.shiftU;
			const sv = this.shiftV;
			if (su === 0 && sv === 0) for (let i = 0, k = base * 2, n = vertexCount * 2; i < n; i++, k++) u[k] = uvs[i];
			else
				for (let i = 0, k = base * 2, n = vertexCount * 2; i < n; i += 2, k += 2) {
					u[k] = uvs[i] - su;
					u[k + 1] = uvs[i + 1] - sv;
				}
		}
		if (this.vertexColors) {
			const c = b.colors;
			const d = b.darks;
			for (let i = base, n = base + vertexCount; i < n; i++) {
				c[i] = light;
				d[i] = dark;
			}
		}
		const ix = b.indices;
		if (!kept) for (let i = 0, w = indexStart; i < indexCount; i++) ix[w++] = indices[i] + base;
		b.indexCount = indexStart + indexCount;
		// The part, compared with the one in its place last frame.
		if (!part) part = this.parts[this.partCount] = new DrawPart();
		this.partCount++;
		const tinted = (dark & 0xffffff) !== 0;
		let hash = 0;
		if (clipped) for (let i = 0; i < indexCount; i++) hash = (Math.imul(hash, 31) + indices[i]) | 0;
		if (
			part.key !== this.partKey ||
			part.batch !== batch ||
			part.vertexCount !== vertexCount ||
			part.indexCount !== indexCount ||
			part.indexStart !== indexStart ||
			part.tinted !== tinted ||
			part.indexHash !== hash
		)
			this.layoutChanged = true;
		part.key = this.partKey;
		part.batch = batch;
		part.vertexStart = base;
		part.vertexCount = vertexCount;
		part.indexStart = indexStart;
		part.indexCount = indexCount;
		part.light = light;
		part.dark = dark;
		part.tinted = tinted;
		part.indexHash = hash;
		part.region = this.partRegion;
		part.clipped = clipped;
		part.shiftU = this.shiftU;
		part.shiftV = this.shiftV;
		b.vertexCount += vertexCount;
		this.vertices += vertexCount;
		this.triangles += indexCount / 3;
	}
}
