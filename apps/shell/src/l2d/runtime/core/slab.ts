// Small typed arrays carved from shared buffers. A skeleton holds thousands of tiny key arrays (a
// timeline averages three keys); a view on a shared buffer costs a fraction of a separate array, and
// loading the corpus makes 45,000 of them. The arrays are zeroed, never reused, and keep their
// buffer alive while any of them lives (skeleton data lives as long as the game).

const CHUNK = 1 << 16;
const BIG = CHUNK >> 2;
let buffer = new ArrayBuffer(CHUNK);
let offset = 0;

function take(bytes: number): number {
	offset = (offset + 7) & ~7;
	if (offset + bytes > CHUNK) {
		buffer = new ArrayBuffer(CHUNK);
		offset = 0;
	}
	const at = offset;
	offset += bytes;
	return at;
}

// take() may start a new buffer, so it runs before `buffer` is read.

export function slabF64(n: number): Float64Array {
	if (n * 8 > BIG) return new Float64Array(n);
	const at = take(n * 8);
	return new Float64Array(buffer, at, n);
}

export function slabF32(n: number): Float32Array {
	if (n * 4 > BIG) return new Float32Array(n);
	const at = take(n * 4);
	return new Float32Array(buffer, at, n);
}

export function slabU8(n: number): Uint8Array {
	if (n > BIG) return new Uint8Array(n);
	const at = take(n);
	return new Uint8Array(buffer, at, n);
}
