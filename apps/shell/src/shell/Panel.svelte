<script lang="ts">
	// Shared frame for anything that opens over the game: a dimmed scrim, a
	// titled plate and a close button. Escape and a click on the scrim close it.
	import type { Snippet } from 'svelte';

	import { audio } from './audio';

	type Props = { title: string; onclose: () => void; wide?: boolean; children: Snippet };

	const props: Props = $props();

	const close = () => {
		audio.play('sfx.click');
		props.onclose();
	};
</script>

<svelte:window onkeydown={(event) => event.key === 'Escape' && close()} />

<div
	class="scrim"
	role="presentation"
	onclick={(event) => event.target === event.currentTarget && close()}
>
	<section class="panel plate" class:wide={props.wide} role="dialog" aria-modal="true" aria-label={props.title}>
		<header>
			<h2 class="display">{props.title}</h2>
			<button class="close" aria-label="Close" onclick={close}>
				<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
			</button>
		</header>
		<div class="body">
			{@render props.children()}
		</div>
	</section>
</div>

<style>
	.panel {
		display: flex;
		flex-direction: column;
		width: min(calc(680 * var(--u)), 94vw);
		max-height: 94vh;
		animation: dnl-rise 220ms ease both;
	}

	.panel.wide {
		width: min(calc(1180 * var(--u)), 96vw);
	}

	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: calc(18 * var(--u)) calc(22 * var(--u)) calc(6 * var(--u)) calc(30 * var(--u));
	}

	h2 {
		margin: 0;
		font-size: calc(34 * var(--u));
	}

	.close {
		display: grid;
		place-items: center;
		width: calc(48 * var(--u));
		height: calc(48 * var(--u));
		border-radius: 50%;
		background: rgba(255, 255, 255, 0.07);
	}

	.close:hover {
		background: rgba(255, 255, 255, 0.16);
	}

	svg {
		width: calc(22 * var(--u));
		height: calc(22 * var(--u));
		fill: none;
		stroke: currentColor;
		stroke-width: 2.4;
		stroke-linecap: round;
	}

	.body {
		padding: calc(12 * var(--u)) calc(30 * var(--u)) calc(28 * var(--u));
		overflow-y: auto;
	}
</style>
