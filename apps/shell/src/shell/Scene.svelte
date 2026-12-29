<script lang="ts">
	// The setting behind the reels. Step 3 of the bonus flow is this component
	// cross-fading from the base scene to the bonus scene.
	import { getContext } from '../game/context';
	import { assetUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { stateShell } from './stateShell.svelte';
	import Life from './Life.svelte';
	import FarmLife from './FarmLife.svelte';
	import SceneLife from './SceneLife.svelte';

	const context = getContext();
	const portrait = $derived(context.stateLayoutDerived.layoutType() === 'portrait');
	const base = $derived(assetUrl(portrait ? 'background.base.portrait' : 'background.base'));
	const bonus = $derived(assetUrl(portrait ? 'background.bonus.portrait' : 'background.bonus'));

	// a slow phone can reach the bonus before its picture has: the base scene stays up until it is there, never black
	let ready = $state('');
	const night = $derived(stateShell.scene === 'bonus' && Boolean(bonus) && ready === bonus);

	// The scene drifts a few pixels with the pointer.
	let dx = $state(0);
	let dy = $state(0);
	const onpointermove = (event: PointerEvent) => {
		if (event.pointerType !== 'mouse') return;
		dx = (event.clientX / window.innerWidth - 0.5) * -14;
		dy = (event.clientY / window.innerHeight - 0.5) * -10;
	};
</script>

<svelte:window {onpointermove} />

<!-- game.polish.backgroundBlur: the scene is softly blurred so the board stands out (Engine reviewer, Dec 2026) -->
<div class="scene" style:transform="translate({dx}px, {dy}px) scale(1.03)" style:--soften={game.polish?.backgroundBlur ? `blur(${game.polish.backgroundBlur}vmin)` : 'none'}>
	{#if base}<img src={base} alt="" class:show={!night} draggable="false" />{/if}
	{#if bonus && stateShell.screen !== 'loading'}<img src={bonus} alt="" class:show={night} onload={() => (ready = bonus)} draggable="false" />{/if}
	{#if game.sceneLife && base}<SceneLife src={base} bonus={game.sceneLife.same ? undefined : bonus} {portrait} />{/if}
	{#if game.sceneShade && stateShell.screen !== 'loading'}<div class="shade" style:background={night ? game.sceneShade[1] : game.sceneShade[0]}></div>{/if}
	<Life layer="back" />
	{#if game.farm}<FarmLife {portrait} {night} />{/if}
</div>

<style>
	/* game.sceneShade: a plain dark layer (a CSS filter here cost 35 ms a frame while spinning, 28 Dec 2026) */
	.shade {
		position: absolute;
		inset: 0;
		transition: background 900ms ease;
	}

	.scene {
		position: absolute;
		inset: 0;
		background: #07060a;
		transition: transform 500ms ease-out;
	}

	img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		filter: var(--soften);
		opacity: 0;
		transition: opacity 900ms ease;
	}

	img.show {
		opacity: 1;
	}
</style>
