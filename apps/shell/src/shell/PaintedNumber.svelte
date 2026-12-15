<script lang="ts">
	// A win amount drawn with the game's painted number sheet (ui/digits.png). Each glyph's
	// cut is listed in game.js under `digits`. A character with no glyph is written in the
	// title face in matching colours. Without a sheet the whole amount is lettered in the game's own win font
	// (game.winFont), the same face as the count-up on the board.
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';

	type Props = { text: string; height: string };
	const props: Props = $props();

	const sheet = assetUrl('ui.digits');
	const map = game.digits;
	const face = sheet && map ? 'Titan One' : (game.winFont ?? 'Titan One');
	const glyphs = $derived([...props.text].map((char) => ({ char, cut: sheet && map ? map.glyphs[char] : undefined })));
</script>

<span class="number" style:--h={props.height} style:--face="'{face}'" aria-label={props.text} role="img">
	{#each glyphs as glyph}
		{#if glyph.cut && map}
			{@const [x, y, w, h] = glyph.cut}
			<i
				style:width="calc(var(--h) * {w / map.height})"
				style:height="calc(var(--h) * {h / map.height})"
				style:margin-top="calc(var(--h) * {y / map.height})"
				style:background-image="url({sheet})"
				style:background-size="calc(var(--h) * {map.width / map.height}) auto"
				style:background-position="calc(var(--h) * {-x / map.height}) calc(var(--h) * {-y / map.height})"
			></i>
		{:else}
			<b>{glyph.char}</b>
		{/if}
	{/each}
</span>

<style>
	.number {
		display: inline-flex;
		align-items: flex-start;
		justify-content: center;
		height: var(--h);
		filter: drop-shadow(0 calc(var(--h) * 0.06) calc(var(--h) * 0.1) rgba(0, 0, 0, 0.65));
	}

	i {
		display: block;
		flex: none;
		background-repeat: no-repeat;
		margin-inline: calc(var(--h) * -0.02);
	}

	b {
		align-self: center;
		font: 400 calc(var(--h) * 0.8) / 1 var(--face), sans-serif;
		color: #ffcf3a;
		-webkit-text-stroke: calc(var(--h) * 0.07) #7a1206;
		paint-order: stroke fill;
	}
</style>
