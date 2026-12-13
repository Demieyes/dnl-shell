// Attachments: what a slot shows (or uses) on its bone.
//
// Coordinates are skeleton units with y up. Vertex attachments (meshes, clipping polygons, paths,
// bounding boxes) store their vertices either relative to the slot's bone ("unweighted"), or as
// per-bone influences ("weighted"): each vertex lists the bones it follows, with the vertex position
// in each bone's space and a weight, and its world position is the weighted sum.

import type { TextureRegion } from './atlas';
import type { Skeleton, Slot } from './skeleton';

export type AttachmentKind = 'region' | 'mesh' | 'clipping' | 'path' | 'point' | 'boundingbox' | 'emitter';

let nextVertexId = 0;
let nextSequenceId = 0;

export abstract class Attachment {
	abstract readonly kind: AttachmentKind;
	constructor(readonly name: string) {}
}

/** A run of numbered images played as a flipbook on a region or mesh. */
export class Sequence {
	readonly id = nextSequenceId++;
	/** Regions per frame, filled when the atlas is attached. */
	regions: (TextureRegion | null)[];

	constructor(
		readonly count: number,
		/** Number of the first image ("name" + start, zero-padded to `digits`). */
		readonly start: number,
		readonly digits: number,
		/** Frame shown in the setup pose. */
		readonly setupIndex: number,
	) {
		this.regions = new Array(count).fill(null);
	}

	/** Image name for frame i, e.g. "spark_07". */
	frameName(path: string, i: number): string {
		return path + String(this.start + i).padStart(this.digits, '0');
	}

	/** Region shown for a slot's sequence index (-1 means the setup frame). */
	region(index: number): TextureRegion | null {
		const i = index < 0 ? this.setupIndex : index;
		return this.regions[Math.min(Math.max(i, 0), this.count - 1)] ?? null;
	}
}

export abstract class VertexAttachment extends Attachment {
	readonly id = nextVertexId++;
	/**
	 * Null when unweighted. When weighted: for each vertex, the number of bones n, then n bone indices.
	 */
	bones: Int32Array | null = null;
	/** Unweighted: x, y per vertex. Weighted: x, y, weight per influence (bone-local positions). */
	vertices: Float32Array = new Float32Array(0);
	/** Number of floats of world vertices this attachment produces (2 per vertex). */
	worldVerticesLength = 0;
	/**
	 * The attachment whose deform keys apply to this one. Linked meshes may share their parent's
	 * deform keys; every other attachment uses its own.
	 */
	timelineAttachment: VertexAttachment = this;

	/** Number of deform floats this attachment takes: one x, y per vertex or per influence. */
	get deformLength(): number {
		return this.bones ? (this.vertices.length / 3) * 2 : this.vertices.length;
	}

	/**
	 * World positions of vertices [start, start + count) (counted in floats), written to
	 * out[offset], out[offset + stride], ... Deform offsets on the slot are added when present.
	 */
	computeWorldVertices(
		skeleton: Skeleton,
		slot: Slot,
		start: number,
		count: number,
		out: Float32Array | number[],
		offset = 0,
		stride = 2,
	): void {
		const end = offset + (count >> 1) * stride;
		const deform = slot.deformCount > 0 ? slot.deform : null;
		const v = this.vertices;
		if (!this.bones) {
			const b = slot.bone;
			const { a, b: bb, c, d, worldX, worldY } = b;
			for (let i = start, w = offset; w < end; i += 2, w += stride) {
				let x = v[i];
				let y = v[i + 1];
				if (deform) {
					x += deform[i];
					y += deform[i + 1];
				}
				out[w] = x * a + y * bb + worldX;
				out[w + 1] = x * c + y * d + worldY;
			}
			return;
		}
		// Weighted: skip to the first requested vertex.
		const bones = this.bones;
		const sb = skeleton.bones;
		let bi = 0;
		let vi = 0;
		for (let i = 0; i < start; i += 2) {
			const n = bones[bi];
			bi += n + 1;
			vi += n;
		}
		for (let w = offset; w < end; w += stride) {
			let n = bones[bi++];
			let wx = 0;
			let wy = 0;
			for (; n > 0; n--, bi++, vi++) {
				const bone = sb[bones[bi]];
				const k = vi * 3;
				let x = v[k];
				let y = v[k + 1];
				if (deform) {
					x += deform[vi * 2];
					y += deform[vi * 2 + 1];
				}
				const weight = v[k + 2];
				wx += (x * bone.a + y * bone.b + bone.worldX) * weight;
				wy += (x * bone.c + y * bone.d + bone.worldY) * weight;
			}
			out[w] = wx;
			out[w + 1] = wy;
		}
	}
}

/** A textured rectangle on a bone. */
export class RegionAttachment extends Attachment {
	readonly kind = 'region';
	/** Image name in the atlas. */
	path: string;
	region: TextureRegion | null = null;
	x = 0;
	y = 0;
	rotation = 0;
	scaleX = 1;
	scaleY = 1;
	/** Size of the original (untrimmed) image in skeleton units. */
	width = 0;
	height = 0;
	readonly color = new Float32Array([1, 1, 1, 1]);
	sequence: Sequence | null = null;
	private readonly cache = new Map<TextureRegion, { offsets: Float32Array; uvs: Float32Array }>();
	/** The last geometry looked up (most frames ask for the same region as the last). */
	private lastKey: TextureRegion | null = null;
	private lastGeometry: { offsets: Float32Array; uvs: Float32Array } | null = null;

	constructor(name: string, path: string) {
		super(name);
		this.path = path;
	}

	/** The region shown for a slot's current sequence index. */
	currentRegion(slot: Slot): TextureRegion | null {
		return this.sequence ? this.sequence.region(slot.sequenceIndex) : this.region;
	}

	/**
	 * Bone-space corners (bottom-left, top-left, top-right, bottom-right) and their UVs for a region.
	 * The rectangle covers only the region's trimmed pixels, placed where they sat in the original image.
	 */
	geometry(region: TextureRegion | null): { offsets: Float32Array; uvs: Float32Array } {
		const key = region ?? NO_REGION;
		if (key === this.lastKey && this.lastGeometry) return this.lastGeometry;
		let g = this.cache.get(key);
		if (!g) {
			g = this.buildGeometry(region);
			this.cache.set(key, g);
		}
		this.lastKey = key;
		this.lastGeometry = g;
		return g;
	}

	/**
	 * Kept out of geometry(): a function holding a closure allocates its context on every call, even
	 * when the closure's branch is not taken.
	 */
	private buildGeometry(region: TextureRegion | null): { offsets: Float32Array; uvs: Float32Array } {
		const W = this.width;
		const H = this.height;
		let left = -W / 2;
		let bottom = -H / 2;
		let right = W / 2;
		let top = H / 2;
		if (region && region.originalWidth > 0 && region.originalHeight > 0) {
			const sx = W / region.originalWidth;
			const sy = H / region.originalHeight;
			left += region.offsetX * sx;
			bottom += region.offsetY * sy;
			right = left + region.width * sx;
			top = bottom + region.height * sy;
		}
		left *= this.scaleX;
		right *= this.scaleX;
		bottom *= this.scaleY;
		top *= this.scaleY;
		const r = (this.rotation * Math.PI) / 180;
		const cos = Math.cos(r);
		const sin = Math.sin(r);
		const offsets = new Float32Array(8);
		const put = (i: number, x: number, y: number) => {
			offsets[i] = x * cos - y * sin + this.x;
			offsets[i + 1] = x * sin + y * cos + this.y;
		};
		put(0, left, bottom);
		put(2, left, top);
		put(4, right, top);
		put(6, right, bottom);
		const uvs = new Float32Array(8);
		if (region) regionCornerUVs(region, uvs);
		return { offsets, uvs };
	}

	/** World corners of the whole image rectangle, ignoring atlas trimming. */
	computeUntrimmedWorldVertices(slot: Slot, out: Float32Array | number[]): void {
		this.worldCorners(slot, this.geometry(null).offsets, out, 0, 2);
	}

	computeWorldVertices(slot: Slot, out: Float32Array | number[], offset = 0, stride = 2): void {
		this.worldCorners(slot, this.geometry(this.currentRegion(slot)).offsets, out, offset, stride);
	}

	private worldCorners(slot: Slot, offsets: Float32Array, out: Float32Array | number[], offset: number, stride: number): void {
		const { a, b, c, d, worldX, worldY } = slot.bone;
		for (let i = 0, w = offset; i < 8; i += 2, w += stride) {
			const x = offsets[i];
			const y = offsets[i + 1];
			out[w] = x * a + y * b + worldX;
			out[w + 1] = x * c + y * d + worldY;
		}
	}
}

const NO_REGION = {} as TextureRegion;

/**
 * UVs of a region's corners in the order bottom-left, top-left, top-right, bottom-right of the image
 * as it is shown. A region stored rotated (`rotate: 90`) has the image turned a quarter turn
 * counter-clockwise in the page: its left edge runs along the page rectangle's bottom.
 */
export function regionCornerUVs(region: TextureRegion, out: Float32Array): void {
	const { u, v, u2, v2 } = region;
	if (region.degrees === 90) {
		out.set([u2, v2, u, v2, u, v, u2, v]);
	} else {
		out.set([u, v2, u, v, u2, v, u2, v2]);
	}
}

/** Map a point given in the original image's normalised coordinates (y down) into page UVs. */
export function imageToPageUV(region: TextureRegion, ix: number, iy: number, out: Float32Array, at: number): void {
	// Pixel position inside the original image, then inside the trimmed rectangle (0..1).
	const px = ix * region.originalWidth;
	const py = iy * region.originalHeight;
	const top = region.originalHeight - region.offsetY - region.height;
	const tx = (px - region.offsetX) / region.width;
	const ty = (py - top) / region.height;
	if (region.degrees === 90) {
		// Image y runs left-to-right across the page, image x runs up the page.
		out[at] = region.u + ty * (region.u2 - region.u);
		out[at + 1] = region.v + (1 - tx) * (region.v2 - region.v);
	} else {
		out[at] = region.u + tx * (region.u2 - region.u);
		out[at + 1] = region.v + ty * (region.v2 - region.v);
	}
}

/** A textured triangle mesh, optionally weighted to several bones. */
export class MeshAttachment extends VertexAttachment {
	readonly kind = 'mesh';
	path: string;
	region: TextureRegion | null = null;
	/** Texture coordinates of each vertex in the original image, 0..1, y down. */
	regionUVs: Float32Array = new Float32Array(0);
	triangles: Uint16Array = new Uint16Array(0);
	readonly color = new Float32Array([1, 1, 1, 1]);
	/** Number of hull vertices (the outline) times 2; kept for tools. */
	hullLength = 0;
	edges: Uint16Array | null = null;
	width = 0;
	height = 0;
	sequence: Sequence | null = null;
	/** For a linked mesh: the mesh whose geometry it shares. */
	parentMesh: MeshAttachment | null = null;
	private readonly uvCache = new Map<TextureRegion, Float32Array>();

	constructor(name: string, path: string) {
		super(name);
		this.path = path;
	}

	currentRegion(slot: Slot): TextureRegion | null {
		return this.sequence ? this.sequence.region(slot.sequenceIndex) : this.region;
	}

	/** Forget the page UVs made so far (after regionUVs change). */
	protected clearUVCache(): void {
		this.uvCache.clear();
	}

	/** Page UVs for each vertex, for a region. */
	uvs(region: TextureRegion | null): Float32Array {
		const key = region ?? NO_REGION;
		let uvs = this.uvCache.get(key);
		if (uvs) return uvs;
		const src = this.regionUVs;
		uvs = new Float32Array(src.length);
		if (region) for (let i = 0; i < src.length; i += 2) imageToPageUV(region, src[i], src[i + 1], uvs, i);
		this.uvCache.set(key, uvs);
		return uvs;
	}

	/** Make this a linked mesh sharing `parent`'s geometry. */
	linkTo(parent: MeshAttachment, inheritTimelines: boolean): void {
		this.parentMesh = parent;
		this.bones = parent.bones;
		this.vertices = parent.vertices;
		this.worldVerticesLength = parent.worldVerticesLength;
		this.regionUVs = parent.regionUVs;
		this.triangles = parent.triangles;
		this.hullLength = parent.hullLength;
		this.edges = parent.edges;
		if (inheritTimelines) this.timelineAttachment = parent.timelineAttachment;
	}
}

/**
 * A flow strip (docs/FORMAT.md, "Living backgrounds"): a mesh built along a centre line, its texture
 * coordinates in tiles, u along the line (arc length / tile), v across it (0 on the left edge, `across` on
 * the right). It is a mesh in every other respect (drawn, bounded and deformed as one); with a `uv`
 * timeline its tileable texture scrolls along the line.
 */
export class FlowAttachment extends MeshAttachment {
	/** The centre line, x, y per point, in the slot bone's space. */
	points: Float32Array = new Float32Array(0);
	/** One width, or one per point. */
	widths: Float32Array = new Float32Array([10]);
	smooth = true;
	samples = 8;
	closed = false;
	/** One tile's length along the line (0: the image's aspect at the mean width, known once bound). */
	tile = 0;
	across = 1;
	/**
	 * Breathing (docs/FORMAT.md, "breathe"): the width scaled by 1 ± breatheWidth and the line moved
	 * sideways by up to breatheOffset units, by slow noise travelling down the line, closed-form in the
	 * skeleton's clock (seamless every breathePeriod seconds when it is set). Off when both are 0.
	 */
	breatheWidth = 0;
	breatheOffset = 0;
	breathePeriod = 0;
	/** Seconds a swell takes, about (rounded so whole swells fit the period). */
	breatheCycle = 1.5;
	/** Units between swells along the line (0: three mean widths). */
	breatheWave = 0;
	breatheSeed = 1;
	/** Arc length at each section (for u), and the mean width. */
	private arc: Float64Array = new Float64Array(0);
	/** Each section's centre, unit left normal and half width (for breathing). */
	private centre: Float32Array = new Float32Array(0);
	private normal: Float32Array = new Float32Array(0);
	private half: Float32Array = new Float32Array(0);
	private meanWidth = 0;
	/** The tile length the texture coordinates were last made with (0: none yet). */
	private madeWith = 0;

	/** Build the mesh from the line (call after setting the fields). */
	build(): void {
		const P = this.points;
		const m = P.length >> 1;
		if (m < 2) throw new Error(`flow ${this.name}: needs at least 2 points`);
		const W = this.widths;
		const widthAt = (i: number) => (W.length === 1 ? W[0] : W[Math.min(i, W.length - 1)]);
		const segs = this.closed ? m : m - 1;
		const steps = this.smooth ? Math.max(1, this.samples | 0) : 1;
		const pt = (i: number, out: number[]) => {
			// A point, wrapping for a closed line, or reflected past an open line's ends (Catmull-Rom ends).
			if (this.closed) i = ((i % m) + m) % m;
			else if (i < 0) {
				out[0] = 2 * P[0] - P[2];
				out[1] = 2 * P[1] - P[3];
				return;
			} else if (i >= m) {
				const a = (m - 1) * 2;
				out[0] = 2 * P[a] - P[a - 2];
				out[1] = 2 * P[a + 1] - P[a - 1];
				return;
			}
			out[0] = P[i * 2];
			out[1] = P[i * 2 + 1];
		};
		// Sections along the line: position and width.
		const sx: number[] = [];
		const sy: number[] = [];
		const sw: number[] = [];
		const p0 = [0, 0];
		const p1 = [0, 0];
		const p2 = [0, 0];
		const p3 = [0, 0];
		for (let s = 0; s < segs; s++) {
			pt(s - 1, p0);
			pt(s, p1);
			pt(s + 1, p2);
			pt(s + 2, p3);
			const w0 = widthAt(s);
			const w1 = widthAt(this.closed ? (s + 1) % m : s + 1);
			for (let j = 0; j < steps; j++) {
				const t = j / steps;
				if (this.smooth) {
					// Uniform Catmull-Rom between p1 and p2.
					const t2 = t * t;
					const t3 = t2 * t;
					const f0 = -0.5 * t3 + t2 - 0.5 * t;
					const f1 = 1.5 * t3 - 2.5 * t2 + 1;
					const f2 = -1.5 * t3 + 2 * t2 + 0.5 * t;
					const f3 = 0.5 * t3 - 0.5 * t2;
					sx.push(f0 * p0[0] + f1 * p1[0] + f2 * p2[0] + f3 * p3[0]);
					sy.push(f0 * p0[1] + f1 * p1[1] + f2 * p2[1] + f3 * p3[1]);
				} else {
					sx.push(p1[0] + (p2[0] - p1[0]) * t);
					sy.push(p1[1] + (p2[1] - p1[1]) * t);
				}
				sw.push(w0 + (w1 - w0) * t);
			}
		}
		// The last section: the line's end, or (closed) the first section again at the full length.
		if (this.closed) {
			sx.push(sx[0]);
			sy.push(sy[0]);
			sw.push(sw[0]);
		} else {
			const a = (m - 1) * 2;
			sx.push(P[a]);
			sy.push(P[a + 1]);
			sw.push(widthAt(m - 1));
		}
		const n = sx.length;
		const arc = new Float64Array(n);
		for (let k = 1; k < n; k++) arc[k] = arc[k - 1] + Math.sqrt((sx[k] - sx[k - 1]) ** 2 + (sy[k] - sy[k - 1]) ** 2);
		const verts = new Float32Array(n * 4);
		const centre = new Float32Array(n * 2);
		const normal = new Float32Array(n * 2);
		const half = new Float32Array(n);
		let minX = Infinity;
		let minY = Infinity;
		let maxX = -Infinity;
		let maxY = -Infinity;
		let wsum = 0;
		for (let k = 0; k < n; k++) {
			// The tangent by central difference (a closed line wraps; an open one is one-sided at its ends).
			const a = this.closed ? (k === 0 ? n - 2 : k - 1) : Math.max(0, k - 1);
			const b = this.closed ? (k === n - 1 ? 1 : k + 1) : Math.min(n - 1, k + 1);
			let tx = sx[b] - sx[a];
			let ty = sy[b] - sy[a];
			const len = Math.sqrt(tx * tx + ty * ty) || 1;
			tx /= len;
			ty /= len;
			// The left normal, half the width out on either side: left vertex first, then right.
			const h = sw[k] / 2;
			const lx = sx[k] - ty * h;
			const ly = sy[k] + tx * h;
			const rx = sx[k] + ty * h;
			const ry = sy[k] - tx * h;
			verts.set([lx, ly, rx, ry], k * 4);
			centre[k * 2] = sx[k];
			centre[k * 2 + 1] = sy[k];
			normal[k * 2] = -ty;
			normal[k * 2 + 1] = tx;
			half[k] = h;
			minX = Math.min(minX, lx, rx);
			maxX = Math.max(maxX, lx, rx);
			minY = Math.min(minY, ly, ry);
			maxY = Math.max(maxY, ly, ry);
			wsum += sw[k];
		}
		const tris = new Uint16Array((n - 1) * 6);
		for (let k = 0; k < n - 1; k++) tris.set([2 * k, 2 * k + 1, 2 * k + 2, 2 * k + 1, 2 * k + 3, 2 * k + 2], k * 6);
		this.vertices = verts;
		this.bones = null;
		this.worldVerticesLength = verts.length;
		this.triangles = tris;
		this.hullLength = 0;
		this.edges = null;
		this.width = maxX - minX;
		this.height = maxY - minY;
		this.arc = arc;
		this.centre = centre;
		this.normal = normal;
		this.half = half;
		this.meanWidth = wsum / n;
		this.madeWith = 0;
		this.makeUVs(this.tile > 0 ? this.tile : this.meanWidth);
	}

	/** Texture coordinates in tiles for a tile length. */
	private makeUVs(tile: number): void {
		const n = this.arc.length;
		const uvs = new Float32Array(n * 4);
		for (let k = 0; k < n; k++) {
			const u = this.arc[k] / tile;
			uvs[k * 4] = u;
			uvs[k * 4 + 1] = 0;
			uvs[k * 4 + 2] = u;
			uvs[k * 4 + 3] = this.across;
		}
		this.regionUVs = uvs;
		this.madeWith = tile;
	}

	/** Whether the strip breathes. */
	get breathes(): boolean {
		return this.breatheWidth !== 0 || this.breatheOffset !== 0;
	}

	/**
	 * The vertices with the breathing at the skeleton's clock (then deform keys, then the bone), else as
	 * a mesh's. Per section: two noises of the arc length s and the clock t, each two travelling sines,
	 *   n(s, t) = 0.6 sin 2π(f1 t + p1 − s/λ) + 0.4 sin 2π(f2 t + p2 − 1.7 s/λ),
	 * with f1 = k / period and f2 = (k + 1) / period (k = whole swells a period), so the strip at t +
	 * period is the strip at t. An open strip's ends are held (the noise eases in over its first and last
	 * 15%). Allocates nothing.
	 */
	override computeWorldVertices(skeleton: Skeleton, slot: Slot, start: number, count: number, out: Float32Array | number[], offset = 0, stride = 2): void {
		if (!this.breathes || this.bones) {
			super.computeWorldVertices(skeleton, slot, start, count, out, offset, stride);
			return;
		}
		const t = skeleton.time;
		const P = this.breathePeriod;
		const cycle = this.breatheCycle > 0 ? this.breatheCycle : 1.5;
		const k = P > 0 ? Math.max(1, Math.round(P / cycle)) : 0;
		const f1 = P > 0 ? k / P : 1 / cycle;
		const f2 = P > 0 ? (k + 1) / P : 1.618 / cycle;
		const wave = this.breatheWave > 0 ? this.breatheWave : 3 * (this.meanWidth || 1);
		const seed = this.breatheSeed | 0;
		// Phases: width noise (streams 1, 2) and offset noise (3, 4).
		const pw1 = INV30 * hash30(seed, 1, 0);
		const pw2 = INV30 * hash30(seed, 2, 0);
		const po1 = INV30 * hash30(seed, 3, 0);
		const po2 = INV30 * hash30(seed, 4, 0);
		const L = this.arc.length ? this.arc[this.arc.length - 1] : 0;
		const ease = this.closed || L <= 0 ? 0 : 0.15 * L;
		const deform = slot.deformCount > 0 ? slot.deform : null;
		const b = slot.bone;
		const ba = b.a;
		const bb = b.b;
		const bc = b.c;
		const bd = b.d;
		const wx = b.worldX;
		const wy = b.worldY;
		const c = this.centre;
		const nr = this.normal;
		const hf = this.half;
		const arc = this.arc;
		const TAU = 2 * Math.PI;
		const end = offset + (count >> 1) * stride;
		let sec = -1;
		let across = 0;
		let shift = 0;
		for (let i = start, w = offset; w < end; i += 2, w += stride) {
			const vi = i >> 1;
			const ks = vi >> 1;
			if (ks !== sec) {
				sec = ks;
				const sa = arc[ks];
				let env = 1;
				if (ease > 0) {
					const e = Math.min(1, sa / ease, (L - sa) / ease);
					env = e * e * (3 - 2 * e);
				}
				const q = sa / wave;
				const nw = 0.6 * Math.sin(TAU * (f1 * t + pw1 - q)) + 0.4 * Math.sin(TAU * (f2 * t + pw2 - 1.7 * q));
				const no = 0.6 * Math.sin(TAU * (f1 * t + po1 - q)) + 0.4 * Math.sin(TAU * (f2 * t + po2 - 1.7 * q));
				across = hf[ks] * (1 + this.breatheWidth * env * nw);
				shift = this.breatheOffset * env * no;
			}
			// Left vertex (even) out along the normal, right (odd) back.
			const side = (vi & 1) === 0 ? across : -across;
			let x = c[ks * 2] + nr[ks * 2] * (side + shift);
			let y = c[ks * 2 + 1] + nr[ks * 2 + 1] * (side + shift);
			if (deform) {
				x += deform[i];
				y += deform[i + 1];
			}
			out[w] = x * ba + y * bb + wx;
			out[w + 1] = x * bc + y * bd + wy;
		}
	}

	/** The line's length in skeleton units. */
	get length(): number {
		return this.arc.length ? this.arc[this.arc.length - 1] : 0;
	}

	override uvs(region: TextureRegion | null): Float32Array {
		// With no tile length given, a tile keeps the image's aspect at the mean width: known once bound.
		if (this.tile <= 0 && region && region.originalHeight > 0) {
			const tile = (this.meanWidth * region.originalWidth) / region.originalHeight;
			if (tile !== this.madeWith) {
				this.makeUVs(tile);
				this.clearUVCache();
			}
		}
		return super.uvs(region);
	}
}

/**
 * A deterministic particle emitter (docs/FORMAT.md, "Living backgrounds"): particles in the space of
 * the slot's bone, each a closed-form function of the seed, its index and the clock (the skeleton's
 * time), never of earlier frames. `particle()` evaluates one; the batcher draws `max` quads a frame.
 */
export class EmitterAttachment extends Attachment {
	readonly kind = 'emitter';
	path: string;
	region: TextureRegion | null = null;
	sequence: Sequence | null = null;
	fps = 0;
	seed = 1;
	rate = 10;
	/** time, count pairs. */
	bursts: Float32Array = new Float32Array(0);
	period = 0;
	prewarm = false;
	lifeMin = 1;
	lifeMax = 1;
	x = 0;
	y = 0;
	areaW = 0;
	areaH = 0;
	speedMin = 0;
	speedMax = 0;
	angle = 90;
	spread = 0;
	gravityX = 0;
	gravityY = 0;
	windX = 0;
	windY = 0;
	swayAmp = 0;
	swayFreq = 0;
	/** Particle size in units (0: the image's size in pixels). */
	width = 0;
	height = 0;
	/** Over life: t, value pairs (t 0..1), linear between. */
	scale: Float32Array = new Float32Array([0, 1]);
	alpha: Float32Array = new Float32Array([0, 1]);
	scaleRandomMin = 1;
	scaleRandomMax = 1;
	rotationMin = 0;
	rotationMax = 0;
	spinMin = 0;
	spinMax = 0;
	readonly color = new Float32Array([1, 1, 1, 1]);
	max = 64;

	/**
	 * In and out of particle() and birthOf() through fields, not arguments and return values: a computed
	 * float passed to or returned from a call the engine does not inline is boxed (allocated).
	 */
	clock = 0;
	birth = 0;
	/** The last particle evaluated by particle(): bone-space centre, rotation (degrees), scale, alpha, flipbook frame. */
	px = 0;
	py = 0;
	pr = 0;
	ps = 0;
	pa = 0;
	pframe = 0;

	private readonly uvCache = new Map<TextureRegion, Float32Array>();

	constructor(name: string, path: string) {
		super(name);
		this.path = path;
	}

	/** A region's corner UVs (bottom-left, top-left, top-right, bottom-right), made once per region. */
	cornerUVs(region: TextureRegion): Float32Array {
		let uvs = this.uvCache.get(region);
		if (!uvs) {
			uvs = new Float32Array(8);
			regionCornerUVs(region, uvs);
			this.uvCache.set(region, uvs);
		}
		return uvs;
	}

	/** Particles a period (the rate is N / period), or 0 without a period. */
	get perPeriod(): number {
		return this.period > 0 && this.rate > 0 ? Math.max(1, Math.round(this.rate * this.period)) : 0;
	}

	/** The rate in effect (N / period with a period). */
	get effectiveRate(): number {
		return this.period > 0 && this.rate > 0 ? this.perPeriod / this.period : this.rate;
	}

	/**
	 * Evaluate a continuous particle (`burst` < 0) or particle `index` of burst `burst`, born at `birth`,
	 * at `clock`; true when alive, its state then in px, py, pr, ps, pa, pframe. Allocates nothing.
	 */
	particle(index: number, burst: number): boolean {
		const t = this.clock;
		const birth = this.birth;
		// Its random stream: a continuous particle by index (mod N with a period), a burst particle by burst
		// and index, salted apart.
		const salt = burst < 0 ? this.seed : this.seed ^ Math.imul(burst + 1, 0x5bd1e995);
		const N = this.perPeriod;
		const key = burst < 0 && N > 0 ? ((index % N) + N) % N : index;
		const age = t - birth;
		if (age < 0) return false;
		const life = this.lifeMin + (this.lifeMax - this.lifeMin) * INV30 * hash30(salt, key, 1);
		if (age >= life) return false;
		const p = life > 0 ? age / life : 0;
		const speed = this.speedMin + (this.speedMax - this.speedMin) * INV30 * hash30(salt, key, 2);
		const ang = ((this.angle + (INV30 * hash30(salt, key, 3) - 0.5) * this.spread) * Math.PI) / 180;
		const ax = this.gravityX + this.windX;
		const ay = this.gravityY + this.windY;
		let x = this.x + (INV30 * hash30(salt, key, 4) - 0.5) * this.areaW + Math.cos(ang) * speed * age + 0.5 * ax * age * age;
		const y = this.y + (INV30 * hash30(salt, key, 5) - 0.5) * this.areaH + Math.sin(ang) * speed * age + 0.5 * ay * age * age;
		if (this.swayAmp !== 0) x += this.swayAmp * Math.sin(2 * Math.PI * (this.swayFreq * age + INV30 * hash30(salt, key, 9)));
		this.px = x;
		this.py = y;
		this.pr = this.rotationMin + (this.rotationMax - this.rotationMin) * INV30 * hash30(salt, key, 7) + (this.spinMin + (this.spinMax - this.spinMin) * INV30 * hash30(salt, key, 8)) * age;
		this.phase = p;
		this.curve(this.scale);
		this.ps = this.curveOut * (this.scaleRandomMin + (this.scaleRandomMax - this.scaleRandomMin) * INV30 * hash30(salt, key, 6));
		this.curve(this.alpha);
		this.pa = this.curveOut * this.color[3];
		const seq = this.sequence;
		this.pframe = !seq ? 0 : this.fps > 0 ? Math.floor(age * this.fps) % seq.count : Math.min(seq.count - 1, Math.floor(p * seq.count));
		return true;
	}

	/** In and out of curve(): the phase of life (0..1), and the curve's value there. */
	private phase = 0;
	private curveOut = 0;

	/** A curve of t, value pairs at `phase` into `curveOut` (fields, not arguments: see `clock`). */
	private curve(c: Float32Array): void {
		const t = this.phase;
		const n = c.length;
		if (n === 0) {
			this.curveOut = 1;
			return;
		}
		if (t <= c[0]) {
			this.curveOut = c[1];
			return;
		}
		for (let i = 2; i < n; i += 2) {
			if (t <= c[i]) {
				const t0 = c[i - 2];
				const span = c[i] - t0;
				this.curveOut = span > 0 ? c[i - 1] + ((c[i + 1] - c[i - 1]) * (t - t0)) / span : c[i + 1];
				return;
			}
		}
		this.curveOut = c[n - 1];
	}

	/** Set `birth` to continuous particle `k`'s birth time (an even stream, each moved by up to half an interval). */
	birthOf(k: number): void {
		const rate = this.effectiveRate;
		const N = this.perPeriod;
		const key = N > 0 ? ((k % N) + N) % N : k;
		this.birth = (k + INV30 * hash30(this.seed, key, 0) - 0.5) / rate;
	}
}

/** 2^-30: hash30() times this is in [0, 1). */
export const INV30 = 1 / 1073741824;

/**
 * A fixed 32-bit integer hash of (seed, index, stream), kept to 30 bits: the same on every machine, and a
 * small integer the engine never boxes (a float returned from a call it does not inline would be).
 * Times INV30 it is a random number in [0, 1).
 */
export function hash30(seed: number, index: number, stream: number): number {
	let x = Math.imul(seed ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(index | 0, 0xc2b2ae35) ^ Math.imul(stream + 1, 0x27d4eb2f);
	x ^= x >>> 16;
	x = Math.imul(x, 0x7feb352d);
	x ^= x >>> 15;
	x = Math.imul(x, 0x846ca68b);
	x ^= x >>> 16;
	return x >>> 2;
}

/** hash30 as a number in [0, 1) (for tools; the runtime's hot path multiplies by INV30 itself). */
export function hash01(seed: number, index: number, stream: number): number {
	return hash30(seed, index, stream) * INV30;
}

/** A curve of t, value pairs (t ascending, 0..1) at t: linear between, held past the ends. */
export function curveAt(c: Float32Array, t: number): number {
	const n = c.length;
	if (n === 0) return 1;
	if (t <= c[0]) return c[1];
	for (let i = 2; i < n; i += 2) {
		if (t <= c[i]) {
			const t0 = c[i - 2];
			const span = c[i] - t0;
			return span > 0 ? c[i - 1] + ((c[i + 1] - c[i - 1]) * (t - t0)) / span : c[i + 1];
		}
	}
	return c[n - 1];
}

/** A polygon that clips the slots drawn after its own, up to and including `endSlot`. */
export class ClippingAttachment extends VertexAttachment {
	readonly kind = 'clipping';
	/** Index of the last slot that is clipped, or -1 for "to the end of the draw order". */
	endSlot = -1;
	readonly color = new Float32Array([0.8, 0.2, 0.2, 1]);
}

/** A cubic bezier spline used by path constraints. */
export class PathAttachment extends VertexAttachment {
	readonly kind = 'path';
	closed = false;
	/** Move along the path at constant speed (arc length) rather than per-curve parameter. */
	constantSpeed = true;
	/** Cumulative length at the end of each curve, as written by the source (setup pose). */
	lengths: Float32Array = new Float32Array(0);
}

/** A single point with a rotation, for attaching things in the game. */
export class PointAttachment extends Attachment {
	readonly kind = 'point';
	x = 0;
	y = 0;
	rotation = 0;
}

/** A polygon for hit tests. */
export class BoundingBoxAttachment extends VertexAttachment {
	readonly kind = 'boundingbox';
}

export function isVertexAttachment(a: Attachment | null | undefined): a is VertexAttachment {
	return a instanceof VertexAttachment;
}
