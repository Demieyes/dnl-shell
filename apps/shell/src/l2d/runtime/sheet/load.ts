// Loading frame atlases and cut-out sheets into PixiJS textures. MIT, our own code.

import { Assets, Rectangle, Texture, type TextureSource } from 'pixi.js';
import type { CutoutSheet, FrameAtlasMeta, SheetClip, TPFrame, TPSheet } from './format';

export interface LoadOptions {
	/** Load the pages with this extension instead (e.g. '.png' where WebP is not supported). */
	imageExtension?: string;
}

/** A frame atlas or cut-out sheet ready to play. */
export interface LoadedSheet {
	kind: 'frames' | 'cutout';
	fps: number;
	profile: 'hd' | 'pixel';
	size: { w: number; h: number };
	anchor: { x: number; y: number };
	scale: number;
	clips: Record<string, SheetClip>;
	/** Frame atlas: each clip's textures, one per frame. */
	frames?: Record<string, Texture[]>;
	/** Cut-out sheet: the parts, and each clip's placements per frame (flat part, x, y). */
	parts?: Texture[];
	layouts?: Record<string, number[][]>;
}

async function loadPage(url: string, image: string, nearest: boolean, o: LoadOptions): Promise<TextureSource> {
	let name = image;
	if (o.imageExtension) name = name.replace(/\.[a-z0-9]+$/i, o.imageExtension);
	const src = new URL(name, new URL(url, location.href)).href;
	const tex: Texture = await Assets.load({
		src,
		// Frame coordinates are in the page's own pixels, whatever its file name says (`@2x`).
		data: { scaleMode: nearest ? 'nearest' : 'linear', alphaMode: 'premultiply-alpha-on-upload', autoGenerateMipmaps: !nearest, resolution: 1 },
	});
	return tex.source;
}

/** A texture for one frame of a TexturePacker sheet (turned frames are stored a quarter turn clockwise). */
export function frameTexture(source: TextureSource, f: TPFrame, label = ''): Texture {
	const r = f.frame;
	return new Texture({
		source,
		frame: f.rotated ? new Rectangle(r.x, r.y, r.h, r.w) : new Rectangle(r.x, r.y, r.w, r.h),
		orig: new Rectangle(0, 0, f.sourceSize.w, f.sourceSize.h),
		trim: f.trimmed ? new Rectangle(f.spriteSourceSize.x, f.spriteSourceSize.y, r.w, r.h) : undefined,
		rotate: f.rotated ? 2 : 0,
		label,
	});
}

/** Every page of a TexturePacker sheet (following related_multi_packs), as textures by frame name. */
async function loadTPSheet(url: string, nearest: boolean, o: LoadOptions, read?: TPSheet): Promise<{ first: TPSheet; textures: Map<string, Texture> }> {
	const first = read ?? ((await (await fetch(url)).json()) as TPSheet);
	const pages: [string, TPSheet][] = [[url, first]];
	for (const rel of first.meta.related_multi_packs ?? []) {
		const u = new URL(rel, new URL(url, location.href)).href;
		pages.push([u, (await (await fetch(u)).json()) as TPSheet]);
	}
	const textures = new Map<string, Texture>();
	await Promise.all(
		pages.map(async ([u, sheet]) => {
			const source = await loadPage(u, sheet.meta.image, nearest, o);
			for (const [name, f] of Object.entries(sheet.frames)) textures.set(name, frameTexture(source, f, name));
		}),
	);
	return { first, textures };
}

/** Load a frame atlas (`<name>.frames.json`). */
export async function loadFrameAtlas(url: string, o: LoadOptions = {}): Promise<LoadedSheet> {
	const res = await fetch(url);
	if (!res.ok) throw new Error(`llm2d sheet: ${url}: HTTP ${res.status}`);
	const peek = (await res.json()) as TPSheet;
	const meta = peek.meta.l2d as FrameAtlasMeta | undefined;
	if (!meta || meta.kind !== 'frames') throw new Error(`llm2d sheet: ${url} is not an LLM2D frame atlas`);
	const { first, textures } = await loadTPSheet(url, meta.profile === 'pixel', o, peek);
	const frames: Record<string, Texture[]> = {};
	for (const [clip, names] of Object.entries(first.animations ?? {}))
		frames[clip] = names.map((n) => {
			const t = textures.get(n);
			if (!t) throw new Error(`llm2d sheet: frame ${n} missing`);
			return t;
		});
	return { kind: 'frames', fps: meta.fps, profile: meta.profile, size: meta.size, anchor: meta.anchor, scale: meta.scale, clips: meta.clips, frames };
}

/** Load a cut-out sheet (`<name>.cutout.json` and its parts sheet). */
export async function loadCutoutSheet(url: string, o: LoadOptions = {}): Promise<LoadedSheet> {
	const res = await fetch(url);
	if (!res.ok) throw new Error(`llm2d sheet: ${url}: HTTP ${res.status}`);
	const s = (await res.json()) as CutoutSheet;
	if (s.format !== 'llm2d-cutout') throw new Error(`llm2d sheet: ${url} is not an LLM2D cut-out sheet`);
	const partsUrl = new URL(s.parts, new URL(url, location.href)).href;
	const { textures } = await loadTPSheet(partsUrl, s.profile === 'pixel', o);
	const parts = s.partNames.map((n) => {
		const t = textures.get(n);
		if (!t) throw new Error(`llm2d sheet: part ${n} missing`);
		return t;
	});
	const layouts: Record<string, number[][]> = {};
	for (const [clip, c] of Object.entries(s.clips)) layouts[clip] = c.frames.map((i) => s.layouts[i]);
	return { kind: 'cutout', fps: s.fps, profile: s.profile, size: s.size, anchor: s.anchor, scale: s.scale, clips: s.clips, parts, layouts };
}

/** Load either kind, by its content. */
export async function loadSheet(url: string, o: LoadOptions = {}): Promise<LoadedSheet> {
	return /\.cutout\.json(\?|$)/.test(url) ? loadCutoutSheet(url, o) : loadFrameAtlas(url, o);
}
