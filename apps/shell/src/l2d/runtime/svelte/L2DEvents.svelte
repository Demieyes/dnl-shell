<!-- Listen to the skeleton's animation state: keyed events, starts, completions, ends. -->
<script lang="ts" module>
	import type { SkeletonEvent } from '../core/animation';
	import type { TrackEntry } from '../core/state';

	export type Props = {
		onevent?: (event: SkeletonEvent, entry: TrackEntry) => void;
		onstart?: (entry: TrackEntry) => void;
		oncomplete?: (entry: TrackEntry) => void;
		onend?: (entry: TrackEntry) => void;
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import type { StateListener } from '../core/state';
	import { getViewContext } from './context';

	const props: Props = $props();
	const view = getViewContext();
	// Handlers are synchronous and guarded: a throwing handler must not stop the animation (playbook §6.8).
	const guard =
		<A extends unknown[]>(fn: ((...a: A) => void) | undefined) =>
		(...a: A) => {
			try {
				fn?.(...a);
			} catch (e) {
				console.error(e);
			}
		};
	const listener: StateListener = {
		event: (entry, ev) => guard(props.onevent)(ev!, entry),
		start: (entry) => guard(props.onstart)(entry),
		complete: (entry) => guard(props.oncomplete)(entry),
		end: (entry) => guard(props.onend)(entry),
	};
	view.state.addListener(listener);
	onDestroy(() => view.state.removeListener(listener));
</script>
