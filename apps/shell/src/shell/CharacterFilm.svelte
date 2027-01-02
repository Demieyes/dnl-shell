<script lang="ts">
	// The character on one canvas (game.character.film). Her clips are ordinary video, colour on the left and the cut-out as grey on the
	// right (source/tools/make_films.py), put together by a small shader. Why not video with transparency: browsers decode that on the
	// processor, two pictures a frame, beside the game; and a clip put on by swapping elements shows a gap whenever one is slow to start.
	// (Dylan, 31 Dec 2026: "she still has some random lag in her animation for example if I click her")
	//   - every clip waits decoded on its first frame, and is never wound back while it can be seen
	//   - the last picture stays up until the next clip has one, so there is never a gap
	//   - nobody is ever mixed out of two poses, which shows double (Ribbit Ronin, 1 Jan 2027: "fluctuations or blurring, breaking of
	//     animation"). From his rest he moves into the clip's first pose, bent there by film/home.webp (source/tools/make_films.py home());
	//     a clip that has ended fades into the next with both standing still in the same pose; anything else is a plain cut with a little give
	//   - at rest she plays 'rest' (always near her standing pose, so anything can begin at once); 'hair', her longer look about, only
	//     comes when nothing has been played for a while, and is finished quicker as soon as something is
	import { onMount } from 'svelte';
	import { fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { getContext } from '../game/context';
	import { stateShell, stateShellDerived, clipClock, moveClock, sprayClock, characterFilm } from './stateShell.svelte';

	const { onfail, onready }: { onfail: () => void; onready?: () => void } = $props();
	const context = getContext();
	// (a game whose big moves need room round him films on a larger canvas: game.character.filmSize, one of its clips' two halves)
	const [W, H] = game.character?.filmSize ?? [720, 1280];
	type Name = string;
	/** his own clips for the game's named moves: the board waits for them, so they come first */
	const moves = Object.entries(game.moves ?? {}).filter(([, look]) => look.windMs).map(([id]) => id);
	/** the films this game has, the ones wanted first at the front */
	const has = (name: Name) => Boolean(fileUrl(`character/film/${name === 'rest2' ? 'rest' : name}.mp4`) ?? fileUrl(`character/film/${name === 'rest2' ? 'rest' : name}.webm`));
	const ORDER = (['rest', 'spray', 'slash', 'smallwin', 'tease', 'teaseout', 'rest2', 'win', 'letdown', 'bonus', 'bigwin', 'hair', ...(game.character?.extras ?? [])] as Name[]).filter((name, i, all) => all.indexOf(name) === i && has(name));
	ORDER.splice(1, 0, ...moves.filter(has));
	/** his many pastimes are not all kept waiting (a phone only holds so many films at once): one is fetched as it is asked for, and let go after */
	const LAZY = new Set(ORDER.filter((name) => /^idle\d$/.test(name) && !game.character?.spinBeats?.includes(name as never)));
	/** the film for what the game asks: his win stands in for a small win he has no film of, his tease for a look-up */
	const filmFor = (clip: string): Name => (has(clip) ? clip : clip === 'smallwin' ? 'win' : clip === 'anticipate' ? 'tease' : clip);
	/** left alone this long at rest, she looks about */
	const ALONE = 5200;

	let host: HTMLDivElement;
	let canvas: HTMLCanvasElement;
	let fetchFilm: ((name: Name) => void) | undefined;
	let put: ((name: Name, fade?: number, from?: number) => void) | undefined;
	let now: Name = 'rest';
	let asked = '';

	onMount(() => {
		const gl = canvas.getContext('webgl', { alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: true, antialias: false, powerPreference: 'high-performance' });
		const kind = document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"') ? 'mp4' : 'webm';
		if (!gl || !fileUrl(`character/film/rest.${kind}`)) return onfail();
		const shader = (type: number, text: string) => {
			const s = gl.createShader(type)!;
			gl.shaderSource(s, text);
			gl.compileShader(s);
			return s;
		};
		const program = gl.createProgram()!;
		gl.attachShader(program, shader(gl.VERTEX_SHADER, 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0.,1.);}'));
		// (half a texel in from the seam, so the colour never bleeds into the cut-out)
		// (highp: with less, a phone is up to a pixel out in where it reads the picture, and his ink lines go soft)
		gl.attachShader(program, shader(gl.FRAGMENT_SHADER, `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 v;uniform sampler2D a;uniform sampler2D b;uniform sampler2D c;uniform float k;uniform float cell;
vec4 at(sampler2D t,vec2 p){float x=clamp(p.x,.001,.999)*.5;float m=clamp((texture2D(t,vec2(x+.5,p.y)).g-.03)/.94,0.,1.);return vec4(min(texture2D(t,vec2(x,p.y)).rgb,vec3(m)),m);}
void main(){
if(k>=1.)gl_FragColor=at(b,v);
else if(cell<0.)gl_FragColor=mix(at(a,v),at(b,v),k);
else{vec2 q=(vec2(mod(cell,8.),floor(cell/8.))+clamp(v,vec2(.007,.004),vec2(.993,.996)))/vec2(8.,5.);vec2 f=(texture2D(c,q).rg-.5)*96./vec2(720.,1280.);gl_FragColor=mix(at(a,v+k*f),at(b,v-(1.-k)*f),k);}
}`));
		gl.linkProgram(program);
		if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return onfail();
		gl.useProgram(program);
		gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
		gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
		gl.enableVertexAttribArray(0);
		gl.bindAttribLocation(program, 0, 'p');
		gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
		gl.uniform1i(gl.getUniformLocation(program, 'a'), 0);
		gl.uniform1i(gl.getUniformLocation(program, 'b'), 1);
		gl.uniform1i(gl.getUniformLocation(program, 'c'), 2);
		const mixAt = gl.getUniformLocation(program, 'k');
		const cellAt = gl.getUniformLocation(program, 'cell');
		/** the way from any moment of the rest into a clip (40 cells, one for every third picture) */
		let home = false;
		/** which of them this hand-over goes by, -1: none */
		let cell = -1;
		const homeUrl = fileUrl('character/film/home.webp');
		if (homeUrl) {
			const image = new Image();
			image.onload = () => {
				const texture = gl.createTexture();
				gl.activeTexture(gl.TEXTURE2);
				gl.bindTexture(gl.TEXTURE_2D, texture);
				for (const [key, value] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, key, value);
				gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
				home = true;
			};
			image.src = homeUrl;
		}

		type Film = { video: HTMLVideoElement; texture: WebGLTexture; at: number; drawn: boolean; /** counts the pictures the video has shown (where the browser tells) */ fresh: number };
		const films = {} as Record<Name, Film>;
		let told = false;
		for (const name of ORDER) {
			const video = document.createElement('video');
			Object.assign(video, { muted: true, playsInline: true, preload: name === 'rest' ? 'auto' : 'none', src: fileUrl(`character/film/${name === 'rest2' ? 'rest' : name}.${kind}`)! });
			video.setAttribute('muted', '');
			video.setAttribute('playsinline', '');
			host.append(video);
			const texture = gl.createTexture()!;
			gl.bindTexture(gl.TEXTURE_2D, texture);
			for (const [key, value] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, key, value);
			films[name] = { video, texture, at: -1, drawn: false, fresh: 1 };
			// only a new picture is taken from the video: 24 or 48 a second, not one for every frame the screen shows
			const film = films[name];
			if ('requestVideoFrameCallback' in video) {
				const seen = () => { film.fresh += 1; video.requestVideoFrameCallback(seen); };
				video.requestVideoFrameCallback(seen);
				told = true;
			}
		}
		films.rest.video.addEventListener('error', () => onfail());
		// one after another, the ones wanted first at the front
		let coming = 1;
		const next = () => {
			while (LAZY.has(ORDER[coming])) coming += 1;
			if (coming >= ORDER.length) return;
			const { video } = films[ORDER[coming++]];
			const go = () => { clearTimeout(patience); next(); };
			const patience = setTimeout(go, 8000);
			video.addEventListener('canplaythrough', go, { once: true });
			video.preload = 'auto';
			video.load();
		};
		if (films.rest.video.readyState >= 3) next();
		else films.rest.video.addEventListener('canplaythrough', next, { once: true });

		const ready = (name: Name) => Boolean(films[name]) && films[name].video.readyState >= 2;
		let was: Name | undefined;
		let fadeFrom = 0;
		let fadeFor = 0;
		/** the new clip stands on its first picture until the fade into it is done */
		let holding = false;
		let restSince = performance.now();
		put = (name, fade = 100, from = 0) => {
			if (name === 'rest' && now === 'rest') name = 'rest2';
			if (!ready(name) || name === now) return;
			// (one still fading out from the swap before this one goes at once)
			if (was && was !== now) away(was);
			const resting = now.startsWith('rest') && (name.startsWith('rest') || name === 'hair');
			const apart = now === 'tease' ? name !== 'teaseout' || films.tease.video.currentTime < 0.7 : !now.startsWith('rest') && (characterFilm.away?.() ?? 0) > 150;
			const rested = now.startsWith('rest') && !resting;
			cell = -1;
			if (rested && home) {
				fade = 130;
				films[now].video.pause();
				cell = Math.min(39, Math.round((films[now].video.currentTime * 24) / 3));
			} else if (apart) {
				fade = 0;
				canvas.animate([{ transform: 'scale(1.025, 0.975)' }, { transform: 'scale(0.995, 1.005)', offset: 0.6 }, { transform: 'none' }], { duration: 190, easing: 'ease-out' });
			}
			holding = !resting && !from && fade > 0;
			was = films[now].drawn ? now : undefined;
			if (name.startsWith('rest') && !now.startsWith('rest')) restSince = performance.now();
			now = name;
			if (moves.includes(name)) moveClock.id = name;
			fadeFrom = 0;
			fadeFor = fade;
			films[name].video.playbackRate = 1;
			if (from && from < films[name].video.duration - 0.2) films[name].video.currentTime = from;
			if (!holding) void films[name].video.play().catch(() => undefined);
		};
		/** wound back out of sight, so it stands on its first frame for the next time */
		const away = (name: Name) => {
			const { video } = films[name];
			video.pause();
			if (video.currentTime > 0) video.currentTime = 0;
			films[name].at = -1;
			films[name].drawn = false;
			if (LAZY.has(name)) { video.preload = 'none'; video.load(); }
		};
		fetchFilm = (name) => {
			const { video } = films[name] ?? {};
			if (!video || video.preload === 'auto') return;
			video.preload = 'auto';
			video.load();
		};
		let changed = true;
		const load = (name: Name, unit: number) => {
			const film = films[name];
			gl.activeTexture(gl.TEXTURE0 + unit);
			gl.bindTexture(gl.TEXTURE_2D, film.texture);
			const { video } = film;
			const at = told ? film.fresh : Math.floor(video.currentTime * 48 + 0.01);
			if (video.readyState < 2 || video.seeking || (film.drawn && film.at === at)) return film.drawn;
			gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, video);
			film.at = at;
			changed = true;
			return (film.drawn = true);
		};
		const rate = (video: HTMLVideoElement, want: number) => {
			if (Math.abs(video.playbackRate - want) > 0.05) video.playbackRate = want;
		};
		const left = () => films[now].video.duration - films[now].video.currentTime;
		characterFilm.on = true;
		characterFilm.name = () => now;
		// how far she is from her standing pose: 0 at rest; seconds do for the others, whose ends stand in it
		characterFilm.away = () => (now.startsWith('rest') || (now === 'smallwin' && !game.character?.bigMoves) ? 0 : Math.max(0, left() * 1000));
		moveClock.ready = (id) => (id in films ? ready(id as Name) : undefined);
		clipClock.canHold = false;
		clipClock.now = () => films[now].video.currentTime * 1000;
		// how far he is into a move, so what it does to the board comes on his own hit
		moveClock.now = () => (moves.includes(now) ? films[now].video.currentTime * 1000 : undefined);
		sprayClock.now = () => (now === 'spray' || now === 'slash' ? films[now].video.currentTime : 0);

		let frame = 0;
		let first = true;
		const draw = (time: number) => {
			frame = requestAnimationFrame(draw);
			const { video } = films[now];
			if (holding && !was) {
				holding = false;
				void video.play().catch(() => undefined);
			}
			// ---- how fast, and what comes after ----
			const busy = !context.stateXstateDerived.isIdle() || Boolean(stateShell.overlay);
			if (busy) restSince = time;
			if (now === 'hair') rate(video, busy ? 2 : 1);
			else if (now === 'spray') {
				const pace = Math.min(2, 1 / Math.max(0.5, stateShellDerived.pace()));
				const hold = game.nozzle!.hold[1] - 0.12;
				// (she keeps the pose for as long as there is water)
				if (stateShell.spraying && video.currentTime > hold) { if (!video.paused) video.pause(); }
				else {
					if (video.paused && !holding) void video.play().catch(() => undefined);
					rate(video, stateShell.spraying ? pace : Math.max(1.35, pace));
				}
			} else if (now === 'slash') {
				// he stands in his strike for as long as there are cuts to make
				if (stateShell.slashing && video.currentTime * 1000 >= (game.slash?.hold ?? 0)) { if (!video.paused) video.pause(); }
				else {
					if (video.paused && !holding) void video.play().catch(() => undefined);
					rate(video, stateShell.slashing ? 1 / Math.max(0.55, stateShellDerived.pace()) : busy ? 1.25 : 1);
				}
			} else if (now === 'bigwin' || now === 'win' || now === 'grab' || now === 'letdown' || now === 'teaseout') rate(video, stateShell.clipRush ? 1.6 : 1);
			else if (moves.includes(now)) rate(video, stateShell.hurry ? 1.8 : stateShell.turbo ? 1.18 : 1);
			else if (game.character?.spinBeats?.includes(now as never)) rate(video, stateShell.clipRush ? 1.8 : 1);
			else rate(video, 1);
			const over = video.ended || (video.duration > 0 && left() < 0.05);
			if (over) {
				if (now.startsWith('rest')) put!(time - restSince > ALONE && ready('hair') && !busy && stateShell.screen === 'game' ? 'hair' : now === 'rest' ? 'rest2' : 'rest', 60);
				else if (now === 'hair' || now === 'teaseout') put!('rest');
				else if (now === 'tease') put!('teaseout');
				else {
					stateShellDerived.clipEnded();
					if (!now.startsWith('rest')) put!('rest');
				}
			}
			// ---- the picture ----
			const wide = Math.min(W, Math.round(canvas.clientWidth * Math.min(devicePixelRatio, 3))) || W;
			if (Math.abs(canvas.width - wide) > 2) {
				canvas.width = wide;
				canvas.height = Math.round((wide * H) / W);
				gl.viewport(0, 0, canvas.width, canvas.height);
				changed = true;
			}
			const here = load(now, 1);
			if (here && !fadeFrom) fadeFrom = time;
			let k = fadeFor ? Math.min(1, (time - fadeFrom) / fadeFor) : 1;
			if (cell >= 0) k = k * k * (3 - 2 * k);
			if (!here) {
				if (!was) return;
				k = 0;
			}
			if (was && k < 1) load(was, 0);
			if (changed || was) {
				gl.uniform1f(mixAt, was ? k : 1);
				gl.uniform1f(cellAt, cell);
				gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
				changed = false;
			}
			if (first && here) {
				first = false;
				onready?.();
			}
			if (was && here && k >= 1) {
				away(was);
				was = undefined;
			}
		};
		void films.rest.video.play().catch(() => undefined);
		frame = requestAnimationFrame(draw);
		const lost = () => onfail();
		canvas.addEventListener('webglcontextlost', lost);
		return () => {
			cancelAnimationFrame(frame);
			canvas.removeEventListener('webglcontextlost', lost);
			characterFilm.on = false;
			characterFilm.away = undefined;
			for (const { video } of Object.values(films)) { video.pause(); video.removeAttribute('src'); video.load(); }
			gl.getExtension('WEBGL_lose_context')?.loseContext();
		};
	});

	/** Starts a clip, or waits up to a second for one that is still on its way and joins it where it would be by then. One that never comes is
	 *  given up, so he is not left waiting for it (Ribbit Ronin, 1 Jan 2027: asked for as the game opened, he stood still for good). */
	const begin = (asks: Name, since: number) => {
		if (stateShell.characterClip !== asks || !put) return;
		const clip = filmFor(asks);
		const late = performance.now() - since;
		const idler = LAZY.has(clip);
		if (idler) fetchFilm?.(clip);
		put(clip, characterFilm.away?.() ? 80 : 110, late > 60 && !idler ? late / 1000 : 0);
		if (now === clip) return;
		if (late < (idler ? 4000 : 1000)) requestAnimationFrame(() => begin(asks, since));
		else stateShellDerived.clipEnded();
	};
	// what the game asks for (stateShell calmly)
	$effect(() => {
		const clip = stateShell.characterClip;
		if (clip === asked) return;
		const before = asked;
		asked = clip;
		if (!before || !put) return;
		if (clip === 'idle') {
			if (before === 'tease' && now === 'tease') put('teaseout', 110);
			else if (now === filmFor(before)) put('rest', 110);
		} else begin(clip as Name, performance.now());
	});
</script>

<div class="films" bind:this={host} aria-hidden="true"></div>
<canvas bind:this={canvas} width={W} height={H}></canvas>

<style>
	/* (kept in the page and as good as unseen: some browsers stop a video that is not) */
	.films { position: absolute; left: 50%; bottom: 0; width: 2px; height: 2px; overflow: hidden; opacity: 0.01; pointer-events: none; }
	.films :global(video) { position: absolute; width: 2px; height: 2px; }
	canvas { position: absolute; left: 0; bottom: 0; width: 100%; height: auto; transform-origin: 50% 95%; }
</style>
