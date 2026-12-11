<script lang="ts">
	// Step 4 of the bonus flow, and any large win in the main game. The amount
	// counts up and the banner climbs through the tiers as it passes each
	// threshold; gold sparkles twinkle over the lightly dimmed board. One press finishes
	// the count, a second moves on. Turbo does not shorten a banner.
	import { onMount } from 'svelte';

	import { assetUrl } from '../game/assets';
	import type { WinTier } from '../game/gameTypes';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney, bookAmountToMultiple } from './format';
	import { audio } from './audio';
	import PaintedNumber from './PaintedNumber.svelte';

	type Props = { overlay: Extract<Overlay, { type: 'banner' }> };
	const props: Props = $props();

	const COUNT_MS: Record<WinTier, number> = {
		nice: 2200,
		amazing: 3200,
		epic: 4400,
		mega: 5600,
		insane: 7000,
		max: 8500,
	};
	const HOLD_MS = 1600;

	let counted = $state(0);
	let done = $state(false);
	let frame = 0;
	let holdTimeout: ReturnType<typeof setTimeout> | undefined;

	const target = props.overlay.amount;
	const duration = COUNT_MS[props.overlay.tier];
	const tier = $derived(
		done ? props.overlay.tier : (stateShellDerived.tierForMultiple(bookAmountToMultiple(counted)) ?? 'nice'),
	);
	const lettering = $derived(assetUrl(`banner.${tier}`));

	// gold sparkles twinkle around the lettering; the board stays visible behind
	const pieces = Array.from({ length: 26 }, (_, index) => ({
		left: 6 + ((index * 37) % 88),
		top: 14 + ((index * 53) % 66),
		delay: (index * 173) % 2200,
		life: 1100 + ((index * 311) % 1100),
		size: 18 + ((index * 29) % 34),
	}));

	const finish = () => {
		if (done) return;
		cancelAnimationFrame(frame);
		counted = target;
		done = true;
		audio.stop('sfx.countup');
		audio.play('sfx.countend');
		holdTimeout = setTimeout(() => stateShellDerived.dismissOverlay(), HOLD_MS);
	};

	const press = () => {
		if (!done) return finish();
		clearTimeout(holdTimeout);
		stateShellDerived.dismissOverlay();
	};

	onMount(() => {
		const startedAt = performance.now();
		audio.play(['insane', 'max'].includes(props.overlay.tier) ? 'stinger.maxwin' : 'stinger.bigwin');
		audio.play('sfx.countup');
		const tick = (now: number) => {
			const progress = Math.min(1, (now - startedAt) / duration);
			// ease-out: fast at first, slowing into the total
			counted = target * (1 - Math.pow(1 - progress, 2.2));
			if (progress >= 1) finish();
			else frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);

		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(holdTimeout);
			audio.stop('sfx.countup');
		};
	});
</script>

<svelte:window onkeydown={(event) => (event.code === 'Space' || event.key === 'Enter') && press()} />

<button class="scrim banner" data-tier={tier} onclick={press} aria-label="Win {formatMoney(bookAmountToMoney(target))}">
	<div class="confetti" aria-hidden="true">
		{#each pieces as piece}
			<i
				style:left="{piece.left}%"
				style:top="{piece.top}%"
				style:width="calc({piece.size} * var(--u))"
				style:animation-delay="{piece.delay}ms"
				style:animation-duration="{piece.life}ms"
			></i>
		{/each}
	</div>

	<div class="inner">
		{#key tier}
			{#if lettering}
				<img class="lettering" src={lettering} alt={tier} draggable="false" />
			{:else}
				<h2 class="display">{tier === 'max' ? 'Max win' : tier}</h2>
			{/if}
		{/key}
		<strong class="amount" class:done><PaintedNumber text={formatMoney(bookAmountToMoney(counted))} height="calc(96 * var(--u))" /></strong>
	</div>
</button>

<style>
	.banner {
		width: 100%;
		height: 100%;
		background: radial-gradient(ellipse at center, rgba(5, 3, 7, 0.34) 0%, rgba(5, 3, 7, 0.6) 80%);
	}

	.inner {
		position: relative;
		filter: drop-shadow(0 calc(10 * var(--u)) calc(26 * var(--u)) rgba(0, 0, 0, 0.75));
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.lettering,
	h2 {
		animation: slam 420ms cubic-bezier(0.2, 1.4, 0.4, 1) both;
	}

	.lettering {
		width: calc(820 * var(--u));
		max-width: 92vw;
		height: auto;
	}

	h2 {
		margin: 0;
		font-size: calc(120 * var(--u));
		line-height: 1.1;
	}

	.amount {
		font-size: calc(104 * var(--u));
		line-height: 1.1;
		font-variant-numeric: tabular-nums;
	}

	.amount.done {
		animation: land 360ms ease;
	}

	.confetti {
		position: absolute;
		inset: 0;
		overflow: hidden;
		pointer-events: none;
	}

	.confetti i {
		position: absolute;
		aspect-ratio: 1;
		background: radial-gradient(circle, #fff 0 8%, #ffe9a6 14%, rgba(255, 214, 110, 0) 60%);
		clip-path: polygon(50% 0, 58% 42%, 100% 50%, 58% 58%, 50% 100%, 42% 58%, 0 50%, 42% 42%);
		opacity: 0;
		animation: twinkle ease-in-out infinite both;
	}

	@keyframes twinkle {
		0%,
		100% {
			opacity: 0;
			transform: scale(0.2) rotate(0deg);
		}
		50% {
			opacity: 1;
			transform: scale(1) rotate(45deg);
		}
	}

	@keyframes slam {
		from {
			opacity: 0;
			transform: scale(1.7);
		}
		to {
			opacity: 1;
			transform: none;
		}
	}

	@keyframes land {
		40% {
			transform: scale(1.12);
		}
	}
</style>
