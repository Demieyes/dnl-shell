// Drawing skeletons through PixiJS 8's own batcher.
//
// A skeleton's batcher (runtime/core/batcher.ts) lays every drawn attachment out as a "part": a run
// of vertices and indices inside one vertex buffer per atlas page and blend mode, with one colour.
// Here each part becomes a batchable element handed to Pixi's batch pipe, so parts merge into as few
// draw calls as Pixi can make: across slots, across skeletons that share pages, with sprites in
// between, and up to the renderer's texture limit per call. Parts whose slot has a two-colour tint go
// to a small batcher of our own (`llm2d-tint`) whose vertices carry the dark colour too.
//
// Pixi asks each frame whether a renderable's layout changed (validateRenderable): when only vertex
// positions, UVs and colours moved, it repacks the elements in place (updateRenderable); when the
// parts themselves changed (an attachment swapped, a clip cut differently) it rebuilds instructions.

import {
	Batcher,
	type BatchableMeshElement,
	type BatchableQuadElement,
	type Batch,
	type BLEND_MODES,
	Buffer,
	BufferUsage,
	compileHighShaderGlProgram,
	compileHighShaderGpuProgram,
	colorBit,
	colorBitGl,
	ExtensionType,
	extensions,
	generateTextureBatchBit,
	generateTextureBatchBitGl,
	Geometry,
	getBatchSamplersUniformGroup,
	type InstructionSet,
	type Matrix,
	type Renderer,
	type RenderPipe,
	roundPixelsBit,
	roundPixelsBitGl,
	Shader,
	Texture,
	type Topology,
	ViewContainer,
} from 'pixi.js';
import type { AtlasPage } from '../core/atlas';
import type { DrawPart, SkeletonBatcher } from '../core/batcher';

/** Resolve an atlas page to a Pixi texture (set by the loader on page.texture). */
export function pageTexture(page: AtlasPage): Texture {
	const t = page.texture;
	if (t instanceof Texture) return t;
	throw new Error(`atlas page ${page.name} has no texture`);
}

/** Multiply two packed RGBA8 colours (r in the low byte) channel by channel. */
function mulColor(a: number, b: number): number {
	if (b === 0xffffffff) return a;
	const r = ((a & 0xff) * (b & 0xff) + 127) / 255;
	const g = (((a >>> 8) & 0xff) * ((b >>> 8) & 0xff) + 127) / 255;
	const bl = (((a >>> 16) & 0xff) * ((b >>> 16) & 0xff) + 127) / 255;
	const al = ((a >>> 24) * (b >>> 24) + 127) / 255;
	return ((r | 0) | ((g | 0) << 8) | ((bl | 0) << 16) | ((al | 0) << 24)) >>> 0;
}

/** One part of a skeleton, as Pixi's batcher sees it. */
export class PartElement implements BatchableMeshElement {
	batcherName = 'default';
	packAsQuad = false as const;
	topology: Topology = 'triangle-list';
	roundPixels: 0 | 1 = 0;
	texture: Texture = Texture.WHITE;
	blendMode: BLEND_MODES = 'normal';
	attributeOffset = 0;
	indexOffset = 0;
	attributeSize = 0;
	indexSize = 0;
	_textureId = 0;
	_attributeStart = 0;
	_indexStart = 0;
	_batcher: Batcher = null as unknown as Batcher;
	_batch: Batch = null as unknown as Batch;
	/** The renderable it belongs to (for its transform and tint), and the part it draws. */
	run: SkeletonRun;
	part: DrawPart = null as unknown as DrawPart;

	constructor(run: SkeletonRun) {
		this.run = run;
	}

	/** Point the element at a part (attribute and index ranges in the part's batch). */
	set(part: DrawPart): void {
		const b = this.run.batcher.batches[part.batch];
		this.part = part;
		this.batcherName = part.tinted ? TINT_BATCHER : 'default';
		this.texture = pageTexture(b.page!);
		this.blendMode = b.blend;
		this.attributeOffset = part.vertexStart;
		this.attributeSize = part.vertexCount;
		this.indexOffset = part.indexStart;
		this.indexSize = part.indexCount;
		this.roundPixels = this.run._roundPixels as 0 | 1;
	}

	get positions(): Float32Array {
		return this.run.batcher.batches[this.part.batch].positions;
	}

	get uvs(): Float32Array {
		return this.run.batcher.batches[this.part.batch].uvs;
	}

	get indices(): Uint32Array {
		return this.run.batcher.batches[this.part.batch].indices;
	}

	get transform(): Matrix {
		return this.run.groupTransform;
	}

	/** Light colour times the container's tint and alpha. */
	get color(): number {
		return mulColor(this.part.light, this.run.groupColorAlpha);
	}

	get dark(): number {
		return this.part.dark;
	}
}

/**
 * The parts of a skeleton drawn between two of its slot objects (or all of them): what Pixi renders.
 * Lives inside the SkeletonView, which poses it.
 */
export class SkeletonRun extends ViewContainer {
	override readonly renderPipeId = 'llm2d';
	override batched = true;
	/** First part and one past the last, in the batcher's parts. */
	partStart = 0;
	partEnd = 0;
	/** The batcher's layoutVersion and range when Pixi last built instructions for this run. */
	seenVersion = -1;
	seenStart = -1;
	seenEnd = -1;
	readonly elements: PartElement[] = [];

	constructor(readonly batcher: SkeletonBatcher) {
		super({ label: 'llm2d-run' });
	}

	/** Show parts [start, end) of the batcher's last build. */
	show(start: number, end: number): void {
		this.partStart = start;
		this.partEnd = end;
		this.onViewUpdate();
	}

	/** True when Pixi must rebuild its instructions for this run (its parts changed shape). */
	get layoutStale(): boolean {
		return this.seenVersion !== this.batcher.layoutVersion || this.seenStart !== this.partStart || this.seenEnd !== this.partEnd;
	}

	protected override updateBounds(): void {
		const bounds = this._bounds;
		bounds.clear();
		const b = this.batcher;
		let minX = Infinity;
		let minY = Infinity;
		let maxX = -Infinity;
		let maxY = -Infinity;
		for (let i = this.partStart; i < this.partEnd; i++) {
			const part = b.parts[i];
			const p = b.batches[part.batch].positions;
			for (let k = part.vertexStart * 2, n = (part.vertexStart + part.vertexCount) * 2; k < n; k += 2) {
				const x = p[k];
				const y = p[k + 1];
				if (x < minX) minX = x;
				if (x > maxX) maxX = x;
				if (y < minY) minY = y;
				if (y > maxY) maxY = y;
			}
		}
		if (minX <= maxX) {
			bounds.minX = minX;
			bounds.minY = minY;
			bounds.maxX = maxX;
			bounds.maxY = maxY;
		}
	}
}

/** Pixi render pipe for SkeletonRun: adds each part to the batch pipe. */
export class SkeletonPipe implements RenderPipe<SkeletonRun> {
	static extension = {
		type: [ExtensionType.WebGLPipes, ExtensionType.WebGPUPipes, ExtensionType.CanvasPipes],
		name: 'llm2d',
	} as const;

	constructor(private readonly renderer: Renderer) {}

	validateRenderable(run: SkeletonRun): boolean {
		return run.layoutStale;
	}

	addRenderable(run: SkeletonRun, instructionSet: InstructionSet): void {
		run.seenVersion = run.batcher.layoutVersion;
		run.seenStart = run.partStart;
		run.seenEnd = run.partEnd;
		const batch = this.renderer.renderPipes.batch;
		const parts = run.batcher.parts;
		const elements = run.elements;
		for (let i = run.partStart, k = 0; i < run.partEnd; i++, k++) {
			let e = elements[k];
			if (!e) e = elements[k] = new PartElement(run);
			e.set(parts[i]);
			batch.addToBatch(e, instructionSet);
		}
	}

	updateRenderable(run: SkeletonRun): void {
		const elements = run.elements;
		for (let k = 0, n = run.partEnd - run.partStart; k < n; k++) {
			const e = elements[k];
			if (e._batcher) e._batcher.updateElement(e);
		}
	}

	destroyRenderable(run: SkeletonRun): void {
		run.elements.length = 0;
	}

	destroy(): void {}
}

// ---------------------------------------------------------------------------------------------
// The two-colour tint batcher: the default batcher's vertex plus a dark colour.

export const TINT_BATCHER = 'llm2d-tint';

const VERTEX_WORDS = 7; // x, y, u, v, light, dark, texture id and round

class TintGeometry extends Geometry {
	constructor() {
		const usage = BufferUsage.VERTEX | BufferUsage.COPY_DST;
		const attributeBuffer = new Buffer({ data: new Float32Array(1), label: 'llm2d-tint-attributes', usage, shrinkToFit: false });
		const indexBuffer = new Buffer({ data: new Uint32Array(1), label: 'llm2d-tint-indices', usage: BufferUsage.INDEX | BufferUsage.COPY_DST, shrinkToFit: false });
		const stride = VERTEX_WORDS * 4;
		super({
			attributes: {
				aPosition: { buffer: attributeBuffer, format: 'float32x2', stride, offset: 0 },
				aUV: { buffer: attributeBuffer, format: 'float32x2', stride, offset: 8 },
				aColor: { buffer: attributeBuffer, format: 'unorm8x4', stride, offset: 16 },
				aDark: { buffer: attributeBuffer, format: 'unorm8x4', stride, offset: 20 },
				aTextureIdAndRound: { buffer: attributeBuffer, format: 'uint16x2', stride, offset: 24 },
			},
			indexBuffer,
		});
	}
}

// Two-colour tint maps a texture colour t (straight) to dark + (light - dark) * t. With premultiplied
// textures and vColor = (light * a, a): rgb = dark * a * t.a + (light * a - dark * a) * t.rgb.
const darkBitGl = {
	name: 'llm2d-dark-bit',
	vertex: {
		header: /* glsl */ `
			in vec4 aDark;
			out vec3 vDark;
		`,
		main: /* glsl */ `
			vDark = aDark.rgb;
		`,
	},
	fragment: {
		header: /* glsl */ `
			in vec3 vDark;
		`,
		end: /* glsl */ `
			vec3 darkA = vDark * vColor.a;
			finalColor = vec4(darkA * outColor.a + (vColor.rgb - darkA) * outColor.rgb, outColor.a * vColor.a);
		`,
	},
};

const darkBit = {
	name: 'llm2d-dark-bit',
	vertex: {
		header: /* wgsl */ `
			@in aDark: vec4<f32>;
			@out vDark: vec3<f32>;
		`,
		main: /* wgsl */ `
			vDark = aDark.rgb;
		`,
	},
	fragment: {
		header: /* wgsl */ `
			@in vDark: vec3<f32>;
		`,
		end: /* wgsl */ `
			let darkA = vDark * vColor.a;
			finalColor = vec4<f32>(darkA * outColor.a + (vColor.rgb - darkA) * outColor.rgb, outColor.a * vColor.a);
		`,
	},
};

let tintShader: Shader | null = null;

function makeTintShader(maxTextures: number): Shader {
	return new Shader({
		glProgram: compileHighShaderGlProgram({ name: 'llm2d-tint', bits: [colorBitGl, darkBitGl, generateTextureBatchBitGl(maxTextures), roundPixelsBitGl] }),
		gpuProgram: compileHighShaderGpuProgram({ name: 'llm2d-tint', bits: [colorBit, darkBit, generateTextureBatchBit(maxTextures), roundPixelsBit] }),
		resources: { batchSamplers: getBatchSamplersUniformGroup(maxTextures) },
	});
}

export class TintBatcher extends Batcher {
	static extension = { type: [ExtensionType.Batcher], name: TINT_BATCHER } as const;
	name = TINT_BATCHER;
	protected vertexSize = VERTEX_WORDS;
	geometry = new TintGeometry();
	shader = (tintShader ??= makeTintShader(this.maxTextures));

	packAttributes(element: BatchableMeshElement, f32: Float32Array, u32: Uint32Array, index: number, textureId: number): void {
		const e = element as unknown as PartElement;
		const textureIdAndRound = (textureId << 16) | (e.roundPixels & 0xffff);
		const wt = e.transform;
		const a = wt.a;
		const b = wt.b;
		const c = wt.c;
		const d = wt.d;
		const tx = wt.tx;
		const ty = wt.ty;
		const positions = e.positions;
		const uvs = e.uvs;
		const light = e.color;
		const dark = e.dark;
		for (let i = e.attributeOffset, end = i + e.attributeSize; i < end; i++) {
			const x = positions[i * 2];
			const y = positions[i * 2 + 1];
			f32[index++] = a * x + c * y + tx;
			f32[index++] = d * y + b * x + ty;
			f32[index++] = uvs[i * 2];
			f32[index++] = uvs[i * 2 + 1];
			u32[index++] = light;
			u32[index++] = dark;
			u32[index++] = textureIdAndRound;
		}
	}

	packQuadAttributes(_element: BatchableQuadElement): void {
		throw new Error('llm2d-tint: parts are never quads');
	}
}

extensions.add(SkeletonPipe, TintBatcher);
