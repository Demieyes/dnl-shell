<script lang="ts">
	// Full Service: the Pressure Wash's layer over the symbols (game/washFx.ts)
	import { onMount } from 'svelte';
	import { Container } from 'pixi.js';
	import { getContextApp, getContextParent } from 'pixi-svelte';
	import { mountWash } from '../game/washFx';

	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		const layer = new Container();
		parent.parent.addChild(layer);
		const stop = mountWash(layer, pixi.renderer, pixi.ticker);
		return () => {
			stop();
			layer.destroy({ children: true });
		};
	});
</script>
