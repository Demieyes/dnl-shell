<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { hasAsset } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { BOARD_SIZES, FRAME_SIZES } from '../game/constants';

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	// Tinted glass, as on the Bride: the scene shows through the reel window.
	const glass = {
		color: Number.parseInt((game.glass?.color ?? '#0c0d22').replace('#', ''), 16),
		alpha: game.glass?.alpha ?? 0.8,
	};
</script>

<Container x={layout.x} y={layout.y} scale={layout.scale}>
	{#if hasAsset('frame.backing')}
		<Sprite key="frame.backing" anchor={0.5} width={BOARD_SIZES.width} height={BOARD_SIZES.height} />
	{:else}
		<Rectangle
			anchor={0.5}
			width={BOARD_SIZES.width}
			height={BOARD_SIZES.height}
			backgroundColor={glass.color}
			backgroundAlpha={glass.alpha}
		/>
	{/if}
	{#if hasAsset('frame.reels')}
		<Sprite key="frame.reels" anchor={0.5} width={FRAME_SIZES.width} height={FRAME_SIZES.height} />
	{/if}
</Container>
