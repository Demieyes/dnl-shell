// The show behind a big win (WinShow.svelte, game.winShow): a wall of real-looking fire along the bottom of the screen,
// light beams and shock rings on the GPU, and in front of it the game's own symbols thrown up and tumbling, embers and
// fireworks on a 2D canvas. One number, `power`, runs all of it: 0 is a small win, 1 the max win. No art files.
// The fire is compiled behind the title screen, so the first big win never waits for it.

import { game } from '../game/gameConfig';
const VERT = `#version 300 es
in vec2 a; void main(){ gl_Position = vec4(a,0.,1.); }`;
const FRAG = `#version 300 es
precision highp float; out vec4 o;
uniform vec2 uRes; uniform float uT, uFire, uSide, uBeam, uBoom, uFlash, uBrew; uniform vec2 uAt;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
const mat2 R=mat2(.8,.6,-.6,.8);
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=R*p*2.04+5.3; a*=.5; } return s; }
void main(){
  vec2 u=gl_FragCoord.xy/uRes; float asp=uRes.x/uRes.y; vec2 p=vec2((u.x-.5)*asp,u.y); vec3 C=vec3(0.); float A=0.;
  vec2 c=p-vec2((uAt.x-.5)*asp,uAt.y); float r=length(c), an=atan(c.y,c.x);
  // beams turning slowly behind the title
  float bm=pow(.5+.5*sin(an*9.+uT*.35+.6*sin(uT*.5)),3.)*.6+pow(.5+.5*sin(an*14.-uT*.23),5.)*.5;
  C+=vec3(1.,.62,.20)*bm*uBeam*exp(-r*1.7)*.75; C+=vec3(1.,.55,.16)*uBeam*exp(-r*r*7.)*.38;
  // the shock ring and the flash of each hit
  float w=uBoom*1.9, k=exp(-uBoom*3.2); float ring=exp(-pow((r-w)*(16.-uBoom*8.),2.))*k; C+=vec3(1.,.78,.42)*ring*1.5; C+=vec3(1.,.86,.62)*uFlash;
  // the fire: tall tongues along the bottom, and up both sides for the biggest wins
  float side=(asp*.5-abs(p.x))/max(.001,uSide*.25*min(1.,asp*.62)); float y=uSide>.01?min(u.y/max(uFire,.02),mix(9.,side,step(.01,uSide))*(.55+u.y*.75)+.0):u.y/max(uFire,.02);
  if(uFire>.01&&y<1.9){
    float z=max(1.,.85/asp); vec2 q=vec2(p.x*3.1*z,u.y*2.1*z-uT*1.25); /* as many tongues across a phone as across a screen */ vec2 wv=vec2(fbm(q+vec2(0.,-uT*.35)),fbm(q*1.2+7.)); float f=fbm(q*1.35+1.7*(wv-.5)+vec2(0.,-uT*.75));
    float tongue=.62+.75*n(vec2(p.x*2.6*z+wv.x*.9,uT*.9)); float b=(1.-y/tongue)*.78+(f-.52)*2.5; b=clamp(b,0.,1.5);
    float vein=fbm(q*2.3+2.2*(wv-.5)+vec2(3.,-uT*1.1)); b*=.62+.75*vein; // hot veins and darker gaps, so it reads as flames and not as a glow
    vec3 fire=vec3(1.05*smoothstep(.02,.30,b),.80*smoothstep(.16,.86,b)+.10*smoothstep(.02,.3,b),.50*smoothstep(.62,1.15,b)); float a=smoothstep(.03,.30,b);
    C=C*(1.-a*.85)+fire; A=max(A,a*.92);
    // the glow it throws on everything above it
    C+=vec3(1.,.36,.07)*exp(-max(0.,y-.6)*2.2)*.22;
  }
  // game.winShow.fire 'green': the same flames as a witch's, from bottle green through leaf to a pale hot heart. (Swapping red for
  // green gave one flat neon.)
  float m=clamp(C.r*.36+C.g*.40+C.b*.50,0.,1.2); vec3 G=mix(vec3(0.),vec3(.02,.27,.11),smoothstep(0.,.34,m)); G=mix(G,vec3(.16,.62,.10),smoothstep(.34,.62,m)); G=mix(G,vec3(.66,.92,.26),smoothstep(.60,.90,m)); G=mix(G,vec3(.97,1.,.72),smoothstep(.90,1.15,m));
  C=mix(C,G,uBrew);
  A=clamp(max(A,max(C.r,max(C.g,C.b))*.55),0.,1.); o=vec4(min(C,vec3(1.)),A); }`;

type Food = { x: number; y: number; vx: number; vy: number; r: number; rot: number; vr: number; flip: number; vf: number; pic: number; at: number };
type Spark = { x: number; y: number; vx: number; vy: number; g: number; drag: number; at: number; life: number; r: number; hue: number; tail: number };
type Rocket = { x: number; y0: number; y1: number; at: number; hue: number; done: boolean };

const rand = (a: number, b: number) => a + Math.random() * (b - a);
// gold, red, white, sky, green, orange: the colours of a backyard firework night
const COLOURS: [string, string][] = [['#fff3c0', '#ffb52e'], ['#ffd9cf', '#ff4a30'], ['#ffffff', '#ffe9c4'], ['#d5f1ff', '#3fb4ff'], ['#e9ffc9', '#7fe04a'], ['#ffe6bd', '#ff8a1e']];

export type ShowLook = { /** 0 a small win, 1 the max win */ power: number; max: boolean; /** someone stands in the middle: nothing flies over the face */ clear?: boolean };

/** farm things for the flat show, drawn once: a straw, a feather, a small dice, a shell */
const strawBit = (n: number) => {
	const c = document.createElement('canvas');
	c.width = c.height = 64;
	const x = c.getContext('2d')!;
	const INK = '#120a08';
	x.lineJoin = x.lineCap = 'round';
	const shape = (path: () => void, fill: string) => {
		x.beginPath();
		path();
		x.lineWidth = 9;
		x.strokeStyle = INK;
		x.stroke();
		x.fillStyle = fill;
		x.fill();
	};
	if (n % 4 === 0) {
		shape(() => { x.moveTo(8, 38); x.lineTo(54, 20); x.lineTo(56, 27); x.lineTo(11, 45); x.closePath(); }, '#ffc62e');
		x.fillStyle = '#e09212';
		x.beginPath(); x.moveTo(10, 42); x.lineTo(56, 24); x.lineTo(56, 27); x.lineTo(11, 45); x.fill();
	} else if (n % 4 === 1) {
		shape(() => { x.moveTo(8, 50); x.quadraticCurveTo(16, 14, 56, 10); x.quadraticCurveTo(52, 44, 14, 52); x.closePath(); }, '#fff6e6');
		x.beginPath(); x.moveTo(14, 52); x.quadraticCurveTo(48, 44, 56, 10); x.quadraticCurveTo(38, 34, 10, 50); x.fillStyle = '#d9c4ae'; x.fill();
		x.beginPath(); x.moveTo(8, 54); x.quadraticCurveTo(28, 32, 48, 18); x.lineWidth = 3; x.strokeStyle = INK; x.stroke();
	} else if (n % 4 === 2) {
		shape(() => { x.roundRect(14, 14, 36, 36, 8); }, '#ffffff');
		x.fillStyle = '#cfcbe0'; x.fillRect(42, 18, 7, 29); x.fillRect(18, 43, 30, 6);
		x.fillStyle = INK;
		for (const [a, b] of [[23, 23], [38, 38], [23, 38], [38, 23], [30.5, 30.5]]) { x.beginPath(); x.arc(a, b, 3.1, 0, 7); x.fill(); }
	} else {
		shape(() => { x.moveTo(12, 40); x.lineTo(20, 16); x.lineTo(32, 26); x.lineTo(42, 12); x.lineTo(54, 34); x.lineTo(36, 52); x.closePath(); }, '#ffd23a');
		x.beginPath(); x.moveTo(36, 52); x.lineTo(54, 34); x.lineTo(42, 12); x.lineTo(38, 36); x.closePath(); x.fillStyle = '#e09212'; x.fill();
	}
	return c;
};

export class WinShow {
	readonly light = document.createElement('canvas');
	readonly front = document.createElement('canvas');
	private gl: WebGL2RenderingContext | null;
	private program?: WebGLProgram;
	private at: Record<string, WebGLUniformLocation | null> = {};
	private pics: (HTMLCanvasElement | undefined)[] = [];
	private glows: HTMLCanvasElement[] = [];
	private foods: Food[] = [];
	private sparks: Spark[] = [];
	private rockets: Rocket[] = [];
	private size = [1, 1];
	private look: ShowLook = { power: 0, max: false };
	private fire = 0;
	private boomAt = -9;
	private flash = 0;
	private last = 0;
	private nextFood = 0;
	private nextRocket = 0;
	private slow = 1;
	private lag = 16;

	constructor() {
		this.gl = this.light.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false });
	}

	/** everything a win needs, made ahead of time and without holding the page up */
	async prepare(pictures: string[]) {
		for (const [hot, warm] of COLOURS) {
			const c = document.createElement('canvas');
			c.width = c.height = 32;
			const x = c.getContext('2d')!;
			if (game.winShow?.flat) {
				// a scrap of confetti: one flat colour in an ink outline
				if (game.winShow.bits === 'straw') {
					this.glows.push(strawBit(this.glows.length));
					continue;
				}
				x.fillStyle = '#120a08';
				x.fillRect(5, 9, 22, 14);
				x.fillStyle = warm;
				x.fillRect(8, 12, 16, 8);
				this.glows.push(c);
				continue;
			}
			const g = x.createRadialGradient(16, 16, 0, 16, 16, 16);
			g.addColorStop(0, '#fff');
			g.addColorStop(0.22, hot);
			g.addColorStop(0.5, `${warm}99`);
			g.addColorStop(1, `${warm}00`);
			x.fillStyle = g;
			x.fillRect(0, 0, 32, 32);
			this.glows.push(c);
		}
		pictures.forEach((url, i) => {
			const image = new Image();
			image.onload = () => {
				const c = document.createElement('canvas');
				c.width = c.height = 200;
				const x = c.getContext('2d')!;
				x.imageSmoothingQuality = 'high';
				x.drawImage(image, 0, 0, 200, 200);
				this.pics[i] = c;
			};
			image.src = url;
		});
		const { gl } = this;
		if (!gl) return;
		const parallel = gl.getExtension('KHR_parallel_shader_compile');
		const rest = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));
		const program = gl.createProgram()!;
		for (const [type, text] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
			const shader = gl.createShader(type)!;
			gl.shaderSource(shader, text);
			gl.compileShader(shader);
			gl.attachShader(program, shader);
		}
		gl.bindAttribLocation(program, 0, 'a');
		gl.linkProgram(program);
		if (parallel) while (!gl.isContextLost() && !gl.getProgramParameter(program, parallel.COMPLETION_STATUS_KHR)) await rest(40);
		else await rest(80);
		if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
			if (!gl.isContextLost()) console.warn('winShow: no fire on this device', gl.getProgramInfoLog(program));
			return;
		}
		gl.useProgram(program);
		gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
		gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
		gl.enableVertexAttribArray(0);
		gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
		for (const name of ['uRes', 'uT', 'uFire', 'uSide', 'uBeam', 'uBoom', 'uFlash', 'uBrew', 'uAt']) this.at[name] = gl.getUniformLocation(program, name);
		gl.viewport(0, 0, 2, 2);
		gl.uniform2f(this.at.uRes, 2, 2);
		gl.uniform1f(this.at.uFire, 0.5);
		gl.drawArrays(gl.TRIANGLES, 0, 3); // first use, tiny, here and not in the win
		this.program = program;
	}

	resize(width: number, height: number, dpr = 1) {
		this.size = [width, height];
		const area = Math.max(1, width * height);
		const set = (canvas: HTMLCanvasElement, k: number) => {
			canvas.width = Math.max(1, Math.round(width * k));
			canvas.height = Math.max(1, Math.round(height * k));
		};
		set(this.light, Math.min(1, Math.sqrt((game.winShow?.fine ? 1_100_000 : 420_000) / area)) * this.slow); // (420,000 dots looked smeared on a full desktop screen)
		const k = Math.min(dpr, 2, Math.sqrt(1_500_000 / area)) * (this.slow < 1 ? 0.75 : 1);
		set(this.front, k);
		this.front.getContext('2d')!.setTransform(k, 0, 0, k, 0, 0);
	}

	begin(look: ShowLook) {
		this.look = look;
		this.fire = 0;
		this.flash = 0;
		this.boomAt = -9;
		this.foods = [];
		this.sparks = [];
		this.rockets = [];
		this.last = 0;
		this.nextFood = this.nextRocket = 0;
	}

	set(look: ShowLook) {
		this.look = look;
	}

	/** a hit: ring, flash, sparks and an armful of food thrown out from behind the title */
	boom(t: number, strength = 1) {
		const [w, h] = this.size;
		const s = Math.min(w, h);
		this.boomAt = t;
		this.flash = 0.42 * strength;
		const [x, y] = [w / 2, h * 0.46];
		for (let i = 0; i < 12 * strength + 4; i += 1) {
			const a = rand(-Math.PI, 0);
			const v = rand(0.7, 1.5) * s;
			this.throwFood(x + Math.cos(a) * s * 0.1, y, Math.cos(a) * v, Math.sin(a) * v - 0.35 * s, t);
		}
		for (let i = 0; i < 90 * strength; i += 1) {
			const a = rand(0, Math.PI * 2);
			const v = rand(0.3, 1.9) * s;
			this.sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 0.5 * s, drag: 2.2, at: t, life: rand(0.5, 1.3), r: rand(0.004, 0.011) * s, hue: i % 3 ? 0 : 5, tail: 0.05 });
		}
	}

	/** `count` fireworks over the yard, one after another */
	salute(t: number, count: number, gap = 0.16) {
		const [w, h] = this.size;
		// with someone standing in the middle they go off beside and above her, never over her face
		const clear = (this.look.max || this.look.clear) && game.winShow?.raised;
		const place = (u: number) => (clear ? (u < 0.5 ? 0.04 + u * 0.4 : 0.76 + (u - 0.5) * 0.4) : 0.1 + 0.8 * u);
		for (let i = 0; i < count; i += 1)
			this.rockets.push({ x: w * place((i * 0.618 + Math.random() * 0.15) % 1), y0: h, y1: h * (clear && h > w ? rand(0.03, 0.13) : rand(0.1, 0.36)), at: t + i * gap, hue: Math.floor(rand(0, COLOURS.length)), done: false });
	}

	private throwFood(x: number, y: number, vx: number, vy: number, at: number) {
		if (this.foods.length > 70) return;
		// with her in the middle they fly up on her two sides and away from her, never over her face
		if ((this.look.max || this.look.clear) && game.winShow?.raised) {
			const w = this.size[0];
			const side = x < w / 2 ? -1 : 1;
			x = side < 0 ? Math.min(x, w * 0.17) : Math.max(x, w * 0.83);
			vx = side * Math.abs(vx) * 0.45;
		}
		this.foods.push({ x, y, vx, vy, r: rand(0.055, 0.1) * Math.min(...this.size) * (this.look.max ? 1.15 : 1), rot: rand(0, 6), vr: rand(-5, 5), flip: rand(0, 6), vf: rand(2, 7), pic: Math.floor(rand(0, Math.max(1, this.pics.length))), at });
	}

	draw(t: number) {
		const dt = Math.min(0.05, this.last ? t - this.last : 0.016);
		// a device that falls behind draws it coarser, once
		if (this.last) this.lag = this.lag * 0.93 + (t - this.last) * 70;
		if (this.lag > 44 && this.slow === 1) {
			this.slow = 0.7;
			this.resize(this.size[0], this.size[1], window.devicePixelRatio);
		}
		this.last = t;
		const { power, max } = this.look;
		const [w, h] = this.size;
		const s = Math.min(w, h);
		this.fire += ((max ? (game.winShow?.raised ? 0.33 : 0.42) + 0.05 * Math.sin(t * 2.1) : 0.05 + power * 0.34) - this.fire) * Math.min(1, dt * 2.6);
		this.flash *= Math.exp(-dt * 7);
		const { gl } = this;
		const tall = h > w;
		if (gl && this.program) {
			gl.viewport(0, 0, this.light.width, this.light.height);
			gl.uniform2f(this.at.uRes, this.light.width, this.light.height);
			gl.uniform1f(this.at.uT, t);
			gl.uniform1f(this.at.uBrew, game.winShow?.fire === 'green' ? 1 : 0);
			gl.uniform1f(this.at.uFire, this.fire * (tall ? 0.62 : 1));
			gl.uniform1f(this.at.uSide, max ? Math.min(1, this.fire * 2) : 0);
			gl.uniform1f(this.at.uBeam, max ? 1.15 : 0.35 + power * 0.6);
			gl.uniform1f(this.at.uBoom, Math.max(0, t - this.boomAt));
			gl.uniform1f(this.at.uFlash, this.flash * (game.winShow?.fire === 'green' ? 0.45 : 1));
			gl.uniform2f(this.at.uAt, 0.5, 0.54);
			gl.drawArrays(gl.TRIANGLES, 0, 3);
		}

		if (t >= this.nextFood) {
			this.nextFood = t + (max ? 0.11 : 0.34 - power * 0.24);
			// in the max win it flies up on both sides of him, never across his face
			const x = (max || this.look.clear ? (Math.random() < 0.5 ? rand(0, 0.24) : rand(0.76, 1)) : rand(0.02, 0.98)) * w;
			this.throwFood(x, h * 1.08, (w / 2 - x) * (max ? rand(-0.25, 0.12) : rand(-0.05, 0.35)), -Math.sqrt(2 * 1.5 * s * h * rand(0.5, 1.02)), t);
		}
		if (power >= 0.4 && t >= this.nextRocket) {
			this.nextRocket = t + (max ? 0.32 : 1.5 - power);
			this.salute(t, max && Math.random() < 0.3 ? 2 : 1);
		}
		for (let i = 0; i < 1 + power * 4; i += 1)
			if (Math.random() < 0.6) this.sparks.push({ x: rand(0, w), y: h * (1 - this.fire * rand(0, 0.7)), vx: rand(-0.08, 0.08) * s, vy: -rand(0.2, 0.75) * s, g: -0.1 * s, drag: 0.5, at: t, life: rand(0.8, 2), r: rand(0.003, 0.008) * s, hue: i % 2 ? 5 : 0, tail: 0.02 });

		const c = this.front.getContext('2d')!;
		c.clearRect(0, 0, w, h);
		const flat = Boolean(game.winShow?.flat);
		c.globalCompositeOperation = flat ? 'source-over' : 'lighter';
		c.lineCap = 'round';
		for (const rocket of this.rockets) {
			const a = (t - rocket.at) / 0.55;
			if (a < 0 || rocket.done) continue;
			const e = 1 - (1 - Math.min(1, a)) ** 2;
			const y = rocket.y0 + (rocket.y1 - rocket.y0) * e;
			if (a >= 1) {
				rocket.done = true;
				const v0 = rand(0.55, 0.85) * s;
				const second = Math.floor(rand(0, COLOURS.length));
				for (let i = 0; i < 64; i += 1) {
					const angle = (i / 64) * Math.PI * 2;
					const v = v0 * (i % 2 ? 1 : rand(0.35, 0.8));
					this.sparks.push({ x: rocket.x, y, vx: Math.cos(angle) * v, vy: Math.sin(angle) * v, g: 0.32 * s, drag: 2.1, at: t, life: rand(0.9, 1.6), r: rand(0.005, 0.009) * s, hue: i % 2 ? rocket.hue : second, tail: 0.075 });
				}
				c.globalAlpha = 0.9;
				if (!flat) c.drawImage(this.glows[rocket.hue], rocket.x - s * 0.17, y - s * 0.17, s * 0.34, s * 0.34);
				continue;
			}
			c.globalAlpha = 0.9;
			c.strokeStyle = '#ffd98a';
			c.lineWidth = s * 0.004;
			c.beginPath();
			c.moveTo(rocket.x, y + s * 0.09 * (1 - a));
			c.lineTo(rocket.x, y);
			c.stroke();
			c.drawImage(this.glows[0], rocket.x - s * 0.014, y - s * 0.014, s * 0.028, s * 0.028);
		}
		this.rockets = this.rockets.filter((rocket) => !rocket.done);
		if (this.sparks.length > 760) this.sparks.splice(0, this.sparks.length - 760);
		this.sparks = this.sparks.filter((p) => t - p.at < p.life);
		for (const p of this.sparks) {
			const a = t - p.at;
			const e = Math.exp(-p.drag * a);
			const k = (1 - e) / p.drag;
			const [x, y] = [p.x + p.vx * k, p.y + p.vy * k + 0.5 * p.g * a * a];
			const left = 1 - a / p.life;
			if (flat) {
				// confetti: it turns as it flies and drops away, in full colour to the end
				// it flies past behind him, never over his face
				const upright = this.size[1] > this.size[0];
				if (game.winShow?.bits && ((x - this.size[0] / 2) / (upright ? this.size[0] * 0.36 : this.size[1] * 0.25)) ** 2 + ((y - this.size[1] * 0.52) / (this.size[1] * (upright ? 0.27 : 0.38))) ** 2 < 1) continue;
				// farm things: mixed, each at its own turn and size, a third as many as the paper scraps
				const own = game.winShow?.bits ? Math.abs(Math.sin(p.vx * 12.9898 + p.vy * 78.233) * 43758.5453) % 1 : 0;
				if (own > 0.36) continue;
				const scrap = p.r * (game.winShow?.bits ? 6 + own * 16 : 3.4) * Math.min(1, left * 5);
				c.globalAlpha = 1;
				c.save();
				c.translate(x, y);
				c.rotate(p.x + own * 97 + a * (own ? 2 + own * 9 : 5));
				c.scale(1, own ? 1 : Math.abs(Math.cos(p.y + a * 9)) * 0.8 + 0.2);
				c.drawImage(this.glows[own ? Math.floor(own * 997) % this.glows.length : p.hue], -scrap, -scrap, scrap * 2, scrap * 2);
				c.restore();
				continue;
			}
			c.globalAlpha = Math.min(1, left * 1.8) * (left < 0.45 ? 0.55 + 0.45 * Math.sin(a * 46 + p.x) : 1);
			c.strokeStyle = COLOURS[p.hue][1];
			c.lineWidth = p.r * 0.75;
			c.beginPath();
			c.moveTo(x - p.vx * e * p.tail, y - (p.vy * e + p.g * a) * p.tail);
			c.lineTo(x, y);
			c.stroke();
			const r = p.r * 1.7;
			c.drawImage(this.glows[p.hue], x - r, y - r, r * 2, r * 2);
		}
		c.globalCompositeOperation = 'source-over';
		c.globalAlpha = 1;
		const g = 1.5 * s;
		this.foods = this.foods.filter((food) => {
			const a = t - food.at;
			const y = food.y + food.vy * a + 0.5 * g * a * a;
			if (a > 0.6 && y > h + food.r * 2) return false;
			const pic = this.pics[food.pic];
			if (!pic) return true;
			const turn = Math.cos(food.flip + food.vf * a); // tumbles towards and away from us
			c.save();
			c.translate(food.x + food.vx * a, y);
			c.rotate(food.rot + food.vr * a);
			c.scale(1, Math.abs(turn) * 0.72 + 0.28);
			c.drawImage(pic, -food.r, -food.r, food.r * 2, food.r * 2);
			c.restore();
			return true;
		});
	}
}

let shared: WinShow | undefined;
/** the one WinShow of the game; the first call (behind the title screen) starts building it */
export const winShow = (pictures: string[] = []) => {
	if (!shared) {
		shared = new WinShow();
		void shared.prepare(pictures);
	}
	return shared;
};
