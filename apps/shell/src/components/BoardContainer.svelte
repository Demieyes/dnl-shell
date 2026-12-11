<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';

	type Props = { children: Snippet };

	const props: Props = $props();
	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
</script>

<Container x={layout.x} y={layout.y} scale={layout.scale} pivot={layout.pivot}>
	{@render props.children()}
</Container>
