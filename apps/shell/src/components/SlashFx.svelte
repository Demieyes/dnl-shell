<script lang="ts">
	// Ribbit Ronin: the cuts, over the symbols (game/slashFx.ts)
	import { onMount } from 'svelte';
	import { Container } from 'pixi.js';
	import { getContextApp, getContextParent } from 'pixi-svelte';
	import { mountSlash } from '../game/slashFx';

	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		const layer = new Container();
		parent.parent.addChild(layer);
		const stop = mountSlash(layer, pixi.ticker);
		return () => {
			stop();
			layer.destroy({ children: true });
		};
	});
</script>
