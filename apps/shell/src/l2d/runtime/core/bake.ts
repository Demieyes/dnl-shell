// Physics baked to keys: run an animation with its physics springs, record what the springs do to
// their bones, and write that as ordinary keys, so a phone can play the clip with physics off.
//
// The recorded value of a bone driven by physics is its applied pose after the springs (position,
// rotation, scale and shear relative to its parent), sampled on a fixed grid. Played back with
// physics 'none', the bone shows the same pose at every sample and in between moves linearly.
// Physics on a looping clip settles into its own cycle only after a while, so loops are run first
// and the last one is recorded; its end then meets its start as well as the springs allow.

import { Animation, RotateTimeline, ScaleTimeline, ShearTimeline, TranslateTimeline, PhysicsTimeline, PhysicsResetTimeline, type Timeline } from './animation';
import type { SkeletonData } from './data';
import { Skeleton } from './skeleton';
import { AnimationState } from './state';

export interface BakeOptions {
	/** Samples per second (default 30, the authoring grid). */
	fps?: number;
	/** Loops run before the recorded one, for looping clips (default 2). */
	warmupLoops?: number;
	/** Name of the new animation (default: the source name). */
	name?: string;
}

/**
 * A copy of `animation` with the effect of every physics constraint baked into keys on the bones they
 * drive (their own keys for those bones are replaced, physics timelines dropped). Play it with
 * physics off (`SkeletonView.physics = 'none'`, or updateWorldTransform('none')).
 */
export function bakePhysics(data: SkeletonData, animation: string, loop = true, options: BakeOptions = {}): Animation {
	const source = data.findAnimation(animation);
	if (!source) throw new Error(`bakePhysics: no animation ${animation}`);
	const fps = options.fps ?? 30;
	const bones = [...new Set(data.constraints.filter((c) => c.kind === 'physics').map((c) => (c.kind === 'physics' ? c.bone : -1)))].filter((b) => b >= 0);
	if (bones.length === 0) return new Animation(options.name ?? source.name, source.timelines, source.duration);
	const duration = source.duration;
	const frames = Math.max(1, Math.round(duration * fps));
	const sk = new Skeleton(data);
	const state = new AnimationState(data);
	state.setAnimation(0, source, loop);
	const step = 1 / fps;
	// Physics steps at its own rate; drive it in steps no longer than its step for a faithful run.
	const sub = Math.max(1, Math.ceil(step * 60));
	const advance = (dt: number) => {
		for (let s = 0; s < sub; s++) {
			state.update(dt / sub);
			state.apply(sk);
			sk.update(dt / sub);
			sk.updateWorldTransform('update');
		}
	};
	state.apply(sk);
	sk.updateWorldTransform('reset');
	if (loop && duration > 0) for (let f = 0; f < frames * (options.warmupLoops ?? 2); f++) advance(step);
	// Record frames 0..frames of the clip: x, y, rotation, scaleX, scaleY, shearX, shearY per bone.
	const rec = bones.map(() => new Float64Array((frames + 1) * 7));
	const record = (f: number) => {
		bones.forEach((b, i) => {
			const bone = sk.bones[b];
			const r = rec[i];
			const o = f * 7;
			r[o] = bone.ax;
			r[o + 1] = bone.ay;
			r[o + 2] = bone.arotation;
			r[o + 3] = bone.ascaleX;
			r[o + 4] = bone.ascaleY;
			r[o + 5] = bone.ashearX;
			r[o + 6] = bone.ashearY;
		});
	};
	record(0);
	for (let f = 1; f <= frames; f++) {
		advance(step);
		record(f);
	}
	const baked = new Set(bones);
	const kept: Timeline[] = source.timelines.filter((t) => {
		if (t instanceof PhysicsTimeline || t instanceof PhysicsResetTimeline) return false;
		const bone = (t as unknown as { bone?: number }).bone;
		const boneTimeline = t instanceof RotateTimeline || t instanceof TranslateTimeline || t instanceof ScaleTimeline || t instanceof ShearTimeline;
		return !(boneTimeline && bone !== undefined && baked.has(bone));
	});
	const time = (f: number) => (f === frames ? duration : f / fps);
	bones.forEach((b, i) => {
		const d = data.bones[b];
		const r = rec[i];
		const n = frames + 1;
		const rotate = new RotateTimeline(n, b);
		const translate = new TranslateTimeline(n, b, 'xy');
		const scale = new ScaleTimeline(n, b, 'xy');
		const shear = new ShearTimeline(n, b, 'xy');
		for (let f = 0; f < n; f++) {
			const o = f * 7;
			const t = time(f);
			rotate.setKey(f, t, r[o + 2] - d.rotation);
			translate.setKey(f, t, r[o] - d.x, r[o + 1] - d.y);
			scale.setKey(f, t, d.scaleX !== 0 ? r[o + 3] / d.scaleX : 1, d.scaleY !== 0 ? r[o + 4] / d.scaleY : 1);
			shear.setKey(f, t, r[o + 5] - d.shearX, r[o + 6] - d.shearY);
		}
		kept.push(rotate, translate, scale, shear);
	});
	return new Animation(options.name ?? source.name, kept, duration);
}
