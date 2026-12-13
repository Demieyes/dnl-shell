// Frame atlases and cut-out sheets: clips baked to images, for games that play them with no skeleton
// (PLAN §4.10, §4.11). MIT, our own code.
//
// A frame atlas is a TexturePacker "JSON hash" sheet (any tool or Pixi's own Spritesheet reads its
// frames): every distinct frame stored once, trimmed, with its untrimmed `sourceSize` kept so frames
// stay registered to one another. A frame stored turned is turned a quarter turn clockwise, as
// TexturePacker does. Our clip table rides in `meta.l2d`.
//
// A cut-out sheet (pixel profile) stores the parts instead of the frames: every part as the clip shows
// it (already turned, already dithered), packed in a TexturePacker sheet of its own, plus a placement
// table: for each frame, which parts go where, back to front.

export interface Rect {
	x: number;
	y: number;
	w: number;
	h: number;
}

export interface TPFrame {
	/** Where the stored pixels are in the page (w, h as shown, before any turn). */
	frame: Rect;
	rotated: boolean;
	trimmed: boolean;
	/** Where the stored pixels sit inside the untrimmed frame. */
	spriteSourceSize: Rect;
	sourceSize: { w: number; h: number };
}

/** One page of a TexturePacker JSON hash sheet. */
export interface TPSheet {
	frames: Record<string, TPFrame>;
	/** Frame names of each clip, in order (a name repeats where a frame repeats). */
	animations?: Record<string, string[]>;
	meta: {
		app: string;
		version: string;
		/** The page image (WebP); a PNG with the same name beside it is the fallback. */
		image: string;
		format: 'RGBA8888';
		size: { w: number; h: number };
		scale: string;
		/** The other pages of a sheet that did not fit on one. */
		related_multi_packs?: string[];
		/** Our clip table (first page only). */
		l2d?: FrameAtlasMeta;
	};
}

export interface SheetEvent {
	/** When it fires, in frames from the clip's start (fractional: the time it was keyed). */
	frame: number;
	name: string;
	int?: number;
	float?: number;
	string?: string;
}

export interface SheetClip {
	/** Frames baked: the clip's start to its end inclusive, at the sheet's fps. */
	length: number;
	/** The last frame shows the first again: a loop plays frames 0 .. length - 2. */
	seamless: boolean;
	/** Frames identical to the rest pose (the hand-off points). */
	rest: number[];
	events: SheetEvent[];
}

interface CommonMeta {
	fps: number;
	profile: 'hd' | 'pixel';
	/** Size of every frame, untrimmed, in sheet pixels. */
	size: { w: number; h: number };
	/** Where the skeleton's origin falls in a frame, in sheet pixels (y down). */
	anchor: { x: number; y: number };
	/** Sheet pixels per skeleton unit. */
	scale: number;
}

export interface FrameAtlasMeta extends CommonMeta {
	kind: 'frames';
	clips: Record<string, SheetClip>;
}

export interface CutoutSheet extends CommonMeta {
	format: 'llm2d-cutout';
	version: 1;
	kind: 'cutout';
	/** The parts' TexturePacker sheet (first page), relative to this file. */
	parts: string;
	/** Part names (frames of the parts sheet), indexed by the placements. */
	partNames: string[];
	/** Distinct frames, each a flat list of placements (part, x, y), back to front; x, y is the part's top-left in the frame. */
	layouts: number[][];
	clips: Record<string, SheetClip & { frames: number[] }>;
}
