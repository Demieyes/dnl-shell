// The setup-pose data of a skeleton: shared, read-only, parsed once and used by every instance.

import type { Animation } from './animation';
import type { Attachment } from './attachments';

export type Inherit = 'normal' | 'onlyTranslation' | 'noRotationOrReflection' | 'noScale' | 'noScaleOrReflection';
export const INHERITS: readonly Inherit[] = ['normal', 'onlyTranslation', 'noRotationOrReflection', 'noScale', 'noScaleOrReflection'];

export type BlendMode = 'normal' | 'add' | 'multiply' | 'screen';
export const BLEND_MODES: readonly BlendMode[] = ['normal', 'add', 'multiply', 'screen'];

export interface BoneData {
	index: number;
	name: string;
	/** Index of the parent bone, or -1 for the root. Parents always come before children. */
	parent: number;
	length: number;
	x: number;
	y: number;
	rotation: number;
	scaleX: number;
	scaleY: number;
	shearX: number;
	shearY: number;
	inherit: Inherit;
	/** Active only when the current skin lists it. */
	skinRequired: boolean;
}

export interface SlotData {
	index: number;
	name: string;
	bone: number;
	/** Light colour, RGBA 0..1. */
	color: Float32Array;
	/** Dark colour for two-colour tint, RGB 0..1, or null when the slot has none. */
	dark: Float32Array | null;
	attachment: string | null;
	blend: BlendMode;
	visible: boolean;
}

interface ConstraintBase {
	name: string;
	/** Position in the update order among all constraints. */
	order: number;
	skinRequired: boolean;
}

export interface IkData extends ConstraintBase {
	kind: 'ik';
	bones: number[];
	target: number;
	mix: number;
	softness: number;
	/** 1 or -1: which way a two-bone chain bends. */
	bendDirection: number;
	compress: boolean;
	stretch: boolean;
	uniform: boolean;
}

export interface TransformData extends ConstraintBase {
	kind: 'transform';
	bones: number[];
	target: number;
	local: boolean;
	relative: boolean;
	offsetRotation: number;
	offsetX: number;
	offsetY: number;
	offsetScaleX: number;
	offsetScaleY: number;
	offsetShearY: number;
	mixRotate: number;
	mixX: number;
	mixY: number;
	mixScaleX: number;
	mixScaleY: number;
	mixShearY: number;
}

export type PositionMode = 'fixed' | 'percent';
export type SpacingMode = 'length' | 'fixed' | 'percent' | 'proportional';
export type RotateMode = 'tangent' | 'chain' | 'chainScale';

export interface PathData extends ConstraintBase {
	kind: 'path';
	bones: number[];
	/** Slot whose attachment is the path. */
	target: number;
	positionMode: PositionMode;
	spacingMode: SpacingMode;
	rotateMode: RotateMode;
	offsetRotation: number;
	position: number;
	spacing: number;
	mixRotate: number;
	mixX: number;
	mixY: number;
}

export interface PhysicsData extends ConstraintBase {
	kind: 'physics';
	bone: number;
	/** How much of each property the simulation drives, 0..1. */
	x: number;
	y: number;
	rotate: number;
	scaleX: number;
	shearX: number;
	/** Largest offset the simulation may reach, in skeleton units. */
	limit: number;
	/** Fixed simulation step in seconds. */
	step: number;
	inertia: number;
	strength: number;
	damping: number;
	mass: number;
	wind: number;
	gravity: number;
	mix: number;
}

export type ConstraintData = IkData | TransformData | PathData | PhysicsData;

export interface EventData {
	name: string;
	int: number;
	float: number;
	string: string;
	audio: string | null;
	volume: number;
	balance: number;
}

export class Skin {
	/** attachments[slotIndex] maps an attachment name to the attachment. */
	readonly attachments: Map<string, Attachment>[] = [];
	readonly bones: number[] = [];
	readonly constraints: ConstraintData[] = [];

	constructor(readonly name: string) {}

	/** Counts changes to any skin's attachments: lookups cached by skin check it (Slot.find, the setup attachment). */
	static changes = 0;

	set(slot: number, name: string, attachment: Attachment): void {
		Skin.changes++;
		(this.attachments[slot] ??= new Map()).set(name, attachment);
	}

	get(slot: number, name: string): Attachment | undefined {
		return this.attachments[slot]?.get(name);
	}

	*entries(): Generator<[number, string, Attachment]> {
		for (let slot = 0; slot < this.attachments.length; slot++) {
			const m = this.attachments[slot];
			if (!m) continue;
			for (const [name, att] of m) yield [slot, name, att];
		}
	}
}

export class SkeletonData {
	name = '';
	/** Version of the tool or format that wrote the source data. */
	version = '';
	/** Setup-pose bounds as written by the source, in skeleton units (y up). */
	x = 0;
	y = 0;
	width = 0;
	height = 0;
	/** Frames per second the keys were authored on. */
	fps = 30;
	readonly bones: BoneData[] = [];
	readonly slots: SlotData[] = [];
	readonly constraints: ConstraintData[] = [];
	readonly skins: Skin[] = [];
	defaultSkin: Skin | null = null;
	readonly events: EventData[] = [];
	readonly animations: Animation[] = [];

	findBone(name: string): BoneData | undefined {
		return this.bones.find((b) => b.name === name);
	}

	findSlot(name: string): SlotData | undefined {
		return this.slots.find((s) => s.name === name);
	}

	findSkin(name: string): Skin | undefined {
		return this.skins.find((s) => s.name === name);
	}

	findAnimation(name: string): Animation | undefined {
		return this.animations.find((a) => a.name === name);
	}

	findEvent(name: string): EventData | undefined {
		return this.events.find((e) => e.name === name);
	}

	findConstraint(name: string): ConstraintData | undefined {
		return this.constraints.find((c) => c.name === name);
	}
}
