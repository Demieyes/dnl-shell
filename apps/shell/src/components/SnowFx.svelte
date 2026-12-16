<script lang="ts">
	// The board's snow (board.winFx 'snow'): one layer of pooled sprites, moved by the app's ticker (game/snowFx.ts).
	import { onMount } from 'svelte';
	import { getContextApp, getContextParent } from 'pixi-svelte';

	import type { Texture } from 'pixi.js';
	import { mountSnowFx } from '../game/snowFx';
	import { stateShell } from '../shell/stateShell.svelte';

	const app = getContextApp();
	const parent = getContextParent();

	onMount(() => {
		const pixi = app.stateApp.pixiApplication;
		if (!pixi) return;
		// the symbol pictures, so winners can break into their own pieces of ice (game/iceShatter.ts)
		const loaded = () => (app.stateApp.loadedAssets ?? {}) as Record<string, unknown>;
		const fx = mountSnowFx(pixi.renderer, pixi.ticker, () => stateShell.skipping, {
			find: (name) => loaded()[`symbol.${name}`] as Texture | undefined,
			names: () => Object.keys(loaded()).filter((key) => key.startsWith('symbol.')).map((key) => key.slice(7)),
		});
		parent.parent.addChild(fx.layer);
		return () => {
			fx.layer.destroy({ children: true });
			fx.destroy();
		};
	});
</script>
