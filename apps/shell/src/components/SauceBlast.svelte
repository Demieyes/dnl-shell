<script lang="ts">
	// board.calmWin.blast: the winners' explosions (game/sauceBlast.ts): `splats` is the layer on the board
	// under every symbol, without it the layer over the winners where the flash, the chunks and the bits fly.
	import { onMount } from 'svelte';
	import { Container } from 'pixi.js';
	import { getContextApp, getContextParent } from 'pixi-svelte';
	import { mountBlasts, mountSplats } from '../game/sauceBlast';

	const { splats = false }: { splats?: boolean } = $props();
	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		const layer = new Container();
		parent.parent.addChild(layer);
		const stop = splats ? mountSplats(layer) : mountBlasts(layer, pixi.ticker);
		return () => {
			stop();
			layer.destroy({ children: true });
		};
	});
</script>
