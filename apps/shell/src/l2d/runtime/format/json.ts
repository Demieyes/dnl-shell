// The .l2d format, JSON form: the readable encoding the tool and its author work in.
// Specified in docs/FORMAT.md. Defaults are omitted on write and restored on read; references use
// names. The binary form (.l2db, binary.ts) encodes this same object tree.

import {
	SkeletonData,
	Skin,
	type BlendMode,
	type BoneData,
	type ConstraintData,
	type EventData,
	type Inherit,
	type SlotData,
} from '../core/data';
import {
	type Attachment,
	BoundingBoxAttachment,
	ClippingAttachment,
	EmitterAttachment,
	FlowAttachment,
	MeshAttachment,
	PathAttachment,
	PointAttachment,
	RegionAttachment,
	Sequence,
	type VertexAttachment,
} from '../core/attachments';
import {
	Animation,
	AttachmentTimeline,
	BEZIER,
	ColorTimeline,
	type ColorKind,
	CurveTimeline,
	DeformTimeline,
	DrawOrderTimeline,
	EventTimeline,
	IkTimeline,
	InheritTimeline,
	PathConstraintTimeline,
	type PathProperty,
	PhysicsResetTimeline,
	PhysicsTimeline,
	type PhysicsProperty,
	RotateTimeline,
	ScaleTimeline,
	SequenceTimeline,
	type SequenceMode,
	ShearTimeline,
	STEPPED,
	type Timeline,
	TransformConstraintTimeline,
	TranslateTimeline,
	UvTimeline,
	ClockTimeline,
	type Axis,
} from '../core/animation';
import { KeyTable, LazyValue } from './binary';

export const FORMAT = 'llm2d';
/** The newest version this runtime reads (docs/FORMAT.md: version 2 adds texture flow and emitters). */
export const VERSION = 2;

/** The lowest version that holds a written document: 2 when it uses a version 2 feature. */
function versionOf(doc: L2dJson): number {
	const v2Attachment = (doc.skins as L2dJson[] | undefined)?.some((sk) => Object.values((sk.attachments ?? {}) as Record<string, Record<string, L2dJson>>).some((slot) => Object.values(slot).some((a) => a.type === 'flow' || a.type === 'emitter')));
	const v2Timeline = (doc.animations as L2dJson[] | undefined)?.some((a) => (a.timelines as L2dJson[]).some((t) => t.type === 'uv' || t.type === 'clock'));
	return v2Attachment || v2Timeline ? 2 : 1;
}

/* eslint-disable @typescript-eslint/no-explicit-any */
export type L2dJson = Record<string, any>;

const r6 = (v: number) => (Number.isInteger(v) ? v : Math.round(v * 1e6) / 1e6);
const arr = (a: ArrayLike<number>) => Array.from(a, r6);

/** Put `key: value` on o unless value equals the default. */
function opt(o: L2dJson, key: string, value: unknown, def: unknown): void {
	if (value === def || value === undefined) return;
	if (Array.isArray(value) && Array.isArray(def) && value.length === def.length && value.every((v, i) => v === (def as unknown[])[i])) return;
	o[key] = typeof value === 'number' ? r6(value) : value;
}

const colorArr = (c: ArrayLike<number>) => arr(c);
const isWhite = (c: ArrayLike<number>) => Array.from(c).every((v) => v === 1);

// ---------------------------------------------------------------------------------------------
// Write

export function toL2dJson(data: SkeletonData): L2dJson {
	const boneName = (i: number) => data.bones[i].name;
	const slotName = (i: number) => data.slots[i].name;
	const out: L2dJson = { format: FORMAT, version: 1 };
	const sk: L2dJson = {};
	opt(sk, 'name', data.name, '');
	opt(sk, 'source', data.version, '');
	sk.x = r6(data.x);
	sk.y = r6(data.y);
	sk.width = r6(data.width);
	sk.height = r6(data.height);
	opt(sk, 'fps', data.fps, 30);
	out.skeleton = sk;

	out.bones = data.bones.map((b) => {
		const o: L2dJson = { name: b.name };
		if (b.parent >= 0) o.parent = boneName(b.parent);
		opt(o, 'length', b.length, 0);
		opt(o, 'x', b.x, 0);
		opt(o, 'y', b.y, 0);
		opt(o, 'rotation', b.rotation, 0);
		opt(o, 'scaleX', b.scaleX, 1);
		opt(o, 'scaleY', b.scaleY, 1);
		opt(o, 'shearX', b.shearX, 0);
		opt(o, 'shearY', b.shearY, 0);
		opt(o, 'inherit', b.inherit, 'normal');
		opt(o, 'skin', b.skinRequired, false);
		return o;
	});

	out.slots = data.slots.map((s) => {
		const o: L2dJson = { name: s.name, bone: boneName(s.bone) };
		if (!isWhite(s.color)) o.color = colorArr(s.color);
		if (s.dark) o.dark = colorArr(s.dark);
		opt(o, 'attachment', s.attachment, null);
		opt(o, 'blend', s.blend, 'normal');
		opt(o, 'visible', s.visible, true);
		return o;
	});

	if (data.constraints.length) {
		out.constraints = data.constraints.map((c) => {
			const o: L2dJson = { kind: c.kind, name: c.name };
			opt(o, 'order', c.order, 0);
			opt(o, 'skin', c.skinRequired, false);
			switch (c.kind) {
				case 'ik':
					o.bones = c.bones.map(boneName);
					o.target = boneName(c.target);
					opt(o, 'mix', c.mix, 1);
					opt(o, 'softness', c.softness, 0);
					opt(o, 'bendDirection', c.bendDirection, 1);
					opt(o, 'compress', c.compress, false);
					opt(o, 'stretch', c.stretch, false);
					opt(o, 'uniform', c.uniform, false);
					break;
				case 'transform':
					o.bones = c.bones.map(boneName);
					o.target = boneName(c.target);
					opt(o, 'local', c.local, false);
					opt(o, 'relative', c.relative, false);
					for (const k of ['offsetRotation', 'offsetX', 'offsetY', 'offsetScaleX', 'offsetScaleY', 'offsetShearY'] as const) opt(o, k, c[k], 0);
					for (const k of ['mixRotate', 'mixX', 'mixY', 'mixScaleX', 'mixScaleY', 'mixShearY'] as const) opt(o, k, c[k], 1);
					break;
				case 'path':
					o.bones = c.bones.map(boneName);
					o.target = slotName(c.target);
					opt(o, 'positionMode', c.positionMode, 'percent');
					opt(o, 'spacingMode', c.spacingMode, 'length');
					opt(o, 'rotateMode', c.rotateMode, 'tangent');
					opt(o, 'offsetRotation', c.offsetRotation, 0);
					opt(o, 'position', c.position, 0);
					opt(o, 'spacing', c.spacing, 0);
					for (const k of ['mixRotate', 'mixX', 'mixY'] as const) opt(o, k, c[k], 1);
					break;
				case 'physics':
					o.bone = boneName(c.bone);
					for (const k of ['x', 'y', 'rotate', 'scaleX', 'shearX', 'wind', 'gravity'] as const) opt(o, k, c[k], 0);
					opt(o, 'limit', c.limit, 5000);
					opt(o, 'step', c.step, 1 / 60);
					opt(o, 'inertia', c.inertia, 1);
					opt(o, 'strength', c.strength, 100);
					opt(o, 'damping', c.damping, 1);
					opt(o, 'mass', c.mass, 1);
					opt(o, 'mix', c.mix, 1);
					break;
			}
			return o;
		});
	}

	// Where each attachment lives, for linked meshes and attachment timelines.
	const where = new Map<Attachment, { skin: string; slot: string; name: string }>();
	for (const skin of data.skins) for (const [slot, name, att] of skin.entries()) where.set(att, { skin: skin.name, slot: slotName(slot), name });

	out.skins = data.skins.map((skin) => {
		const o: L2dJson = { name: skin.name };
		if (skin.bones.length) o.bones = skin.bones.map(boneName);
		if (skin.constraints.length) o.constraints = skin.constraints.map((c) => c.name);
		const atts: L2dJson = {};
		for (const [slot, name, att] of skin.entries()) {
			(atts[slotName(slot)] ??= {})[name] = writeAttachment(att, name, where, slotName);
		}
		o.attachments = atts;
		return o;
	});

	if (data.events.length) {
		out.events = data.events.map((e) => {
			const o: L2dJson = { name: e.name };
			opt(o, 'int', e.int, 0);
			opt(o, 'float', e.float, 0);
			opt(o, 'string', e.string, '');
			opt(o, 'audio', e.audio, null);
			opt(o, 'volume', e.volume, 1);
			opt(o, 'balance', e.balance, 0);
			return o;
		});
	}

	out.animations = data.animations.map((a) => ({
		name: a.name,
		duration: a.duration,
		...(a.next ? { next: [...a.next] } : {}),
		timelines: a.timelines.map((t) => writeTimeline(t, data, where)),
	}));
	out.version = versionOf(out);
	return out;
}

function writeSequence(s: Sequence | null): L2dJson | undefined {
	if (!s) return undefined;
	const o: L2dJson = { count: s.count };
	opt(o, 'start', s.start, 1);
	opt(o, 'digits', s.digits, 0);
	opt(o, 'setup', s.setupIndex, 0);
	return o;
}

function writeVertices(o: L2dJson, a: VertexAttachment): void {
	o.vertexCount = a.worldVerticesLength >> 1;
	if (a.bones) o.bones = Array.from(a.bones);
	o.vertices = arr(a.vertices);
}

function writeAttachment(
	att: Attachment,
	key: string,
	where: Map<Attachment, { skin: string; slot: string; name: string }>,
	slotName: (i: number) => string,
): L2dJson {
	const o: L2dJson = { type: att.kind };
	opt(o, 'name', att.name, key);
	if (att instanceof RegionAttachment) {
		opt(o, 'path', att.path, att.name);
		for (const k of ['x', 'y', 'rotation'] as const) opt(o, k, att[k], 0);
		opt(o, 'scaleX', att.scaleX, 1);
		opt(o, 'scaleY', att.scaleY, 1);
		o.width = r6(att.width);
		o.height = r6(att.height);
		if (!isWhite(att.color)) o.color = colorArr(att.color);
		opt(o, 'sequence', writeSequence(att.sequence), undefined);
	} else if (att instanceof FlowAttachment) {
		o.type = 'flow';
		opt(o, 'path', att.path, att.name);
		o.points = arr(att.points);
		const w = att.widths;
		o.width = w.length === 1 || Array.from(w).every((v) => v === w[0]) ? r6(w[0]) : arr(w);
		if (o.width === 10) delete o.width;
		opt(o, 'smooth', att.smooth, true);
		opt(o, 'samples', att.samples, 8);
		opt(o, 'closed', att.closed, false);
		opt(o, 'tile', att.tile, 0);
		opt(o, 'across', att.across, 1);
		if (att.breathes) {
			const b: L2dJson = {};
			opt(b, 'width', r6(att.breatheWidth), 0);
			opt(b, 'offset', r6(att.breatheOffset), 0);
			opt(b, 'period', r6(att.breathePeriod), 0);
			opt(b, 'cycle', r6(att.breatheCycle), 1.5);
			opt(b, 'wave', r6(att.breatheWave), 0);
			opt(b, 'seed', att.breatheSeed, 1);
			o.breathe = b;
		}
		if (!isWhite(att.color)) o.color = colorArr(att.color);
	} else if (att instanceof MeshAttachment) {
		opt(o, 'path', att.path, att.name);
		if (!isWhite(att.color)) o.color = colorArr(att.color);
		opt(o, 'width', att.width, 0);
		opt(o, 'height', att.height, 0);
		opt(o, 'sequence', writeSequence(att.sequence), undefined);
		if (att.parentMesh) {
			const p = where.get(att.parentMesh)!;
			const self = where.get(att);
			o.parent = { skin: p.skin, attachment: p.name };
			if (self && self.slot !== p.slot) o.parent.slot = p.slot;
			opt(o, 'inheritTimelines', att.timelineAttachment !== att, false);
		} else {
			writeVertices(o, att);
			o.uvs = arr(att.regionUVs);
			o.triangles = Array.from(att.triangles);
			opt(o, 'hull', att.hullLength >> 1, 0);
			if (att.edges) o.edges = Array.from(att.edges);
		}
	} else if (att instanceof EmitterAttachment) {
		opt(o, 'path', att.path, att.name);
		opt(o, 'sequence', writeSequence(att.sequence), undefined);
		opt(o, 'fps', att.fps, 0);
		opt(o, 'seed', att.seed, 1);
		opt(o, 'rate', att.rate, 10);
		if (att.bursts.length) o.bursts = Array.from({ length: att.bursts.length / 2 }, (_, i) => [r6(att.bursts[i * 2]), att.bursts[i * 2 + 1]]);
		opt(o, 'period', att.period, 0);
		opt(o, 'prewarm', att.prewarm, false);
		opt(o, 'life', [att.lifeMin, att.lifeMax].map(r6), [1, 1]);
		opt(o, 'x', att.x, 0);
		opt(o, 'y', att.y, 0);
		opt(o, 'area', [att.areaW, att.areaH].map(r6), [0, 0]);
		opt(o, 'speed', [att.speedMin, att.speedMax].map(r6), [0, 0]);
		opt(o, 'angle', att.angle, 90);
		opt(o, 'spread', att.spread, 0);
		opt(o, 'gravity', [att.gravityX, att.gravityY].map(r6), [0, 0]);
		opt(o, 'wind', [att.windX, att.windY].map(r6), [0, 0]);
		opt(o, 'sway', [att.swayAmp, att.swayFreq].map(r6), [0, 0]);
		if (att.width > 0 || att.height > 0) o.size = [r6(att.width), r6(att.height)];
		const curve = (c: Float32Array) => Array.from({ length: c.length / 2 }, (_, i) => [r6(c[i * 2]), r6(c[i * 2 + 1])]);
		if (!(att.scale.length === 2 && att.scale[1] === 1)) o.scale = curve(att.scale);
		opt(o, 'scaleRandom', [att.scaleRandomMin, att.scaleRandomMax].map(r6), [1, 1]);
		if (!(att.alpha.length === 2 && att.alpha[1] === 1)) o.alpha = curve(att.alpha);
		opt(o, 'rotation', [att.rotationMin, att.rotationMax].map(r6), [0, 0]);
		opt(o, 'spin', [att.spinMin, att.spinMax].map(r6), [0, 0]);
		if (!isWhite(att.color)) o.color = colorArr(att.color);
		opt(o, 'max', att.max, 64);
	} else if (att instanceof ClippingAttachment) {
		if (att.endSlot >= 0) o.end = slotName(att.endSlot);
		writeVertices(o, att);
	} else if (att instanceof PathAttachment) {
		opt(o, 'closed', att.closed, false);
		opt(o, 'constantSpeed', att.constantSpeed, true);
		o.lengths = arr(att.lengths);
		writeVertices(o, att);
	} else if (att instanceof PointAttachment) {
		for (const k of ['x', 'y', 'rotation'] as const) opt(o, k, att[k], 0);
	} else if (att instanceof BoundingBoxAttachment) {
		writeVertices(o, att);
	}
	return o;
}

/** A key's curve: omitted for linear, "s" for stepped, or bezier numbers (x1, y1, x2, y2 per channel; x normalised 0..1, y absolute). */
function curveOf(t: CurveTimeline, k: number): unknown {
	if (k === t.keyCount - 1) return undefined;
	const type = t.curveTypes[k];
	if (type === STEPPED) return 's';
	if (type !== BEZIER) return undefined;
	const t0 = t.times[k];
	const dt = t.times[k + 1] - t0 || 1;
	const out: number[] = [];
	for (let c = 0; c < t.channels; c++) {
		const b = (k * t.channels + c) * 4;
		const z = t.beziers;
		out.push(r6((z[b] - t0) / dt), r6(z[b + 1]), r6((z[b + 2] - t0) / dt), r6(z[b + 3]));
	}
	return out;
}

function curveKeys(t: CurveTimeline): unknown[] {
	const keys: unknown[] = [];
	for (let k = 0; k < t.keyCount; k++) {
		const key: unknown[] = [t.times[k]];
		for (let c = 0; c < t.channels; c++) key.push(r6(t.values[k * t.channels + c]));
		const curve = curveOf(t, k);
		if (curve !== undefined) key.push(curve);
		keys.push(key);
	}
	return keys;
}

const AXIS_SUFFIX: Record<Axis, string> = { xy: '', x: 'x', y: 'y' };

function writeTimeline(t: Timeline, data: SkeletonData, where: Map<Attachment, { skin: string; slot: string; name: string }>): L2dJson {
	const bone = (i: number) => data.bones[i].name;
	const slot = (i: number) => data.slots[i].name;
	const constraint = (i: number) => (i < 0 ? '' : data.constraints[i].name);
	if (t instanceof RotateTimeline) return { type: 'rotate', bone: bone(t.bone), keys: curveKeys(t) };
	if (t instanceof TranslateTimeline) return { type: 'translate' + AXIS_SUFFIX[t.axis], bone: bone(t.bone), keys: curveKeys(t) };
	if (t instanceof ScaleTimeline) return { type: 'scale' + AXIS_SUFFIX[t.axis], bone: bone(t.bone), keys: curveKeys(t) };
	if (t instanceof ShearTimeline) return { type: 'shear' + AXIS_SUFFIX[t.axis], bone: bone(t.bone), keys: curveKeys(t) };
	if (t instanceof InheritTimeline) return { type: 'inherit', bone: bone(t.bone), keys: Array.from(t.times, (time, k) => [time, t.modes[k]]) };
	if (t instanceof ColorTimeline) return { type: t.kind, slot: slot(t.slot), keys: curveKeys(t) };
	if (t instanceof UvTimeline) return { type: 'uv', slot: slot(t.slot), keys: curveKeys(t) };
	if (t instanceof ClockTimeline) return { type: 'clock', slot: slot(t.slot), keys: curveKeys(t) };
	if (t instanceof AttachmentTimeline) return { type: 'attachment', slot: slot(t.slot), keys: Array.from(t.times, (time, k) => [time, t.names[k]]) };
	if (t instanceof DeformTimeline) {
		const w = where.get(t.attachment)!;
		const keys = Array.from(t.times, (time, k) => {
			const f = t.frames[k];
			let start = 0;
			let end = f.length;
			while (start < end && f[start] === 0) start++;
			while (end > start && f[end - 1] === 0) end--;
			if (start === end) start = end = 0; // all zero: no offsets
			const key: unknown[] = [time, start, arr(f.subarray(start, end))];
			if (k < t.keyCount - 1) {
				const type = t.curveTypes[k];
				if (type === STEPPED) key.push('s');
				else if (type === BEZIER) {
					const t0 = t.times[k];
					const dt = t.times[k + 1] - t0 || 1;
					const z = t.beziers;
					key.push([r6((z[k * 4] - t0) / dt), r6(z[k * 4 + 1]), r6((z[k * 4 + 2] - t0) / dt), r6(z[k * 4 + 3])]);
				}
			}
			return key;
		});
		return { type: 'deform', skin: w.skin, slot: slot(t.slot), attachment: w.name, keys };
	}
	if (t instanceof SequenceTimeline) {
		const w = where.get(t.attachment as unknown as Attachment)!;
		return {
			type: 'sequence',
			skin: w.skin,
			slot: slot(t.slot),
			attachment: w.name,
			keys: Array.from(t.times, (time, k) => [time, t.modes[k], t.indices[k], r6(t.delays[k])]),
		};
	}
	if (t instanceof DrawOrderTimeline)
		return { type: 'drawOrder', keys: Array.from(t.times, (time, k) => [time, t.orders[k] ? Array.from(t.orders[k]!, slot) : null]) };
	if (t instanceof EventTimeline) {
		return {
			type: 'event',
			keys: t.events.map((e) => {
				const extra: L2dJson = {};
				opt(extra, 'int', e.int, e.data.int);
				opt(extra, 'float', e.float, e.data.float);
				opt(extra, 'string', e.string, e.data.string);
				opt(extra, 'volume', e.volume, e.data.volume);
				opt(extra, 'balance', e.balance, e.data.balance);
				return Object.keys(extra).length ? [e.time, e.data.name, extra] : [e.time, e.data.name];
			}),
		};
	}
	if (t instanceof IkTimeline) {
		const keys = curveKeys(t) as unknown[][];
		keys.forEach((key, k) => key.splice(3, 0, t.bend[k], t.compress[k], t.stretch[k]));
		return { type: 'ik', constraint: constraint(t.constraint), keys };
	}
	if (t instanceof TransformConstraintTimeline) return { type: 'transform', constraint: constraint(t.constraint), keys: curveKeys(t) };
	if (t instanceof PathConstraintTimeline) return { type: 'path' + t.property[0].toUpperCase() + t.property.slice(1), constraint: constraint(t.constraint), keys: curveKeys(t) };
	if (t instanceof PhysicsTimeline) return { type: 'physics', property: t.property, constraint: constraint(t.constraint), keys: curveKeys(t) };
	if (t instanceof PhysicsResetTimeline) return { type: 'physicsReset', constraint: constraint(t.constraint), keys: Array.from(t.times) };
	throw new Error(`l2d: cannot write timeline ${t.constructor.name}`);
}

// ---------------------------------------------------------------------------------------------
// Read

const d = <T>(v: T | undefined, def: T): T => (v === undefined ? def : v);

/**
 * A key time as read. The binary form may store a time as float32 (28/30 s comes back 0.93333334), which
 * puts a key a hair after its frame: a discrete key (an attachment swap) then fired one frame late when
 * posed exactly on that frame. Times within 1e-5 of a frame of the 30 fps grid are put back on it.
 */
function keyTime(t: number): number {
	const f = t * 30;
	const r = Math.round(f);
	return Math.abs(f - r) < 1e-5 ? r / 30 : t;
}

export function fromL2dJson(j: L2dJson): SkeletonData {
	if (j.format !== FORMAT) throw new Error('l2d: not an llm2d file');
	if (j.version > VERSION) throw new Error(`l2d: version ${j.version} is newer than this runtime (${VERSION})`);
	const data = new SkeletonData();
	const sk = j.skeleton ?? {};
	data.name = d(sk.name, '');
	data.version = d(sk.source, '');
	data.x = d(sk.x, 0);
	data.y = d(sk.y, 0);
	data.width = d(sk.width, 0);
	data.height = d(sk.height, 0);
	data.fps = d(sk.fps, 30);

	const boneIndex = new Map<string, number>();
	for (const b of j.bones ?? []) {
		const bd: BoneData = {
			index: data.bones.length,
			name: b.name,
			parent: b.parent !== undefined ? need(boneIndex, b.parent, 'bone') : -1,
			length: d(b.length, 0),
			x: d(b.x, 0),
			y: d(b.y, 0),
			rotation: d(b.rotation, 0),
			scaleX: d(b.scaleX, 1),
			scaleY: d(b.scaleY, 1),
			shearX: d(b.shearX, 0),
			shearY: d(b.shearY, 0),
			inherit: d(b.inherit, 'normal') as Inherit,
			skinRequired: d(b.skin, false),
		};
		boneIndex.set(bd.name, bd.index);
		data.bones.push(bd);
	}
	const bone = (n: string) => need(boneIndex, n, 'bone');
	const slotIndex = new Map<string, number>();
	for (const s of j.slots ?? []) {
		const sd: SlotData = {
			index: data.slots.length,
			name: s.name,
			bone: bone(s.bone),
			color: new Float32Array(d(s.color, [1, 1, 1, 1])),
			dark: s.dark ? new Float32Array(s.dark) : null,
			attachment: d(s.attachment, null),
			blend: d(s.blend, 'normal') as BlendMode,
			visible: d(s.visible, true),
		};
		slotIndex.set(sd.name, sd.index);
		data.slots.push(sd);
	}
	const slot = (n: string) => need(slotIndex, n, 'slot');

	for (const c of j.constraints ?? []) {
		const base = { name: c.name, order: d(c.order, 0), skinRequired: d(c.skin, false) };
		let cd: ConstraintData;
		switch (c.kind) {
			case 'ik':
				cd = {
					...base,
					kind: 'ik',
					bones: c.bones.map(bone),
					target: bone(c.target),
					mix: d(c.mix, 1),
					softness: d(c.softness, 0),
					bendDirection: d(c.bendDirection, 1),
					compress: d(c.compress, false),
					stretch: d(c.stretch, false),
					uniform: d(c.uniform, false),
				};
				break;
			case 'transform':
				cd = {
					...base,
					kind: 'transform',
					bones: c.bones.map(bone),
					target: bone(c.target),
					local: d(c.local, false),
					relative: d(c.relative, false),
					offsetRotation: d(c.offsetRotation, 0),
					offsetX: d(c.offsetX, 0),
					offsetY: d(c.offsetY, 0),
					offsetScaleX: d(c.offsetScaleX, 0),
					offsetScaleY: d(c.offsetScaleY, 0),
					offsetShearY: d(c.offsetShearY, 0),
					mixRotate: d(c.mixRotate, 1),
					mixX: d(c.mixX, 1),
					mixY: d(c.mixY, 1),
					mixScaleX: d(c.mixScaleX, 1),
					mixScaleY: d(c.mixScaleY, 1),
					mixShearY: d(c.mixShearY, 1),
				};
				break;
			case 'path':
				cd = {
					...base,
					kind: 'path',
					bones: c.bones.map(bone),
					target: slot(c.target),
					positionMode: d(c.positionMode, 'percent'),
					spacingMode: d(c.spacingMode, 'length'),
					rotateMode: d(c.rotateMode, 'tangent'),
					offsetRotation: d(c.offsetRotation, 0),
					position: d(c.position, 0),
					spacing: d(c.spacing, 0),
					mixRotate: d(c.mixRotate, 1),
					mixX: d(c.mixX, 1),
					mixY: d(c.mixY, 1),
				};
				break;
			case 'physics':
				cd = {
					...base,
					kind: 'physics',
					bone: bone(c.bone),
					x: d(c.x, 0),
					y: d(c.y, 0),
					rotate: d(c.rotate, 0),
					scaleX: d(c.scaleX, 0),
					shearX: d(c.shearX, 0),
					limit: d(c.limit, 5000),
					step: d(c.step, 1 / 60),
					inertia: d(c.inertia, 1),
					strength: d(c.strength, 100),
					damping: d(c.damping, 1),
					mass: d(c.mass, 1),
					wind: d(c.wind, 0),
					gravity: d(c.gravity, 0),
					mix: d(c.mix, 1),
				};
				break;
			default:
				throw new Error(`l2d: constraint kind ${c.kind}`);
		}
		data.constraints.push(cd);
	}
	const constraint = (n: string) => {
		if (n === '') return -1;
		const i = data.constraints.findIndex((c) => c.name === n);
		if (i < 0) throw new Error(`l2d: unknown constraint ${n}`);
		return i;
	};

	const linked: { mesh: MeshAttachment; skin: string; parent: string; slot: number | string; inherit: boolean }[] = [];
	for (const sj of j.skins ?? []) {
		const skin = new Skin(sj.name);
		for (const b of sj.bones ?? []) skin.bones.push(bone(b));
		for (const n of sj.constraints ?? []) skin.constraints.push(data.constraints[constraint(n)]);
		for (const [sn, atts] of Object.entries(sj.attachments ?? {}) as [string, L2dJson][]) {
			const si = slot(sn);
			for (const [key, aj] of Object.entries(atts) as [string, L2dJson][]) skin.set(si, key, readAttachment(aj, key, si, slot, linked));
		}
		data.skins.push(skin);
		if (skin.name === 'default') data.defaultSkin = skin;
	}
	for (const l of linked) {
		const parent = data.findSkin(l.skin)?.get(typeof l.slot === 'string' ? slot(l.slot) : l.slot, l.parent);
		if (!(parent instanceof MeshAttachment)) throw new Error(`l2d: linked mesh parent ${l.parent}`);
		l.mesh.linkTo(parent, l.inherit);
	}

	for (const e of j.events ?? []) {
		const ed: EventData = {
			name: e.name,
			int: d(e.int, 0),
			float: d(e.float, 0),
			string: d(e.string, ''),
			audio: d(e.audio, null),
			volume: d(e.volume, 1),
			balance: d(e.balance, 0),
		};
		data.events.push(ed);
	}

	for (const aj of j.animations ?? []) {
		const read = (list: L2dJson[]) => list.map((t: L2dJson) => readTimeline(t, data, bone, slot, constraint));
		if (aj.timelines instanceof LazyValue) {
			// Left in the bytes by the binary reader: read when the clip is first played.
			const lazy = aj.timelines as LazyValue;
			data.animations.push(Animation.lazy(aj.name, Math.max(aj.duration ?? 0, lazy.lastKey), () => read(lazy.decode() as L2dJson[])));
		} else data.animations.push(new Animation(aj.name, read(aj.timelines ?? []), aj.duration ?? 0));
		if (Array.isArray(aj.next)) data.animations[data.animations.length - 1].next = aj.next.map(String);
	}
	return data;
}

function need(m: Map<string, number>, n: string, what: string): number {
	const i = m.get(n);
	if (i === undefined) throw new Error(`l2d: unknown ${what} ${n}`);
	return i;
}

function readSequence(s: L2dJson | undefined): Sequence | null {
	return s ? new Sequence(s.count, d(s.start, 1), d(s.digits, 0), d(s.setup, 0)) : null;
}

function readVertices(a: VertexAttachment, o: L2dJson): void {
	a.worldVerticesLength = o.vertexCount * 2;
	a.bones = o.bones ? Int32Array.from(o.bones) : null;
	a.vertices = Float32Array.from(o.vertices ?? []);
}

function readAttachment(
	o: L2dJson,
	key: string,
	slot: number,
	slotByName: (n: string) => number,
	linked: { mesh: MeshAttachment; skin: string; parent: string; slot: number | string; inherit: boolean }[],
): Attachment {
	const name = d(o.name, key);
	switch (o.type) {
		case 'region': {
			const a = new RegionAttachment(name, d(o.path, name));
			a.x = d(o.x, 0);
			a.y = d(o.y, 0);
			a.rotation = d(o.rotation, 0);
			a.scaleX = d(o.scaleX, 1);
			a.scaleY = d(o.scaleY, 1);
			a.width = o.width;
			a.height = o.height;
			if (o.color) a.color.set(o.color);
			a.sequence = readSequence(o.sequence);
			return a;
		}
		case 'mesh': {
			const a = new MeshAttachment(name, d(o.path, name));
			if (o.color) a.color.set(o.color);
			a.width = d(o.width, 0);
			a.height = d(o.height, 0);
			a.sequence = readSequence(o.sequence);
			if (o.parent) {
				linked.push({ mesh: a, skin: o.parent.skin, parent: o.parent.attachment, slot: o.parent.slot ?? slot, inherit: d(o.inheritTimelines, false) });
				return a;
			}
			readVertices(a, o);
			a.regionUVs = Float32Array.from(o.uvs);
			a.triangles = Uint16Array.from(o.triangles);
			a.hullLength = d(o.hull, 0) * 2;
			a.edges = o.edges ? Uint16Array.from(o.edges) : null;
			return a;
		}
		case 'emitter': {
			const a = new EmitterAttachment(name, d(o.path, name));
			a.sequence = readSequence(o.sequence);
			a.fps = d(o.fps, 0);
			a.seed = d(o.seed, 1);
			a.rate = d(o.rate, 10);
			// Lists of number pairs (bursts, curves) may come back from the binary reader as key tables.
			const pairs = (v: unknown, def: number[][]) => (v === undefined ? def : v instanceof KeyTable ? v.rows() : (v as ArrayLike<number>[])).map((q) => [Number(q[0]), Number(q[1])]);
			// Bursts in time order (the batcher draws them oldest first).
			const bursts = pairs(o.bursts, []).sort((p, q) => p[0] - q[0]);
			a.bursts = Float32Array.from(bursts.flat());
			a.period = d(o.period, 0);
			a.prewarm = d(o.prewarm, false);
			[a.lifeMin, a.lifeMax] = d(o.life, [1, 1]);
			a.x = d(o.x, 0);
			a.y = d(o.y, 0);
			[a.areaW, a.areaH] = d(o.area, [0, 0]);
			[a.speedMin, a.speedMax] = d(o.speed, [0, 0]);
			a.angle = d(o.angle, 90);
			a.spread = d(o.spread, 0);
			[a.gravityX, a.gravityY] = d(o.gravity, [0, 0]);
			[a.windX, a.windY] = d(o.wind, [0, 0]);
			[a.swayAmp, a.swayFreq] = d(o.sway, [0, 0]);
			[a.width, a.height] = d(o.size, [0, 0]);
			a.scale = Float32Array.from(pairs(o.scale, [[0, 1]]).flat());
			[a.scaleRandomMin, a.scaleRandomMax] = d(o.scaleRandom, [1, 1]);
			a.alpha = Float32Array.from(pairs(o.alpha, [[0, 1]]).flat());
			[a.rotationMin, a.rotationMax] = d(o.rotation, [0, 0]);
			[a.spinMin, a.spinMax] = d(o.spin, [0, 0]);
			if (o.color) a.color.set(o.color);
			a.max = d(o.max, 64);
			return a;
		}
		case 'flow': {
			const a = new FlowAttachment(name, d(o.path, name));
			a.points = Float32Array.from(o.points);
			a.widths = Float32Array.from(typeof o.width === 'number' || o.width === undefined ? [d(o.width, 10)] : o.width);
			a.smooth = d(o.smooth, true);
			a.samples = d(o.samples, 8);
			a.closed = d(o.closed, false);
			a.tile = d(o.tile, 0);
			a.across = d(o.across, 1);
			if (o.breathe) {
				a.breatheWidth = d(o.breathe.width, 0);
				a.breatheOffset = d(o.breathe.offset, 0);
				a.breathePeriod = d(o.breathe.period, 0);
				a.breatheCycle = d(o.breathe.cycle, 1.5);
				a.breatheWave = d(o.breathe.wave, 0);
				a.breatheSeed = d(o.breathe.seed, 1);
			}
			if (o.color) a.color.set(o.color);
			a.build();
			return a;
		}
		case 'clipping': {
			const a = new ClippingAttachment(name);
			a.endSlot = o.end !== undefined ? slotByName(o.end) : -1;
			readVertices(a, o);
			return a;
		}
		case 'path': {
			const a = new PathAttachment(name);
			a.closed = d(o.closed, false);
			a.constantSpeed = d(o.constantSpeed, true);
			a.lengths = Float32Array.from(o.lengths ?? []);
			readVertices(a, o);
			return a;
		}
		case 'point': {
			const a = new PointAttachment(name);
			a.x = d(o.x, 0);
			a.y = d(o.y, 0);
			a.rotation = d(o.rotation, 0);
			return a;
		}
		case 'boundingbox': {
			const a = new BoundingBoxAttachment(name);
			readVertices(a, o);
			return a;
		}
	}
	throw new Error(`l2d: attachment type ${o.type}`);
}

/** Fill a curve timeline from keys, as rows or as a key table. */
function fill(t: CurveTimeline, keys: unknown[][] | KeyTable): void {
	if (!(keys instanceof KeyTable)) return fillCurves(t, keys);
	if (keys.channels !== t.channels) return fillCurves(t, keys.rows());
	// Linear keys are 0 in curveTypes, stepped 1: the table's curve bytes, except the last key (linear).
	keys.decode(t.times, t.values, t.curveTypes, null, t);
}

/** Fill a curve timeline from keys [time, ...values, curve?]. */
function fillCurves(t: CurveTimeline, keys: unknown[][], valuesAt = 1): void {
	const ch = t.channels;
	keys.forEach((key, k) => {
		t.times[k] = keyTime(key[0] as number);
		for (let c = 0; c < ch; c++) t.values[k * ch + c] = key[valuesAt + c] as number;
		const curve = key[valuesAt + ch];
		if (k === keys.length - 1 || curve === undefined) t.setLinear(k);
		else if (curve === 's') t.setStepped(k);
		else {
			const z = curve as number[];
			const t0 = key[0] as number;
			const dt = (keys[k + 1][0] as number) - t0;
			for (let c = 0; c < ch; c++) t.setBezier(k, c, t0 + z[c * 4] * dt, z[c * 4 + 1], t0 + z[c * 4 + 2] * dt, z[c * 4 + 3]);
		}
	});
}

const AXES: Record<string, Axis> = { '': 'xy', x: 'x', y: 'y' };
const CURVES = /^(rotate|(translate|scale|shear)[xy]?|rgba2?|rgb2?|alpha|uv|clock|transform|path(Position|Spacing|Mix)|physics)$/;

function readTimeline(
	t: L2dJson,
	data: SkeletonData,
	bone: (n: string) => number,
	slot: (n: string) => number,
	constraint: (n: string) => number,
): Timeline {
	const type = t.type as string;
	// Curve timelines read a key table as it is; every other kind reads rows.
	const table = t.keys instanceof KeyTable && CURVES.test(type) ? (t.keys as KeyTable) : null;
	const keys = (t.keys instanceof KeyTable ? (table ? [] : t.keys.rows()) : t.keys) as unknown[][];
	const n = table ? table.length : keys.length;
	const vec = /^(translate|scale|shear)(x|y)?$/.exec(type);
	if (vec) {
		const axis = AXES[vec[2] ?? ''];
		const Ctor = vec[1] === 'translate' ? TranslateTimeline : vec[1] === 'scale' ? ScaleTimeline : ShearTimeline;
		const tl = new Ctor(n, bone(t.bone), axis);
		fill(tl, table ?? keys);
		return tl;
	}
	switch (type) {
		case 'rotate': {
			const tl = new RotateTimeline(n, bone(t.bone));
			fill(tl, table ?? keys);
			return tl;
		}
		case 'inherit': {
			const tl = new InheritTimeline(n, bone(t.bone));
			keys.forEach((k, i) => {
				tl.times[i] = keyTime(k[0] as number);
				tl.modes[i] = k[1] as Inherit;
			});
			return tl;
		}
		case 'rgba':
		case 'rgb':
		case 'alpha':
		case 'rgba2':
		case 'rgb2': {
			const tl = new ColorTimeline(n, slot(t.slot), type as ColorKind);
			fill(tl, table ?? keys);
			return tl;
		}
		case 'uv': {
			const tl = new UvTimeline(n, slot(t.slot));
			fill(tl, table ?? keys);
			return tl;
		}
		case 'clock': {
			const tl = new ClockTimeline(n, slot(t.slot));
			fill(tl, table ?? keys);
			return tl;
		}
		case 'attachment': {
			const tl = new AttachmentTimeline(n, slot(t.slot));
			keys.forEach((k, i) => {
				tl.times[i] = keyTime(k[0] as number);
				tl.names[i] = k[1] as string | null;
			});
			return tl;
		}
		case 'deform': {
			const si = slot(t.slot);
			const att = data.findSkin(t.skin)?.get(si, t.attachment) as VertexAttachment | undefined;
			if (!att) throw new Error(`l2d: deform attachment ${t.attachment}`);
			const tl = new DeformTimeline(n, si, att);
			const len = att.deformLength;
			keys.forEach((k, i) => {
				const vals = k[2] as number[];
				const frame = new Float32Array(len);
				frame.set(vals, k[1] as number);
				tl.setFrame(i, k[0] as number, frame);
				const curve = k[3];
				if (i === n - 1 || curve === undefined) tl.setLinear(i);
				else if (curve === 's') tl.setStepped(i);
				else {
					const z = curve as number[];
					const t0 = k[0] as number;
					const dt = (keys[i + 1][0] as number) - t0;
					tl.setPercentBezier(i, t0 + z[0] * dt, z[1], t0 + z[2] * dt, z[3]);
				}
			});
			return tl;
		}
		case 'sequence': {
			const si = slot(t.slot);
			const att = data.findSkin(t.skin)?.get(si, t.attachment) as RegionAttachment | undefined;
			if (!att) throw new Error(`l2d: sequence attachment ${t.attachment}`);
			const tl = new SequenceTimeline(n, si, att);
			keys.forEach((k, i) => {
				tl.times[i] = keyTime(k[0] as number);
				tl.modes[i] = k[1] as SequenceMode;
				tl.indices[i] = k[2] as number;
				tl.delays[i] = k[3] as number;
			});
			return tl;
		}
		case 'drawOrder': {
			const tl = new DrawOrderTimeline(n);
			keys.forEach((k, i) => {
				tl.times[i] = keyTime(k[0] as number);
				tl.orders[i] = k[1] ? Int32Array.from(k[1] as string[], slot) : null;
			});
			return tl;
		}
		case 'event': {
			const tl = new EventTimeline(n);
			keys.forEach((k, i) => {
				const ed = data.findEvent(k[1] as string);
				if (!ed) throw new Error(`l2d: unknown event ${k[1]}`);
				const x = (k[2] ?? {}) as L2dJson;
				tl.setEvent(i, {
					data: ed,
					time: k[0] as number,
					int: d(x.int, ed.int),
					float: d(x.float, ed.float),
					string: d(x.string, ed.string),
					volume: d(x.volume, ed.volume),
					balance: d(x.balance, ed.balance),
				});
			});
			return tl;
		}
		case 'ik': {
			const tl = new IkTimeline(n, constraint(t.constraint));
			const plain = keys.map((k) => [k[0], k[1], k[2], ...k.slice(6)]);
			fillCurves(tl, plain);
			keys.forEach((k, i) => {
				tl.bend[i] = k[3] as number;
				tl.compress[i] = k[4] as number;
				tl.stretch[i] = k[5] as number;
			});
			return tl;
		}
		case 'transform': {
			const tl = new TransformConstraintTimeline(n, constraint(t.constraint));
			fill(tl, table ?? keys);
			return tl;
		}
		case 'pathPosition':
		case 'pathSpacing':
		case 'pathMix': {
			const prop = type.slice(4).toLowerCase() as PathProperty;
			const tl = new PathConstraintTimeline(n, constraint(t.constraint), prop);
			fill(tl, table ?? keys);
			return tl;
		}
		case 'physics': {
			const tl = new PhysicsTimeline(n, constraint(t.constraint), t.property as PhysicsProperty);
			fill(tl, table ?? keys);
			return tl;
		}
		case 'physicsReset': {
			const tl = new PhysicsResetTimeline(keys.length, constraint(t.constraint));
			(t.keys as number[]).forEach((time, i) => (tl.times[i] = keyTime(time)));
			return tl;
		}
	}
	throw new Error(`l2d: timeline type ${type}`);
}
