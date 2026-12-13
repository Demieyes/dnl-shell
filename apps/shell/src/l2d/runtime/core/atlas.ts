// Texture atlases: pages of packed images and the named regions inside them.
//
// The text form is the common "libGDX-style" atlas layout used across 2D tools: a page line (the image
// file) followed by `key: value` page fields, then one block per region. Pixel coordinates are in page
// pixels with y down. A region may be trimmed (its transparent margin removed, recorded as `offsets`)
// and may be stored rotated 90 degrees to pack tighter.

export interface AtlasPage {
	index: number;
	/** Image file name, relative to the atlas file. */
	name: string;
	width: number;
	height: number;
	/** 'linear' or 'nearest' magnification and minification. */
	filter: 'linear' | 'nearest';
	/** True when the image's colours are already multiplied by alpha. */
	pma: boolean;
	/**
	 * Texture coordinates wrap on these axes instead of clamping (`repeat: x | y | xy`; absent: none). A
	 * tileable region (texture flow, docs/FORMAT.md) is alone on such a page and fills it.
	 */
	repeat?: 'x' | 'y' | 'xy';
	/**
	 * A plate's page (`plate: true`): a full-screen painting a first-person camera carries, kept on pages
	 * of its own so its GPU memory is counted apart from the skeleton's parts (docs/FORMAT.md).
	 */
	plate?: boolean;
	/**
	 * A paged page (`paged: <group>`): images shown only in some clips, after their first moments, loaded
	 * around the moments they show and freed after (residency.ts, docs/FORMAT.md). Its group names the clips
	 * that share it.
	 */
	paged?: string;
	/** False while a paged page's texture is not loaded (nothing is drawn from it); unset: always ready. */
	ready?: boolean;
	/** A paged page's loader: fetch its texture (set by whoever loads the atlas), and free it. */
	fetch?: () => Promise<unknown>;
	drop?: (texture: unknown) => void;
	/** Renderer-specific texture, set by whoever loads the image. */
	texture: unknown;
}

export interface TextureRegion {
	page: AtlasPage;
	name: string;
	/** Frame number for sequences (`index`), or -1. */
	index: number;
	/** Top-left corner of the packed pixels in the page. */
	x: number;
	y: number;
	/** Size of the packed (trimmed) pixels in the image's own orientation. */
	width: number;
	height: number;
	/** 0, or 90 when the packed pixels are stored turned a quarter turn (counter-clockwise) in the page. */
	degrees: number;
	/** Size of the image before trimming. */
	originalWidth: number;
	originalHeight: number;
	/** Position of the trimmed pixels inside the original image, from its bottom-left corner. */
	offsetX: number;
	offsetY: number;
	/** Normalised page coordinates of the packed rectangle (u, v top-left; u2, v2 bottom-right). */
	u: number;
	v: number;
	u2: number;
	v2: number;
}

export class TextureAtlas {
	readonly pages: AtlasPage[] = [];
	readonly regions: TextureRegion[] = [];
	private readonly byName = new Map<string, TextureRegion[]>();

	add(region: TextureRegion): void {
		this.regions.push(region);
		const list = this.byName.get(region.name);
		if (list) list.push(region);
		else this.byName.set(region.name, [region]);
	}

	/** The region with this name (and frame index, for sequences). */
	find(name: string, index = -1): TextureRegion | undefined {
		const list = this.byName.get(name);
		if (!list) return undefined;
		if (index < 0) return list[0];
		return list.find((r) => r.index === index);
	}

	static parse(text: string): TextureAtlas {
		const atlas = new TextureAtlas();
		const lines = text.split(/\r?\n/);
		let page: AtlasPage | null = null;
		let i = 0;
		const field = (line: string): [string, string[]] | null => {
			const c = line.indexOf(':');
			if (c < 0) return null;
			return [line.slice(0, c).trim(), line.slice(c + 1).split(',').map((s) => s.trim())];
		};
		while (i < lines.length) {
			const line = lines[i].trim();
			if (line.length === 0) {
				page = null;
				i++;
				continue;
			}
			if (!page) {
				page = { index: atlas.pages.length, name: line, width: 0, height: 0, filter: 'linear', pma: false, texture: null };
				atlas.pages.push(page);
				i++;
				for (; i < lines.length; i++) {
					const f = field(lines[i]);
					if (!f) break;
					const [k, v] = f;
					if (k === 'size') {
						page.width = +v[0];
						page.height = +v[1];
					} else if (k === 'filter') {
						page.filter = v[1]?.toLowerCase().startsWith('nearest') ? 'nearest' : 'linear';
					} else if (k === 'pma') {
						page.pma = v[0] === 'true';
					} else if (k === 'repeat') {
						const r = v[0]?.toLowerCase();
						if (r === 'x' || r === 'y' || r === 'xy') page.repeat = r;
					} else if (k === 'plate') {
						page.plate = v[0] === 'true';
					} else if (k === 'paged') {
						if (v[0]) page.paged = v[0];
					}
				}
				continue;
			}
			// A region block: its name, then fields.
			const r: TextureRegion = {
				page,
				name: line,
				index: -1,
				x: 0,
				y: 0,
				width: 0,
				height: 0,
				degrees: 0,
				originalWidth: 0,
				originalHeight: 0,
				offsetX: 0,
				offsetY: 0,
				u: 0,
				v: 0,
				u2: 0,
				v2: 0,
			};
			let hasOrig = false;
			i++;
			for (; i < lines.length; i++) {
				const f = field(lines[i]);
				if (!f) break;
				const [k, v] = f;
				switch (k) {
					case 'bounds':
						r.x = +v[0];
						r.y = +v[1];
						r.width = +v[2];
						r.height = +v[3];
						break;
					case 'xy':
						r.x = +v[0];
						r.y = +v[1];
						break;
					case 'size':
						r.width = +v[0];
						r.height = +v[1];
						break;
					case 'offsets':
						r.offsetX = +v[0];
						r.offsetY = +v[1];
						r.originalWidth = +v[2];
						r.originalHeight = +v[3];
						hasOrig = true;
						break;
					case 'offset':
						r.offsetX = +v[0];
						r.offsetY = +v[1];
						break;
					case 'orig':
						r.originalWidth = +v[0];
						r.originalHeight = +v[1];
						hasOrig = true;
						break;
					case 'rotate':
						r.degrees = v[0] === 'true' ? 90 : v[0] === 'false' ? 0 : +v[0];
						break;
					case 'index':
						r.index = +v[0];
						break;
				}
			}
			if (!hasOrig) {
				r.originalWidth = r.width;
				r.originalHeight = r.height;
			}
			// Footprint in the page is the packed size, swapped when stored rotated.
			const fw = r.degrees === 90 ? r.height : r.width;
			const fh = r.degrees === 90 ? r.width : r.height;
			r.u = r.x / page.width;
			r.v = r.y / page.height;
			r.u2 = (r.x + fw) / page.width;
			r.v2 = (r.y + fh) / page.height;
			atlas.add(r);
		}
		return atlas;
	}
}
