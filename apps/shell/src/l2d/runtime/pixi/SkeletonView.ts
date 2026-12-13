// PixiJS 8 view of an LLM2D skeleton: owns a Skeleton and an AnimationState, poses them every tick,
// and draws the result through Pixi's own batcher (pipe.ts): every drawn attachment is one batchable
// element, so skeletons that share atlas pages share draw calls.
//
// The render pipe is registered when this module loads; create the Pixi renderer after importing it.

import { Container, Matrix, Ticker } from 'pixi.js';
import { SkeletonBatcher } from '../core/batcher';
import { Skin, type SkeletonData } from '../core/data';
import { Skeleton, type PhysicsMode } from '../core/skeleton';
import { PhysicsConstraint } from '../core/constraints';
import { EmitterAttachment, FlowAttachment } from '../core/attachments';
import { AnimationState, AnimationStateData } from '../core/state';
import { PagePager } from '../core/residency';
import { SkeletonRun } from './pipe';

export interface SkeletonViewOptions {
	/** Advance with Pixi's shared ticker (default true). */
	autoUpdate?: boolean;
	ticker?: Ticker;
	stateData?: AnimationStateData;
	physics?: PhysicsMode;
	/** Skip posing and redrawing while nothing can change (default true). See SkeletonView.skipIdle. */
	skipIdle?: boolean;
	/** Render the pose to a texture while it is idle (default false). See SkeletonView.cacheIdle. */
	cacheIdle?: boolean;
}

export class SkeletonView extends Container {
	readonly skeleton: Skeleton;
	readonly state: AnimationState;
	/** Keeps paged atlas pages loaded around the moments they show (null: the atlas has none). */
	readonly pager: PagePager | null;
	private pagesReady = 0;
	physics: PhysicsMode = 'update';
	/** Skip updates while not visible. */
	pauseWhenHidden = true;
	/**
	 * Skip posing and redrawing while nothing can change: every track holds a finished clip (or a
	 * looping one of no length) and the physics springs are at rest. Time still advances. A new skin,
	 * a change to a skin's attachments or to the skeleton's colour is noticed; code that changes the
	 * skeleton in other ways between updates (a bone, a constraint's mix) calls invalidate().
	 */
	skipIdle = true;
	/**
	 * While idle, draw the pose from a texture rendered once (Pixi's cacheAsTexture): one sprite in
	 * place of the skeleton's parts. Worth it for many still skeletons, such as symbols at rest.
	 */
	cacheIdle = false;
	/**
	 * Skip posing and redrawing while the skeleton's last drawn bounds lie outside this rectangle (in
	 * global coordinates, e.g. the screen). Time still advances; events of the skipped frames are
	 * delivered when it is posed again.
	 */
	updateArea: { x: number; y: number; width: number; height: number } | null = null;
	/** True while the last update was skipped because the skeleton was idle or culled. */
	skipped = false;
	/** The settled pose has been drawn: further idle updates can be skipped. */
	private idleDrawn = false;
	private cachedIdle = false;
	private stateVersion = -1;
	/** The skin, skeleton colour and Skin.changes when last posed (see update). */
	private seenSkin: Skin | null | undefined = undefined;
	private readonly seen = new Float64Array(5);
	private readonly batcher = new SkeletonBatcher();
	/** What Pixi draws: the parts between slot objects (one run when there are none). */
	private readonly runs: SkeletonRun[] = [];
	/** Holds the runs; flipped vertically because skeletons are authored y-up. */
	private readonly flip = new Container();
	private readonly boneLayer = new Container();
	private ticker: Ticker | null = null;
	/** Objects drawn in a slot's place in the draw order, keyed by slot index. */
	private readonly slotObjects = new Map<number, { outer: Container; inner: Container; hideWithoutAttachment: boolean }>();
	/** Objects that follow a bone, drawn above the skeleton. */
	private readonly boneObjects: { bone: number; outer: Container; inner: Container }[] = [];
	/** Child order of `flip` last frame, to rebuild it only when it changes. */
	private order: Container[] = [];
	private readonly nextOrder: Container[] = [];
	private readonly tmpMatrix = new Matrix();
	/** Mirrors drawing this view's pose; told after every redraw. */
	private readonly mirrors: SkeletonMirror[] = [];

	constructor(
		readonly data: SkeletonData,
		options: SkeletonViewOptions = {},
	) {
		super({ label: data.name || 'llm2d' });
		this.skeleton = new Skeleton(data);
		// Parts carry their colours to Pixi; per-vertex colours are not needed.
		this.batcher.vertexColors = false;
		this.state = new AnimationState(data, options.stateData);
		// Paged atlas pages (residency.ts): loaded around the moments the playing clips show them.
		this.pager = PagePager.needed(data) ? new PagePager(data) : null;
		this.physics = options.physics ?? 'update';
		this.skipIdle = options.skipIdle ?? true;
		this.cacheIdle = options.cacheIdle ?? false;
		this.flip.scale.y = -1;
		this.boneLayer.scale.y = -1;
		this.addChild(this.flip, this.boneLayer);
		this.skeleton.updateWorldTransform('reset');
		this.redraw();
		if (options.autoUpdate ?? true) {
			this.ticker = options.ticker ?? Ticker.shared;
			this.ticker.add(this.onTick, this);
		}
	}

	private onTick(t: Ticker): void {
		if (this.pauseWhenHidden && !this.visible) return;
		this.update(t.deltaMS / 1000);
	}

	/** Advance time, pose and redraw (unless idle or outside updateArea: see skipIdle). */
	update(delta: number): void {
		if (this.destroyed) return;
		this.state.update(delta);
		if (this.state.version !== this.stateVersion) {
			this.stateVersion = this.state.version;
			this.idleDrawn = false;
		}
		if (this.pager) {
			// Load ahead, free behind, even when the draw is skipped; a page that became ready redraws.
			this.pager.update(this.state, delta);
			let ready = 0;
			for (const p of this.pager.pages) if (p.ready) ready++;
			if (ready !== this.pagesReady) {
				this.pagesReady = ready;
				this.idleDrawn = false;
			}
		}
		// Changes made to the skeleton itself that an idle pose would miss: its skin (or any skin's
		// attachments) and its colour.
		const sk = this.skeleton;
		const c = sk.color;
		const seen = this.seen;
		if (sk.skin !== this.seenSkin || Skin.changes !== seen[4] || c[0] !== seen[0] || c[1] !== seen[1] || c[2] !== seen[2] || c[3] !== seen[3]) {
			this.seenSkin = sk.skin;
			seen[0] = c[0];
			seen[1] = c[1];
			seen[2] = c[2];
			seen[3] = c[3];
			seen[4] = Skin.changes;
			this.idleDrawn = false;
		}
		const idle = this.skipIdle && this.isIdle();
		if ((idle && this.idleDrawn) || this.outsideUpdateArea()) {
			this.skeleton.update(delta);
			this.skipped = true;
			if (idle && this.cacheIdle && !this.cachedIdle) this.setCached(true);
			return;
		}
		if (this.cachedIdle) this.setCached(false);
		this.skipped = false;
		this.state.apply(this.skeleton);
		this.skeleton.update(delta);
		this.skeleton.updateWorldTransform(this.physics);
		this.redraw();
		// Settled by this apply (a clip just reached its end): the drawn pose is the idle one.
		this.idleDrawn = this.skipIdle && this.isIdle();
	}

	/**
	 * Tint these slots (a team's kit colour, 0xRRGGBB; 0xffffff is none). It multiplies into each slot's colour as
	 * drawn and holds across clips: no animation or setup pose touches it (Slot.tint).
	 */
	setSlotTint(names: readonly string[], rgb: number): void {
		const c = [((rgb >> 16) & 255) / 255, ((rgb >> 8) & 255) / 255, (rgb & 255) / 255];
		for (const n of names) {
			const slot = this.skeleton.slots.find((s) => s.data.name === n);
			if (slot) slot.tint.set(c);
		}
		this.invalidate();
	}

	/** Pose and redraw at the next update even if idle (after changing the skeleton directly). */
	invalidate(): void {
		this.idleDrawn = false;
	}

	/** Nothing can change: the animation state is settled and every physics spring is at rest. */
	isIdle(): boolean {
		if (!this.state.settled) return false;
		const slots = this.skeleton.slots;
		// Particles and breathing flows move on the skeleton's clock with no animation playing.
		for (let i = 0; i < slots.length; i++) {
			const a = slots[i].attachment;
			if (slots[i].visible && (a instanceof EmitterAttachment || (a instanceof FlowAttachment && a.breathes))) return false;
		}
		if (this.physics === 'update') {
			const cs = this.skeleton.constraints;
			for (let i = 0; i < cs.length; i++) {
				const c = cs[i];
				if (c instanceof PhysicsConstraint && c.active && !c.atRest()) return false;
			}
		}
		return true;
	}

	private outsideUpdateArea(): boolean {
		const area = this.updateArea;
		if (!area) return false;
		const b = this.getBounds();
		if (b.width <= 0 || b.height <= 0) return false;
		return b.maxX < area.x || b.minX > area.x + area.width || b.maxY < area.y || b.minY > area.y + area.height;
	}

	private setCached(on: boolean): void {
		this.cachedIdle = on;
		this.cacheAsTexture(on);
	}

	/** Rebuild what is drawn from the skeleton's current pose. */
	redraw(): void {
		if (this.destroyed) return;
		const b = this.batcher;
		b.build(this.skeleton);
		// Children in draw order: runs of parts, with slot objects where their slots are drawn.
		// (Written by index: emptying the list with length = 0 would drop its storage every frame.)
		const next = this.nextOrder;
		let count = 0;
		let start = 0;
		for (let m = 0; m <= b.markerCount; m++) {
			const end = m < b.markerCount ? b.markers[m].afterPart : b.partCount;
			let run = this.runs[m];
			if (!run) run = this.runs[m] = new SkeletonRun(b);
			run.show(start, end);
			next[count++] = run;
			start = end;
			if (m < b.markerCount) {
				const slot = b.markers[m].slot;
				const so = this.slotObjects.get(slot);
				if (so) {
					this.placeSlotObject(slot, so);
					next[count++] = so.outer;
				}
			}
		}
		let same = count === this.order.length;
		for (let i = 0; same && i < count; i++) same = next[i] === this.order[i];
		if (!same) {
			this.flip.removeChildren();
			for (let i = 0; i < count; i++) this.flip.addChild(next[i]);
			this.order = next.slice(0, count);
		}
		const bones = this.boneObjects;
		for (let i = 0; i < bones.length; i++) this.placeOnBone(this.skeleton.bones[bones[i].bone], bones[i].outer);
		const mirrors = this.mirrors;
		for (let i = 0; i < mirrors.length; i++) mirrors[i].sync();
	}

	/**
	 * A mirror of this view: draws this view's pose, posed and built once here, with the mirror's own
	 * transform, tint and alpha. For cells showing the same symbol in step (a line of wins starts
	 * together): one view poses, the others mirror it.
	 */
	mirror(): SkeletonMirror {
		return new SkeletonMirror(this);
	}

	/** @internal Used by SkeletonMirror. */
	link(m: SkeletonMirror, on: boolean): SkeletonBatcher {
		const i = this.mirrors.indexOf(m);
		if (on && i < 0) this.mirrors.push(m);
		if (!on && i >= 0) this.mirrors.splice(i, 1);
		return this.batcher;
	}

	private placeSlotObject(slotIndex: number, so: { outer: Container; hideWithoutAttachment: boolean }): void {
		const slot = this.skeleton.slots[slotIndex];
		this.placeOnBone(slot.bone, so.outer);
		so.outer.visible = slot.visible && slot.bone.active && (!so.hideWithoutAttachment || slot.attachment !== null);
		so.outer.alpha = slot.color[3] * this.skeleton.color[3];
	}

	/** Give a y-up container the bone's world transform. */
	private placeOnBone(bone: { a: number; b: number; c: number; d: number; worldX: number; worldY: number }, c: Container): void {
		c.setFromMatrix(this.tmpMatrix.set(bone.a, bone.c, bone.b, bone.d, bone.worldX, bone.worldY));
	}

	/**
	 * Draw a Pixi object in a slot's place in the draw order, moving with the slot's bone (and taking the
	 * slot's alpha). Returns the container to add children to (y down, like any Pixi content).
	 */
	addSlotObject(slotName: string, child?: Container, options: { hideWithoutAttachment?: boolean } = {}): Container {
		const slot = this.skeleton.findSlot(slotName);
		if (!slot) throw new Error(`llm2d: no slot ${slotName}`);
		let so = this.slotObjects.get(slot.index);
		if (!so) {
			const outer = new Container({ label: `slot:${slotName}` });
			const inner = new Container();
			inner.scale.y = -1;
			outer.addChild(inner);
			so = { outer, inner, hideWithoutAttachment: options.hideWithoutAttachment ?? false };
			this.slotObjects.set(slot.index, so);
			this.batcher.breakSlots.add(slot.index);
		}
		if (child) so.inner.addChild(child);
		this.redraw();
		return so.inner;
	}

	removeSlotObject(slotName: string): void {
		if (this.destroyed) return;
		const slot = this.skeleton.findSlot(slotName);
		if (!slot) return;
		const so = this.slotObjects.get(slot.index);
		if (!so) return;
		this.slotObjects.delete(slot.index);
		this.batcher.breakSlots.delete(slot.index);
		so.outer.destroy({ children: false });
		this.redraw();
	}

	/** A container that follows a bone, drawn above the skeleton (y down inside). */
	followBone(boneName: string, child?: Container): Container {
		const bone = this.skeleton.findBone(boneName);
		if (!bone) throw new Error(`llm2d: no bone ${boneName}`);
		const outer = new Container({ label: `bone:${boneName}` });
		const inner = new Container();
		inner.scale.y = -1;
		outer.addChild(inner);
		// Bone followers live in a y-up layer above the meshes.
		this.boneLayer.addChild(outer);
		this.boneObjects.push({ bone: bone.index, outer, inner });
		if (child) inner.addChild(child);
		this.placeOnBone(bone, outer);
		return inner;
	}

	unfollowBone(container: Container): void {
		if (this.destroyed) return;
		const i = this.boneObjects.findIndex((b) => b.inner === container);
		if (i < 0) return;
		this.boneObjects[i].outer.destroy({ children: false });
		this.boneObjects.splice(i, 1);
	}

	/** Bounds of what was drawn in the last frame, in this view's local space (y down). */
	drawnBounds(out = { minX: Infinity, minY: Infinity, maxX: -Infinity, maxY: -Infinity }) {
		out.minX = out.minY = Infinity;
		out.maxX = out.maxY = -Infinity;
		const b = this.batcher;
		for (let i = 0; i < b.partCount; i++) {
			const part = b.parts[i];
			const p = b.batches[part.batch].positions;
			for (let k = part.vertexStart * 2, n = (part.vertexStart + part.vertexCount) * 2; k < n; k += 2) {
				const x = p[k];
				const y = -p[k + 1];
				if (x < out.minX) out.minX = x;
				if (x > out.maxX) out.maxX = x;
				if (y < out.minY) out.minY = y;
				if (y > out.maxY) out.maxY = y;
			}
		}
		return out;
	}

	/**
	 * Runs of one atlas page and blend mode in the last frame: the most draw calls this skeleton needs
	 * alone. Pixi's batcher may merge them further, and with other skeletons.
	 */
	get drawCalls(): number {
		return this.batcher.batchCount;
	}

	/** Attachments drawn in the last frame (the elements handed to Pixi's batcher). */
	get partCount(): number {
		return this.batcher.partCount;
	}

	get triangleCount(): number {
		return this.batcher.triangles;
	}

	/** Leave the ticker, detach mirrors, destroy. Safe to call again (a parent's cleanup may). */
	override destroy(options?: Parameters<Container['destroy']>[0]): void {
		if (this.destroyed) return;
		this.ticker?.remove(this.onTick, this);
		this.ticker = null;
		this.pager?.dispose();
		for (const m of this.mirrors.slice()) m.detach();
		super.destroy(options);
	}
}

/**
 * Draws a SkeletonView's current pose without posing or building anything itself (see
 * SkeletonView.mirror). Its own position, scale, rotation, tint and alpha apply; the source's slot
 * objects and bone followers are not drawn. Pixi still packs the mirrored parts into its batches, so a
 * mirror costs that and nothing else.
 */
export class SkeletonMirror extends Container {
	private readonly flip = new Container();
	private run: SkeletonRun | null;
	private batcher: SkeletonBatcher | null;

	constructor(public source: SkeletonView | null) {
		super({ label: `${source?.data.name || 'llm2d'} (mirror)` });
		this.flip.scale.y = -1;
		this.addChild(this.flip);
		this.batcher = source ? source.link(this, true) : null;
		this.run = this.batcher ? new SkeletonRun(this.batcher) : null;
		if (this.run) this.flip.addChild(this.run);
		this.sync();
	}

	/** Show the source's last build (called by the source after it redraws). */
	sync(): void {
		if (this.run && this.batcher) this.run.show(0, this.batcher.partCount);
	}

	/** Stop mirroring; draws nothing afterwards. */
	detach(): void {
		this.source?.link(this, false);
		this.source = null;
		this.batcher = null;
		if (this.run) {
			this.run.destroy();
			this.run = null;
		}
	}

	/** Bounds of what was drawn in the last frame, in this mirror's local space (y down). */
	drawnBounds(out = { minX: Infinity, minY: Infinity, maxX: -Infinity, maxY: -Infinity }) {
		if (this.source) return this.source.drawnBounds(out);
		out.minX = out.minY = Infinity;
		out.maxX = out.maxY = -Infinity;
		return out;
	}

	override destroy(options?: Parameters<Container['destroy']>[0]): void {
		if (this.destroyed) return;
		this.detach();
		super.destroy(options);
	}
}
