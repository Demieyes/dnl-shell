<script lang="ts">
	// game.frameName: what is running, in its own painted lettering, on the frame: the bonus in the free spins, and the
	// feature that is switched on or bought in the normal game. On the top beam where the screen is wide, on the bottom
	// beam where the logo stands over the board. It never covers a symbol.
	import { stateBet } from 'state-shared';

	import { assetUrl } from '../game/assets';
	import { features } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';

	const props: { rect: { left: number; top: number; width: number; height: number }; upright: boolean } = $props();
	const slot = $derived(features.find((feature) => feature.mode === stateBet.activeBetModeKey?.toLowerCase())?.slot);
	const id = $derived(stateShell.scene === 'bonus' ? `title.tier.${stateShell.bonusTier}` : slot && `title.feature.${slot}`);
	const url = $derived(id ? assetUrl(id) : undefined);
	const high = $derived(props.rect.height * (props.upright ? 0.17 : 0.14));
</script>

{#if url}
	{#key url}<img src={url} alt="" draggable="false" style:height="{high}px" style:left="{props.rect.left + props.rect.width / 2}px" style:top="{props.upright ? props.rect.top + props.rect.height * 1.045 : props.rect.top - props.rect.height * 0.048}px" />{/key}
{/if}

<style>
	img {
		position: absolute;
		transform: translate(-50%, -50%);
		max-width: calc(var(--board-width) * 0.62);
		object-fit: contain;
		pointer-events: none;
		z-index: 2;
		filter: drop-shadow(0 3px 0 rgba(20, 8, 6, 0.55));
		animation: drop 380ms cubic-bezier(0.2, 1.4, 0.4, 1) both;
	}
	@keyframes drop {
		from { opacity: 0; transform: translate(-50%, -50%) scale(1.5); }
	}
</style>
