<!--
	An LLM2D skeleton in a pixi-svelte tree. Children (L2DTrack, L2DSlot, L2DBone, L2DEvents) control it.
	Size it with width/height (scales to the skeleton's setup bounds) or scale; place it with x, y and anchor
	(0..1 of those bounds, default the skeleton's origin).
-->
<script lang="ts" module>
	import type { Snippet } from 'svelte';
	import type { SkeletonData } from '../core/data';
	import type { AnimationStateData } from '../core/state';

	export type Props = {
		data: SkeletonData;
		x?: number;
		y?: number;
		width?: number;
		height?: number;
		scale?: number | { x: number; y: number };
		anchor?: { x: number; y: number };
		alpha?: number;
		visible?: boolean;
		zIndex?: number;
		timeScale?: number;
		stateData?: AnimationStateData;
		/** Crossfade seconds between any two animations without a mix of their own (AnimationStateData.defaultMix). */
		defaultMix?: number;
		skin?: string;
		/** Use your own clock (call view.update) instead of Pixi's shared ticker. */
		autoUpdate?: boolean;
		children?: Snippet;
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { Container } from 'pixi.js';
	import { SkeletonView } from '../pixi/SkeletonView';
	import { getParentContext, setViewContext } from './context';

	const props: Props = $props();
	// The data is read once: give the component a new {#key} to swap skeletons.
	const view = new SkeletonView(props.data, { autoUpdate: props.autoUpdate ?? true, stateData: props.stateData });
	if (props.defaultMix !== undefined) view.state.data.defaultMix = props.defaultMix;
	const holder = new Container({ label: 'llm2d-provider' });
	holder.addChild(view);
	setViewContext(view);

	const parent = getParentContext();
	if (parent) parent.addToParent(holder);

	$effect(() => {
		const d = props.data;
		let sx = 1;
		let sy = 1;
		if (props.width && d.width) sx = sy = props.width / d.width;
		if (props.height && d.height) {
			sy = props.height / d.height;
			if (!props.width) sx = sy;
		}
		const s = props.scale ?? 1;
		sx *= typeof s === 'number' ? s : s.x;
		sy *= typeof s === 'number' ? s : s.y;
		view.scale.set(sx, sy);
		// Anchor within the setup bounds (y up in the data, y down on screen).
		if (props.anchor) {
			const ax = d.x + d.width * props.anchor.x;
			const ay = d.y + d.height * (1 - props.anchor.y);
			view.position.set(-ax * sx, ay * sy);
		} else view.position.set(0, 0);
		holder.position.set(props.x ?? 0, props.y ?? 0);
		holder.alpha = props.alpha ?? 1;
		holder.visible = props.visible ?? true;
		holder.zIndex = props.zIndex ?? 0;
		view.state.timeScale = props.timeScale ?? 1;
	});

	$effect(() => {
		if (props.defaultMix !== undefined) view.state.data.defaultMix = props.defaultMix;
	});

	$effect(() => {
		if (props.skin !== undefined) {
			view.skeleton.setSkin(props.skin);
			view.skeleton.setSlotsToSetupPose();
		}
	});

	onDestroy(() => {
		// Always destroy the view: it leaves Pixi's ticker, which otherwise holds it (and its skeleton) for
		// good. A parent's cleanup (pixi-svelte's) destroys the holder without its children, so the view
		// cannot be left to it. Both destroys are safe to repeat, in either order.
		view.destroy({ children: true });
		holder.destroy({ children: true });
	});

	export function getView(): SkeletonView {
		return view;
	}
</script>

{@render props.children?.()}
