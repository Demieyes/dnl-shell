<script lang="ts">
	// The game's logo, never standing still (a studio rule): every logo breathes and a shine runs across it
	// now and then; a game can add its own life (game.logoLife): a fire strip burning behind it and sparks
	// rising off it. Used in the corner of the game and on the intro card. Sizing comes from the parent:
	// the logo fills the width it is given.
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import Bolts from './Bolts.svelte';

	const logo = assetUrl('title.logo');
	const lifeOf = game.logoLife;
	const flames = lifeOf?.flames;
	const flameSrc = flames ? fileUrl(flames.src) : undefined;
	// flame crowns cut from the logo (game.logoLife.tips), each flickering up from its base over the painted one
	const tips = (lifeOf?.tips ?? []).map((tip, index) => ({
		src: fileUrl(tip.src),
		left: tip.box[0] * 100,
		top: tip.box[1] * 100,
		width: (tip.box[2] - tip.box[0]) * 100,
		height: (tip.box[3] - tip.box[1]) * 100,
		time: [1.15, 0.95, 1.3, 1.05][index % 4],
		delay: -[0, 0.41, 0.83, 0.27][index % 4],
	}));
	const glints = (lifeOf?.glints ?? []).map(([x, y], index, all) => ({ x, y, delay: (index / all.length) * 3.2, size: [1, 0.75, 0.9][index % 3] }));
	const sparks = (lifeOf?.sparks ?? []).flatMap(([x, y], index) =>
		[0, 1].map((k) => ({ x, y, delay: -(index * 0.7 + k * 1.3), drift: (index % 2 ? 1 : -1) * (150 + k * 130), time: 1.9 + ((index + k) % 3) * 0.35 })),
	);
	// the fire strip keeps its own shape: as wide as its box, standing on the box's bottom edge
	const flameBox = flames && {
		left: flames.box[0] * 100,
		width: (flames.box[2] - flames.box[0]) * 100,
		bottom: (1 - flames.box[3]) * 100,
		aspect: flames.size[0] / flames.size[1],
		time: flames.frames / (flames.fps ?? 14),
	};
</script>

{#if logo}
	<span class="art" class:sway={lifeOf?.sway} role="img" aria-label={game.title}>
		{#if flameBox && flameSrc}
			<span class="flames" style:left="{flameBox.left}%" style:width="{flameBox.width}%" style:bottom="{flameBox.bottom}%" style:aspect-ratio={flameBox.aspect}>
				<img src={flameSrc} alt="" draggable="false" style:width="{flames!.frames * 100}%" style:--frames={flames!.frames} style:animation-duration="{flameBox.time}s" />
			</span>
		{/if}
		<span class="breathe">
			<img class="logo" src={logo} alt="" draggable="false" />
			<Bolts asset="title.logo" />
			{#each tips as tip}
				{#if tip.src}
					<img class="tip" src={tip.src} alt="" draggable="false" style:left="{tip.left}%" style:top="{tip.top}%" style:width="{tip.width}%" style:height="{tip.height}%" style:animation-duration="{tip.time}s" style:animation-delay="{tip.delay}s" />
				{/if}
			{/each}
			<span class="shine" style:-webkit-mask-image="url({logo})" style:mask-image="url({logo})"><i></i></span>
		</span>
		{#each glints as glint}
			<i class="glint" style:left="{glint.x * 100}%" style:top="{glint.y * 100}%" style:--s={glint.size} style:animation-delay="{glint.delay}s"></i>
		{/each}
		{#each sparks as spark}
			<i class="spark" style:left="{spark.x * 100}%" style:top="{spark.y * 100}%" style:--drift="{spark.drift}%" style:animation-duration="{spark.time}s" style:animation-delay="{spark.delay}s"></i>
		{/each}
	</span>
{:else}
	<span class="display">{game.title}</span>
{/if}

<style>
	.art {
		position: relative;
		display: block;
		width: 100%;
	}

	.breathe {
		position: relative;
		display: block;
		transform-origin: 50% 60%;
		animation: breathe 3.4s ease-in-out infinite alternate;
	}
	@keyframes breathe {
		from { transform: scale(1) rotate(-0.5deg); }
		to { transform: scale(1.035) rotate(0.5deg); }
	}

	.logo {
		display: block;
		width: 100%;
		height: auto;
	}

	/* a flame crown of the logo licking upwards: only ever its own size or taller and wider, from its base, so
	   the painted crown under it stays hidden; an uneven beat so the four never pulse together */
	.tip {
		position: absolute;
		max-width: none;
		pointer-events: none;
		transform-origin: 50% 100%;
		animation: lick ease-in-out infinite;
	}
	@keyframes lick {
		0% { transform: scale(1, 1) skewX(0deg); }
		17% { transform: scale(1.03, 1.14) skewX(-2.5deg); }
		31% { transform: scale(1.01, 1.04) skewX(1deg); }
		52% { transform: scale(1.04, 1.19) skewX(2.5deg); }
		68% { transform: scale(1.01, 1.06) skewX(-1deg); }
		84% { transform: scale(1.03, 1.12) skewX(-2deg); }
		100% { transform: scale(1, 1) skewX(0deg); }
	}

	/* a band of light crossing the logo every few seconds, only where the logo is */
	.shine {
		position: absolute;
		inset: 0;
		overflow: hidden;
		-webkit-mask-size: 100% 100%;
		mask-size: 100% 100%;
		pointer-events: none;
	}
	.shine i {
		position: absolute;
		top: -20%;
		bottom: -20%;
		left: 0;
		width: 22%;
		background: linear-gradient(100deg, transparent 0%, rgba(255, 255, 255, 0.55) 50%, transparent 100%);
		transform: translateX(-150%) skewX(-12deg);
		animation: shine 4.8s ease-in-out infinite;
	}
	@keyframes shine {
		0%, 58% { transform: translateX(-150%) skewX(-12deg); }
		82%, 100% { transform: translateX(560%) skewX(-12deg); }
	}

	/* the game's fire behind the logo: a sprite strip stepped by moving it */
	.flames {
		position: absolute;
		overflow: hidden;
		pointer-events: none;
		-webkit-mask-image: linear-gradient(to right, transparent, #000 18%, #000 82%, transparent);
		mask-image: linear-gradient(to right, transparent, #000 18%, #000 82%, transparent);
	}
	.flames img {
		position: absolute;
		left: 0;
		top: 0;
		height: 100%;
		max-width: none;
		animation: logo-burn steps(var(--frames)) infinite;
	}
	@keyframes logo-burn {
		from { transform: translateX(0); }
		to { transform: translateX(-100%); }
	}

	.spark {
		position: absolute;
		width: 1.6%;
		aspect-ratio: 1;
		border-radius: 50%;
		background: radial-gradient(circle, #fff6c8 0%, #ffb12e 45%, rgba(255, 90, 20, 0) 75%);
		animation: spark ease-out infinite;
		pointer-events: none;
	}
	@keyframes spark {
		0% { transform: translate(0, 0) scale(1); opacity: 0; }
		10% { opacity: 1; }
		100% { transform: translate(var(--drift), -1100%) scale(0.3); opacity: 0; }
	}

	.sway { transform-origin: 50% 4%; animation: logo-sway 4.6s ease-in-out infinite alternate; }
	@keyframes logo-sway {
		from { transform: rotate(-1.4deg); }
		to { transform: rotate(1.4deg); }
	}
	.glint {
		position: absolute;
		width: calc(11% * var(--s));
		aspect-ratio: 1;
		margin: calc(-5.5% * var(--s)) 0 0 calc(-5.5% * var(--s));
		background: radial-gradient(circle, #fff 0 8%, rgba(255, 244, 200, 0.9) 14%, rgba(255, 214, 110, 0) 34%),
			linear-gradient(90deg, transparent 47%, #fffbe8 49% 51%, transparent 53%),
			linear-gradient(0deg, transparent 47%, #fffbe8 49% 51%, transparent 53%);
		-webkit-mask: radial-gradient(circle, #000 0 30%, transparent 50%);
		mask: radial-gradient(circle, #000 0 30%, transparent 50%);
		opacity: 0;
		animation: glint 3.2s ease-in-out infinite;
		pointer-events: none;
		mix-blend-mode: screen;
	}
	@keyframes glint {
		0%, 70%, 100% { opacity: 0; transform: scale(0.2) rotate(0deg); }
		80% { opacity: 1; transform: scale(1) rotate(45deg); }
		90% { opacity: 0.6; transform: scale(0.7) rotate(80deg); }
	}

	.display {
		font-size: calc(40 * var(--u, 1px));
	}
</style>
