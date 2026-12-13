// Small numeric helpers shared by the evaluator, the tool and the renderer.

export const DEG = Math.PI / 180;
export const RAD = 180 / Math.PI;

export function clamp(v: number, lo: number, hi: number): number {
	return v < lo ? lo : v > hi ? hi : v;
}

/** Wrap an angle in degrees to (-180, 180]. */
export function wrapDeg(a: number): number {
	a %= 360;
	if (a > 180) a -= 360;
	else if (a <= -180) a += 360;
	return a;
}

/** Wrap an angle in radians to (-PI, PI]. */
export function wrapRad(a: number): number {
	const t = Math.PI * 2;
	a %= t;
	if (a > Math.PI) a -= t;
	else if (a <= -Math.PI) a += t;
	return a;
}

/**
 * Solve a key's cubic bezier for the value at `time`.
 *
 * The curve runs from (t0, v0) to (t1, v1) with handles (cx1, cy1) and (cx2, cy2), all in absolute
 * time and value units. Time along the curve is monotonic when the handles stay inside [t0, t1], which
 * every authoring tool enforces, so the curve parameter for `time` is found by bisection refined with
 * Newton steps, then the value is read at that parameter.
 */
export function bezierValue(
	time: number,
	t0: number,
	v0: number,
	cx1: number,
	cy1: number,
	cx2: number,
	cy2: number,
	t1: number,
	v1: number,
): number {
	if (time <= t0) return v0;
	if (time >= t1) return v1;
	// One leaf function with the cubic written out: the solve allocates nothing even where the engine
	// does not inline it (a call taking or returning a computed float boxes it).
	let lo = 0;
	let hi = 1;
	let u = (time - t0) / (t1 - t0);
	for (let i = 0; i < 12; i++) {
		const m = 1 - u;
		const x = m * m * m * t0 + 3 * m * m * u * cx1 + 3 * m * u * u * cx2 + u * u * u * t1 - time;
		if (x < 1e-7 && x > -1e-7) break;
		if (x > 0) hi = u;
		else lo = u;
		const d = 3 * m * m * (cx1 - t0) + 6 * m * u * (cx2 - cx1) + 3 * u * u * (t1 - cx2);
		let next = d !== 0 ? u - x / d : (lo + hi) / 2;
		if (!(next > lo && next < hi)) next = (lo + hi) / 2;
		u = next;
	}
	const m = 1 - u;
	return m * m * m * v0 + 3 * m * m * u * cy1 + 3 * m * u * u * cy2 + u * u * u * v1;
}

export function cubic(u: number, p0: number, p1: number, p2: number, p3: number): number {
	const m = 1 - u;
	return m * m * m * p0 + 3 * m * m * u * p1 + 3 * m * u * u * p2 + u * u * u * p3;
}

function cubicSlope(u: number, p0: number, p1: number, p2: number, p3: number): number {
	const m = 1 - u;
	return 3 * m * m * (p1 - p0) + 6 * m * u * (p2 - p1) + 3 * u * u * (p3 - p2);
}

/** The curve parameter u in [0, 1] whose time coordinate equals `time`. */
export function bezierParam(time: number, t0: number, cx1: number, cx2: number, t1: number): number {
	let lo = 0;
	let hi = 1;
	// Start from the linear guess, then Newton with a bisection fallback.
	let u = (time - t0) / (t1 - t0);
	for (let i = 0; i < 12; i++) {
		const x = cubic(u, t0, cx1, cx2, t1) - time;
		if (Math.abs(x) < 1e-7) return u;
		if (x > 0) hi = u;
		else lo = u;
		const d = cubicSlope(u, t0, cx1, cx2, t1);
		let next = d !== 0 ? u - x / d : (lo + hi) / 2;
		if (!(next > lo && next < hi)) next = (lo + hi) / 2;
		u = next;
	}
	return u;
}

/** Length of the vector (x, y). Math.hypot takes a variable argument list and allocates per call. */
export function len2(x: number, y: number): number {
	return Math.sqrt(x * x + y * y);
}

/** Parse "RRGGBB" or "RRGGBBAA" into 0..1 channels. Missing alpha is 1. */
export function parseHexColor(hex: string, out: Float32Array | number[] = new Float32Array(4), at = 0): Float32Array | number[] {
	const n = (i: number) => parseInt(hex.substr(i, 2), 16) / 255;
	out[at] = n(0);
	out[at + 1] = n(2);
	out[at + 2] = n(4);
	out[at + 3] = hex.length >= 8 ? n(6) : 1;
	return out;
}

export function toHexColor(r: number, g: number, b: number, a?: number): string {
	const h = (v: number) => Math.round(clamp(v, 0, 1) * 255).toString(16).padStart(2, '0');
	return h(r) + h(g) + h(b) + (a === undefined ? '' : h(a));
}

/** Axis-aligned bounds accumulator. */
export class Bounds {
	minX = Infinity;
	minY = Infinity;
	maxX = -Infinity;
	maxY = -Infinity;

	reset(): this {
		this.minX = this.minY = Infinity;
		this.maxX = this.maxY = -Infinity;
		return this;
	}

	addPoints(v: ArrayLike<number>, count: number, stride = 2, offset = 0): void {
		for (let i = offset, n = offset + count * stride; i < n; i += stride) {
			const x = v[i];
			const y = v[i + 1];
			if (x < this.minX) this.minX = x;
			if (y < this.minY) this.minY = y;
			if (x > this.maxX) this.maxX = x;
			if (y > this.maxY) this.maxY = y;
		}
	}

	get empty(): boolean {
		return this.minX > this.maxX;
	}

	get width(): number {
		return this.empty ? 0 : this.maxX - this.minX;
	}

	get height(): number {
		return this.empty ? 0 : this.maxY - this.minY;
	}
}
