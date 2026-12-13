// Constraints: rules that adjust bones' world transforms after their parents are posed.
//
// Each constraint reads some bones (inputs), changes others, and is placed in the skeleton's update
// order after its inputs. Bones it changes, and their children, are recomputed after it.

import { DEG } from './math';
import { PathAttachment } from './attachments';
import type { IkData, PathData, PhysicsData, TransformData, ConstraintData } from './data';
import type { Bone, PhysicsMode, Skeleton, Slot } from './skeleton';

export interface Constraint {
	readonly data: ConstraintData;
	active: boolean;
	isActive(): boolean;
	/** Bones whose world transforms this constraint reads. */
	inputBones(): Bone[];
	/** Bones whose world transforms this constraint writes. */
	changedBones(): Bone[];
	setToSetupPose(): void;
	apply(physics: PhysicsMode): void;
}

const PI = Math.PI;
const TAU = Math.PI * 2;

/**
 * Angle in radians for turn(). Constraints run for every skeleton every frame; the engine boxes a
 * computed float passed to a call it does not inline, so helpers take their numbers through here.
 */
const ANGLE = new Float64Array(1);

/** Rotate a bone's world axes by ANGLE[0] radians (Bone.rotateWorld, in radians). */
function turn(bone: Bone): void {
	const r = ANGLE[0];
	const cos = Math.cos(r);
	const sin = Math.sin(r);
	const a = bone.a;
	const b = bone.b;
	const c = bone.c;
	const d = bone.d;
	bone.a = cos * a - sin * c;
	bone.b = cos * b - sin * d;
	bone.c = sin * a + cos * c;
	bone.d = sin * b + cos * d;
}

// ---------------------------------------------------------------------------------------------
// IK: aim one bone, or bend a two-bone chain, so the chain's end reaches a target bone.

export class IkConstraint implements Constraint {
	active = true;
	readonly bones: Bone[];
	readonly target: Bone;
	mix = 1;
	softness = 0;
	bendDirection = 1;
	compress = false;
	stretch = false;

	constructor(
		readonly data: IkData,
		readonly skeleton: Skeleton,
	) {
		this.bones = data.bones.map((i) => skeleton.bones[i]);
		this.target = skeleton.bones[data.target];
		this.setToSetupPose();
	}

	isActive(): boolean {
		return this.target.active && this.bones.every((b) => b.active);
	}

	inputBones(): Bone[] {
		return [this.target];
	}

	changedBones(): Bone[] {
		return this.bones;
	}

	setToSetupPose(): void {
		const d = this.data;
		this.mix = d.mix;
		this.softness = d.softness;
		this.bendDirection = d.bendDirection;
		this.compress = d.compress;
		this.stretch = d.stretch;
	}

	apply(): void {
		if (this.mix === 0) return;
		if (this.bones.length === 1) this.aimOne(this.bones[0]);
		else this.bendTwo(this.bones[0], this.bones[1]);
	}

	private aimOne(bone: Bone): void {
		const tx = this.target.worldX;
		const ty = this.target.worldY;
		bone.updateWorldTransform();
		let r = (Math.atan2(ty - bone.worldY, tx - bone.worldX) - Math.atan2(bone.c, bone.a)) % TAU;
		if (r > PI) r -= TAU;
		else if (r <= -PI) r += TAU;
		ANGLE[0] = r * this.mix;
		turn(bone);
		const len = bone.data.length * Math.sqrt(bone.a * bone.a + bone.c * bone.c);
		if (len > 1e-4 && (this.compress || this.stretch)) {
			const dx = tx - bone.worldX;
			const dy = ty - bone.worldY;
			const s = Math.sqrt(dx * dx + dy * dy) / len;
			if ((this.compress && s < 1) || (this.stretch && s > 1)) {
				const k = (s - 1) * this.mix + 1;
				bone.a *= k;
				bone.c *= k;
				if (this.data.uniform) {
					bone.b *= k;
					bone.d *= k;
				}
			}
		}
		bone.updateLocalFromWorld();
	}

	private bendTwo(parent: Bone, child: Bone): void {
		const tx = this.target.worldX;
		const ty = this.target.worldY;
		parent.updateWorldTransform();
		child.updateWorldTransform();
		const px = parent.worldX;
		const py = parent.worldY;
		let cx = child.worldX - px;
		let cy = child.worldY - py;
		const l1 = Math.sqrt(cx * cx + cy * cy);
		const l2 = child.data.length * Math.sqrt(child.a * child.a + child.c * child.c);
		if (l1 < 1e-4) {
			this.aimOne(child);
			return;
		}
		let d = Math.sqrt((tx - px) * (tx - px) + (ty - py) * (ty - py));
		const reach = l1 + l2;
		// Softness eases the last stretch of reach so the joint never snaps straight.
		const soft = this.softness;
		if (soft > 0 && d > reach - soft) {
			const over = d - (reach - soft);
			d = reach - soft * (1 - Math.exp(-over / soft)) - 1e-4;
		}
		if (this.stretch && d > reach && reach > 0) {
			const k = (d / reach - 1) * this.mix + 1;
			parent.a *= k;
			parent.c *= k;
			child.updateWorldTransform();
		}
		cx = child.worldX - px;
		cy = child.worldY - py;
		const L1 = Math.sqrt(cx * cx + cy * cy);
		const L2 = child.data.length * Math.sqrt(child.a * child.a + child.c * child.c);
		const dc = Math.min(Math.max(d, Math.abs(L1 - L2) + 1e-6), L1 + L2 - 1e-6);
		const cosA = (L1 * L1 + dc * dc - L2 * L2) / (2 * L1 * dc);
		const A = Math.acos(Math.min(1, Math.max(-1, cosA)));
		const want1 = Math.atan2(ty - py, tx - px) + this.bendDirection * A;
		let r = (want1 - Math.atan2(cy, cx)) % TAU;
		if (r > PI) r -= TAU;
		else if (r <= -PI) r += TAU;
		ANGLE[0] = r * this.mix;
		turn(parent);
		parent.updateLocalFromWorld();
		child.updateWorldTransform();
		r = (Math.atan2(ty - child.worldY, tx - child.worldX) - Math.atan2(child.c, child.a)) % TAU;
		if (r > PI) r -= TAU;
		else if (r <= -PI) r += TAU;
		ANGLE[0] = r * this.mix;
		turn(child);
		child.updateLocalFromWorld();
	}
}

// ---------------------------------------------------------------------------------------------
// Transform: move bones' rotation, position, scale and shear toward a target bone's.

export class TransformConstraint implements Constraint {
	active = true;
	readonly bones: Bone[];
	readonly target: Bone;
	mixRotate = 1;
	mixX = 1;
	mixY = 1;
	mixScaleX = 1;
	mixScaleY = 1;
	mixShearY = 1;

	constructor(
		readonly data: TransformData,
		readonly skeleton: Skeleton,
	) {
		this.bones = data.bones.map((i) => skeleton.bones[i]);
		this.target = skeleton.bones[data.target];
		this.setToSetupPose();
	}

	isActive(): boolean {
		return this.target.active && this.bones.some((b) => b.active);
	}

	inputBones(): Bone[] {
		return [this.target];
	}

	changedBones(): Bone[] {
		return this.bones;
	}

	setToSetupPose(): void {
		const d = this.data;
		this.mixRotate = d.mixRotate;
		this.mixX = d.mixX;
		this.mixY = d.mixY;
		this.mixScaleX = d.mixScaleX;
		this.mixScaleY = d.mixScaleY;
		this.mixShearY = d.mixShearY;
	}

	apply(): void {
		if (
			this.mixRotate === 0 &&
			this.mixX === 0 &&
			this.mixY === 0 &&
			this.mixScaleX === 0 &&
			this.mixScaleY === 0 &&
			this.mixShearY === 0
		)
			return;
		if (this.data.local) {
			if (this.data.relative) this.applyLocal(true);
			else this.applyLocal(false);
		} else if (this.data.relative) this.applyWorldRelative();
		else this.applyWorldAbsolute();
	}

	private applyWorldAbsolute(): void {
		const d = this.data;
		const t = this.target;
		const flip = t.a * t.d - t.b * t.c > 0 ? 1 : -1;
		const offRot = d.offsetRotation * DEG * flip;
		const offShear = d.offsetShearY * DEG * flip;
		const tRot = Math.atan2(t.c, t.a);
		const tx = d.offsetX * t.a + d.offsetY * t.b + t.worldX;
		const ty = d.offsetX * t.c + d.offsetY * t.d + t.worldY;
		const tsx = Math.sqrt(t.a * t.a + t.c * t.c);
		const tsy = Math.sqrt(t.b * t.b + t.d * t.d);
		const bones = this.bones;
		for (let i = 0; i < bones.length; i++) {
			const bone = bones[i];
			if (!bone.active) continue;
			if (this.mixRotate !== 0) {
				let r = (tRot - Math.atan2(bone.c, bone.a) + offRot) % TAU;
				if (r > PI) r -= TAU;
				else if (r <= -PI) r += TAU;
				ANGLE[0] = r * this.mixRotate;
				turn(bone);
			}
			if (this.mixX !== 0) bone.worldX += (tx - bone.worldX) * this.mixX;
			if (this.mixY !== 0) bone.worldY += (ty - bone.worldY) * this.mixY;
			if (this.mixScaleX !== 0) {
				const s = Math.sqrt(bone.a * bone.a + bone.c * bone.c);
				if (s !== 0) {
					const k = (s + (tsx - s + d.offsetScaleX) * this.mixScaleX) / s;
					bone.a *= k;
					bone.c *= k;
				}
			}
			if (this.mixScaleY !== 0) {
				const s = Math.sqrt(bone.b * bone.b + bone.d * bone.d);
				if (s !== 0) {
					const k = (s + (tsy - s + d.offsetScaleY) * this.mixScaleY) / s;
					bone.b *= k;
					bone.d *= k;
				}
			}
			if (this.mixShearY !== 0) {
				// Angle between the y and x axes, moved toward the target's.
				const by = Math.atan2(bone.d, bone.b);
				const tShear = Math.atan2(t.d, t.b) - tRot;
				const bShear = by - Math.atan2(bone.c, bone.a);
				let w = (tShear - bShear + offShear) % TAU;
				if (w > PI) w -= TAU;
				else if (w <= -PI) w += TAU;
				const r = by + w * this.mixShearY;
				const s = Math.sqrt(bone.b * bone.b + bone.d * bone.d);
				bone.b = Math.cos(r) * s;
				bone.d = Math.sin(r) * s;
			}
			bone.updateLocalFromWorld();
		}
	}

	private applyWorldRelative(): void {
		const d = this.data;
		const t = this.target;
		const flip = t.a * t.d - t.b * t.c > 0 ? 1 : -1;
		const tRot = Math.atan2(t.c, t.a);
		const tx = d.offsetX * t.a + d.offsetY * t.b + t.worldX;
		const ty = d.offsetX * t.c + d.offsetY * t.d + t.worldY;
		const bones = this.bones;
		for (let i = 0; i < bones.length; i++) {
			const bone = bones[i];
			if (!bone.active) continue;
			if (this.mixRotate !== 0) {
				ANGLE[0] = (tRot + d.offsetRotation * DEG * flip) * this.mixRotate;
				turn(bone);
			}
			bone.worldX += tx * this.mixX;
			bone.worldY += ty * this.mixY;
			if (this.mixScaleX !== 0) {
				const k = (Math.sqrt(t.a * t.a + t.c * t.c) - 1 + d.offsetScaleX) * this.mixScaleX + 1;
				bone.a *= k;
				bone.c *= k;
			}
			if (this.mixScaleY !== 0) {
				const k = (Math.sqrt(t.b * t.b + t.d * t.d) - 1 + d.offsetScaleY) * this.mixScaleY + 1;
				bone.b *= k;
				bone.d *= k;
			}
			if (this.mixShearY !== 0) {
				const by = Math.atan2(bone.d, bone.b);
				const shear = Math.atan2(t.d, t.b) - tRot - Math.PI / 2 + d.offsetShearY * DEG * flip;
				const r = by + shear * this.mixShearY;
				const s = Math.sqrt(bone.b * bone.b + bone.d * bone.d);
				bone.b = Math.cos(r) * s;
				bone.d = Math.sin(r) * s;
			}
			bone.updateLocalFromWorld();
		}
	}

	private applyLocal(relative: boolean): void {
		const d = this.data;
		const t = this.target;
		const bones = this.bones;
		for (let i = 0; i < bones.length; i++) {
			const bone = bones[i];
			if (!bone.active) continue;
			if (relative) {
				bone.arotation += (t.arotation + d.offsetRotation) * this.mixRotate;
				bone.ax += (t.ax + d.offsetX) * this.mixX;
				bone.ay += (t.ay + d.offsetY) * this.mixY;
				bone.ascaleX *= (t.ascaleX - 1 + d.offsetScaleX) * this.mixScaleX + 1;
				bone.ascaleY *= (t.ascaleY - 1 + d.offsetScaleY) * this.mixScaleY + 1;
				bone.ashearY += (t.ashearY + d.offsetShearY) * this.mixShearY;
			} else {
				bone.arotation += (t.arotation + d.offsetRotation - bone.arotation) * this.mixRotate;
				bone.ax += (t.ax + d.offsetX - bone.ax) * this.mixX;
				bone.ay += (t.ay + d.offsetY - bone.ay) * this.mixY;
				bone.ascaleX += (t.ascaleX + d.offsetScaleX - bone.ascaleX) * this.mixScaleX;
				bone.ascaleY += (t.ascaleY + d.offsetScaleY - bone.ascaleY) * this.mixScaleY;
				bone.ashearY += (t.ashearY + d.offsetShearY - bone.ashearY) * this.mixShearY;
			}
			bone.updateWorldTransform();
		}
	}
}

// ---------------------------------------------------------------------------------------------
// Path: place bones along a bezier spline (a path attachment on a slot) and turn them along it.

const SAMPLES_PER_CURVE = 24;

export class PathConstraint implements Constraint {
	active = true;
	readonly bones: Bone[];
	readonly target: Slot;
	position = 0;
	spacing = 0;
	mixRotate = 1;
	mixX = 1;
	mixY = 1;
	private world = new Float32Array(0);
	/** The path's world points (and path) the arc table was built from. */
	private last = new Float32Array(0);
	private lastPath: PathAttachment | null = null;
	/** Sampled arc-length table: for each sample, the cumulative length. */
	private arc = new Float32Array(0);
	private pts = new Float32Array(0);

	constructor(
		readonly data: PathData,
		readonly skeleton: Skeleton,
	) {
		this.bones = data.bones.map((i) => skeleton.bones[i]);
		this.target = skeleton.slots[data.target];
		this.setToSetupPose();
	}

	isActive(): boolean {
		return this.target.bone.active && this.bones.some((b) => b.active);
	}

	inputBones(): Bone[] {
		// The path's own bone, and every bone a weighted path follows.
		const out: Bone[] = [this.target.bone];
		const skin = this.skeleton.skin ?? this.skeleton.data.defaultSkin;
		const seen = new Set<number>();
		const add = (att: unknown) => {
			if (!(att instanceof PathAttachment) || !att.bones) return;
			const b = att.bones;
			for (let i = 0; i < b.length; ) {
				const n = b[i++];
				for (let k = 0; k < n; k++, i++) {
					if (!seen.has(b[i])) {
						seen.add(b[i]);
						out.push(this.skeleton.bones[b[i]]);
					}
				}
			}
		};
		const slot = this.target.index;
		if (skin) for (const att of skin.attachments[slot]?.values() ?? []) add(att);
		const def = this.skeleton.data.defaultSkin;
		if (def && def !== skin) for (const att of def.attachments[slot]?.values() ?? []) add(att);
		return out;
	}

	changedBones(): Bone[] {
		return this.bones;
	}

	setToSetupPose(): void {
		const d = this.data;
		this.position = d.position;
		this.spacing = d.spacing;
		this.mixRotate = d.mixRotate;
		this.mixX = d.mixX;
		this.mixY = d.mixY;
	}

	apply(): void {
		const att = this.target.attachment;
		if (!(att instanceof PathAttachment)) return;
		if (this.mixRotate === 0 && this.mixX === 0 && this.mixY === 0) return;
		const n = att.worldVerticesLength;
		if (this.world.length < n) {
			this.world = new Float32Array(n);
			this.last = new Float32Array(n);
			this.lastPath = null;
		}
		att.computeWorldVertices(this.skeleton, this.target, 0, n, this.world, 0, 2);
		// The arc-length table depends only on the path's world points: keep it while they hold still.
		let same = this.lastPath === att;
		const w = this.world;
		const last = this.last;
		for (let i = 0; same && i < n; i++) same = w[i] === last[i];
		if (!same) {
			for (let i = 0; i < n; i++) last[i] = w[i];
			this.lastPath = att;
			this.buildArcTable(w, n >> 1, att.closed);
		}
		const total = this.total;
		if (total <= 0) return;
		const d = this.data;
		const bones = this.bones;
		const closed = att.closed;
		// Distances along the path go to pointAt and come back from space through fields (see ANGLE).
		this.at = d.positionMode === 'percent' ? this.position * total : this.position;
		const offRot = d.offsetRotation;
		for (let i = 0; i < bones.length; i++) {
			const bone = bones[i];
			this.pointAt(closed, tmpPoint);
			if (bone.active) {
				bone.worldX += (tmpPoint.x - bone.worldX) * this.mixX;
				bone.worldY += (tmpPoint.y - bone.worldY) * this.mixY;
				if (this.mixRotate !== 0) {
					let angle = tmpPoint.angle;
					if (d.rotateMode !== 'tangent' && i < bones.length - 1) {
						// Chain: point at where the next bone will sit.
						this.space(bone);
						const here = this.at;
						this.at = here + this.gap;
						this.pointAt(closed, tmpNext);
						this.at = here;
						angle = Math.atan2(tmpNext.y - tmpPoint.y, tmpNext.x - tmpPoint.x);
						if (d.rotateMode === 'chainScale' && bone.data.length > 0) {
							const dx = tmpNext.x - tmpPoint.x;
							const dy = tmpNext.y - tmpPoint.y;
							const want = Math.sqrt(dx * dx + dy * dy);
							const have = bone.data.length * Math.sqrt(bone.a * bone.a + bone.c * bone.c);
							if (have > 0) {
								const k = (want / have - 1) * this.mixRotate + 1;
								bone.a *= k;
								bone.c *= k;
							}
						}
					}
					let r = (angle + offRot * DEG - Math.atan2(bone.c, bone.a)) % TAU;
					if (r > PI) r -= TAU;
					else if (r <= -PI) r += TAU;
					ANGLE[0] = r * this.mixRotate;
					turn(bone);
				}
				bone.updateLocalFromWorld();
			}
			this.space(bone);
			this.at += this.gap;
		}
	}

	/** Length of the last arc table. */
	private total = 0.5;
	/** Distance along the path that pointAt reads. */
	private at = 0.5;
	/** Distance from a bone to the next, written by space(). */
	private gap = 0.5;

	/** Distance from `bone` to the next bone along the path, into `gap`. */
	private space(bone: Bone): void {
		const d = this.data;
		const total = this.total;
		switch (d.spacingMode) {
			case 'fixed':
				this.gap = this.spacing;
				return;
			case 'percent':
				this.gap = this.spacing * total;
				return;
			case 'proportional': {
				let sum = 0;
				const bones = this.bones;
				for (let i = 0; i < bones.length; i++) sum += bones[i].data.length;
				this.gap = sum > 0 ? (bone.data.length / sum) * total * this.spacing : 0;
				return;
			}
			case 'length':
			default:
				this.gap = bone.data.length * Math.sqrt(bone.a * bone.a + bone.c * bone.c) + this.spacing;
		}
	}

	/**
	 * Path vertices come in triples per point: in-handle, point, out-handle. Curve i runs from point i
	 * (with its out-handle) to point i+1 (with its in-handle); a closed path also joins the last to the first.
	 */
	private buildArcTable(v: Float32Array, vertexCount: number, closed: boolean): void {
		this.total = 0;
		const points = Math.floor(vertexCount / 3);
		const curves = closed ? points : points - 1;
		if (curves <= 0) return;
		const samples = curves * SAMPLES_PER_CURVE + 1;
		if (this.arc.length < samples) {
			this.arc = new Float32Array(samples);
			this.pts = new Float32Array(samples * 2);
		}
		let len = 0;
		let k = 0;
		let lx = 0;
		let ly = 0;
		for (let c = 0; c < curves; c++) {
			const i0 = c * 3 + 1;
			const i1 = ((c + 1) % points) * 3 + 1;
			const x0 = v[i0 * 2];
			const y0 = v[i0 * 2 + 1];
			const x1 = v[(i0 + 1) * 2];
			const y1 = v[(i0 + 1) * 2 + 1];
			const x2 = v[(i1 - 1) * 2];
			const y2 = v[(i1 - 1) * 2 + 1];
			const x3 = v[i1 * 2];
			const y3 = v[i1 * 2 + 1];
			for (let s = c === 0 ? 0 : 1; s <= SAMPLES_PER_CURVE; s++) {
				const u = s / SAMPLES_PER_CURVE;
				const m = 1 - u;
				const x = m * m * m * x0 + 3 * m * m * u * x1 + 3 * m * u * u * x2 + u * u * u * x3;
				const y = m * m * m * y0 + 3 * m * m * u * y1 + 3 * m * u * u * y2 + u * u * u * y3;
				if (k > 0) len += Math.sqrt((x - lx) * (x - lx) + (y - ly) * (y - ly));
				this.arc[k] = len;
				this.pts[k * 2] = x;
				this.pts[k * 2 + 1] = y;
				lx = x;
				ly = y;
				k++;
			}
		}
		this.sampleCount = k;
		this.total = len;
	}

	private sampleCount = 0;

	/** The point, and the tangent's angle, `at` along the path. */
	private pointAt(closed: boolean, out: { x: number; y: number; angle: number }): void {
		const n = this.sampleCount;
		const arc = this.arc;
		const pts = this.pts;
		const total = this.total;
		let s = this.at;
		if (closed) {
			s %= total;
			if (s < 0) s += total;
		} else if (s < 0 || s > total) {
			// Beyond an open path's ends: continue straight along the end tangent.
			const atStart = s < 0;
			const i = atStart ? 0 : n - 2;
			const dx = pts[(i + 1) * 2] - pts[i * 2];
			const dy = pts[(i + 1) * 2 + 1] - pts[i * 2 + 1];
			const l = Math.sqrt(dx * dx + dy * dy) || 1;
			const base = atStart ? 0 : n - 1;
			const extra = atStart ? s : s - total;
			out.x = pts[base * 2] + (dx / l) * extra;
			out.y = pts[base * 2 + 1] + (dy / l) * extra;
			out.angle = Math.atan2(dy, dx);
			return;
		}
		// Binary search the arc table.
		let lo = 0;
		let hi = n - 1;
		while (hi - lo > 1) {
			const mid = (lo + hi) >> 1;
			if (arc[mid] <= s) lo = mid;
			else hi = mid;
		}
		const seg = arc[hi] - arc[lo];
		const f = seg > 0 ? (s - arc[lo]) / seg : 0;
		const ax = pts[lo * 2];
		const ay = pts[lo * 2 + 1];
		const bx = pts[hi * 2];
		const by = pts[hi * 2 + 1];
		out.x = ax + (bx - ax) * f;
		out.y = ay + (by - ay) * f;
		out.angle = Math.atan2(by - ay, bx - ax);
	}
}

const tmpPoint = { x: 0, y: 0, angle: 0 };
const tmpNext = { x: 0, y: 0, angle: 0 };

// ---------------------------------------------------------------------------------------------
// Physics: a damped spring that lets a bone lag behind its pose and settle (hair, cloth, antennae).

export class PhysicsConstraint implements Constraint {
	active = true;
	readonly bone: Bone;
	inertia = 1;
	strength = 100;
	damping = 1;
	mass = 1;
	wind = 0;
	gravity = 0;
	mix = 1;
	/** Simulation state: offset of the bone's origin and tip from their posed positions, and velocities. */
	private ox = 0;
	private oy = 0;
	private vx = 0;
	private vy = 0;
	private tx = 0;
	private ty = 0;
	private tvx = 0;
	private tvy = 0;
	private lastX = 0;
	private lastY = 0;
	private lastTipX = 0;
	private lastTipY = 0;
	private lastTime = 0;
	private reset = true;

	constructor(
		readonly data: PhysicsData,
		readonly skeleton: Skeleton,
	) {
		this.bone = skeleton.bones[data.bone];
		this.setToSetupPose();
	}

	isActive(): boolean {
		return this.bone.active;
	}

	inputBones(): Bone[] {
		return [];
	}

	changedBones(): Bone[] {
		return [this.bone];
	}

	setToSetupPose(): void {
		const d = this.data;
		this.inertia = d.inertia;
		this.strength = d.strength;
		this.damping = d.damping;
		this.mass = d.mass;
		this.wind = d.wind;
		this.gravity = d.gravity;
		this.mix = d.mix;
	}

	resetState(): void {
		this.reset = true;
	}

	/** True when the springs have stopped moving (velocities under `epsilon` units a second: 0.01 moves a 6000th of a unit a frame). */
	atRest(epsilon = 0.01): boolean {
		if (this.mix === 0) return true;
		return Math.abs(this.vx) < epsilon && Math.abs(this.vy) < epsilon && Math.abs(this.tvx) < epsilon && Math.abs(this.tvy) < epsilon;
	}

	apply(physics: PhysicsMode): void {
		const mix = this.mix;
		if (mix === 0 || physics === 'none') return;
		const bone = this.bone;
		bone.updateWorldTransform();
		const d = this.data;
		const len = bone.data.length;
		const tipX = bone.worldX + bone.a * len;
		const tipY = bone.worldY + bone.c * len;
		if (physics === 'reset' || this.reset) {
			this.ox = this.oy = this.vx = this.vy = 0;
			this.tx = this.ty = this.tvx = this.tvy = 0;
			this.lastX = bone.worldX;
			this.lastY = bone.worldY;
			this.lastTipX = tipX;
			this.lastTipY = tipY;
			this.lastTime = this.skeleton.time;
			this.reset = false;
			if (physics === 'reset') return;
		}
		if (physics === 'update') {
			// Inertia: the simulated mass stays behind when the pose moves.
			this.ox -= (bone.worldX - this.lastX) * this.inertia;
			this.oy -= (bone.worldY - this.lastY) * this.inertia;
			this.tx -= (tipX - this.lastTipX) * this.inertia;
			this.ty -= (tipY - this.lastTipY) * this.inertia;
			this.lastX = bone.worldX;
			this.lastY = bone.worldY;
			this.lastTipX = tipX;
			this.lastTipY = tipY;
			let elapsed = this.skeleton.time - this.lastTime;
			const step = d.step > 0 ? d.step : 1 / 60;
			let steps = 0;
			while (elapsed >= step && steps < 16) {
				this.stepSpring();
				elapsed -= step;
				this.lastTime += step;
				steps++;
			}
			if (steps === 16) this.lastTime = this.skeleton.time;
		}
		const limit = d.limit > 0 ? d.limit : Infinity;
		const lo = Math.sqrt(this.ox * this.ox + this.oy * this.oy);
		const k = lo > limit ? limit / lo : 1;
		if (d.x !== 0) bone.worldX += this.ox * k * mix * d.x;
		if (d.y !== 0) bone.worldY += this.oy * k * mix * d.y;
		if (len > 0 && (d.rotate !== 0 || d.scaleX !== 0)) {
			const lt = Math.sqrt(this.tx * this.tx + this.ty * this.ty);
			const kt = lt > limit ? limit / lt : 1;
			const ax = bone.a * len + this.tx * kt;
			const ay = bone.c * len + this.ty * kt;
			if (d.rotate !== 0) {
				let r = (Math.atan2(ay, ax) - Math.atan2(bone.c, bone.a)) % TAU;
				if (r > PI) r -= TAU;
				else if (r <= -PI) r += TAU;
				ANGLE[0] = r * mix * d.rotate;
				turn(bone);
			}
			if (d.scaleX !== 0) {
				const want = Math.sqrt(ax * ax + ay * ay) / (Math.sqrt(bone.a * bone.a + bone.c * bone.c) * len);
				const s = (want - 1) * mix * d.scaleX + 1;
				bone.a *= s;
				bone.c *= s;
			}
		}
		bone.updateLocalFromWorld();
	}

	/** One fixed step of the springs (the step is read here, not passed: see ANGLE). */
	private stepSpring(): void {
		const dt = this.data.step > 0 ? this.data.step : 1 / 60;
		const m = this.mass > 0 ? this.mass : 1;
		const st = this.strength;
		const dm = this.damping;
		const fx = this.wind;
		const fy = -this.gravity;
		// Semi-implicit Euler: stable for the stiffness and step sizes used in animation.
		this.vx += ((-st * this.ox - dm * this.vx) / m + fx) * dt;
		this.vy += ((-st * this.oy - dm * this.vy) / m + fy) * dt;
		this.ox += this.vx * dt;
		this.oy += this.vy * dt;
		this.tvx += ((-st * this.tx - dm * this.tvx) / m + fx) * dt;
		this.tvy += ((-st * this.ty - dm * this.tvy) / m + fy) * dt;
		this.tx += this.tvx * dt;
		this.ty += this.tvy * dt;
	}
}
