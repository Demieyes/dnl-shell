<script lang="ts">
	// One symbol on its live rig: 'win' when it wins, 'land' as it lands, 'pass' now and then while it waits, else still.
	import { L2DProvider, L2DTrack } from '../l2d';
	import type { SkeletonData } from '../l2d';

	type Props = { data: SkeletonData; clip: string; speed: number; size: number };
	const props: Props = $props();
</script>

<L2DProvider data={props.data} width={props.size} anchor={{ x: 0.5, y: 0.5 }} timeScale={props.speed}>
	<L2DTrack animationName={props.clip} loop={false} mixDuration={0.08} />
</L2DProvider>
