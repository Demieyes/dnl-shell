<script lang="ts" module>
	// Numbers on the board drawn with the game's painted sheet (ui/digits.png, cuts in game.digits), so the small wins
	// on the reels match the big win cards. `canPaint` is false for a text with a character the sheet does not have.
	import { Assets, Texture, Rectangle } from 'pixi.js';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	const map = game.digits;
	// (filming intro clips: no amounts of money on the board, tools/film-game.mjs NO_MONEY)
	const noMoney = import.meta.env.DEV && typeof window !== 'undefined' && '__noMoney' in window;
	const cut = $state<{ made?: Record<string, Texture> }>({});
	const url = map ? assetUrl('ui.digits') : undefined;
	if (url && map && typeof window !== 'undefined')
		Assets.load(url).then((sheet: Texture) => { cut.made = Object.fromEntries(Object.entries(map.glyphs).map(([c, [x, y, w, h]]) => [c, new Texture({ source: sheet.source, frame: new Rectangle(x, y, w, h) })])); }).catch(() => undefined);
	export const canPaint = (text: string) => Boolean(cut.made) && [...text].every((c) => c === ' ' || c === '\u00a0' || map?.glyphs[c]);
	/** how wide a text comes out, as a share of its height */
	export const paintedWidth = (text: string) => [...text].reduce((sum, c) => sum + (map?.glyphs[c]?.[2] ?? 40) - 5, 0) / (map?.height ?? 1);
</script>

<script lang="ts">
	import { Container, BaseSprite } from 'pixi-svelte';
	type Props = { text: string; x: number; y: number; height: number; scale?: number; alpha?: number };
	const props: Props = $props();
	const unit = $derived(props.height / (map?.height ?? 1));
	const glyphs = $derived.by(() => {
		let at = (-paintedWidth(props.text) * (map?.height ?? 1)) / 2;
		return [...props.text].map((c) => { const g = map?.glyphs[c]; const here = at; at += (g?.[2] ?? 40) - 5; return { c, g, at: here }; });
	});
</script>

<Container x={props.x} y={props.y} scale={(props.scale ?? 1) * unit} alpha={noMoney && !props.text.startsWith('x') ? 0 : (props.alpha ?? 1)}>
	{#each glyphs as glyph, i (i)}
		{#if glyph.g && cut.made}<BaseSprite texture={cut.made[glyph.c]} x={glyph.at} y={glyph.g[1] - (map?.height ?? 0) / 2} />{/if}
	{/each}
</Container>
