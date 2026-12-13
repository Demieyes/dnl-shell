// Clipping masks: triangles drawn while a clipping attachment is active are cut to its polygon.
//
// The polygon (any simple polygon) is split into convex pieces: triangles by ear clipping, merged
// where the union stays convex (Hertel–Mehlhorn). Each drawn triangle is clipped against each piece
// it overlaps with Sutherland–Hodgman, and the pieces are fanned back into triangles. Texture
// coordinates follow by barycentric interpolation.
//
// A rigid clip polygon (on one bone, not deformed) keeps its decomposition: an affine map keeps
// convexity, so the pieces are found once and only their corners are moved each frame.

/** A decomposition into convex pieces: piece i is points idx[start[i]] .. idx[start[i + 1] - 1]. */
interface Decomposition {
	pointCount: number;
	/** Number of pieces (start may be longer when its arrays are reused). */
	count: number;
	start: Int32Array;
	idx: Int32Array;
}

export class Clipper {
	/** Convex pieces of the clip polygon in world space: flat x, y lists, counter-clockwise. */
	private pieces: Float32Array[] = [];
	/** Corners of each piece, and its bounding box (minX, minY, maxX, maxY per piece). */
	private pieceSizes = new Int32Array(16);
	private pieceBoxes = new Float32Array(64);
	private pieceCount = 0;
	private readonly decompositions = new Map<object, Decomposition>();
	active = false;
	/** Slot index at which clipping ends (inclusive), -1 for the end of the draw order. */
	endSlot = -1;

	// Output of the last clipTriangles call.
	outVertices = new Float32Array(256);
	outUVs = new Float32Array(256);
	outIndices = new Uint32Array(384);
	outVertexCount = 0;
	outIndexCount = 0;

	private polyA = new Float32Array(64);
	private polyB = new Float32Array(64);
	private triIndices = new Int32Array(48);

	/**
	 * Start clipping to `polygon` (pointCount x, y pairs in world space) up to slot `endSlot`. Pass
	 * `rigid` (any object, e.g. the attachment) when the polygon only moves by an affine map from frame
	 * to frame, so its decomposition is kept under that key.
	 */
	begin(polygon: ArrayLike<number>, pointCount: number, endSlot: number, rigid: object | null = null): void {
		this.active = true;
		this.endSlot = endSlot;
		let dec: Decomposition | undefined;
		if (rigid) {
			dec = this.decompositions.get(rigid);
			if (!dec || dec.pointCount !== pointCount) {
				dec = this.decompose(polygon, pointCount);
				this.decompositions.set(rigid, dec);
			}
		} else {
			// A polygon that changes shape: triangulate it again, into the reused decomposition.
			dec = this.triangles(polygon, pointCount);
		}
		const count = dec.count;
		if (this.pieceSizes.length < count) {
			this.pieceSizes = new Int32Array(count * 2);
			this.pieceBoxes = new Float32Array(count * 8);
		}
		const box = this.pieceBoxes;
		for (let p = 0; p < count; p++) {
			const s0 = dec.start[p];
			const n = dec.start[p + 1] - s0;
			let piece = this.pieces[p];
			if (!piece || piece.length < n * 2) piece = this.pieces[p] = new Float32Array(Math.max(6, n * 2));
			let minX = Infinity;
			let minY = Infinity;
			let maxX = -Infinity;
			let maxY = -Infinity;
			for (let k = 0; k < n; k++) {
				const i = dec.idx[s0 + k] * 2;
				const x = polygon[i];
				const y = polygon[i + 1];
				piece[k * 2] = x;
				piece[k * 2 + 1] = y;
				if (x < minX) minX = x;
				if (x > maxX) maxX = x;
				if (y < minY) minY = y;
				if (y > maxY) maxY = y;
			}
			makeCounterClockwise(piece, n);
			this.pieceSizes[p] = n;
			box[p * 4] = minX;
			box[p * 4 + 1] = minY;
			box[p * 4 + 2] = maxX;
			box[p * 4 + 3] = maxY;
		}
		this.pieceCount = count;
	}

	/** The polygon's triangles as a decomposition, in reused arrays (no allocation once grown). */
	private triangles(polygon: ArrayLike<number>, pointCount: number): Decomposition {
		if (this.triIndices.length < pointCount * 3) this.triIndices = new Int32Array(pointCount * 6);
		const triCount = triangulateInto(polygon, pointCount, this.triIndices);
		const pieces = triCount / 3;
		let d = this.scratch;
		if (d.start.length < pieces + 1 || d.idx.length < triCount) d = this.scratch = { pointCount: 0, count: 0, start: new Int32Array(pieces * 2 + 1), idx: new Int32Array(triCount * 2) };
		d.pointCount = pointCount;
		for (let i = 0; i < triCount; i++) d.idx[i] = this.triIndices[i];
		for (let p = 0; p <= pieces; p++) d.start[p] = p * 3;
		d.count = pieces;
		return d;
	}

	private scratch: Decomposition = { pointCount: 0, count: 0, start: new Int32Array(1), idx: new Int32Array(0) };

	/** Triangulate the polygon, then merge triangles into larger convex pieces (kept for rigid clips). */
	private decompose(polygon: ArrayLike<number>, pointCount: number): Decomposition {
		const polys = convexPieces(polygon, pointCount);
		const start = new Int32Array(polys.length + 1);
		const idx = new Int32Array(polys.reduce((a, q) => a + q.length, 0));
		let w = 0;
		polys.forEach((q, i) => {
			start[i] = w;
			for (const v of q) idx[w++] = v;
		});
		start[polys.length] = w;
		return { pointCount, start, idx, count: polys.length };
	}

	end(): void {
		this.active = false;
		this.endSlot = -1;
		this.pieceCount = 0;
	}

	/**
	 * Clip a triangle list. vertices and uvs are flat x, y pairs; indices point into them. The result is
	 * in outVertices / outUVs / outIndices.
	 */
	clipTriangles(vertices: ArrayLike<number>, uvs: ArrayLike<number>, indices: ArrayLike<number>, indexCount: number): void {
		this.outVertexCount = 0;
		this.outIndexCount = 0;
		for (let t = 0; t < indexCount; t += 3) {
			const i0 = indices[t] * 2;
			const i1 = indices[t + 1] * 2;
			const i2 = indices[t + 2] * 2;
			const x0 = vertices[i0];
			const y0 = vertices[i0 + 1];
			const x1 = vertices[i1];
			const y1 = vertices[i1 + 1];
			const x2 = vertices[i2];
			const y2 = vertices[i2 + 1];
			const den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
			if (Math.abs(den) < 1e-12) continue;
			const tMinX = x0 < x1 ? (x0 < x2 ? x0 : x2) : x1 < x2 ? x1 : x2;
			const tMaxX = x0 > x1 ? (x0 > x2 ? x0 : x2) : x1 > x2 ? x1 : x2;
			const tMinY = y0 < y1 ? (y0 < y2 ? y0 : y2) : y1 < y2 ? y1 : y2;
			const tMaxY = y0 > y1 ? (y0 > y2 ? y0 : y2) : y1 > y2 ? y1 : y2;
			const box = this.pieceBoxes;
			for (let p = 0; p < this.pieceCount; p++) {
				// Pieces the triangle's box misses cannot cut anything from it.
				if (box[p * 4] > tMaxX || box[p * 4 + 2] < tMinX || box[p * 4 + 1] > tMaxY || box[p * 4 + 3] < tMinY) continue;
				// The triangle goes in through polyA (passing computed floats to a call would box them).
				const tri = this.polyA;
				tri[0] = x0;
				tri[1] = y0;
				tri[2] = x1;
				tri[3] = y1;
				tri[4] = x2;
				tri[5] = y2;
				let n = this.clipToPiece(this.pieces[p], this.pieceSizes[p]);
				if (n < 3) continue;
				const poly = this.polyA;
				const base = this.outVertexCount;
				this.reserve(base + n, this.outIndexCount + (n - 2) * 3);
				for (let k = 0; k < n; k++) {
					const x = poly[k * 2];
					const y = poly[k * 2 + 1];
					// Barycentric weights of (x, y) in the source triangle.
					const w0 = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / den;
					const w1 = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / den;
					const w2 = 1 - w0 - w1;
					const o = (base + k) * 2;
					this.outVertices[o] = x;
					this.outVertices[o + 1] = y;
					this.outUVs[o] = uvs[i0] * w0 + uvs[i1] * w1 + uvs[i2] * w2;
					this.outUVs[o + 1] = uvs[i0 + 1] * w0 + uvs[i1 + 1] * w1 + uvs[i2 + 1] * w2;
				}
				for (let k = 1; k < n - 1; k++) {
					this.outIndices[this.outIndexCount++] = base;
					this.outIndices[this.outIndexCount++] = base + k;
					this.outIndices[this.outIndexCount++] = base + k + 1;
				}
				this.outVertexCount += n;
				n = 0;
			}
		}
	}

	private reserve(vertices: number, indices: number): void {
		if (this.outVertices.length < vertices * 2) {
			this.outVertices = grown(this.outVertices, vertices * 2);
			this.outUVs = grown(this.outUVs, vertices * 2);
		}
		if (this.outIndices.length < indices) {
			const b = new Uint32Array(Math.max(indices, this.outIndices.length * 2));
			b.set(this.outIndices);
			this.outIndices = b;
		}
	}

	/** Sutherland–Hodgman: clip the triangle in polyA[0..5] to a convex CCW piece; result in polyA, returns point count. */
	private clipToPiece(piece: Float32Array, edges: number): number {
		// Clipping a triangle to a convex polygon of `edges` sides leaves at most 3 + edges points (room
		// for twice that, should rounding make a piece a hair concave).
		const room = (3 + edges) * 4;
		if (this.polyB.length < room) this.polyB = new Float32Array(room * 2);
		if (this.polyA.length < room) {
			const a = new Float32Array(room * 2);
			a.set(this.polyA.subarray(0, 6));
			this.polyA = a;
		}
		let input = this.polyA;
		let output = this.polyB;
		let n = 3;
		// No modulo in the loops (an integer division each time): the closing edge and point are
		// handled by a comparison, and each point's side is computed once and carried to the next edge.
		for (let e = 0; e < edges && n > 0; e++) {
			const ex0 = piece[e * 2];
			const ey0 = piece[e * 2 + 1];
			const e1 = e + 1 === edges ? 0 : (e + 1) * 2;
			const dx = piece[e1] - ex0;
			const dy = piece[e1 + 1] - ey0;
			let m = 0;
			let ax = input[0];
			let ay = input[1];
			let sa = dx * (ay - ey0) - dy * (ax - ex0);
			const sFirst = sa;
			for (let k = 0; k < n; k++) {
				const last = k + 1 === n;
				const k1 = last ? 0 : (k + 1) * 2;
				const bx = input[k1];
				const by = input[k1 + 1];
				const sb = last ? sFirst : dx * (by - ey0) - dy * (bx - ex0);
				const ina = sa >= 0;
				if (ina) {
					output[m++] = ax;
					output[m++] = ay;
				}
				if (ina !== sb >= 0) {
					const t = sa / (sa - sb);
					output[m++] = ax + (bx - ax) * t;
					output[m++] = ay + (by - ay) * t;
				}
				ax = bx;
				ay = by;
				sa = sb;
			}
			n = m >> 1;
			const swap = input;
			input = output;
			output = swap;
		}
		if (input !== this.polyA) {
			const a = this.polyA;
			for (let i = 0; i < n * 2; i++) a[i] = input[i];
		}
		return n;
	}
}

/**
 * The convex pieces a rigid clip mask is drawn with (point indices, counter-clockwise): ear-clipped
 * triangles merged where the union stays convex. Each triangle drawn under the mask is clipped
 * against every piece whose bounding box it meets, so its cost is about the art's triangles times the
 * pieces each one overlaps. A mask that bends or deforms is cut into its triangles every frame instead.
 */
export function convexPieces(polygon: ArrayLike<number>, pointCount: number): number[][] {
	const tris = new Int32Array(Math.max(0, pointCount - 2) * 3);
	const n = triangulateInto(polygon, pointCount, tris);
	const polys: number[][] = [];
	for (let i = 0; i + 2 < n; i += 3) polys.push([tris[i], tris[i + 1], tris[i + 2]]);
	mergeConvex(polygon, polys);
	return polys;
}

/**
 * Hertel–Mehlhorn: remove diagonals between pieces (index lists, counter-clockwise) wherever the union
 * stays convex. Gives at most four times the fewest convex pieces, in one pass.
 */
function mergeConvex(v: ArrayLike<number>, polys: number[][]): void {
	const turn = (a: number, b: number, c: number) => (v[b * 2] - v[a * 2]) * (v[c * 2 + 1] - v[a * 2 + 1]) - (v[b * 2 + 1] - v[a * 2 + 1]) * (v[c * 2] - v[a * 2]);
	const convex = (q: number[]) => {
		for (let i = 0; i < q.length; i++) {
			const a = q[(i + q.length - 1) % q.length];
			const b = q[i];
			const c = q[(i + 1) % q.length];
			const ab = Math.hypot(v[b * 2] - v[a * 2], v[b * 2 + 1] - v[a * 2 + 1]);
			const bc = Math.hypot(v[c * 2] - v[b * 2], v[c * 2 + 1] - v[b * 2 + 1]);
			if (turn(a, b, c) < -1e-9 * ab * bc) return false;
		}
		return true;
	};
	let merged = true;
	while (merged) {
		merged = false;
		search: for (let i = 0; i < polys.length; i++) {
			const A = polys[i];
			for (let ai = 0; ai < A.length; ai++) {
				const u = A[ai];
				const w = A[(ai + 1) % A.length];
				for (let j = i + 1; j < polys.length; j++) {
					const B = polys[j];
					const bi = B.indexOf(w);
					if (bi < 0 || B[(bi + 1) % B.length] !== u) continue;
					// A runs u -> w, B runs w -> u: join A from w round to u with B after u up to before w.
					const q: number[] = [];
					for (let k = 0; k < A.length; k++) q.push(A[(ai + 1 + k) % A.length]);
					for (let k = 2; k < B.length; k++) q.push(B[(bi + k) % B.length]);
					if (!convex(q)) continue;
					polys[i] = q;
					polys.splice(j, 1);
					merged = true;
					break search;
				}
			}
		}
	}
}

function grown(a: Float32Array, atLeast: number): Float32Array<ArrayBuffer> {
	const b = new Float32Array(Math.max(atLeast, a.length * 2));
	b.set(a);
	return b;
}

function makeCounterClockwise(v: Float32Array, n: number): void {
	let area = 0;
	for (let i = 0; i < n; i++) {
		const j = (i + 1) % n;
		area += v[i * 2] * v[j * 2 + 1] - v[j * 2] * v[i * 2 + 1];
	}
	if (area < 0) {
		for (let i = 0, j = n - 1; i < j; i++, j--) {
			const x = v[i * 2];
			const y = v[i * 2 + 1];
			v[i * 2] = v[j * 2];
			v[i * 2 + 1] = v[j * 2 + 1];
			v[j * 2] = x;
			v[j * 2 + 1] = y;
		}
	}
}

let earIdx = new Int32Array(64);

function cross(v: ArrayLike<number>, a: number, b: number, c: number): number {
	const ax = v[a * 2];
	const ay = v[a * 2 + 1];
	return (v[b * 2] - ax) * (v[c * 2 + 1] - ay) - (v[b * 2 + 1] - ay) * (v[c * 2] - ax);
}

/**
 * Ear-clipping triangulation of a simple polygon; returns point indices, three per triangle. Runs every
 * frame for every clip polygon, so it works in a reused index buffer with no closures; `out` is reused.
 */
export function triangulate(v: ArrayLike<number>, n: number, out: number[] = []): number[] {
	const tris = new Int32Array(Math.max(0, n - 2) * 3);
	const count = triangulateInto(v, n, tris);
	out.length = 0;
	for (let i = 0; i < count; i++) out.push(tris[i]);
	return out;
}

/** triangulate() into `out` (room for (n - 2) * 3 indices); returns the number of indices written. */
export function triangulateInto(v: ArrayLike<number>, n: number, out: Int32Array): number {
	let w = 0;
	if (n < 3) return 0;
	if (earIdx.length < n) earIdx = new Int32Array(n * 2);
	const idx = earIdx;
	// Work counter-clockwise.
	let area = 0;
	for (let i = 0; i < n; i++) {
		const j = (i + 1) % n;
		area += v[i * 2] * v[j * 2 + 1] - v[j * 2] * v[i * 2 + 1];
	}
	for (let i = 0; i < n; i++) idx[i] = area < 0 ? n - 1 - i : i;
	let count = n;
	let guard = 0;
	while (count > 3 && guard++ < n * n) {
		let clipped = false;
		for (let i = 0; i < count; i++) {
			const a = idx[(i + count - 1) % count];
			const b = idx[i];
			const c = idx[(i + 1) % count];
			if (!(cross(v, a, b, c) > 0)) continue;
			let ear = true;
			for (let q = 0; q < count; q++) {
				const p = idx[q];
				if (p === a || p === b || p === c) continue;
				// Inside (or on the edge of) triangle c, b, a.
				if (cross(v, b, p, c) <= 0 && cross(v, c, p, a) <= 0 && cross(v, a, p, b) <= 0) {
					ear = false;
					break;
				}
			}
			if (!ear) continue;
			out[w++] = a;
			out[w++] = b;
			out[w++] = c;
			for (let q = i; q < count - 1; q++) idx[q] = idx[q + 1];
			count--;
			clipped = true;
			break;
		}
		if (!clipped) break; // degenerate polygon: give up on the rest
	}
	if (count === 3) {
		out[w++] = idx[0];
		out[w++] = idx[1];
		out[w++] = idx[2];
	}
	return w;
}
