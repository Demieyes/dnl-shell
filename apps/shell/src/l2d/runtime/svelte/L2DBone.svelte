<!-- Children follow a bone (position, rotation, scale), drawn above the skeleton. -->
<script lang="ts" module>
	import type { Snippet } from 'svelte';

	export type Props = { boneName: string; children?: Snippet };
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getViewContext, createParentContext } from './context';

	const props: Props = $props();
	const view = getViewContext();
	const container = view.followBone(props.boneName);
	createParentContext(container);

	onDestroy(() => view.unfollowBone(container));
</script>

{@render props.children?.()}
