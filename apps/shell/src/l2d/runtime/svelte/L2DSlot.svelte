<!-- Draw children in a slot's place in the draw order, moving with its bone and fading with its alpha. -->
<script lang="ts" module>
	import type { Snippet } from 'svelte';

	export type Props = {
		slotName: string;
		/** Hide the children while the slot shows no attachment. */
		hideWithoutAttachment?: boolean;
		children?: Snippet;
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getViewContext, createParentContext } from './context';

	const props: Props = $props();
	const view = getViewContext();
	const container = view.addSlotObject(props.slotName, undefined, { hideWithoutAttachment: props.hideWithoutAttachment });
	createParentContext(container);

	onDestroy(() => view.removeSlotObject(props.slotName));
</script>

{@render props.children?.()}
