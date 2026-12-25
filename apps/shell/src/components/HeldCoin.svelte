<script lang="ts">
	// Captain Squawk: a gold coin held on its cell through the free spins. It stands on its own plate
	// over the spinning reel; a new one drops in with a bounce.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { BaseSprite, Container, Rectangle, Sprite, Text } from 'pixi-svelte';

	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import { coinLabel, COIN_TEXT } from '../game/coins';
	import { stateShellDerived } from '../shell/stateShell.svelte';
	import { stateGame } from '../game/stateGame.svelte';
	import { game } from '../game/gameConfig';
	import { idleClock, idlePose } from '../game/idle.svelte';
	import { liveFrames, liveMs, liveScale } from '../game/liveSymbols';

	type Props = { coin: { reel: number; row: number; prize: number; isNew: boolean } };
	const props: Props = $props();

	const appear = new Tween(props.coin.isNew ? 0 : 1);

	// it lives like the coins on the reels: a gentle bob, its glint clip now and then on its own timer,
	// as it drops in, and at every grab
	const glint = liveFrames('C');
	const spin = liveFrames('C2');
	let frames = $state.raw(glint);
	const clip = new Tween(-1);
	const frame = $derived(frames && clip.current >= 0 ? frames[Math.min(frames.length - 1, Math.floor(clip.current))] : undefined);
	const shine = async (other = false) => {
		if (!glint || clip.current >= 0) return;
		frames = other && spin ? spin : glint;
		await clip.set(0, { duration: 0 });
		await clip.set(frames.length - 0.001, { duration: liveMs(frames === spin && spin ? 'C2' : 'C') * stateShellDerived.pace() });
		clip.set(-1, { duration: 0 });
	};
	const offset = Math.random() * 20;
	const pose = $derived(idlePose(game.idle?.C, idleClock.now + offset));
	let shineSeen = stateGame.coinShine;
	$effect(() => {
		const count = stateGame.coinShine;
		if (count === shineSeen) return;
		shineSeen = count;
		shine();
	});
	onMount(() => {
		if (props.coin.isNew) appear.set(1, { duration: 420 * stateShellDerived.pace(), easing: backOut }).then(() => shine(true));
		let timer: ReturnType<typeof setTimeout>;
		const next = () => {
			timer = setTimeout(() => {
				shine(Math.random() < 0.6);
				next();
			}, 4000 + Math.random() * 5000);
		};
		next();
		return () => clearTimeout(timer);
	});
	const x = $derived(getSymbolX(props.coin.reel));
	const y = $derived((props.coin.row - 0.5) * SYMBOL_SIZE);
</script>

<Rectangle
	{x}
	{y}
	anchor={0.5}
	width={SYMBOL_SIZE * 0.9}
	height={SYMBOL_SIZE * 0.9}
	borderRadius={SYMBOL_SIZE * 0.16}
	backgroundColor={0x2a1606}
	backgroundAlpha={Math.min(1, appear.current * 2) * 0.92}
	borderColor={0xf2b53a}
	borderWidth={4}
	borderAlpha={0.6 * Math.min(1, appear.current)}
/>
<Container {x} y={y - (1 - Math.min(1, appear.current)) * SYMBOL_SIZE * 0.5 + pose.y * SYMBOL_SIZE} scale={{ x: appear.current * pose.scaleX, y: appear.current * pose.scaleY }} rotation={pose.rotation}>
	<Sprite key="symbol.C" anchor={0.5} width={SYMBOL_SIZE} height={SYMBOL_SIZE} alpha={frame ? 0 : 1} />
	{#if frames}
		<BaseSprite texture={frame ?? frames[0]} anchor={0.5} width={SYMBOL_SIZE * liveScale()} height={SYMBOL_SIZE * liveScale()} alpha={frame ? 1 : 0} />
	{/if}
	<Text anchor={0.5} y={SYMBOL_SIZE * 0.3} text={coinLabel(props.coin.prize)} style={COIN_TEXT(SYMBOL_SIZE)} />
</Container>
