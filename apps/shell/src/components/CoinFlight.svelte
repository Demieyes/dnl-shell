<script lang="ts">
	// Captain Squawk: one gold coin flying from its cell into the parrot that grabbed it.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicIn } from 'svelte/easing';
	import { Container, Sprite } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { stateShellDerived } from '../shell/stateShell.svelte';

	type Props = { flight: { from: { reel: number; row: number }; to: { reel: number; row: number }; delay: number } };
	const props: Props = $props();

	const p = new Tween(0);
	onMount(() => {
		const pace = stateShellDerived.pace();
		setTimeout(() => p.set(1, { duration: 380 * pace, easing: cubicIn }), props.flight.delay * pace);
	});
	const fx = $derived(getSymbolX(props.flight.from.reel));
	const fy = $derived((props.flight.from.row - 0.5) * SYMBOL_SIZE);
	const tx = $derived(getSymbolX(props.flight.to.reel));
	const ty = $derived((props.flight.to.row - 0.5) * SYMBOL_SIZE);
	// an arc up and over, shrinking into the parrot
	const t = $derived(p.current);
</script>

{#if t > 0 && t < 1}
	<Container x={fx + (tx - fx) * t} y={fy + (ty - fy) * t - Math.sin(Math.PI * t) * SYMBOL_SIZE * 0.6} scale={1 - 0.55 * t} rotation={t * 6}>
		<Sprite key="symbol.C" anchor={0.5} width={SYMBOL_SIZE * 0.7} height={SYMBOL_SIZE * 0.7} />
	</Container>
{/if}
