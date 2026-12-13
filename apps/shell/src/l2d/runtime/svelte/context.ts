// Context shared by the LLM2D Svelte components. The parent context uses pixi-svelte's key, so an
// L2DProvider placed inside a pixi-svelte tree adds itself to the right container without this
// package depending on pixi-svelte.

import { getContext, onMount, setContext } from 'svelte';
import type { Container, ContainerChild } from 'pixi.js';
import type { SkeletonView } from '../pixi/SkeletonView';

const PARENT_NS = '@@pixi_parent';
const VIEW_NS = '@@llm2d_view';

export interface ParentContext {
	parent: Container;
	addToParent(node: ContainerChild): void;
}

export function getParentContext(): ParentContext | undefined {
	return getContext(PARENT_NS) as ParentContext | undefined;
}

/** Make `container` the parent for components below (the same shape pixi-svelte uses). */
export function createParentContext(container: Container): ParentContext {
	const ctx: ParentContext = {
		parent: container,
		addToParent(node) {
			onMount(() => {
				container.addChild(node);
				container.sortChildren();
				return () => node.destroy();
			});
		},
	};
	setContext(PARENT_NS, ctx);
	return ctx;
}

export function setViewContext(view: SkeletonView): void {
	setContext(VIEW_NS, view);
}

export function getViewContext(): SkeletonView {
	const v = getContext(VIEW_NS) as SkeletonView | undefined;
	if (!v) throw new Error('llm2d: this component must be inside <L2DProvider>');
	return v;
}
