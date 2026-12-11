import { createApp } from 'pixi-svelte';

import { pixiAssets } from './assets';

export const { stateApp } = createApp({ assets: pixiAssets });
