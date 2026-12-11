<script lang="ts">
	// Step 4 of the bonus flow, and any large win in the main game. The amount
	// counts up and the banner climbs through the tiers as it passes each
	// threshold; the game's own symbols fall as confetti. One press finishes
	// the count, a second moves on. Turbo does not shorten a banner.
	import { onMount } from 'svelte';

	import { assetUrl } from '../game/assets';
	import { symbolIds } from '../game/gameConfig';
	import type { WinTier } from '../game/gameTypes';
	import { stateShellDerived, type Overlay } from './stateShell.svelte';
	import { formatMoney, bookAmountToMoney, bookAmountToMultiple } from './format';
	import { audio } from './audio';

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

	const confetti = symbolIds
		.map((id) => assetUrl(`symbol.${id}`))
		.filter((url): url is string => Boolean(url));
	const pieces = Array.from({ length: 22 }, (_, index) => ({
		src: confetti[index % Math.max(confetti.length, 1)],
		left: (index * 37) % 100,
		delay: (index * 173) % 2600,
		fall: 2600 + ((index * 311) % 1800),
		size: 46 + ((index * 29) % 44),
		spin: index % 2 ? 1 : -1,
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
			{#if piece.src}
				<img
					src={piece.src}
					alt=""
					draggable="false"
					style:left="{piece.left}%"
					style:width="calc({piece.size} * var(--u))"
					style:animation-delay="{piece.delay}ms"
					style:animation-duration="{piece.fall}ms"
					style:--spin={piece.spin}
				/>
			{/if}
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
		<strong class="amount display" class:done>{formatMoney(bookAmountToMoney(counted))}</strong>
	</div>
</button>

<style>
	.banner {
		width: 100%;
		height: 100%;
		background: radial-gradient(ellipse at center, rgba(5, 3, 7, 0.55) 0%, rgba(5, 3, 7, 0.88) 75%);
	}

	.inner {
		position: relative;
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

	.confetti img {
		position: absolute;
		top: -14%;
		height: auto;
		animation: fall linear infinite both;
	}

	@keyframes fall {
		from {
			transform: translateY(0) rotate(0deg);
		}
		to {
			transform: translateY(125vh) rotate(calc(var(--spin) * 300deg));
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
