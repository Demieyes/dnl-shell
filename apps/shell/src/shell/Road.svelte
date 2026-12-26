<script lang="ts">
	// Gear Jammer's scene (game.road): the truck drives at the player and the highway runs away behind it. One WebGL canvas
	// draws the painted day and night scenes with moving asphalt, lane dashes and sand laid over them in perspective, then the
	// roadside, speed lines, smoke and exhaust flames; the cab is a picture on top that bounces with the road. On an upright
	// screen the cab stands under the board, which is its trailer; on a wide one it drives beside the board.
	// Without WebGL the still scene behind (Scene.svelte) stays, and the cab still bounces.
	import { onMount, untrack } from 'svelte';

	import { getContext } from '../game/context';
	import { game, numReels } from '../game/gameConfig';
	import { boardMarks } from '../game/stateTumble.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import { fileUrl } from '../game/assets';
	import { stateRoad, roadGoal, rush, rushing } from '../game/road.svelte';
	import { stateShell, stateShellDerived } from './stateShell.svelte';
	import { noAlphaVideo } from './preload';

	const { rect }: { rect: { left: number; top: number; width: number; height: number } } = $props();
	const road = game.road!;
	const context = getContext();
	const type = $derived(context.stateLayoutDerived.layoutType());
	const size = $derived(context.stateLayoutDerived.canvasSizes());
	const upright = $derived(type === 'portrait' || type === 'tablet');
	const frame = game.frameArt!;
	const rail = $derived(((frame.size[1] - frame.window[1] - frame.window[3]) / frame.window[3]) * rect.height);
	// the picture is 1170 x 867: the truck is its left 898, the trucker leans out of the side window on the right
	const ASPECT = 1170 / 867;
	const TRUCK = 449 / 1170; // the truck's own middle

	/** where the cab stands, in screen pixels */
	const cab = $derived.by(() => {
		if (upright) {
			const width = rect.width * (type === 'tablet' ? 0.74 : 1.03);
			return { width, height: width / ASPECT, left: rect.left + (rect.width - width) / 2, top: rect.top + rect.height + rail - 2 };
		}
		const from = rect.left + rect.width * 1.055;
		const room = size.width - from;
		const width = Math.min(room * 0.9, size.height * 0.64 * ASPECT);
		return { width, height: width / ASPECT, left: from + (room - width) * 0.35, top: size.height * 0.9 - width / ASPECT };
	});
	/** the horizon and the point everything runs to */
	const horizon = $derived(upright ? rect.top + rect.height * 1.0 : size.height * 0.5);
	const middle = $derived(cab.left + cab.width * TRUCK);

	// the roof of the cab in the board's own pixels: horn blasts and chains start there
	$effect(() => {
		const k = (SYMBOL_SIZE * numReels) / rect.width;
		boardMarks.cab = { x: (middle - rect.left) * k, y: (cab.top + cab.height * 0.06 - rect.top) * k };
	});

	$effect(() => {
		stateRoad.cab = { ...cab };
	});
	/** while it charges at the player in the change of scene, the one on the road is that one */
	let gone = $state(false);
	const arriving = stateShell.wipe; // the charge out of the title screen: this one is only just here, and stands as the glare clears
	$effect(() => {
		if (arriving && stateShell.wipe === arriving) return;
		if (!stateShell.wipe) return void (gone = false);
		gone = true;
		const back = setTimeout(() => (gone = false), 950);
		return () => clearTimeout(back);
	});
	let canvas = $state<HTMLCanvasElement>();
	let body = $state<HTMLDivElement>();
	let working = $state(false);

	const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
	const FS = `precision highp float;
uniform sampler2D day,night,grain;uniform vec2 size;uniform vec2 far;uniform vec2 zoom;uniform float off,speed,dark,unit,rush;
void main(){
	vec2 px=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y);vec2 d=px-far;
	vec2 uv=vec2(.5+d.x/(1536.*zoom.x),.5068+d.y/(1024.*zoom.y));uv.x=1.-abs(mod(uv.x,2.)-1.);uv.y=clamp(uv.y,.001,.999);
	vec3 c=mix(texture2D(day,uv).rgb,texture2D(night,uv).rgb,dark);
	if(rush>.02){
		// foot down: the scenery streaks out from the far point, more the further out it is (the picture itself never zooms)
		vec2 dir=vec2(d.x/(1536.*zoom.x),d.y/(1024.*zoom.y));float jit=fract(sin(dot(px,vec2(12.99,78.23)))*43758.5);
		float pull=rush*.2*smoothstep(.04,.42,length(dir));vec3 sum=c;
		for(int i=1;i<7;i++){vec2 w=uv-dir*pull*(float(i)-jit)/6.;w.x=1.-abs(mod(w.x,2.)-1.);w.y=clamp(w.y,.001,.999);sum+=mix(texture2D(day,w).rgb,texture2D(night,w).rgb,dark);}
		c=sum/7.;
	}
	float dy=d.y/unit;
	if(dy>3.){
		float z=46000./dy;float u=d.x/unit/dy;float edge=2.163*zoom.x/zoom.y;
		float gx=u*.42;float s=speed*.00042;float t=0.;
		for(int i=0;i<4;i++){t+=texture2D(grain,vec2(gx,(z-off)/512.+float(i)*s)).r;}
		t=t*.25-.5;
		float near=smoothstep(20.,150.,dy);
		c*=1.+t*near*(dark>.5?1.5:1.25);
		float lane=min(abs(u/edge-.46),abs(u/edge+.46));
		float seg=mod(z-off,170.);float len=64.+min(56.,speed*1.5);
		float on=smoothstep(0.,5.,seg)*smoothstep(0.,5.,len-seg);
		float w=clamp((.034-lane)*dy*edge*unit*.5,0.,1.);
		c=mix(c,vec3(1.,.88,.6),w*on*.92*smoothstep(8.,45.,dy));
	}
	gl_FragColor=vec4(c,1.);
}`;
	const VS2 = 'attribute vec2 p;attribute vec2 t;attribute vec4 k;varying vec2 v;varying vec4 q;uniform vec2 size;void main(){v=t;q=k;gl_Position=vec4(p.x/size.x*2.-1.,1.-p.y/size.y*2.,0.,1.);}';
	// kind by the texture square: the roadside sheet, or (t.x > 1) a soft round blob
	const FS2 = 'precision mediump float;varying vec2 v;varying vec4 q;uniform sampler2D sheet;void main(){if(v.x>1.){float r=length(v-vec2(2.5,.5))*2.;float a=clamp(1.-r,0.,1.);a=a*a*(3.-2.*a);gl_FragColor=vec4(q.rgb*q.a*a,a*q.a*step(0.,q.g-.0));}else{vec4 c=texture2D(sheet,v);gl_FragColor=vec4(c.rgb*q.rgb*q.a,c.a*q.a);}}';

	onMount(() => {
		const gl = canvas?.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' });
		let stop = false;
		let raf = 0;
		let off = 0;
		let speed = 9;
		let dark = stateShell.scene === 'bonus' ? 1 : 0;
		let last = performance.now();
		let kicked = 0;
		let kickAt = -1e4;
		const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
		type Puff = { x: number; y: number; r: number; dx: number; dy: number; k: number; cold: number };
		const puffs: Puff[] = [];
		const lines: { a: number; r: number }[] = [];
		// what stands by the road: sheet square, distance across (road half-widths), where on the loop, height
		const ITEMS: [number, number, number, number][] = [[1, -1.7, 0, 1.0], [2, 1.55, 130, 0.72], [0, 1.95, 260, 1.7], [2, -1.5, 350, 0.6], [1, 1.75, 500, 0.95], [0, -2.0, 620, 1.7]];
		const LOOP = 750;

		const draw = gl ? setup(gl) : undefined;
		function setup(gl: WebGLRenderingContext) {
			const program = (vs: string, fs: string) => {
				const pr = gl.createProgram()!;
				for (const [kind, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]] as const) {
					const sh = gl.createShader(kind)!;
					gl.shaderSource(sh, src);
					gl.compileShader(sh);
					gl.attachShader(pr, sh);
				}
				gl.linkProgram(pr);
				if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) console.error('road', gl.getProgramInfoLog(pr));
				const at = new Map<string, WebGLUniformLocation | null>();
				return { pr, u: (name: string) => (at.has(name) ? at.get(name)! : (at.set(name, gl.getUniformLocation(pr, name)), at.get(name)!)) };
			};
			const texture = (unit: number, wrap: number, mips: boolean) => {
				const tex = gl.createTexture();
				gl.activeTexture(gl.TEXTURE0 + unit);
				gl.bindTexture(gl.TEXTURE_2D, tex);
				gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
				gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
				gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
				gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
			};
			let got = 0;
			const picture = (unit: number, path: string) => {
				texture(unit, gl.CLAMP_TO_EDGE, false);
				gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
				const url = fileUrl(path);
				const img = new Image();
				img.crossOrigin = 'anonymous';
				img.onload = () => {
					if (stop) return;
					gl.activeTexture(gl.TEXTURE0 + unit);
					gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, unit === 3);
					gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
					got += 1;
					if (got === 3) working = true;
				};
				if (url) img.src = url;
			};
			picture(0, road.day);
			picture(1, road.night);
			// the grain of the asphalt and sand: fine noise and soft patches, the same on every side so it can run for ever
			const N = 512;
			const g = new Float32Array(N * N);
			let seed = 7;
			const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
			for (let i = 0; i < N * N; i += 1) g[i] = (rnd() - 0.5) * 70;
			for (let n = 0; n < 420; n += 1) {
				const [cx, cy, rx, ry, k] = [rnd() * N, rnd() * N, 3 + rnd() * 16, 2 + rnd() * 9, (rnd() < 0.55 ? -1 : 1) * (20 + rnd() * 34)];
				for (let y = -Math.ceil(ry); y <= ry; y += 1)
					for (let x = -Math.ceil(rx); x <= rx; x += 1) {
						const r = (x / rx) ** 2 + (y / ry) ** 2;
						if (r < 1) g[((Math.floor(cy + y) + N) % N) * N + ((Math.floor(cx + x) + N) % N)] += k * Math.min(1, (1 - r) * 3);
					}
			}
			texture(2, gl.REPEAT, true);
			gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
			gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, N, N, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, Uint8Array.from(g, (v) => Math.max(0, Math.min(255, 127.5 + v))));
			gl.generateMipmap(gl.TEXTURE_2D);
			picture(3, road.roadside);

			const back = program(VS, FS);
			const front = program(VS2, FS2);
			const quad = gl.createBuffer();
			gl.bindBuffer(gl.ARRAY_BUFFER, quad);
			gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
			const many = gl.createBuffer();
			const MAX = 420;
			const data = new Float32Array(MAX * 6 * 8);
			let n = 0;
			const push = (x: number, y: number, tx: number, ty: number, c: number[]) => data.set([x, y, tx, ty, c[0], c[1], c[2], c[3]], n++ * 8);
			const four = (pts: number[][], tex: number[], c: number[]) => {
				if (n + 6 > MAX * 6) return;
				const [x0, y0, x1, y1] = tex;
				const v = [[...pts[0], x0, y0], [...pts[1], x1, y0], [...pts[2], x1, y1], [...pts[3], x0, y1]];
				for (const i of [0, 1, 2, 0, 2, 3]) push(v[i][0], v[i][1], v[i][2], v[i][3], c);
			};
			const box = (x: number, y: number, w: number, h: number, tex: number[], c: number[]) => four([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], tex, c);
			const BLOB = [2, 0, 3, 1];
			const flush = (add: boolean, dpr: number) => {
				if (!n) return;
				gl.useProgram(front.pr);
				gl.uniform2f(front.u('size'), canvas!.width / dpr, canvas!.height / dpr);
				gl.uniform1i(front.u('sheet'), 3);
				gl.bindBuffer(gl.ARRAY_BUFFER, many);
				gl.bufferData(gl.ARRAY_BUFFER, data.subarray(0, n * 8), gl.DYNAMIC_DRAW);
				for (const [name, count, at] of [['p', 2, 0], ['t', 2, 8], ['k', 4, 16]] as const) {
					const loc = gl.getAttribLocation(front.pr, name);
					gl.enableVertexAttribArray(loc);
					gl.vertexAttribPointer(loc, count, gl.FLOAT, false, 32, at);
				}
				gl.enable(gl.BLEND);
				gl.blendFunc(gl.ONE, add ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA);
				gl.drawArrays(gl.TRIANGLES, 0, n);
				gl.disable(gl.BLEND);
				n = 0;
			};
			return (now: number, dpr: number) => {
				const [w, h] = [Math.round(size.width * dpr), Math.round(size.height * dpr)];
				if (canvas!.width !== w || canvas!.height !== h) Object.assign(canvas!, { width: w, height: h });
				gl.viewport(0, 0, w, h);
				const unit = upright ? size.width / 720 : size.height / 900;
				const zy = Math.max(horizon / 519, (size.height - horizon) / 505) * 1.02;
				const zx = Math.max(zy * (upright ? 0.62 : 0.8), upright ? size.width / 1536 : 0);
				const slope = (2.163 * zx) / zy;
				gl.useProgram(back.pr);
				gl.bindBuffer(gl.ARRAY_BUFFER, quad);
				const p = gl.getAttribLocation(back.pr, 'p');
				gl.enableVertexAttribArray(p);
				gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
				[['day', 0], ['night', 1], ['grain', 2]].forEach(([name, i]) => gl.uniform1i(back.u(name as string), i as number));
				gl.uniform2f(back.u('size'), w, h);
				// (he swerves with his foot down, and the road swings under him)
				const swing = calm ? 0 : rushing(now) * Math.sin(now * 0.0031 + 1) * cab.width * 0.05;
				const far = middle + swing;
				gl.uniform2f(back.u('far'), far * dpr, horizon * dpr);
				gl.uniform2f(back.u('zoom'), zx * dpr, zy * dpr);
				gl.uniform1f(back.u('off'), off);
				gl.uniform1f(back.u('speed'), speed);
				gl.uniform1f(back.u('dark'), dark);
				gl.uniform1f(back.u('unit'), unit * dpr);
				gl.uniform1f(back.u('rush'), calm ? 0 : rushing(now));
				gl.drawArrays(gl.TRIANGLES, 0, 3);

				// the roadside, far things first
				const tint = [1 - 0.62 * dark, 1 - 0.58 * dark, 1 - 0.28 * dark, 1];
				for (const [cell, across, at, tall, z] of ITEMS.map(([cell, across, at, tall]) => [cell, across, at, tall, ((at + off) % LOOP) + 46]).sort((a, b) => b[4] - a[4])) {
					const dy = 46000 / z;
					const high = dy * tall * unit * 1.05;
					const wide = high / 2;
					if (high < 5 || dy * unit > size.height * 2.2) continue;
					const fade = Math.min(1, (LOOP + 46 - z) / 90);
					box(far + across * slope * dy * unit - wide / 2, horizon + dy * unit - high, wide, high, [cell / 3 + 0.002, 0.004, (cell + 1) / 3 - 0.002, 0.996], tint.map((v) => v * (v === 1 ? fade : 1)));
				}
				// speed lines run in towards the far point
				const light = dark > 0.5 ? [0.72, 0.84, 1, 0.75] : [1, 0.94, 0.82, 0.7];
				const foot = calm ? 0 : rushing(now);
				for (const line of lines) {
					const [c, s] = [Math.cos(line.a), Math.sin(line.a)];
					const [r0, r1, k] = [line.r, line.r * (1.05 + speed / 480 + foot * 0.12), Math.max(0.6, line.r / 420) * unit * (1 + foot * 2.4)];
					four([[far + c * r0 - s * k * 0.4, horizon + s * r0 + c * k * 0.4], [far + c * r1 - s * k, horizon + s * r1 + c * k], [far + c * r1 + s * k, horizon + s * r1 - c * k], [far + c * r0 + s * k * 0.4, horizon + s * r0 - c * k * 0.4]], [2.5, 0.5, 2.5, 0.5], light);
				}
				for (const puff of puffs) {
					const v = dark > 0.5 ? [0.46, 0.48, 0.68] : [0.95, 0.88, 0.84];
					box(puff.x - puff.r, puff.y - puff.r, puff.r * 2, puff.r * 2, BLOB, [...v, puff.k * 0.62]);
				}
				for (const pass of [0, 1]) {
				if (pass) flush(false, dpr);
				// flames from the stacks: orange through the bonus, blue on nitro
				const nitro = now < stateRoad.nitroUntil;
				if (dark > 0.05 || nitro || foot > 0.05)
					for (const side of [-1, 1]) {
						const [x, y] = [cab.left + cab.width * (side < 0 ? 0.083 : 0.685), cab.top + cab.height * 0.024];
						const reach = cab.width * (nitro ? 0.34 : 0.21 + foot * 0.17) * (nitro ? 1 : Math.max(dark, foot > 0.05 ? 0.35 + foot : 0));
						for (let q = 0; q < 16; q += 1) {
							const e = ((now / 1000) * 3.2 + q / 16) % 1;
							const r = cab.width * (0.075 * (1 - e) ** 0.7 + 0.016) * (nitro ? 1 : Math.min(1, Math.max(dark, foot * 2.2)) * (1 + foot * 0.35));
							const j = Math.sin(now * 0.031 + q * 2.1) * cab.width * 0.018 * e;
							const c = nitro ? [0.25 + 0.5 * (1 - e), 0.55 + 0.35 * (1 - e), 1] : [1, 0.66 - 0.44 * e, 0.27 - 0.24 * e];
							// (painted over the sky, not added to it: on the pink dusk the sum came out white)
							const [bx, by] = [x + side * e * reach - r, y + j - (upright ? 0 : e * reach * 0.4) - r + r * 0.5];
							if (pass) box(bx + r * 0.45, by + r * 0.45, r * 1.1, r * 1.1, BLOB, [1, 0.82, 0.42, 0.5 * (1 - e)]);
							else box(bx, by, r * 2, r * 2, BLOB, [...c, 0.92 * (1 - e * 0.55)]);
						}
					}
				}
				// the lamps burn down the road ahead while the foot is down
				if (foot > 0.05)
					for (const at of [0.129, 0.638]) {
						const r = cab.width * (0.12 + 0.12 * foot) * (1 + 0.06 * Math.sin(now * 0.05 + at * 9));
						box(cab.left + cab.width * at - r * 1.7, cab.top + cab.height * 0.7 - r * 0.62, r * 3.4, r * 1.24, BLOB, [1, 0.86, 0.5, 0.55 * foot]);
					}
				flush(true, dpr);
			};
		}

		const tick = (now: number) => {
			if (stop) return;
			raf = requestAnimationFrame(tick);
			if (document.hidden) return;
			const frames = Math.min(3, (now - last) / 33.3);
			last = now;
			speed += (roadGoal(now) - speed) * (1 - 0.9 ** frames);
			off = (off + (calm ? 0.3 : 0.5) * speed * frames) % (512 * 750 * 170 / 10);
			// (under the glare of the change of scene it is night, or day, at once)
			if (stateShell.wipe) dark = stateShell.scene === 'bonus' ? 1 : 0;
			dark += Math.max(-0.12 * frames, Math.min(0.12 * frames, (stateShell.scene === 'bonus' ? 1 : 0) - dark));
			if (stateRoad.kick !== kicked) {
				kicked = stateRoad.kick;
				kickAt = now;
			}
			for (const puff of puffs) {
				puff.x += puff.dx * frames;
				puff.y += puff.dy * frames;
				puff.r += cab.width * 0.0022 * frames;
				puff.k -= 0.03 * frames;
			}
			for (let i = puffs.length - 1; i >= 0; i -= 1) if (puffs[i].k <= 0) puffs.splice(i, 1);
			// dust and tyre smoke thrown out behind the wheels
			const foot = calm ? 0 : rushing(now);
			if (foot > 0.1)
				for (const side of [-1, 1])
					if (puffs.length < 90 && Math.random() < 1.4 * frames) puffs.push({ x: cab.left + cab.width * (side < 0 ? 0.06 : 0.71), y: cab.top + cab.height * (0.9 + Math.random() * 0.08), r: cab.width * (0.03 + Math.random() * 0.035), dx: side * cab.width * (0.01 + Math.random() * 0.02) * (0.6 + foot), dy: cab.width * (0.002 + Math.random() * 0.006), k: 0.8 + 0.2 * foot, cold: 0 });
			for (const side of [-1, 1])
				if (puffs.length < 40 && Math.random() < (0.35 + speed / 60) * frames && dark < 0.5)
					puffs.push({ x: cab.left + cab.width * (side < 0 ? 0.08 : 0.69), y: cab.top + cab.height * 0.03, r: cab.width * 0.02, dx: side * cab.width * (0.004 + Math.random() * 0.003), dy: cab.width * (upright ? 0.0012 : -0.004) * Math.random() * 2, k: 1, cold: 0 });
			for (let i = 0; i < 1 + foot * 4; i += 1) if (!calm && lines.length < 24 + foot * 90 && Math.random() < (speed / 45) * frames) lines.push({ a: Math.random() * 6.283, r: Math.max(size.width, size.height) * 1.1 });
			for (const line of lines) line.r /= (1 + speed / 190 + foot * 0.12) ** frames;
			for (let i = lines.length - 1; i >= 0; i -= 1) if (lines[i].r < Math.min(size.width, size.height) * 0.12) lines.splice(i, 1);
			if (body) {
				const t = now / 1000;
				const since = (now - kickAt) / 520;
				const jump = since < 1 ? Math.sin(since * Math.PI) * (1 - since * 0.4) : 0;
				const horn = now < stateRoad.hornUntil ? Math.sin(t * 90) * 0.5 : 0;
				const shake = calm ? 0 : Math.sin(t * 13) * (0.15 + speed * 0.008) + Math.sin(t * 31) * speed * 0.0045;
				const roll = calm ? 0 : Math.sin(t * 9) * speed * 0.011 + jump * 1.4 * (kicked % 2 ? 1 : -1);
				// a special spin, acted out: the horn rears it up, nitro throws it at you, the tow hook heaves it over, a full load sits it down
				const act = stateRoad.act;
				const k = act ? (now - act.at) / 1000 : 9;
				const does = (kind: string) => act?.kind === kind || act?.kind === 'convoy';
				const rear = does('horn') && k < 0.95 ? Math.sin((k / 0.95) * Math.PI) : 0;
				const lunge = does('nitro') && k < 1.3 ? Math.sin(Math.min(1, k / 1.3) ** 0.6 * Math.PI) : 0;
				const heave = act?.kind === 'hook' && k < 0.9 ? Math.sin((k / 0.9) * Math.PI) : 0;
				const sit = act?.kind === 'load' && k < 1.1 ? Math.abs(Math.sin((k / 1.1) * Math.PI * 3)) * (1 - k / 1.1) : 0;
				// foot down: it squats, digs in and comes at you, weaving from side to side; it grows about its own middle, and on a phone
				// stays small enough that he never leaves the screen
				// it drops back for a blink, then surges at you and settles close
				const since2 = (now - stateRoad.rush.at) / 1000;
				const surge = calm || since2 > 1.6 ? 0 : (since2 < 0.2 ? -0.07 * Math.sin((since2 / 0.2) * Math.PI) : 0.09 * Math.exp(-(since2 - 0.2) * 3.4) * Math.sin(Math.min(1, (since2 - 0.2) / 0.16) * Math.PI * 0.5)) * (0.4 + 0.2 * stateRoad.rush.power);
				const near = foot * (upright ? 0.065 : 0.11) + surge;
				const weave = foot * (Math.sin(t * 3.1 + 1) * 2.3 + Math.sin(t * 6.4) * 0.7);
				const squat = foot * 1.6 + foot * Math.sin(t * 42) * 0.5;
				const push = lunge * (upright ? 0.12 : 0.24);
				const buzz = calm ? 0 : rear * Math.sin(t * 95) * 0.9;
				body.style.transform = `translate(${horn + buzz + weave - (near + push) * (upright ? 38 : 60)}%, ${shake * 0.42 - jump * 4.5 - rear * 7 + lunge * 5 + sit * 3 + squat}%) rotate(${roll + heave * 6 + weave * 0.8}deg) scale(${1 + jump * 0.02 + rear * (upright ? 0.03 : 0.07) + push + near + sit * 0.05}, ${1 - jump * 0.015 + rear * 0.1 + push + near * 1.15 - sit * 0.1})`;
			}
			// a sharp picture where it can afford one, never more than 1.5 pixels to a point: it is a moving background
			draw?.(now, Math.min(1.5, window.devicePixelRatio || 1) * (size.width * size.height > 1.6e6 ? 0.8 : 1));
		};
		raf = requestAnimationFrame(tick);
		return () => {
			stop = true;
			cancelAnimationFrame(raf);
		};
	});

	// ---- the trucker (road.driver): his clips lie over the hole he was cut from, all of them starting and ending in one pose ----
	const CLIPS = ['idle', 'honk', 'smallwin', 'win', 'bigwin', 'bonus', 'tease', 'letdown'] as const;
	type Clip = (typeof CLIPS)[number];
	const has = Boolean(road.driver && fileUrl('character/idle.webm'));
	const clip = $derived((CLIPS as readonly string[]).includes(stateShell.characterClip) ? (stateShell.characterClip as Clip) : stateShell.characterClip === 'anticipate' ? 'tease' : 'win');
	const box = road.driverBox ?? [0, 0, 1, 1];
	const boxStyle = `left:${box[0] * 100}%;top:${box[1] * 100}%;width:${box[2] * 100}%;height:${box[3] * 100}%`;
	const videos = $state<Partial<Record<Clip, HTMLVideoElement>>>({});
	let shown = $state<Clip | null>(null);
	/** Safari drops the see-through part of a video: there he plays as moving pictures (character/<clip>.webp) */
	let picture = $state<{ url: string; key: number } | null>(null);
	let turn = 0;
	const loops = (id: Clip) => id === 'idle' || id === 'tease';
	$effect(() => {
		const id = clip;
		if (!has) {
			// a still of him: each reaction is a bounce of its own (.still.<clip>), then back to rest
			if (loops(id)) return;
			const over = setTimeout(() => stateShellDerived.clipEnded(), Math.min(1600, game.character.clipLengths?.[id] ?? 1200));
			return () => clearTimeout(over);
		}
		const mine = ++turn;
		const ends = () => mine === turn && !loops(id) && stateShellDerived.clipEnded();
		if (noAlphaVideo) {
			const url = fileUrl(`character/${id}.webp`) ?? fileUrl('character/idle.webp');
			if (url) picture = { url: `${url}#${mine}`, key: mine };
			if (loops(id)) return;
			const timer = setTimeout(ends, game.character.clipLengths?.[id] ?? 3000);
			return () => clearTimeout(timer);
		}
		const video = untrack(() => videos[id]);
		if (!video) return;
		video.currentTime = 0;
		video.playbackRate = 1;
		video.onended = ends;
		const start = () => {
			if (mine !== turn) return;
			shown = id;
			for (const other of CLIPS) if (other !== id) setTimeout(() => mine === turn && videos[other]?.pause(), 160);
		};
		video.play().then(start).catch(() => mine === turn && !loops(id) && setTimeout(ends, 900));
		// never stuck on a clip that would not load
		const timer = loops(id) ? undefined : setTimeout(ends, (game.character.clipLengths?.[id] ?? 3000) + 1500);
		return () => clearTimeout(timer);
	});
	// something bigger is waiting: this clip is hurried to its end, never cut
	$effect(() => {
		const due = stateShell.clipRush;
		const video = untrack(() => videos[clip]);
		if (!due || !video || loops(clip)) return;
		const left = (video.duration || 0) - video.currentTime;
		video.playbackRate = Math.min(2.6, Math.max(1, left / Math.max(0.15, (due - performance.now()) / 1000)));
	});
	// the whole cab jumps with him on the big ones
	$effect(() => {
		const id = clip;
		if (id === 'idle' || id === 'tease' || id === 'letdown') return;
		untrack(() => (stateRoad.kick += 1));
		if (id !== 'bigwin' && id !== 'bonus') return;
		const again = setInterval(() => (stateRoad.kick += 1), 560);
		const done = setTimeout(() => clearInterval(again), 2400);
		return () => {
			clearInterval(again);
			clearTimeout(done);
		};
	});
	// a win banner: foot down for as long as the money counts, harder for the bigger ones
	$effect(() => {
		const overlay = stateShell.overlay;
		if (overlay?.type !== 'banner') return;
		const power = ['nice', 'mega'].includes(overlay.tier) ? 2 : 3;
		untrack(() => rush(power, 700));
		const more = setInterval(() => rush(power, 700), 400);
		return () => clearInterval(more);
	});
	const cabArt = $derived(fileUrl(upright ? road.cab : road.cabSolo));
	// the headlamps flash as a special starts
	let flash = $state(false);
	$effect(() => {
		if (!stateRoad.act) return;
		flash = true;
		const off = setTimeout(() => (flash = false), 900);
		return () => clearTimeout(off);
	});
	const night = $derived(stateShell.scene === 'bonus');
</script>

<div class="road" class:working aria-hidden="true">
	<canvas bind:this={canvas}></canvas>
	<div class="cab" class:night class:gone style:left="{cab.left}px" style:top="{cab.top}px" style:width="{cab.width}px" style:height="{cab.height}px">
		<span class="shadow"></span>
		<div class="body" bind:this={body}>
			<img src={cabArt} alt="" draggable="false" />
			{#if road.driver}
				<div class="driver {has ? '' : `still ${clip}`}" style={boxStyle}>
					{#if picture}{#key picture.key}<img src={picture.url} alt="" draggable="false" />{/key}
					{:else}
						{#if !shown}<img src={fileUrl(road.driver)} alt="" draggable="false" />{/if}
						{#if has && !noAlphaVideo}
							{#each CLIPS as id (id)}
								<video bind:this={videos[id]} src={fileUrl(`character/${id}.webm`)} class:on={shown === id} muted playsinline preload="auto" loop={loops(id)}></video>
							{/each}
						{/if}
					{/if}
				</div>
			{/if}
			<span class="lamp" class:flash style:left="12.9%"></span>
			<span class="lamp" class:flash style:left="63.8%"></span>
		</div>
	</div>
</div>

<style>
	.road { position: absolute; inset: 0; pointer-events: none; }
	canvas { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; transition: opacity 300ms; }
	.working canvas { opacity: 1; }
	.cab { position: absolute; }
	.cab.gone { visibility: hidden; }
	.body { position: absolute; inset: 0; transform-origin: 38.4% 100%; will-change: transform; }
	.body > img, .driver img { position: absolute; inset: 0; width: 100%; height: 100%; transition: filter 250ms; }
	.night .body > img { filter: brightness(0.74) saturate(1.05) hue-rotate(-6deg); }
	.driver { position: absolute; }
	/* until his clips for this window are made: he breathes, laughs and bounces on the sill */
	.still { transform-origin: 68% 46%; animation: breathe 1500ms ease-in-out infinite alternate; }
	.still:global(.honk), .still:global(.win), .still:global(.smallwin) { animation: laugh 300ms ease-in-out infinite alternate; }
	.still:global(.bigwin), .still:global(.bonus) { animation: laugh 210ms ease-in-out infinite alternate; }
	.still:global(.tease) { animation: laugh 90ms linear infinite alternate; }
	@keyframes breathe { to { transform: rotate(0.7deg) scaleY(1.012); } }
	@keyframes laugh { from { transform: rotate(-0.6deg) scaleY(0.99); } to { transform: rotate(1.5deg) scaleY(1.035); } }
	.driver video { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; }
	.driver video.on { opacity: 1; }
	.night .driver { filter: brightness(0.74) saturate(1.05) hue-rotate(-6deg); }
	.shadow { position: absolute; left: 3%; right: 26%; bottom: -3%; height: 11%; border-radius: 50%; background: radial-gradient(closest-side, rgba(0, 0, 0, 0.62), transparent); }
	.lamp { position: absolute; top: 67.5%; width: 26%; aspect-ratio: 1; translate: -50% -50%; border-radius: 50%; mix-blend-mode: screen; background: radial-gradient(closest-side, rgba(255, 244, 200, 0.95), rgba(255, 224, 130, 0.5) 32%, rgba(255, 190, 80, 0.14) 62%, transparent); opacity: 0.35; transition: opacity 700ms, scale 700ms; }
	.night .lamp { opacity: 0.85; scale: 1.1; }
	.lamp.flash { animation: flash 300ms 3; }
	@keyframes flash { 40% { opacity: 1; scale: 2.8; } }
</style>
