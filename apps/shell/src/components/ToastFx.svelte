<script lang="ts">
	// Seven Dead Husbands: the drops of poison, over the symbols (game/toastFx.ts)
	import { onMount } from 'svelte';
	import { Container } from 'pixi.js';
	import { getContextApp, getContextParent } from 'pixi-svelte';
	import { mountToast } from '../game/toastFx';

	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		const layer = new Container();
		parent.parent.addChild(layer);
		const stop = mountToast(layer, pixi.ticker);
		return () => {
			stop();
			layer.destroy({ children: true });
		};
	});
</script>
