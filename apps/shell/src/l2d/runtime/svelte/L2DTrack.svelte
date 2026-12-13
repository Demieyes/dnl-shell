<!-- Play an animation on a track while mounted; changing the name crossfades to the new one. -->
<script lang="ts" module>
	export type Props = {
		trackIndex?: number;
		animationName: string;
		loop?: boolean;
		timeScale?: number;
		alpha?: number;
		/** Crossfade seconds from what was playing (default: defaultMix, else the state data's mix). */
		mixDuration?: number;
		/** This track's crossfade when mixDuration is not given (the provider's defaultMix sets the state data's). */
		defaultMix?: number;
		/** Seconds to mix back to the setup pose when unmounted. */
		mixOut?: number;
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import type { TrackEntry } from '../core/state';
	import { getViewContext } from './context';

	const props: Props = $props();
	const view = getViewContext();
	let entry: TrackEntry | null = null;
	let playing = '';

	$effect(() => {
		const track = props.trackIndex ?? 0;
		const name = props.animationName;
		if (name !== playing) {
			if (!view.data.findAnimation(name)) {
				console.error(`llm2d: no animation "${name}"; have: ${view.data.animations.map((a) => a.name).join(', ')}`);
				return;
			}
			// The mix goes in with the call: set afterwards, the change would already have cut.
			entry = view.state.setAnimation(track, name, props.loop ?? false, props.mixDuration ?? props.defaultMix);
			playing = name;
		}
		if (entry) {
			entry.loop = props.loop ?? false;
			entry.timeScale = props.timeScale ?? 1;
			entry.alpha = props.alpha ?? 1;
		}
	});

	onDestroy(() => {
		view.state.setEmptyAnimation(props.trackIndex ?? 0, props.mixOut ?? 0);
	});
</script>
