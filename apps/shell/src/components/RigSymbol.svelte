<script lang="ts">
	// One symbol on its live rig: 'win' when it wins, 'land' as it lands, 'pass' now and then while it waits, else still.
	import { Container, Text } from 'pixi-svelte';
	import { L2DProvider, L2DTrack, L2DBone } from '../l2d';
	import type { SkeletonData } from '../l2d';
	import { SYMBOL_SIZE } from '../game/constants';
	import { game } from '../game/gameConfig';

	type Props = { data: SkeletonData; clip: string; speed: number; size: number; multiplier?: number };
	const props: Props = $props();
	const label = $derived(props.multiplier && props.multiplier > 1 ? `x${props.multiplier}` : '');
	// (the plaque under his portrait, in the rig's own units from the nail he hangs on)
	const PLAQUE = { y: 340, size: 92 };
	// (written at the size it is seen and not shrunk from a big one, which left its edges ragged)
	const k = $derived(props.size / 440);
</script>

<L2DProvider data={props.data} width={props.size} anchor={{ x: 0.5, y: 0.5 }} timeScale={props.speed}>
	<L2DTrack animationName={props.clip} loop={false} mixDuration={0.08} />
	{#if label}
		<L2DBone boneName="body">
			<Container y={PLAQUE.y} scale={1 / k}>
				<Text anchor={0.5} text={label} resolution={3} style={{ fontFamily: game.winFont ?? 'Titan One', fontSize: PLAQUE.size * k * (label.length > 3 ? 0.84 : 1), fill: props.multiplier! >= 25 ? 0xffd23e : 0xffffff, stroke: { color: 0x120a10, width: 14 * k, join: 'round' } }} />
			</Container>
		</L2DBone>
	{/if}
</L2DProvider>
