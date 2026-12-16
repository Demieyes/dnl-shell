<script lang="ts">
	// The board's snow (board.winFx 'snow'): one layer of pooled sprites, moved by the app's ticker (game/snowFx.ts).
	import { onMount } from 'svelte';
	import { getContextApp, getContextParent } from 'pixi-svelte';

	import { mountSnowFx } from '../game/snowFx';
	import { stateShell } from '../shell/stateShell.svelte';

	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		const fx = mountSnowFx(pixi.renderer, pixi.ticker, () => stateShell.skipping);
		parent.parent.addChild(fx.layer);
		return () => {
			fx.layer.destroy({ children: true });
			fx.destroy();
		};
	});
</script>
