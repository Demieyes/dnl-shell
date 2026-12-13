// Loading atlases and their page images into PixiJS textures.

import { Assets, Texture } from 'pixi.js';
import { TextureAtlas, type AtlasPage } from '../core/atlas';

/** Fetch an atlas file and its page images. Page image names resolve relative to the atlas URL. */
export interface AtlasLoadOptions {
	/** Load page images with this extension instead of the atlas's (e.g. '.webp'). */
	imageExtension?: string;
	/** Mipmaps for linear pages (default true). Off for checks that compare against plain bilinear sampling. */
	mipmaps?: boolean;
	/**
	 * Load paged pages (`paged:`) now too (default false: they load around the moments they show, through
	 * the SkeletonView's pager, ../core/residency.ts).
	 */
	eager?: boolean;
}

export async function loadAtlas(url: string, opts: AtlasLoadOptions = {}): Promise<TextureAtlas> {
	const text = await (await fetch(url)).text();
	return loadAtlasText(text, url, opts);
}

export async function loadAtlasText(text: string, baseUrl: string, opts: AtlasLoadOptions = {}): Promise<TextureAtlas> {
	const atlas = TextureAtlas.parse(text);
	const source = (page: AtlasPage) => {
		let name = page.name;
		if (opts.imageExtension) name = name.replace(/\.[a-z0-9]+$/i, opts.imageExtension);
		const src = new URL(name, new URL(baseUrl, location.href)).href;
		return {
			src,
			data: {
				scaleMode: page.filter === 'nearest' ? 'nearest' : 'linear',
				alphaMode: page.pma ? 'premultiplied-alpha' : 'premultiply-alpha-on-upload',
				autoGenerateMipmaps: page.filter !== 'nearest' && opts.mipmaps !== false,
				// A repeating page (texture flow) wraps on its axes; others clamp.
				addressModeU: page.repeat === 'x' || page.repeat === 'xy' ? 'repeat' : 'clamp-to-edge',
				addressModeV: page.repeat === 'y' || page.repeat === 'xy' ? 'repeat' : 'clamp-to-edge',
			},
		} as const;
	};
	await Promise.all(
		atlas.pages.map(async (page) => {
			if (page.paged && !opts.eager) {
				// Loaded when the pager first wants it, freed when it lets it go; nothing drawn from it till then.
				const s = source(page);
				page.ready = false;
				page.fetch = () => Assets.load<Texture>(s);
				page.drop = () => void Assets.unload(s.src);
				return;
			}
			page.texture = (await Assets.load(source(page))) as Texture;
		}),
	);
	return atlas;
}
