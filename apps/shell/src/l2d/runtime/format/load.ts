// Load skeleton data from .l2d (JSON) or .l2db (binary) bytes or text.

import type { SkeletonData } from '../core/data';
import { decodeL2db, isL2db } from './binary';
import { fromL2dJson, type L2dJson } from './json';

export function readSkeleton(input: Uint8Array | string | L2dJson): SkeletonData {
	if (input instanceof Uint8Array) {
		if (isL2db(input)) return fromL2dJson(decodeL2db(input, { typed: true }));
		return fromL2dJson(JSON.parse(new TextDecoder().decode(input)));
	}
	if (typeof input === 'string') return fromL2dJson(JSON.parse(input));
	return fromL2dJson(input);
}

/** Fetch a .l2d or .l2db file. */
export async function fetchSkeleton(url: string): Promise<SkeletonData> {
	const res = await fetch(url);
	if (!res.ok) throw new Error(`llm2d: ${url}: HTTP ${res.status}`);
	return readSkeleton(new Uint8Array(await res.arrayBuffer()));
}
