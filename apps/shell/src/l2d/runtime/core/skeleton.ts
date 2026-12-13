// A posable instance of SkeletonData: bones, slots, draw order, constraints and the world transform.

import { Bounds, DEG, len2 } from './math';
import {
	type Attachment,
	MeshAttachment,
	RegionAttachment,
	VertexAttachment,
} from './attachments';
import type { BoneData, ConstraintData, Inherit, SkeletonData, SlotData } from './data';
import { Skin } from './data';
import {
	IkConstraint,
	PathConstraint,
	PhysicsConstraint,
	TransformConstraint,
	type Constraint,
} from './constraints';

/** Local matrix handed to Bone.setAppliedAxes. */
const AXES = new Float64Array(4);

/** How physics constraints advance during a world-transform update. */
export type PhysicsMode = 'none' | 'reset' | 'update' | 'pose';

export class Bone {
	readonly children: Bone[] = [];
	/** Local pose, set from setup and animations. */
	x = 0;
	y = 0;
	rotation = 0;
	scaleX = 1;
	scaleY = 1;
	shearX = 0;
	shearY = 0;
	inherit: Inherit = 'normal';
	/**
	 * Applied pose: the local pose after constraints. Copied from the local pose at the start of every
	 * world-transform update, then changed by constraints, so constraint results never feed back into
	 * what animations set.
	 */
	ax = 0;
	ay = 0;
	arotation = 0;
	ascaleX = 1;
	ascaleY = 1;
	ashearX = 0;
	ashearY = 0;
	/** World transform: columns (a, c) and (b, d) are the bone's x and y axes; (worldX, worldY) its origin. */
	a = 1;
	b = 0;
	c = 0;
	d = 1;
	worldX = 0;
	worldY = 0;
	/** The axes' angles (radians) at the last world update, and their cosines and sines. */
	private lastRx = 0.5;
	private cosRx = Math.cos(0.5);
	private sinRx = Math.sin(0.5);
	private lastRy = 0.5;
	private cosRy = Math.cos(0.5);
	private sinRy = Math.sin(0.5);
	/** Active in the current skin. */
	active = true;
	/** Bookkeeping for building the update order. */
	sorted = false;

	constructor(
		readonly data: BoneData,
		readonly skeleton: Skeleton,
		readonly parent: Bone | null,
	) {
		this.setToSetupPose();
	}

	get index(): number {
		return this.data.index;
	}

	setToSetupPose(): void {
		const d = this.data;
		this.x = d.x;
		this.y = d.y;
		this.rotation = d.rotation;
		this.scaleX = d.scaleX;
		this.scaleY = d.scaleY;
		this.shearX = d.shearX;
		this.shearY = d.shearY;
		this.inherit = d.inherit;
	}

	/** Start a world-transform update: the applied pose becomes the local pose. */
	resetApplied(): void {
		this.ax = this.x;
		this.ay = this.y;
		this.arotation = this.rotation;
		this.ascaleX = this.scaleX;
		this.ascaleY = this.scaleY;
		this.ashearX = this.shearX;
		this.ashearY = this.shearY;
	}

	/** Compute the world transform from the applied pose and the parent's world transform. */
	updateWorldTransform(): void {
		const rx = (this.arotation + this.ashearX) * DEG;
		const ry = (this.arotation + 90 + this.ashearY) * DEG;
		// Most bones keep their angles from frame to frame: their sines and cosines are kept too.
		if (rx !== this.lastRx) {
			this.lastRx = rx;
			this.cosRx = Math.cos(rx);
			this.sinRx = Math.sin(rx);
		}
		if (ry !== this.lastRy) {
			this.lastRy = ry;
			this.cosRy = Math.cos(ry);
			this.sinRy = Math.sin(ry);
		}
		const la = this.cosRx * this.ascaleX;
		const lb = this.cosRy * this.ascaleY;
		const lc = this.sinRx * this.ascaleX;
		const ld = this.sinRy * this.ascaleY;
		const sk = this.skeleton;
		const p = this.parent;
		if (!p) {
			// Root: the skeleton's own position and scale (scale -1 mirrors).
			this.a = la * sk.scaleX;
			this.b = lb * sk.scaleX;
			this.c = lc * sk.scaleY;
			this.d = ld * sk.scaleY;
			this.worldX = this.ax * sk.scaleX + sk.x;
			this.worldY = this.ay * sk.scaleY + sk.y;
			return;
		}
		this.worldX = p.a * this.ax + p.b * this.ay + p.worldX;
		this.worldY = p.c * this.ax + p.d * this.ay + p.worldY;
		switch (this.inherit) {
			case 'normal': {
				this.a = p.a * la + p.b * lc;
				this.b = p.a * lb + p.b * ld;
				this.c = p.c * la + p.d * lc;
				this.d = p.c * lb + p.d * ld;
				return;
			}
			case 'onlyTranslation': {
				// Orientation and size relative to the skeleton, not the parent.
				this.a = la * sk.scaleX;
				this.b = lb * sk.scaleX;
				this.c = lc * sk.scaleY;
				this.d = ld * sk.scaleY;
				return;
			}
			case 'noRotationOrReflection': {
				// Keep the parent's scale and shear but undo its rotation (and any mirroring).
				const angle = Math.atan2(p.c, p.a);
				const cos = Math.cos(-angle);
				const sin = Math.sin(-angle);
				let pa = cos * p.a - sin * p.c;
				let pb = cos * p.b - sin * p.d;
				let pc = sin * p.a + cos * p.c;
				let pd = sin * p.b + cos * p.d;
				if (pa * pd - pb * pc < 0) {
					pb = -pb;
					pd = -pd;
				}
				this.a = pa * la + pb * lc;
				this.b = pa * lb + pb * ld;
				this.c = pc * la + pd * lc;
				this.d = pc * lb + pd * ld;
				return;
			}
			case 'noScale':
			case 'noScaleOrReflection': {
				// Follow the parent's rotation, not its size: rebuild the parent's frame as a pure rotation.
				const angle = Math.atan2(p.c, p.a);
				const cos = Math.cos(angle);
				const sin = Math.sin(angle);
				// The skeleton's scale still applies (it is how the whole thing is sized and mirrored).
				const za = cos * sk.scaleX;
				const zc = sin * sk.scaleY;
				let zb = -sin * sk.scaleX;
				let zd = cos * sk.scaleY;
				const parentDet = p.a * p.d - p.b * p.c;
				const skelDet = sk.scaleX * sk.scaleY;
				if (this.inherit === 'noScale' && (parentDet < 0) !== (skelDet < 0)) {
					zb = -zb;
					zd = -zd;
				}
				// Normalise so only the skeleton scale's magnitude remains.
				this.a = za * la + zb * lc;
				this.b = za * lb + zb * ld;
				this.c = zc * la + zd * lc;
				this.d = zc * lb + zd * ld;
				return;
			}
		}
	}

	/** World rotation of the bone's x axis, degrees. */
	get worldRotationX(): number {
		return Math.atan2(this.c, this.a) / DEG;
	}

	get worldScaleX(): number {
		return len2(this.a, this.c);
	}

	get worldScaleY(): number {
		return len2(this.b, this.d);
	}

	/** Rotate the world transform by `deg` degrees (both axes). */
	rotateWorld(deg: number): void {
		const r = deg * DEG;
		const cos = Math.cos(r);
		const sin = Math.sin(r);
		const { a, b, c, d } = this;
		this.a = cos * a - sin * c;
		this.b = cos * b - sin * d;
		this.c = sin * a + cos * c;
		this.d = sin * b + cos * d;
	}

	/** Convert a world point into this bone's local space. */
	worldToLocal(wx: number, wy: number, out: { x: number; y: number }): void {
		const det = this.a * this.d - this.b * this.c;
		const x = wx - this.worldX;
		const y = wy - this.worldY;
		out.x = (x * this.d - y * this.b) / det;
		out.y = (y * this.a - x * this.c) / det;
	}

	/** Convert a point in this bone's local space into world space. */
	localToWorld(lx: number, ly: number, out: { x: number; y: number }): void {
		out.x = lx * this.a + ly * this.b + this.worldX;
		out.y = lx * this.c + ly * this.d + this.worldY;
	}

	/**
	 * Set the applied pose from the current world transform (after a constraint changed it), so later
	 * calculations that read it see what is shown.
	 */
	updateLocalFromWorld(): void {
		const p = this.parent;
		if (!p) {
			const sk = this.skeleton;
			this.ax = (this.worldX - sk.x) / sk.scaleX;
			this.ay = (this.worldY - sk.y) / sk.scaleY;
			AXES[0] = this.a / sk.scaleX;
			AXES[1] = this.b / sk.scaleX;
			AXES[2] = this.c / sk.scaleY;
			AXES[3] = this.d / sk.scaleY;
			this.setAppliedAxes();
			return;
		}
		const det = p.a * p.d - p.b * p.c;
		const dx = this.worldX - p.worldX;
		const dy = this.worldY - p.worldY;
		this.ax = (dx * p.d - dy * p.b) / det;
		this.ay = (dy * p.a - dx * p.c) / det;
		if (this.inherit !== 'normal') {
			// Approximation for the rarely constrained non-normal modes: keep orientation relative to the skeleton.
			AXES[0] = this.a;
			AXES[1] = this.b;
			AXES[2] = this.c;
			AXES[3] = this.d;
			this.setAppliedAxes();
			return;
		}
		// Local matrix = inverse(parent) * world.
		const ia = p.d / det;
		const ib = -p.b / det;
		const ic = -p.c / det;
		const id = p.a / det;
		AXES[0] = ia * this.a + ib * this.c;
		AXES[1] = ia * this.b + ib * this.d;
		AXES[2] = ic * this.a + id * this.c;
		AXES[3] = ic * this.b + id * this.d;
		this.setAppliedAxes();
	}

	/**
	 * Decompose the local matrix in AXES (la, lb, lc, ld: columns (la, lc) and (lb, ld)) into rotation,
	 * scale and shear Y. Taken through AXES: computed floats passed to a call are boxed unless inlined.
	 */
	private setAppliedAxes(): void {
		const la = AXES[0];
		const lb = AXES[1];
		const lc = AXES[2];
		const ld = AXES[3];
		this.ashearX = 0;
		const sx = Math.sqrt(la * la + lc * lc);
		const det = la * ld - lb * lc;
		let sy = Math.sqrt(lb * lb + ld * ld);
		if (det < 0) sy = -sy;
		if (sx > 1e-5) {
			const rx = Math.atan2(lc, la);
			const ry = sy !== 0 ? Math.atan2(ld / sy, lb / sy) : rx + Math.PI / 2;
			this.ascaleX = sx;
			this.ascaleY = sy;
			this.arotation = rx / DEG;
			let shear = (ry - rx) / DEG - 90;
			shear %= 360;
			if (shear > 180) shear -= 360;
			else if (shear <= -180) shear += 360;
			this.ashearY = shear;
		} else {
			this.ascaleX = 0;
			this.ascaleY = Math.abs(sy);
			this.ashearY = 0;
			this.arotation = Math.atan2(ld, lb) / DEG - 90;
		}
	}
}

export class Slot {
	/** Light colour RGBA. */
	readonly color = new Float32Array(4);
	/** A tint the game sets per view (a team's kit colour), RGB multiplied into the colour as drawn. No timeline
	 * and no setup pose touches it, so it holds across every clip and the clips' colour keys. */
	readonly tint = new Float32Array([1, 1, 1]);
	/** Dark colour RGB for two-colour tint (black when the slot has none). */
	readonly darkColor: Float32Array | null;
	attachment: Attachment | null = null;
	/** Deform offsets (x, y per vertex or influence) for the current vertex attachment. */
	deform = new Float32Array(0);
	deformCount = 0;
	/** Current sequence frame, -1 for the attachment's setup frame. */
	sequenceIndex = -1;
	/** How far the texture has scrolled, in tiles (the `uv` timeline; 0 in the setup pose). */
	uvU = 0;
	uvV = 0;
	/** The emitter's clock on this slot, seconds (the `clock` timeline); NaN: the skeleton's time. */
	clock = Number.NaN;
	visible = true;

	constructor(
		readonly data: SlotData,
		readonly bone: Bone,
		readonly skeleton: Skeleton,
	) {
		this.darkColor = data.dark ? new Float32Array(3) : null;
		this.setToSetupPose();
	}

	get index(): number {
		return this.data.index;
	}

	setToSetupPose(): void {
		this.color.set(this.data.color);
		if (this.darkColor && this.data.dark) this.darkColor.set(this.data.dark);
		this.visible = this.data.visible;
		this.uvU = 0;
		this.uvV = 0;
		this.clock = Number.NaN;
		const sk = this.skeleton;
		if (this.setupSkin !== sk.skin || this.setupChanges !== Skin.changes) {
			this.setupSkin = sk.skin;
			this.setupChanges = Skin.changes;
			this.setup = this.data.attachment ? sk.getAttachment(this.data.index, this.data.attachment) : null;
		}
		this.setAttachment(this.setup);
	}

	private setupSkin: Skin | null | undefined = undefined;
	private setupChanges = -1;
	private setup: Attachment | null = null;

	/**
	 * The attachment named `name` for this slot in the skeleton's skin (or the default skin). The last
	 * answer is kept: every frame asks again for the setup attachment and for the keyed ones.
	 */
	find(name: string): Attachment | null {
		const sk = this.skeleton;
		if (name === this.foundName && sk.skin === this.foundSkin && this.foundChanges === Skin.changes) return this.found;
		this.foundName = name;
		this.foundSkin = sk.skin;
		this.foundChanges = Skin.changes;
		this.found = sk.getAttachment(this.data.index, name);
		return this.found;
	}

	private foundName: string | null = null;
	private foundSkin: Skin | null | undefined = undefined;
	private foundChanges = -1;
	private found: Attachment | null = null;

	setAttachment(att: Attachment | null): void {
		if (this.attachment === att) return;
		// A new attachment keeps deform only when it shares the same deform keys.
		if (
			!(att instanceof VertexAttachment) ||
			!(this.attachment instanceof VertexAttachment) ||
			att.timelineAttachment !== this.attachment.timelineAttachment
		) {
			this.deformCount = 0;
		}
		this.attachment = att;
		this.sequenceIndex = -1;
	}

	/** Make room for n deform floats and return the array. */
	ensureDeform(n: number): Float32Array {
		if (this.deform.length < n) this.deform = new Float32Array(Math.max(n, this.deform.length * 2));
		this.deformCount = n;
		return this.deform;
	}
}

type Updatable = Bone | Constraint;

export class Skeleton {
	readonly bones: Bone[] = [];
	readonly slots: Slot[] = [];
	/** Slots in the order they are drawn, back to front. */
	drawOrder: Slot[] = [];
	readonly constraints: Constraint[] = [];
	skin: Skin | null = null;
	/** Tint for the whole skeleton. */
	readonly color = new Float32Array([1, 1, 1, 1]);
	x = 0;
	y = 0;
	scaleX = 1;
	scaleY = 1;
	/** Seconds advanced by update(); used by physics. */
	time = 0;
	private updateCache: Updatable[] = [];

	constructor(readonly data: SkeletonData) {
		for (const bd of data.bones) {
			const parent = bd.parent >= 0 ? this.bones[bd.parent] : null;
			const bone = new Bone(bd, this, parent);
			parent?.children.push(bone);
			this.bones.push(bone);
		}
		for (const sd of data.slots) {
			const slot = new Slot(sd, this.bones[sd.bone], this);
			this.slots.push(slot);
		}
		for (const cd of data.constraints) this.constraints.push(createConstraint(cd, this));
		this.drawOrder = this.slots.slice();
		this.updateCacheOrder();
		this.setToSetupPose();
	}

	/** Advance time (physics uses it). */
	update(delta: number): void {
		this.time += delta;
	}

	getAttachment(slot: number, name: string): Attachment | null {
		return this.skin?.get(slot, name) ?? this.data.defaultSkin?.get(slot, name) ?? null;
	}

	setSkin(skin: Skin | string | null): void {
		const s = typeof skin === 'string' ? this.data.findSkin(skin) ?? null : skin;
		if (s === this.skin) return;
		if (s && this.skin === null) {
			// Show the new skin's attachments on slots whose setup attachment it provides.
			for (const slot of this.slots) {
				const name = slot.data.attachment;
				if (name) {
					const att = s.get(slot.index, name);
					if (att) slot.setAttachment(att);
				}
			}
		}
		this.skin = s;
		this.updateCacheOrder();
	}

	setToSetupPose(): void {
		this.setBonesToSetupPose();
		this.setSlotsToSetupPose();
	}

	setBonesToSetupPose(): void {
		for (const b of this.bones) b.setToSetupPose();
		for (const c of this.constraints) c.setToSetupPose();
	}

	setSlotsToSetupPose(): void {
		const order = this.drawOrder;
		const slots = this.slots;
		for (let i = 0; i < slots.length; i++) {
			order[i] = slots[i];
			slots[i].setToSetupPose();
		}
	}

	/**
	 * Build the order in which bones and constraints are updated: every bone after its parent; each
	 * constraint after the bones it reads; bones a constraint changes, and everything below them,
	 * recomputed after it.
	 */
	updateCacheOrder(): void {
		const cache: Updatable[] = [];
		const skinBones = new Set<number>();
		const skinConstraints = new Set<ConstraintData>();
		if (this.skin) {
			for (const b of this.skin.bones) {
				for (let bd: BoneData | undefined = this.data.bones[b]; bd; bd = this.data.bones[bd.parent]) skinBones.add(bd.index);
			}
			for (const c of this.skin.constraints) skinConstraints.add(c);
		}
		for (const bone of this.bones) {
			let active = !bone.data.skinRequired || skinBones.has(bone.index);
			if (bone.parent && !bone.parent.active) active = false;
			bone.active = active;
			bone.sorted = !active;
		}
		const sortBone = (bone: Bone | null) => {
			if (!bone || bone.sorted) return;
			sortBone(bone.parent);
			bone.sorted = true;
			cache.push(bone);
		};
		const resetChildren = (bone: Bone) => {
			for (const child of bone.children) {
				if (!child.active) continue;
				child.sorted = false;
				resetChildren(child);
			}
		};
		const ordered = this.constraints.slice().sort((a, b) => a.data.order - b.data.order);
		for (const c of ordered) {
			c.active = c.isActive() && (!c.data.skinRequired || skinConstraints.has(c.data));
			if (!c.active) continue;
			for (const b of c.inputBones()) sortBone(b);
			const changed = c.changedBones();
			for (const b of changed) sortBone(b.parent);
			for (const b of changed) sortBone(b);
			cache.push(c);
			for (const b of changed) resetChildren(b);
			for (const b of changed) b.sorted = true;
		}
		for (const bone of this.bones) sortBone(bone);
		this.updateCache = cache;
	}

	/** Compute world transforms for every bone, applying constraints in order. */
	updateWorldTransform(physics: PhysicsMode = 'update'): void {
		const cache = this.updateCache;
		const bones = this.bones;
		for (let i = 0, n = bones.length; i < n; i++) bones[i].resetApplied();
		for (let i = 0, n = cache.length; i < n; i++) {
			const u = cache[i];
			if (u instanceof Bone) u.updateWorldTransform();
			else u.apply(physics);
		}
	}

	/**
	 * Bounds of every region and mesh shown in the current pose (y up), whatever its alpha, measured on
	 * the untrimmed image rectangles: the same convention authoring tools use for a skeleton's bounds.
	 */
	getBounds(out = new Bounds(), scratch: { v: Float32Array } = { v: new Float32Array(1024) }): Bounds {
		out.reset();
		for (const slot of this.drawOrder) {
			if (!slot.bone.active) continue;
			const att = slot.attachment;
			let count = 0;
			if (att instanceof RegionAttachment) {
				if (scratch.v.length < 8) scratch.v = new Float32Array(8);
				att.computeUntrimmedWorldVertices(slot, scratch.v);
				count = 4;
			} else if (att instanceof MeshAttachment) {
				const n = att.worldVerticesLength;
				if (scratch.v.length < n) scratch.v = new Float32Array(n * 2);
				att.computeWorldVertices(this, slot, 0, n, scratch.v, 0, 2);
				count = n >> 1;
			}
			if (count > 0) out.addPoints(scratch.v, count);
		}
		return out;
	}

	findBone(name: string): Bone | undefined {
		return this.bones.find((b) => b.data.name === name);
	}

	findSlot(name: string): Slot | undefined {
		return this.slots.find((s) => s.data.name === name);
	}

	findConstraint<T extends Constraint>(name: string): T | undefined {
		return this.constraints.find((c) => c.data.name === name) as T | undefined;
	}
}

function createConstraint(cd: ConstraintData, sk: Skeleton): Constraint {
	switch (cd.kind) {
		case 'ik':
			return new IkConstraint(cd, sk);
		case 'transform':
			return new TransformConstraint(cd, sk);
		case 'path':
			return new PathConstraint(cd, sk);
		case 'physics':
			return new PhysicsConstraint(cd, sk);
	}
}

/** The time an emitter on `slot` draws at: the slot's own clock when a clip keys one, else the skeleton's. */
export function emitterTime(sk: Skeleton, slot: Slot): number {
	return Number.isNaN(slot.clock) ? sk.time : slot.clock;
}
