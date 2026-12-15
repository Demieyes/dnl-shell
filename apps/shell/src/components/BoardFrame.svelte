<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { hasAsset } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { BOARD_SIZES, FRAME_SIZES } from '../game/constants';

	// part 'back': only the glass behind the reels; 'art': only the carved frame (drawn over the spinning
	// symbols when game.frameOnTop, so its bars hide them as they pass); 'all': both, the frame behind
	const { part = 'all' }: { part?: 'all' | 'back' | 'art' } = $props();
	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
	// Tinted glass, as on the Bride: the scene shows through the reel window.
	const glass = {
		color: Number.parseInt((game.glass?.color ?? '#0c0d22').replace('#', ''), 16),
		alpha: game.glass?.alpha ?? 0.8,
	};
	const art = (() => {
		const f = game.frameArt;
		if (!f) return null;
		const [W, H] = f.size;
		const [wx, wy, ww, wh] = f.window;
		const sx = BOARD_SIZES.width / ww;
		const sy = BOARD_SIZES.height / wh;
		return { width: W * sx, height: H * sy, x: (W / 2 - (wx + ww / 2)) * sx, y: (H / 2 - (wy + wh / 2)) * sy };
	})();
</script>

<Container x={layout.x} y={layout.y} scale={layout.scale}>
	{#if part === 'art'}
		<!-- the carved frame alone -->
	{:else if hasAsset('frame.backing')}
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
	{#if part !== 'back' && hasAsset('frame.reels')}
		{#if art}
			<!-- frame art that says where its window is: the window is laid exactly over the board, overhangs kept -->
			<Sprite key="frame.reels" anchor={0.5} x={art.x} y={art.y} width={art.width} height={art.height} />
		{:else}
			<Sprite key="frame.reels" anchor={0.5} width={FRAME_SIZES.width} height={FRAME_SIZES.height} />
		{/if}
	{/if}
</Container>
