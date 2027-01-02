<script lang="ts">
	// A symbol is one painting, optionally split into up to three layers
	// (base, mid, front). A win swells the layers by different amounts, which
	// gives the painting depth without frame-by-frame animation.
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut, sineInOut } from 'svelte/easing';
	import { BaseSprite, Circle, Container, Sprite, Text, Rectangle } from 'pixi-svelte';

	import { hasAsset } from '../game/assets';
	import { SYMBOL_SIZE, WILD_BADGE } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { stateShell, stateShellDerived } from '../shell/stateShell.svelte';
	import { game } from '../game/gameConfig';
	import { idleClock, idlePose, softer, waveHop } from '../game/idle.svelte';
	import { reactBits, reactPose } from '../game/react';
	import { landBits, landPose, LAND_MS } from '../game/land';
	import { liveFrames, liveMs, liveScale } from '../game/liveSymbols';
	import { stateGame } from '../game/stateGame.svelte';
	import RigSymbol from './RigSymbol.svelte';
	import { rigFor } from '../game/rigs';
	import { coinLabel, COIN_TEXT } from '../game/coins';

	type Props = { state: SymbolState; rawSymbol: RawSymbol; /** how far along the board it stands, for the hop that runs over it */ place?: number; oncomplete?: () => void };

	const props: Props = $props();

	const key = $derived(`symbol.${props.rawSymbol.name}`);
	// the plate under a high symbol, as a share of its cell (game.plates.size); a gap is left so it never meets the frame
	const plate = game.plates?.size ?? 0.95;
	// which plate a symbol sits on: the main set (game.plates) or one of game.plates.sets (lows on their own plate, Dec 2026)
	const plateFor = (name: string) => {
		const p = game.plates;
		if (!p) return null;
		if (p.symbols.includes(name)) return p;
		return p.sets?.find((set) => set.symbols.includes(name)) ?? null;
	};
	const ps = $derived(plateFor(props.rawSymbol.name));
	const platesOn = $derived(Boolean(ps) && !(props.rawSymbol.name === 'W' && stateGame.thunderMult));
	const pc = $derived<{ fill: number; rim: number; glow: number; flat?: boolean }>(ps ?? game.plates ?? { fill: 0, rim: 0, glow: 0 });
	// game.symbolSize: the wild and the bonus bigger than their cell, quiet lows smaller
	const big = $derived(SYMBOL_SIZE * (game.symbolSize?.[props.rawSymbol.name] ?? 1));
	const pop = new Tween(0);

	// At rest the symbol makes its own small movement, out of step with its neighbours.
	const offset = Math.random() * 20;
	const resting = $derived(props.state === 'static' || props.state === 'postWinStatic');
	const calm = $derived(softer(idlePose(resting ? game.idle?.[props.rawSymbol.name] : undefined, idleClock.now + offset, game.idleLevel), game.idleGain));
	const wave = $derived(game.idleWave && resting && props.place !== undefined ? softer(waveHop(idleClock.now, props.place), game.idleGain) : undefined);
	const pose = $derived({ rotation: calm.rotation, x: calm.x ?? 0, scaleX: calm.scaleX * (wave?.scaleX ?? 1), scaleY: calm.scaleY * (wave?.scaleY ?? 1), y: calm.y + (wave?.y ?? 0) });

	// A living symbol plays its own hand-drawn clip on a win in place of the swell.
	const frames = $derived(liveFrames(props.rawSymbol.name));
	// how it arrives (game.landing)
	const landing = $derived(game.landing?.[props.rawSymbol.name]);
	const arrive = new Tween(0, { duration: 0 });
	const thud = $derived(landPose(landing, arrive.current));
	const kicked = $derived(landing && arrive.current > 0 && (props.rawSymbol.wild || props.rawSymbol.scatter || props.rawSymbol.name.startsWith('H')) ? landBits(arrive.current, offset) : []);
	// a second clip of its own (game.liveSymbols.clips '<id>2') for landing and resting, so it does not make one move for everything
	const more = $derived(liveFrames(`${props.rawSymbol.name}2`));
	let second = $state(false);
	const shown = $derived(second && more ? more : frames);
	const clip = new Tween(-1);
	const frame = $derived(shown && clip.current >= 0 ? shown[Math.min(shown.length - 1, Math.floor(clip.current))] : undefined);

	// A live rig (game.rigs): its own win, landing and pastime, posed for every frame the screen shows
	const rig = $derived(game.rigs && stateGame.rigsReady ? rigFor(props.rawSymbol) : undefined);
	let rigClip = $state('static');
	let rigSpeed = $state(1);
	let rigTurn = 0;
	const rigPlay = async (name: string, seconds: number, pace: number) => {
		const mine = (rigTurn += 1);
		const slow = Math.max(0.3, pace);
		rigClip = 'static';
		await Promise.resolve();
		if (mine !== rigTurn) return;
		rigSpeed = 1 / slow;
		rigClip = name;
		await new Promise((resolve) => setTimeout(resolve, seconds * 1000 * slow));
		if (mine === rigTurn) rigClip = 'static';
	};

	// Without a clip each symbol still has a move of its own (game.react)
	const reacts = $derived(frames ? undefined : game.react?.[props.rawSymbol.name]);
	const act = new Tween(0, { duration: 0 });
	const move = $derived(reactPose(reacts, act.current));
	const bits = $derived(reactBits(reacts, act.current, offset));

	// the symbol that grabs (Captain Squawk) is the star of the board: bigger than its neighbours at rest, and it grows out over them
	// for the whole of its win, not just a swell at the start (Dylan, 28 Dec 2026: "needs a huge lift")
	const star = $derived(Boolean(game.grabbers?.includes(props.rawSymbol.name)));

	const playWin = async () => {
		const pace = stateShell.special && !stateShell.hurry ? 1 : stateShellDerived.pace();
		if (rig) {
			pop.set(1, { duration: 200 * pace, easing: cubicOut }).then(() => pop.set(0, { duration: 500 * pace, delay: 700 * pace, easing: sineInOut }));
			await rigPlay('win', 1.7, pace);
			props.oncomplete?.();
			return;
		}
		if (frames) {
			second = false;
			await clip.set(0, { duration: 0 });
			await Promise.all([
				clip.set(frames.length - 0.001, { duration: liveMs(props.rawSymbol.name) * pace }),
				pop.set(1, { duration: 200 * pace, easing: cubicOut }).then(() => pop.set(0, { duration: (star ? 500 : 900) * pace, delay: star ? 1150 * pace : 0, easing: sineInOut })),
			]);
			clip.set(-1, { duration: 0 });
			props.oncomplete?.();
			return;
		}
		if (reacts) {
			await act.set(0, { duration: 0 });
			await Promise.all([
				act.set(1, { duration: 980 * pace }),
				pop.set(1, { duration: 180 * pace, easing: cubicOut }).then(() => pop.set(0, { duration: 780 * pace, easing: sineInOut })),
			]);
			act.set(0, { duration: 0 });
			props.oncomplete?.();
			return;
		}
		await pop.set(1, { duration: 220 * pace, easing: cubicOut });
		await pop.set(0.35, { duration: 200 * pace, easing: sineInOut });
		await pop.set(1, { duration: 200 * pace, easing: sineInOut });
		await pop.set(0, { duration: 240 * pace, easing: sineInOut });
		props.oncomplete?.();
	};

	// (other symbols in liveAtRest move less often than the coins, so the board is alive but never all moving)
	// A coin (game.liveAtRest) plays its clip on its own now and then while it rests, and every coin on show
	// flashes it at each of Squawk's grabs (stateGame.coinShine), just before it flies.
	const shine = async (other = false, calmly = false) => {
		if (rig) return void (rigClip === 'static' && rigPlay('pass', 2.4, 1));
		if (!frames || clip.current >= 0) return;
		second = other && Boolean(more);
		await clip.set(0, { duration: 0 });
		await clip.set((shown ?? frames).length - 0.001, { duration: liveMs(second ? `${props.rawSymbol.name}2` : props.rawSymbol.name) * (calmly ? 1 : stateShellDerived.pace()) });
		clip.set(-1, { duration: 0 });
	};
	const atRest = $derived(Boolean(game.liveAtRest?.includes(props.rawSymbol.name)));
	$effect(() => {
		if (!atRest || !resting) return;
		let timer: ReturnType<typeof setTimeout>;
		const next = () => {
			timer = setTimeout(() => {
				shine(Math.random() < 0.6);
				next();
			}, props.rawSymbol.prize || game.grabbers?.includes(props.rawSymbol.name) ? 4000 + Math.random() * 5000 : (game.liveRest?.[0] ?? 3500) + Math.random() * ((game.liveRest?.[1] ?? 14000) - (game.liveRest?.[0] ?? 3500)));
		};
		next();
		return () => clearTimeout(timer);
	});
	// game.liveIdle: every symbol does its own little act (its second clip) soon after it lands and every couple of seconds after that,
	// each in its own time, so somebody on the board is always up to something (Dylan, 29 Dec 2026)
	$effect(() => {
		if (!game.liveIdle || !resting || (!more && !rig)) return;
		let timer: ReturnType<typeof setTimeout>;
		const next = (wait: number) => {
			timer = setTimeout(() => {
				if (!document.hidden) void shine(true, true);
				next(rig ? 7000 + Math.random() * 9000 : liveMs(`${props.rawSymbol.name}2`) + 300 + Math.random() * 1500);
			}, wait);
		};
		next(rig ? 1200 + Math.random() * 9000 : 200 + Math.random() * 1500);
		return () => clearTimeout(timer);
	});
	// As a spin comes to rest with nothing won, one symbol in five plays its clip there and then (stateGame.settled), so the
	// board answers every spin and not only a win. Before this a symbol waited 5 s or more at rest for its first move, which
	// a player who keeps spinning never saw (Dylan, 29 Dec 2026: "symbols feel stiff").
	let settledSeen = stateGame.settled;
	$effect(() => {
		const count = stateGame.settled;
		if (count === settledSeen) return;
		settledSeen = count;
		if (!atRest || !resting || Math.random() > 0.2) return;
		const timer = setTimeout(() => shine(Math.random() < 0.6), Math.random() * 450);
		return () => clearTimeout(timer);
	});
	let shineSeen = stateGame.coinShine;
	$effect(() => {
		const count = stateGame.coinShine;
		if (count === shineSeen) return;
		shineSeen = count;
		if (props.rawSymbol.prize || game.grabbers?.includes(props.rawSymbol.name)) shine(!props.rawSymbol.prize);
	});

	// Wilds and bonus symbols announce themselves with a short bump when they land.
	const bump = new Tween(0);
	const swell = $derived((star ? 1.16 : 1) * (1 + (star ? 0.42 * pop.current : frame || rig ? (rig ? 0.16 * pop.current : game.polish?.bigWins ? 0.26 * pop.current : 0.1 * pop.current) : reacts ? 0 : 0.14 * pop.current) + 0.16 * bump.current));
	const playLand = async () => {
		if (rig) {
			await rigPlay('land', 0.5, stateShellDerived.pace());
			if (props.state === 'land') props.oncomplete?.();
			return;
		}
		// a symbol in game.liveOnLand plays its clip as it lands (Captain Squawk arriving on the reel)
		if (game.liveOnLand?.includes(props.rawSymbol.name)) shine(props.rawSymbol.scatter);
		if (landing) {
			await arrive.set(0, { duration: 0 });
			await arrive.set(1, { duration: LAND_MS * Math.max(0.6, stateShellDerived.pace()) });
			arrive.set(0, { duration: 0 });
		} else if (props.rawSymbol.wild || props.rawSymbol.scatter) {
			const pace = stateShellDerived.pace();
			await bump.set(1, { duration: 110 * pace, easing: cubicOut });
			await bump.set(0, { duration: 190 * pace, easing: sineInOut });
		}
		// a symbol that was asked to win while it was still landing (the last bonus symbol of a trigger) must
		// not end that win with its landing's finish
		if (props.state === 'land') props.oncomplete?.();
	};

	// Burnt to a crisp by the goat's lightning: the symbol chars, shakes, shrinks and crumbles in embers.
	const crisp = new Tween(0);
	$effect(() => {
		if (props.rawSymbol.crisp) crisp.set(1, { duration: 300 * stateShellDerived.pace() });
		else crisp.set(0, { duration: 0 });
	});
	const c = $derived(crisp.current);
	const char = $derived.by(() => {
		// white to scorched orange to charcoal
		const k = Math.min(1, c * 1.6);
		const r = Math.round(255 - (255 - 70) * k);
		const g = Math.round(255 - (255 - 40) * k);
		const b = Math.round(255 - (255 - 25) * k);
		return (r << 16) | (g << 8) | b;
	});
	const embers = Array.from({ length: 9 }, (_, index) => ({ angle: (index / 9) * Math.PI * 2 + Math.random() * 0.5, reach: 0.35 + Math.random() * 0.3, size: 0.04 + Math.random() * 0.04 }));

	let mounted = false;
	onMount(() => {
		mounted = true;
		if (props.state === 'win') playWin();
		else if (props.state === 'land') playLand();
	});

	$effect(() => {
		const state = props.state;
		if (!mounted) return;
		if (state === 'land') playLand();
	});
</script>

<!-- (game.plates.size: the plate's share of the cell, 0.95 unless set) -->
<!-- A soft halo behind a winning symbol, in place of a box around it. -->
<!-- a living symbol carries its own glow in its clip -->
{#if pop.current > 0 && !frames && !rig}
	{#each [1.3, 1.2, 1.1, 1.0, 0.9, 0.8, 0.7] as size}
		<Rectangle
			anchor={0.5}
			width={SYMBOL_SIZE * size}
			height={SYMBOL_SIZE * size}
			borderRadius={SYMBOL_SIZE}
			backgroundColor={0xfff0c8}
			backgroundAlpha={0.045 * Math.min(1, pop.current * 2)}
		/>
	{/each}
{/if}

<!-- the high symbols sit on a gold-rimmed plate so they out-rank the lows (game.plates); lows may have their own (game.plates.sets) -->
<!-- always mounted, shown or hidden: a plate block mounted later (a bat or bonus cell turning into a high or low)
     was added on top of the symbol, so the symbol only showed faintly through it (Dylan, Vampire Husband, Dec 2026) -->
{#if game.plates}
	<Rectangle
		alpha={platesOn ? 1 : 0}
		anchor={0.5}
		width={SYMBOL_SIZE * plate}
		height={SYMBOL_SIZE * plate}
		borderRadius={SYMBOL_SIZE * 0.17 * (plate / 0.95)}
		backgroundColor={pc.fill}
		backgroundAlpha={0.92}
		borderColor={pc.rim}
		borderWidth={SYMBOL_SIZE * (pc.flat ? 0.022 : 0.045) * (plate / 0.95)}
	/>
	<Rectangle
		alpha={platesOn && !pc.flat ? 1 : 0}
		anchor={0.5}
		width={SYMBOL_SIZE * (plate - 0.13)}
		height={SYMBOL_SIZE * (plate - 0.13)}
		borderRadius={SYMBOL_SIZE * 0.12 * (plate / 0.95)}
		backgroundColor={pc.glow}
		backgroundAlpha={0.22 + 0.25 * pop.current}
		borderColor={pc.rim}
		borderWidth={SYMBOL_SIZE * 0.012}
		borderAlpha={0.5}
	/>
{/if}

<!-- a sticky thunder hammer keeps the plate it rode in on while the reels spun under it -->
{#if props.rawSymbol.name === 'W' && stateGame.thunderMult}
	<Rectangle
		anchor={0.5}
		width={SYMBOL_SIZE * 0.94}
		height={SYMBOL_SIZE * 0.94}
		borderRadius={SYMBOL_SIZE * 0.16}
		backgroundColor={0x0e1830}
		borderColor={0x6fc4ff}
		borderWidth={4}
		borderAlpha={0.55}
	/>
{/if}

{#if c > 0}
	{#each embers as ember}
		<Circle
			anchor={0.5}
			x={Math.cos(ember.angle) * ember.reach * SYMBOL_SIZE * c}
			y={Math.sin(ember.angle) * ember.reach * SYMBOL_SIZE * c - c * c * SYMBOL_SIZE * 0.15}
			diameter={SYMBOL_SIZE * ember.size * (1 - c * 0.5)}
			backgroundColor={c < 0.5 ? 0xffd25a : 0xff6a1a}
			backgroundAlpha={Math.min(1, c * 4) * (1 - c)}
		/>
	{/each}
{/if}

<Container
	scale={{ x: swell * pose.scaleX * move.scaleX * thud.scaleX * (1 - 0.45 * c * c), y: swell * pose.scaleY * move.scaleY * thud.scaleY * (1 - 0.45 * c * c) }}
	x={(pose.x + move.x + thud.x) * SYMBOL_SIZE}
	rotation={pose.rotation + move.rotation + thud.rotation + (c > 0 ? Math.sin(c * 40) * 0.12 * (1 - c) : 0)}
	y={(pose.y + move.y + thud.y) * SYMBOL_SIZE}
	alpha={1 - Math.max(0, c - 0.55) / 0.45}
>
	<!-- both stay mounted: the clip's frame shows over the picture's place while it plays -->
	{#if rig}
		{#key rig}<RigSymbol data={rig} clip={rigClip} speed={rigSpeed} size={big * game.rigs!.scale} />{/key}
	{:else}
		<Sprite {key} anchor={0.5} width={big} height={big} alpha={frame ? 0 : 1} tint={char} />
	{/if}
	{#if frames}
		<BaseSprite texture={frame ?? frames[0]} anchor={0.5} width={big * liveScale(second && more ? `${props.rawSymbol.name}2` : props.rawSymbol.name)} height={big * liveScale(second && more ? `${props.rawSymbol.name}2` : props.rawSymbol.name)} alpha={frame ? 1 : 0} />
	{/if}
	{#if !frame && hasAsset(`${key}.mid`)}
		<Sprite
			key={`${key}.mid`}
			anchor={0.5}
			width={SYMBOL_SIZE * (1 + 0.05 * pop.current)}
			height={SYMBOL_SIZE * (1 + 0.05 * pop.current)}
		/>
	{/if}
	{#if !frame && hasAsset(`${key}.front`)}
		<Sprite
			key={`${key}.front`}
			anchor={0.5}
			width={SYMBOL_SIZE * (1 + 0.11 * pop.current)}
			height={SYMBOL_SIZE * (1 + 0.11 * pop.current)}
		/>
	{/if}
	{#if props.rawSymbol.prize}
		<!-- Captain Squawk: a gold coin shows what it is worth at this bet -->
		<Text anchor={0.5} y={SYMBOL_SIZE * 0.3} text={coinLabel(props.rawSymbol.prize)} style={COIN_TEXT(SYMBOL_SIZE)} />
	{/if}
	{#if props.rawSymbol.multiplier && props.rawSymbol.multiplier > 1 && game.wildBadge}
		<!-- game.wildBadge: the number on a bold round badge in the corner, where the spots show theirs (SpotMark.svelte) -->
		{@const m = props.rawSymbol.multiplier}
		<Container x={SYMBOL_SIZE * (0.5 - WILD_BADGE / 2 - 0.01)} y={-SYMBOL_SIZE * (0.5 - WILD_BADGE / 2 - 0.01)} scale={1 + 0.3 * bump.current}>
			<Circle anchor={0.5} diameter={SYMBOL_SIZE * WILD_BADGE} backgroundColor={m >= 6 ? 0xe0208c : m >= 4 ? 0xf09a10 : 0x3f9e1c} borderColor={0xffffff} borderWidth={4.5} />
			<Text anchor={0.5} text={`x${m}`} style={{ fontFamily: 'Titan One', fontSize: SYMBOL_SIZE * WILD_BADGE * (m > 9 ? 0.47 : 0.58), fill: 0xffffff, stroke: { color: 0x250a33, width: 6, join: 'round' } }} />
		</Container>
	{:else if props.rawSymbol.multiplier && props.rawSymbol.multiplier > 1}
		<Text
			anchor={0.5}
			y={SYMBOL_SIZE * 0.26}
			text={`x${props.rawSymbol.multiplier}`}
			style={{
				fontFamily: 'Cinzel',
				fontWeight: '900',
				fontSize: SYMBOL_SIZE * 0.3,
				fill: 0xfff3c4,
				stroke: { color: 0x1a0a05, width: 6 },
			}}
		/>
	{/if}
</Container>

{#each [...bits, ...kicked] as bit}
	<Circle anchor={0.5} x={bit.x * SYMBOL_SIZE} y={bit.y * SYMBOL_SIZE} diameter={bit.size * SYMBOL_SIZE} backgroundColor={bit.color} backgroundAlpha={bit.alpha} />
{/each}
