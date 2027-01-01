// A painted scene brought to life on the GPU (shell/SceneLife.svelte, game.sceneLife): the picture itself moves. A small
// life map says what is what: red = sky (its clouds drift), green = leaves and grass (how much they sway), blue = bulbs
// (they twinkle). On top come smoke from a chimney or a grill, its glow and a few sparks, and pollen in the sun.
// One pass at the screen's own sharpness (coarser on a device that falls behind), 30 times a second.

export type LifeLook = {
	smoke?: [number, number, number];
	pollen?: boolean;
	/** painted fires, [x, y of the base, height] as shares of the picture (height of its height): the flames lick and the room flickers with them */
	fires?: [number, number, number][];
	/** the colour that light has, 0 to 1 each (default warm orange) */
	fireColor?: [number, number, number];
	/** bubbles rising from a pot: [x, y, size] and their colour */
	bubbles?: { at: [number, number, number]; color: [number, number, number] };
	/** the blue of the life map brightens the picture's own colours (glowing bottles) instead of adding lamp light */
	glow?: boolean;
	/** the green of the life map hangs weightless: it bobs slowly instead of blowing in the wind */
	float?: boolean;
	/** where the water starts (share of the height): below it the life map's red .35 is water, and it ripples and carries the lights' reflections */
	water?: number;
	/** the clouds are pushed slowly back and forth where they are painted, for a flat, inked sky: nothing fades, nothing is drawn twice */
	drift?: boolean;
	/** lanterns and lamps: [x, y, size] of soft light round each (size in shares of the height), breathing and now and then guttering */
	lights?: [number, number, number][];
	/** things that hang and swing: [x, y of the hook, half the width, length] as shares of the picture's width, height, height and height */
	swings?: [number, number, number, number][];
	/** fireflies that wander and blink, this many (up to 12) */
	flies?: number;
};
const FIRES = 3;
const LIGHTS = 8;
const SWINGS = 3;

const VERT = `#version 300 es
in vec2 a; out vec2 v; void main(){ v = a*.5+.5; gl_Position = vec4(a,0.,1.); }`;
const FRAG = `#version 300 es
precision highp float;
in vec2 v; out vec4 o;
uniform sampler2D uPic, uMap; uniform vec2 uFit; uniform float uT, uAsp, uFlare, uPollen, uSoft; uniform vec3 uSmoke, uFire[${FIRES}], uFireCol, uBub, uBubCol; uniform float uGlow, uFloat, uWater, uDrift, uFlies; uniform vec3 uLight[${LIGHTS}]; uniform vec4 uSwing[${SWINGS}];
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
const mat2 R=mat2(.8,.6,-.6,.8);
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=R*p*2.03+7.1; a*=.5; } return s; }
void main(){
  vec2 u=(vec2(v.x,1.-v.y)-.5)*uFit+.5; float t=uT; vec3 m=texture(uMap,u).rgb; vec2 q=vec2(u.x*uAsp,u.y);
  // wind: slow gusts cross the garden, leaves flutter inside them
  float gust=.45+.75*n(vec2(q.x*1.6-t*.42,q.y*1.1+t*.05)); float ph=n(q*7.)*6.28;
  vec2 sway=vec2(sin(t*1.15+q.x*5.+ph*.35)*.0030+sin(t*3.7+ph)*.0009, cos(t*1.6+q.y*8.+ph*.5)*.0011+sin(t*4.3+ph*1.7)*.0006)*gust*m.g*1.35;
  if(uFloat>.5){ float a=n(q*2.3+3.)*9.+q.x*2.; sway=vec2(sin(t*.55+a)*.0045,sin(t*.83+a*1.7)*.0105)*m.g; } // drifting in the air
  if(uDrift>.5&&m.r>.5){ float k=smoothstep(.5,1.,m.r); sway+=vec2(sin(t*.10+q.y*9.)*.020+sin(t*.043+q.y*3.)*.014, sin(t*.13+q.x*4.)*.0035)*k; } // each band of the sky at its own pace
  if(uWater>0.&&u.y>uWater){ float w=smoothstep(.2,.34,m.r)*(1.-smoothstep(.42,.5,m.r)), deep=(u.y-uWater)/(1.-uWater); float f=mix(190.,60.,deep); // ripples, closer together far away
    sway+=vec2(sin(q.y*f-t*1.5+2.2*n(vec2(q.x*5.,q.y*16.-t*.3)))*mix(.0012,.0034,deep)+(n(vec2(q.x*2.5+t*.11,q.y*26.))-.5)*.0100, sin(q.x*16.+t*1.1+q.y*40.)*.0009)*w; }
  for(int i=0;i<${SWINGS};i++){ vec4 s=uSwing[i]; if(s.w<=0.) continue; vec2 d=vec2((u.x-s.x)*uAsp,u.y-s.y); float in2=(1.-smoothstep(.75,1.25,abs(d.x)/s.z))*smoothstep(-.03,.12,d.y/s.w)*(1.-smoothstep(1.,1.18,d.y/s.w)); sway.x+=d.y*in2*(sin(t*1.25+float(i)*1.9)*.042+sin(t*.53+float(i))*.022)*(.6+.5*gust); }
  float lit=0.; for(int i=0;i<${FIRES};i++){ if(uFire[i].z<=0.) continue; vec2 s=vec2((u.x-uFire[i].x)*uAsp,uFire[i].y-u.y)/uFire[i].z; // painted flames lick upwards
    float in1=smoothstep(1.25,.45,length(vec2(s.x*.95,(s.y-.45)*1.05))); float up=clamp(s.y,0.,1.); vec2 w=vec2(fbm(vec2(s.x*3.,s.y*2.4-t*2.6)),fbm(vec2(s.x*3.+9.,s.y*2.4-t*3.1)))-.47;
    sway+=w*vec2(.075,.11)*uFire[i].z*in1*(.25+up); float fl=.62*n(vec2(t*5.5,float(i)*7.))+.38*n(vec2(t*13.,3.+float(i))); lit+=exp(-dot(s,s)*.085)*(fl-.42); }
  vec3 c=texture(uPic,u+vec2(sway.x/uAsp,sway.y),uSoft).rgb;
  c*=1.+lit*uFireCol*.62;
  c*=1.+m.g*(gust-.75)*.13*(1.-uFloat); // the light moves over them with the gust
  if(uDrift<.5&&uWater<=0.&&m.r>.02){ // clouds drift for ever: two copies of the slide, each fading out before it has to jump back
    float a=fract(t*.022), b=fract(a+.5), w=abs(1.-2.*a); vec2 d=vec2(-.060,0.);
    vec2 ua=u-d*(a-.5), ub=u-d*(b-.5); float oa=smoothstep(.55,.95,texture(uMap,ua).r), ob=smoothstep(.55,.95,texture(uMap,ub).r);
    vec3 ca=mix(c,texture(uPic,ua,uSoft).rgb,oa), cb=mix(c,texture(uPic,ub,uSoft).rgb,ob); c=mix(c,mix(ca,cb,w),smoothstep(.5,.95,m.r)); }
  float id=h(floor(vec2(u.x*46.,3.))); float tw=.5+.5*sin(t*(1.1+id*2.2)+id*40.); if(uGlow>.5) c+=c*m.b*(sin(t*1.15+n(q*5.)*14.)*.30+.10); else c+=vec3(1.,.72,.30)*m.b*(tw*.75-.22);
  for(int i=0;i<${LIGHTS};i++){ vec3 s=uLight[i]; if(s.z<=0.) continue; vec2 d=vec2((u.x-s.x)*uAsp,u.y-s.y)/s.z; float f=float(i); float b=.78+.16*sin(t*(1.1+.23*f)+f*2.4)+.20*(n(vec2(t*3.1,f*9.))-.5); b*=1.-.55*smoothstep(.90,.97,n(vec2(t*1.7+f*31.,f))); c+=vec3(1.,.60,.20)*exp(-dot(d,d)*2.6)*b*.30; }
  if(uFlies>0.) for(int i=0;i<12;i++){ float f=float(i); if(f>=uFlies) break; float a=h(vec2(f,1.))*6.28; vec2 z=vec2(h(vec2(f,2.))+.060*sin(t*(.21+.07*h(vec2(f,3.)))+a)+.022*sin(t*.71+a*2.), .38+.55*h(vec2(f,4.))+.050*sin(t*(.27+.05*h(vec2(f,5.)))+a*3.)+.014*sin(t*.93+a)); float k=smoothstep(.15,.75,.5+.5*sin(t*(.8+.7*h(vec2(f,6.)))+a*5.)); vec2 d=(u-z)*vec2(uAsp,1.); float e=dot(d,d); c=mix(c,vec3(1.,.96,.45),k*smoothstep(.0000150,.0000080,e)); c=mix(c,vec3(1.,.86,.22),k*.55*exp(-e*3400.)); }
  if(uBub.z>0.) for(int i=0;i<11;i++){ float f=float(i); float sp=.10+.09*h(vec2(f,2.)), g=fract(t*sp+h(vec2(f,5.))), k=floor(t*sp+h(vec2(f,5.))); float rr=(.10+.20*h(vec2(f,k)))*(.55+.45*g); // bubbles off the brew
    vec2 z=vec2((h(vec2(k,f))-.5)*1.7+.16*sin(t*1.7+f*4.),g*4.6), s=vec2((u.x-uBub.x)*uAsp,uBub.y-u.y)/uBub.z-z; float d=length(s)/rr; if(d<1.12){ float e=smoothstep(0.,.10,g)*(1.-smoothstep(.82,.98,g)); float rim=smoothstep(.62,.97,d)*smoothstep(1.12,.99,d); c=mix(c,uBubCol*(.45+.55*smoothstep(.9,-.6,s.y/rr)),e*(.20*step(d,1.)+.62*rim)); c+=vec3(1.)*e*.85*smoothstep(.26,.10,length(s/rr-vec2(-.38,.40))); } }
  if(uSmoke.z>0.){ vec2 s=vec2((u.x-uSmoke.x)*uAsp,uSmoke.y-u.y)/uSmoke.z; float y=s.y; // y climbs from the lid
    float gl=exp(-dot(s*vec2(1.1,1.7)+vec2(0.,.1),s*vec2(1.1,1.7)+vec2(0.,.1))*5.); c+=vec3(1.,.36,.08)*gl*(.16+.10*n(vec2(t*6.,1.))+uFlare*1.1);
    if(y>-.15&&y<4.6&&abs(s.x)<2.6){
      if(uFlare>.01){ float f=fbm(vec2(s.x*2.6,y*1.5-t*4.4)); float b=(1.25-y/(1.6*uFlare+.1))-abs(s.x)*2.0+(f-.5)*2.; b*=smoothstep(-.1,.08,y)*uFlare; c+=vec3(1.7*smoothstep(.05,.5,b),1.1*smoothstep(.2,.9,b),.8*smoothstep(.6,1.2,b)); }
      float lean=.10*y*y*(.55+.5*n(vec2(t*.13,4.)))+.16*y*(n(vec2(y*.8-t*.45,2.))-.5); float wd=.17+.27*y; float x=(s.x-lean)/wd;
      vec2 p=vec2((s.x-lean)*1.9,y*1.35-t*.62); vec2 wv=vec2(fbm(p+3.),fbm(p*1.1-5.)); float d=fbm(p+1.5*(wv-.5)), e=fbm(p+1.5*(wv-.5)+vec2(-.22,.26));
      float k=smoothstep(.30,.66,d+.22*exp(-x*x*1.2)-.10)*exp(-x*x*1.15)*smoothstep(-.02,.22,y)*(1.-smoothstep(1.6,4.4,y)); float li=clamp((d-e)*3.+.62,0.,1.);
      c=mix(c,mix(vec3(.52,.53,.58),vec3(.97,.96,.94),li)+vec3(.5,.2,.04)*exp(-y*3.)*(.25+uFlare),k*.80);
      for(int i=0;i<5;i++){ float f=float(i); float g=fract(t*(.22+.05*f)+f*.37); vec2 z=vec2(lean*.8+(h(vec2(f,floor(t*(.22+.05*f)+f*.37)))-.5)*(.5+g*1.3)+.08*sin(t*5.+f*9.),g*(1.7+uFlare)); float r=length(s-z); c+=vec3(1.,.55,.15)*(1.-g)*.00042/(r*r+.0004)*(.5+uFlare); } } }
  if(uPollen>0.) for(int i=0;i<9;i++){ float f=float(i); vec2 z=vec2(fract(h(vec2(f,1.))+t*(.006+.004*h(vec2(f,2.)))+.02*sin(t*.5+f*3.)),.35+.6*fract(h(vec2(f,3.))-t*.006)+.012*sin(t*.8+f*5.)); vec2 r=(u-z)*vec2(uAsp,1.); c+=vec3(1.,.95,.7)*uPollen*(.4+.6*sin(t*1.4+f*7.)*sin(t*1.4+f*7.))*.0000075/(dot(r,r)+.0000085)*.55; }
  o=vec4(c,1.); }`;

const picture = (url: string) =>
	new Promise<HTMLImageElement>((resolve, reject) => {
		const image = new Image();
		image.onload = () => resolve(image);
		image.onerror = reject;
		image.src = url;
	});

export class SceneLife {
	private gl: WebGL2RenderingContext | null;
	private at: Record<string, WebGLUniformLocation | null> = {};
	private aspect = 16 / 9;
	ready = false;

	constructor(private canvas: HTMLCanvasElement) {
		const gl = (this.gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'low-power' }));
		if (!gl) return;
		const program = gl.createProgram()!;
		for (const [type, text] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
			const shader = gl.createShader(type)!;
			gl.shaderSource(shader, text);
			gl.compileShader(shader);
			if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) console.warn('sceneLife: the scene stays still on this device', gl.getShaderInfoLog(shader));
			gl.attachShader(program, shader);
		}
		gl.bindAttribLocation(program, 0, 'a');
		gl.linkProgram(program);
		if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
			this.gl = null;
			return;
		}
		gl.useProgram(program);
		gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
		gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
		gl.enableVertexAttribArray(0);
		gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
		for (const name of ['uPic', 'uMap', 'uFit', 'uT', 'uAsp', 'uFlare', 'uPollen', 'uSoft', 'uSmoke', 'uFire', 'uFireCol', 'uBub', 'uBubCol', 'uGlow', 'uFloat', 'uWater', 'uDrift', 'uFlies', 'uLight', 'uSwing']) this.at[name] = gl.getUniformLocation(program, name);
	}

	/** Puts a picture and its life map on the graphics card. `set` 0 is the main scene, 1 the bonus scene. */
	async load(pictureUrl: string, mapUrl: string, set = 0) {
		const { gl } = this;
		if (!gl) return;
		const images = await Promise.all([picture(pictureUrl), picture(mapUrl)]);
		if (gl.isContextLost()) return;
		images.forEach((image, i) => {
			gl.activeTexture(gl.TEXTURE0 + set * 2 + i);
			gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
			gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
			gl.generateMipmap(gl.TEXTURE_2D);
			gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
			gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
			gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
		});
		if (set) return;
		this.use(0);
		this.aspect = images[0].naturalWidth / images[0].naturalHeight;
		this.ready = true;
	}

	/** Which of the loaded scenes is drawn. */
	use(set: number) {
		this.gl?.uniform1i(this.at.uPic, set * 2);
		this.gl?.uniform1i(this.at.uMap, set * 2 + 1);
	}

	/** 1, or less on a device that falls behind */
	private quality = 1;
	private box = [1, 1, 1];
	coarser() {
		if (this.quality < 0.6) return false;
		this.quality *= 0.75;
		this.resize(...(this.box as [number, number, number]));
		return true;
	}
	/** as sharp as the screen itself, up to a full-HD picture (it was drawn at a quarter of that and looked blurred on a
	 *  big screen; Dylan, Dec 2026) */
	resize(width: number, height: number, dpr = 1) {
		this.box = [width, height, dpr];
		const k = Math.min(dpr, Math.sqrt((height > width ? 700_000 : 1_300_000) / Math.max(1, width * height))) * this.quality;
		this.canvas.width = Math.max(1, Math.round(width * k));
		this.canvas.height = Math.max(1, Math.round(height * k));
		// a new size wipes the canvas black, and the scene may be on hold for a move: put its last frame straight back
		if (this.last) this.draw(...this.last);
	}
	private last?: Parameters<SceneLife['draw']>;

	/** `flare` 0 to 1: the grill flames up; `soft`: a gentle blur (the picture's own smaller copies), so the board stands out */
	draw(t: number, look: LifeLook, flare = 0, soft = 0) {
		const { gl, canvas } = this;
		if (!gl || !this.ready) return;
		this.last = [t, look, flare, soft];
		const box = canvas.width / canvas.height;
		gl.viewport(0, 0, canvas.width, canvas.height);
		gl.uniform2f(this.at.uFit, Math.min(1, box / this.aspect), Math.min(1, this.aspect / box)); // object-fit: cover
		gl.uniform1f(this.at.uT, t);
		gl.uniform1f(this.at.uAsp, this.aspect);
		gl.uniform1f(this.at.uFlare, flare);
		gl.uniform1f(this.at.uSoft, soft);
		gl.uniform1f(this.at.uPollen, look.pollen ? 1 : 0);
		gl.uniform3f(this.at.uSmoke, ...(look.smoke ?? [0, 0, 0]));
		gl.uniform3fv(this.at.uFire, Array.from({ length: FIRES }, (_, i) => look.fires?.[i] ?? [0, 0, 0]).flat());
		gl.uniform3f(this.at.uFireCol, ...(look.fireColor ?? ([1, 0.62, 0.3] as [number, number, number])));
		gl.uniform3f(this.at.uBub, ...(look.bubbles?.at ?? ([0, 0, 0] as [number, number, number])));
		gl.uniform3f(this.at.uBubCol, ...(look.bubbles?.color ?? ([1, 1, 1] as [number, number, number])));
		gl.uniform1f(this.at.uGlow, look.glow ? 1 : 0);
		gl.uniform1f(this.at.uFloat, look.float ? 1 : 0);
		gl.uniform1f(this.at.uWater, look.water ?? 0);
		gl.uniform1f(this.at.uDrift, look.drift ? 1 : 0);
		gl.uniform1f(this.at.uFlies, look.flies ?? 0);
		gl.uniform3fv(this.at.uLight, Array.from({ length: LIGHTS }, (_, i) => look.lights?.[i] ?? [0, 0, 0]).flat());
		gl.uniform4fv(this.at.uSwing, Array.from({ length: SWINGS }, (_, i) => look.swings?.[i] ?? [0, 0, 0, 0]).flat());
		gl.drawArrays(gl.TRIANGLES, 0, 3);
	}

	destroy() {
		this.gl?.getExtension('WEBGL_lose_context')?.loseContext();
	}
}
