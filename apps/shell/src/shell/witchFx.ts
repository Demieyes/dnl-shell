// Cauldron Queen's five spells, drawn like the moves in moveFx.ts (which runs them): one piece of shader each for the
// light, slime, goo and smoke, and the things that fly about in front (frogs, her broom, the cat's paw) painted in code.
// Everything is a function of time alone, as there.
import { fileUrl } from '../game/assets';
import type { MoveScene } from './moveFx';

/** shader pieces, put into moveFx's program after its shared part (same names: p, q, t, S, uB, uHand, uFrom, uCells, E, over) */
export const WITCH_GLSL: Record<string, string> = {
	// FROG RAIN: green rain, a shadow that grows where each frog will hit, and a crown of slime thrown up as it lands
	frogs: `{
    float rn=ridge(vec2(q.x*2.6+q.y*.22,q.y*.16-t*2.6)); float rain=pow(ss(.52,.95,rn),2.)*ss(0.,.2,t)*(1.-ss(.9,1.5,t));
    E += vec3(.25,.75,.22)*rain*.42;
    float F=0., foam=0.;
    vec2 pw=p+(vec2(fbm3(q*2.1+t*.9),fbm3(q*2.1+7.3-t*.9))-.5)*S*.30;
    for(int i=0;i<min(uN,14);i++){ vec2 c=uCells[i].xy+vec2(0.,S*.30); float ti=t-uCells[i].z, fi=float(i); vec2 l0=(p-c)/S; if(dot(l0,l0)>5.) continue;
      if(ti<.05) over(vec3(0.,.025,.01),exp(-dot(l0*vec2(1.5,3.6),l0*vec2(1.5,3.6)))*ss(-.42,0.,ti)*.8);
      if(ti<=0.||ti>1.25) continue;
      vec2 l=(pw-c)/S; l.y*=1.25; float len=length(l); vec2 di=l/max(len,.001);
      float sp=n2(di*2.7+fi*7.7), s2=n2(di*6.+fi*3.1); float open=1.-exp(-ti*9.); float RR=open*(.40+.95*pow(sp,2.)+.18*s2*s2);
      float h=ss(RR+.05,RR-.18,len); h*=mix(1.,ss(RR*.10,RR*.9,len)*(.45+.8*n2(l*5.+fi)),ss(.12,.55,ti)); h*=1.-ss(.55,1.2,ti+(1.-s2)*.2);
      F=max(F,h); foam=max(foam,h*ss(RR-.2,RR-.02,len)); }
    float a=ss(.28,.42,F); vec2 slope=vec2(dFdx(F),-dFdy(F)); if(a>.002){ vec2 gr=slope*uPix*S*.45+(vec2(n2(q*4.+t*2.),n2(q*4.+4.-t*2.))-.5)*.5; vec3 nr=normalize(vec3(-gr,.6)); float up=dot(nr,normalize(vec3(-.4,-.8,.5)));
      vec3 sl=mix(vec3(.05,.27,.02),vec3(.46,.98,.10),ss(.3,.95,F))*(.62+.62*max(up,0.)); sl+=vec3(.75,1.1,.25)*pow(1.-nr.z,2.)*max(-up,0.)*.8; sl=mix(sl,vec3(.86,1.,.5),foam*.35);
      sl+=vec3(.95,1.,.8)*(pow(max(up,0.),20.)*1.5+pow(max(dot(nr,normalize(vec3(.6,.35,.7))),0.),44.)*.6); over(sl,a*.97*gone); }
  }`,
	// BROOM CRASH: she tears across the row trailing three ribbons of magic and a wall of dust, and hits the far side
	broom: `{
    vec2 c0=uCells[0].xy, cn=uCells[max(uN-1,0)].xy; float z0=uCells[0].z, zn=uCells[max(uN-1,0)].z; float vx=abs(cn.x-c0.x)>S*.5?(cn.x-c0.x)/max(zn-z0,.05):dir*S*10.; float w=sign(vx);
    float hx=c0.x+vx*(t-z0); float wall=w<0.?uB.x:uB.x+uB.z; float tc=z0+(wall-c0.x)/vx;
    float y0=1e5,y1=-1e5; for(int i=0;i<uN;i++){ y0=min(y0,uCells[i].y); y1=max(y1,uCells[i].y); }
    float back=(hx-p.x)*w/S; float far=ss(-.05,.06,(p.x-wall)*-w/S+.35);
    for(int k=0;k<2;k++){ if(k==1&&y1-y0<S*.5) break; float ry=k==0?y0:y1; float y=(p.y-ry)/S; if(abs(y)>2.4) continue;
      float tail=exp(-max(back,0.)*.20)*ss(-.12,.12,back)*(1.-ss(1.,1.75,t))*far;
      float body=exp(-y*y*5.)*ss(.28,.75,fbm(vec2(p.x*w/S*.9+t*3.,y*4.+float(k)*5.))+.28*exp(-max(back,0.)*.5));
      over(mix(vec3(.10,.02,.20),vec3(.46,.12,.72),body),body*tail*.72);
      for(int j=0;j<3;j++){ float fj=float(j); float amp=.34*ss(0.,1.4,back)*(.8+.4*n2(vec2(back,fj))); float yj=amp*sin(back*2.3-t*7.+fj*2.09); float dd=abs(y-yj)+y*y*.25; vec3 rc=j==0?vec3(1.15,.35,1.1):j==1?vec3(.55,.45,1.35):vec3(1.3,.85,.35);
        E += rc*(.018/(dd+.016)+.22*exp(-dd*11.))*exp(-y*y*1.6)*tail*.62; }
      float st=pow(ridge(vec2(p.x*w/S*.55+t*5.,y*5.+fbm3(q)*1.2)),4.); E += vec3(1.,.7,1.2)*st*exp(-y*y*3.5)*tail*.95;
      vec2 hd=vec2(back,y); float hr=length(hd*vec2(.8,1.25)); float on=ss(-.1,.02,tc-t); E += (vec3(1.2,.8,1.25)*.055/(hr*hr+.05)+vec3(1.,.5,1.1)*exp(-hr*2.6)*.35)*on;
      vec2 cr=(p-vec2(wall,ry))/S; float tk=t-tc; if(tk>0.){ float rr=length(cr); float star=ss(.35,.95,n2(cr/max(rr,.01)*2.6+float(k)*9.+3.));
        E += vec3(1.35,1.05,.75)*exp(-tk*7.)*(.45/(rr*rr*2.+.18)+star*2.2*exp(-rr*.9)); float ring=abs(rr-(1.-exp(-tk*4.))*2.6); E += vec3(1.,.55,1.2)*.05/(ring+.05)*exp(-tk*4.);
        vec2 sm=puff(cr*.95/(.5+tk*.9),vec2(0.,tk*.6),vec2(-.2,-1.)); float den=ss(.34,.62,sm.x+.35*exp(-rr*.6)-rr*.13)*ss(0.,.08,tk)*(1.-ss(.55,1.3,tk)); over(mix(vec3(.16,.07,.24),vec3(.86,.62,.90),sm.y),den*.88); } }
  }`,
	// CAT ATTACK: three claw marks rip the board open, magic burning inside them, and close again
	claws: `{
    vec2 ax=normalize(vec2(dir*.62,1.)); vec2 nn=vec2(-ax.y,ax.x); vec2 d=(p-bc)/S; float L=uB.w/S*.66; float u=dot(d,ax)/L, v0=dot(d,nn);
    float edge=(fbm3(q*2.6)-.5)*.16+(ridge(q*3.1)-.5)*.07;
    for(int k=0;k<4;k++){ float fk=float(k)-1.5; float t0=.06+float(k)*.035; float pr=-1.15+2.4*ss(0.,.26,t-t0); float uu=u+fk*.05; float v=v0-fk*1.22+.55*uu*uu*sign(fk+.1)*.5;
      float shut=1.-ss(.95,1.55,t); float wide=(.30-.04*abs(fk))*pow(max(1.-uu*uu,0.),.75)*shut*ss(0.,.16,pr-uu);
      float tip=length(vec2((uu-pr)*L,v)); E += vec3(1.6,1.2,1.5)*(.05/(tip*tip+.04))*exp(-tip*.9)*(1.-ss(.9,1.15,pr))*ss(-1.15,-.9,pr);
      float e=abs(v+edge*.6)-wide*(1.+.0*edge); if(wide<.004) continue; float gate=(1.-ss(.72,1.04,abs(uu)))*ss(.0,.14,pr-uu);
      float in1=(1.-ss(-.02,.02,e))*(1.-ss(.97,1.02,abs(uu))); float mag=fbm(vec2(u*5.-t*2.5,v*4.+fk*3.)); over(vec3(.035,.0,.06),in1*.97);
      E += in1*(vec3(1.25,.18,.75)*ss(.42,.75,mag)*1.1+vec3(.55,.10,1.2)*ridge(vec2(u*4.+t,v*3.))*.75)*(.5+.5*shut);
      E += gate*(vec3(1.5,.95,1.35)*.020/(abs(e)+.014)+vec3(1.1,.18,.85)*exp(-abs(e)*6.5)*.55)*exp(-max(t-.5,0.)*1.1)*shut; }
    E += vec3(.9,.25,.8)*exp(-abs(t-.24)*9.)*exp(-length(d)*.30)*.55;
  }`,
	// BOIL OVER: goo climbs the reel, bubbling, spills over the top, and drains away to show the wilds
	goo: `{
    float F=0., foam=0., near=0.; vec2 lit=vec2(0.); float lev=0., deep=0.;
    float wx=(n2(vec2(q.y*1.1-t*1.6,3.))-.5)*.16;
    for(int k=0;k<3;k++){ float cx=-1e4, top=1e5, low=-1e5, za=1e3, zb=-1.; int seen=0;
      for(int i=0;i<uN;i++){ float x=uCells[i].x; bool old=false; for(int j=0;j<i;j++) if(abs(uCells[j].x-x)<2.) old=true; if(!old) seen++; if(seen!=k+1&&abs(x-cx)>2.) continue; if(!old&&seen==k+1) cx=x; if(abs(x-cx)<2.){ top=min(top,uCells[i].y); low=max(low,uCells[i].y); za=min(za,uCells[i].z); zb=max(zb,uCells[i].z); } }
      if(cx<-1e3) break;
      float x=(p.x-cx)/S; if(abs(x)>1.5) continue; float base=uB.y+uB.w+S*.10; float rise=ss(za-.30,zb+.08,t); float drain=ss(1.22,1.95,t); float ty=mix(base+S*.6,top-S*.62,rise*rise*(3.-2.*rise)); ty=mix(ty,base+S*.8,drain*drain);
      float h=(p.y-ty)/S; float surf=.10*sin(x*5.+t*7.)+.22*(fbm3(vec2(x*1.7+cx,t*1.5))-.5); float wd=.475+wx*.55+.16*exp(-abs(h-.12)*3.4)*(1.-drain); float side=wd-abs(x);
      float f=ss(-.05,.16,side)*ss(-.06,.22,h+surf); f*=ss(.35,.0,(p.y-base)/S);
      f*=ss(.0,.12,rise);
      if(f>F){ F=f; lev=h; deep=ss(0.,.5,side); near=x; } foam=max(foam,exp(-abs(h+surf)*7.)*ss(-.02,.1,side)*ss(0.,.12,rise)); }
    float a=ss(.25,.45,F); if(a>.002){ vec2 gr=vec2(dFdx(F),-dFdy(F))*uPix*S*.32; float bub=0.;
      for(int m=0;m<3;m++){ float sc=2.2+float(m)*1.7; vec2 bq=vec2(p.x/S,p.y/S+t*(1.7-.3*float(m)))*sc+float(m)*7.; vec2 id=floor(bq); vec2 of=.22+.56*h2(id); vec2 bl=fract(bq)-of; float rad=.10+.20*h1(id+3.); float r=length(bl)/rad; if(h1(id+9.)>.52&&r<1.){ gr+=bl/rad*1.15*r; bub=max(bub,ss(1.,.80,r)*ss(.55,.95,r)); } }
      gr+=(vec2(fbm3(q*1.6+vec2(0.,t*1.6)),fbm3(q*1.6+vec2(9.,t*1.6)))-.5)*1.5; vec3 nr=normalize(vec3(-gr,.62)); float up=dot(nr,normalize(vec3(-.45,-.75,.5)));
      vec3 gc=mix(vec3(.10,.42,.03),vec3(.50,1.02,.10),ss(.1,.95,up))*(.55+.55*deep); float glow=fbm(q*1.1+vec2(0.,t*1.3)); gc+=vec3(.38,.62,.04)*ss(.46,.72,glow)*.75; gc=mix(gc,vec3(.86,1.08,.42),clamp(foam*.75+bub*.55,0.,.9));
      gc+=vec3(1.,1.05,.85)*(pow(max(up,0.),24.)*1.35+pow(max(dot(nr,normalize(vec3(.6,.3,.7))),0.),50.)*.7); over(gc,a*.975*gone); }
    E += vec3(.38,.95,.12)*(foam*.35+.20*ss(.0,.5,F))*(1.-a);
  }`,
	// OOPS!: the wrong potion goes off. A flash, a ball of pink smoke that swallows the board, glitter in it, then it thins
	poof: `{
    vec2 d=(p-uFrom)/S; float r=length(d); float grow=1.-exp(-t*3.6); float push=grow*(uB.z/S*.98);
    vec2 rot=mat2(cos(.35*t),-sin(.35*t),sin(.35*t),cos(.35*t))*d; vec2 qq=rot*(1.15/(.40+.85*grow))+vec2(3.,11.); vec2 sm=puff(qq,vec2(t*.22,-t*.30),vec2(-.35,-.92)); vec2 s3=puff(qq*2.2+3.,vec2(-t*.4,-t*.5),vec2(-.35,-.92)); sm=mix(sm,s3,.32);
    float wave=push-r+(sm.x-.5)*4.6; float den=ss(.0,.9,wave)*ss(.30,.50,sm.x+.16*exp(-abs(wave-.9)*.8)+.14*exp(-r*.30)); den*=1.-ss(.78,1.75,t+(.5-sm.x)*.9);
    float hue=n2(qq*.55+4.); vec3 lo=mix(vec3(.34,.03,.26),vec3(.24,.05,.42),hue), hi=mix(vec3(1.05,.42,.78),vec3(.80,.46,1.10),hue); vec3 gas=mix(lo,hi,ss(.12,.75,sm.y)); gas=mix(gas,vec3(1.15,.88,1.02),ss(.60,.98,sm.y)*.85); gas+=vec3(1.1,.35,.65)*exp(-abs(wave-.35)*1.6)*.55;
    over(gas,den*.95);
    float star=pow(max(n2(d/max(r,.01)*3.1+5.)*1.35-.25,0.),2.); E += vec3(1.5,1.05,1.3)*exp(-t*8.)*(.6/(r*r*.8+.22)+star*3.*exp(-r*.35)); float ring=abs(r-push*1.03+.1); E += vec3(1.2,.5,.95)*(.040/(ring+.045))*exp(-t*2.6);
    vec2 gq=q*3.4+vec2(0.,t*.5); vec2 id=floor(gq); vec2 gl2=fract(gq)-.2-.6*h2(id); float tw=pow(max(sin(t*9.+h1(id)*40.),0.),6.); E += vec3(1.4,1.1,1.2)*tw*ss(.55,1.,h1(id+4.))*(.004/(dot(gl2,gl2)+.004))*ss(0.,1.,wave)*(1.-ss(1.3,2.,t));
  }`,
};

const art = new Map<string, HTMLCanvasElement>();
// painted art of the game's own (assets/effects/<name>.webp) takes the place of the drawn stand-in, on the same canvas
const load = (name: string, w: number, h: number) => {
	const src = fileUrl(`effects/${name}.webp`);
	if (!src) return;
	const img = new Image();
	img.onload = () => {
		const s = document.createElement('canvas');
		s.width = w;
		s.height = h;
		const k = Math.min(w / img.width, h / img.height);
		s.getContext('2d')!.drawImage(img, (w - img.width * k) / 2, (h - img.height * k) / 2, img.width * k, img.height * k);
		art.set(name, s);
	};
	img.src = src;
};
const sprite = (name: string, w: number, h: number, paint: (c: CanvasRenderingContext2D) => void) => {
	let s = art.get(name);
	if (!s) {
		s = document.createElement('canvas');
		s.width = w;
		s.height = h;
		const c = s.getContext('2d')!;
		c.translate(w / 2, h / 2);
		c.lineJoin = c.lineCap = 'round';
		paint(c);
		art.set(name, s);
	}
	return s;
};
const ball = (c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, tones: string[], line = '#0f2408', lw = 7) => {
	const g = c.createRadialGradient(x - rx * 0.35, y - ry * 0.5, 2, x, y, Math.max(rx, ry) * 1.1);
	tones.forEach((tone, i) => g.addColorStop(i / (tones.length - 1), tone));
	c.fillStyle = g;
	c.beginPath();
	c.ellipse(x, y, rx, ry, 0, 0, 7);
	c.fill();
	if (!lw) return;
	c.strokeStyle = line;
	c.lineWidth = lw;
	c.stroke();
};

/** a very fat frog, front on: pop eyes, a worried mouth, arms and legs thrown out */
const frog = (v: number) =>
	sprite(`frog${v}`, 320, 300, (c) => {
		const skin = [['#e2ff8a', '#86d92f', '#2f7d14'], ['#c9ffb0', '#4fc84e', '#176330'], ['#fff09a', '#c3c92c', '#5f7410']][v % 3];
		for (const s of [-1, 1]) {
			c.strokeStyle = '#0f2408';
			for (const [width, tone] of [[40, '#0f2408'], [27, skin[1]]] as const) {
				c.strokeStyle = tone;
				c.lineWidth = width;
				c.beginPath();
				c.moveTo(s * 70, 70);
				c.quadraticCurveTo(s * 128, 62, s * 122, 112);
				c.moveTo(s * 80, 0);
				c.quadraticCurveTo(s * 128, -4, s * 134, -46);
				c.stroke();
			}
			for (const [x, y] of [[122, 118], [134, -52]]) for (const k of [-1, 0, 1]) ball(c, s * (x + k * 13), y + (k ? 0 : (y > 0 ? 8 : -9)), 10, 10, [skin[0], skin[1]], '#0f2408', 4);
		}
		ball(c, 0, 30, 104, 92, [skin[0], skin[1], skin[2]]);
		ball(c, 0, 62, 74, 54, ['#fffbd8', '#f1edaa', '#c9c86a'], '#0f2408', 0);
		for (const s of [-1, 1]) {
			ball(c, s * 48, -58, 39, 39, [skin[0], skin[1], skin[2]]);
			ball(c, s * 48, -60, 27, 28, ['#ffffff', '#ffffff', '#dfe8d0'], '#0f2408', 4);
			ball(c, s * 41, -54, 11, 13, ['#1c1408', '#000'], '#000', 0);
			ball(c, s * 37, -60, 4, 4, ['#fff', '#fff'], '#fff', 0);
			ball(c, s * 66, 6, 15, 10, ['rgba(255,140,120,0.75)', 'rgba(255,140,120,0)'], '', 0);
		}
		c.fillStyle = '#5b0f1e';
		c.strokeStyle = '#0f2408';
		c.lineWidth = 7;
		c.beginPath();
		c.moveTo(-46, 4);
		c.quadraticCurveTo(0, -14, 46, 4);
		c.quadraticCurveTo(0, 46, -46, 4);
		c.fill();
		c.stroke();
		ball(c, 0, 18, 18, 8, ['#ff8fa0', '#e0506a'], '', 0);
		c.fillStyle = 'rgba(255,255,255,0.55)';
		c.beginPath();
		c.ellipse(-52, 2, 17, 9, -0.7, 0, 7);
		c.fill();
	});

const broom = () =>
	sprite('broom', 620, 220, (c) => {
		// flying to the left: handle first, bristles behind
		for (const [width, tone] of [[30, '#231006'], [18, '#8a5426'], [6, '#d79a55']] as const) {
			c.strokeStyle = tone;
			c.lineWidth = width;
			c.beginPath();
			c.moveTo(-285, width === 6 ? -14 : -10);
			c.bezierCurveTo(-190, -34, -90, 22, 70, width === 6 ? -4 : 0);
			c.stroke();
		}
		for (let i = 0; i < 46; i += 1) {
			const a = ((i * 29) % 46) / 45 - 0.5;
			const len = 205 + ((i * 53) % 40);
			c.strokeStyle = ['#5e340d', '#b0701e', '#dc9d36', '#f6cc62'][Math.min(3, Math.floor((i / 46) * 4))];
			c.lineWidth = 9 - (i / 46) * 4;
			c.beginPath();
			c.moveTo(70, a * 26);
			c.quadraticCurveTo(150, a * 190, 70 + len, a * 150 + ((i * 17) % 22) - 11);
			c.stroke();
		}
		for (const x of [78, 104]) {
			c.strokeStyle = '#3b0b4a';
			c.lineWidth = 17;
			c.beginPath();
			c.moveTo(x, -20 - (x - 78) * 0.5);
			c.quadraticCurveTo(x + 9, 0, x, 20 + (x - 78) * 0.5);
			c.stroke();
			c.strokeStyle = '#c04be0';
			c.lineWidth = 9;
			c.stroke();
		}
	});

/** the cat's paw, claws out, pads to us */
const paw = () =>
	sprite('paw', 520, 1500, (c) => {
		const g = c.createLinearGradient(-160, 0, 170, 0);
		g.addColorStop(0, '#5a4a74');
		g.addColorStop(0.35, '#2a2138');
		g.addColorStop(1, '#0d0914');
		c.fillStyle = g;
		c.strokeStyle = '#07040c';
		c.lineWidth = 9;
		c.beginPath();
		c.translate(0, 440);
		c.moveTo(-104, -1250);
		c.lineTo(104, -1250);
		c.bezierCurveTo(84, -420, 176, -90, 176, 60);
		c.bezierCurveTo(176, 170, -176, 170, -176, 60);
		c.bezierCurveTo(-176, -90, -84, -420, -104, -1250);
		c.fill();
		c.stroke();
		[-138, -48, 48, 138].forEach((x, i) => {
			const y = i % 3 ? 158 : 112;
			c.fillStyle = '#fff3dc';
			c.strokeStyle = '#2b1a10';
			c.lineWidth = 7;
			c.beginPath();
			c.moveTo(x - 21, y + 40);
			c.quadraticCurveTo(x - 14, y + 112, x + 16, y + 140);
			c.quadraticCurveTo(x + 28, y + 92, x + 21, y + 40);
			c.fill();
			c.stroke();
			ball(c, x, y, 54, 62, ['#6a5888', '#2f2540', '#0f0a17'], '#07040c', 8);
			ball(c, x, y + 14, 25, 28, ['#ffb7cf', '#e86f9b', '#a83a68'], '', 0);
		});
		ball(c, 0, 44, 78, 56, ['#ffb7cf', '#e86f9b', '#a83a68'], '#07040c', 5);
	});

const mix = (a: number, b: number, k: number) => a + (b - a) * k;
const clamp = (x: number) => Math.max(0, Math.min(1, x));

/** the painted things of a spell, drawn over its light and under its debris */
export const witchFront = (c: CanvasRenderingContext2D, scene: MoveScene, t: number, height: number) => {
	const { effect, cells, cell: s, board: b, hand } = scene;
	const stamp = (img: HTMLCanvasElement, x: number, y: number, w: number, turn = 0, sx = 1, sy = 1, alpha = 1) => {
		c.save();
		c.globalAlpha = alpha;
		c.translate(x, y);
		c.rotate(turn);
		c.scale(sx, sy);
		c.drawImage(img, -w / 2, (-w * img.height) / img.width / 2, w, (w * img.height) / img.width);
		c.restore();
	};
	if (effect === 'frogs') {
		const seen = cells.length ? cells : [{ x: b.left + b.width * 0.3, y: b.top + b.height * 0.6, at: 0.4 }, { x: b.left + b.width * 0.55, y: b.top + b.height * 0.4, at: 0.52 }, { x: b.left + b.width * 0.8, y: b.top + b.height * 0.7, at: 0.64 }];
		seen.forEach((cell, i) => {
			const a = t - cell.at;
			if (a < -0.42 || a > 0.75) return;
			const floor = cell.y + s * 0.34;
			if (a < 0) {
				const k = (a + 0.42) / 0.42;
				stamp(frog(i), cell.x, mix(-s, floor - s * 0.48, k * k), s * 1.12, (1 - k) * (i % 2 ? 1.6 : -1.6), 0.9, 1.14);
				return;
			}
			// flat as a pancake, back up with a wobble, then he sinks into the wild he makes
			const squash = 1 - 0.62 * Math.exp(-a * 9) * Math.cos(a * 24);
			const alpha = 1 - clamp((a - 0.42) / 0.3);
			stamp(frog(i), cell.x, floor - s * 0.48 * squash, s * 1.12, 0, mix(1.45, 1, clamp(squash)), squash, alpha);
		});
	} else if (effect === 'broom') {
		const first = cells[0] ?? { x: b.left + b.width * 0.9, y: b.top + b.height / 2, at: 0.3 };
		const last = cells[cells.length - 1] ?? { x: b.left, y: first.y, at: 0.8 };
		const way = Math.sign(b.left + b.width / 2 - hand.x) || -1;
		const vx = Math.abs(last.x - first.x) > s * 0.5 ? (last.x - first.x) / Math.max(0.05, last.at - first.at) : way * s * 10;
		const w = Math.sign(vx);
		const wall = w < 0 ? b.left : b.left + b.width;
		const hit = first.at + (wall - first.x) / vx;
		[...new Set((cells.length ? cells : [first]).map((cell) => Math.round(cell.y)))].forEach((y, i) => {
			if (t < hit) stamp(broom(), first.x + vx * (t - first.at) + w * s * 0.1, y + Math.sin(t * 26 + i) * s * 0.07, s * 2.3, Math.sin(t * 19 + i * 2) * 0.09, -w, 1);
			else {
				// bounced off the far side, turning end over end
				const a = t - hit;
				stamp(broom(), wall - w * a * s * 3.4, y - a * s * 5.2 + a * a * s * 9.5, s * 2.3, -w * a * 11, -w, 1, 1 - clamp((a - 0.55) / 0.25));
			}
		});
	} else if (effect === 'claws') {
		const way = Math.sign(b.left + b.width / 2 - hand.x) || -1;
		const L = Math.hypot(0.62, 1);
		const [ax, ay] = [(way * 0.62) / L, 1 / L];
		const k = (t - 0.05) / 0.3;
		if (k < -0.15 || k > 2.1) return;
		// one swipe down, and the arm is pulled back out the way it came
		const u = mix(-1.45, 1.05, k < 1 ? k : 1 - ((k - 1) / 0.9) ** 2 * 1.3) * b.height * 0.66;
		const w = Math.min(s * 5, height * 0.6);
		stamp(paw(), b.left + b.width / 2 + ax * u - ax * w * 1.27, b.top + b.height / 2 + ay * u - ay * w * 1.27, w, Math.atan2(-ax, ay));
	}
};
export const prepareWitch = () => {
	for (let v = 0; v < 3; v += 1) frog(v);
	broom();
	paw();
	for (let v = 0; v < 3; v += 1) load(`frog${v}`, 420, 450);
	load('broom', 930, 330);
	load('paw', 520, 1500);
};
