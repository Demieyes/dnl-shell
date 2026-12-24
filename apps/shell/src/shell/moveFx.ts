// The character's moves drawn on the GPU (Moves.svelte): one WebGL2 fragment shader for the light, fire, liquid, gas
// and smoke, and one 2D canvas in front of it for the debris. No art files. Everything is a function of time alone, so
// a frame can be drawn for any moment (tools can step it) and a slow phone drops frames without changing the effect.
//
// What makes a hit read as expensive, and what every effect here therefore does:
//   the scene darkens and takes the move's colour; a white-hot source comes from him to the board; the energy runs along
//   the grid lines; every cell that changed keeps burning/dripping edges for a while; smoke and debris pass in front.

import { WITCH_GLSL, prepareWitch, witchFront } from './witchFx';

export type MoveCell = { x: number; y: number; at: number }; // centre in px, the second it turns
export type MoveScene = {
	effect: string;
	board: { left: number; top: number; width: number; height: number };
	cell: number;
	/** reels and rows, for the light that runs along the grid lines */
	grid?: [number, number];
	hand: { x: number; y: number };
	from: { x: number; y: number };
	cells: MoveCell[];
	color: string;
};

export const MOVE_FX_SECONDS = 2.3;
/** ms: the hit lands, then `lead` later the first cell turns, then the rest; the scene is held for `hold` after them */
export const MOVE_HIT = { lead: 380, hold: 650 };
export const moveStep = (cells: number) => Math.min(100, 520 / Math.max(1, cells));
const EFFECTS = ['fire', 'splash', 'quake', 'mow', 'burp', ...Object.keys(WITCH_GLSL)];
const MAX_CELLS = 30;

const VERT = `#version 300 es
in vec2 a; void main(){ gl_Position = vec4(a,0.,1.); }`;

// one small program per effect: FX is set by the line put in front
const FRAG = (fx: number) => `#version 300 es
#define uFx ${fx}
precision highp float; precision highp sampler2D;
out vec4 o;
uniform vec2 uRes; uniform float uPix; uniform float uT; uniform vec4 uB; uniform float uS; uniform vec2 uGrid;
uniform vec2 uHand; uniform vec2 uFrom; uniform vec3 uTint; uniform vec3 uCells[${MAX_CELLS}]; uniform int uN;
vec3 C = vec3(0.); float A = 0.;
void over(vec3 c, float a){ a = clamp(a,0.,1.); C = C*(1.-a) + c*a; A = A*(1.-a) + a; }
float h1(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h2(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
// every noise is looked up in a picture baked once (BAKE): r five octaves, g three, b ridges, a one. Working them out here
// for every pixel froze a desktop card for 13 seconds while the effect was being compiled (Dylan's PC, Dec 2026)
uniform sampler2D uNoise, uStones;
float n2(vec2 p){ return textureLod(uNoise,p/16.,0.).a; }
float fbm(vec2 p){ return textureLod(uNoise,p/16.,0.).r; }
float fbm3(vec2 p){ return textureLod(uNoise,p/16.,0.).g; }
float ridge(vec2 p){ return textureLod(uNoise,p/16.,0.).b; }
float ss(float a, float b, float x){ return smoothstep(a,b,x); }
// a hot body's colours: deep red, orange, yellow, white
vec3 heat(float x){ x=max(x,0.); return vec3(1.7*ss(.02,.5,x), 1.25*pow(ss(.12,.95,x),1.35), 1.05*pow(ss(.5,1.25,x),1.8)) ; }
// distance to cracks between random stones (x) and a stone's own number (y)
vec2 voro(vec2 p){ return textureLod(uStones,p/16.,0.).rg; }
// billowing smoke lit from one side: returns density, and light in y
vec2 puff(vec2 q, vec2 flow, vec2 light){ vec2 w = vec2(fbm3(q*.9+flow), fbm3(q*.9+flow+5.2)); vec2 p = q + 1.1*(w-.5) + flow*.6;
  float d = fbm(p), e = fbm(p + light*.28); return vec2(d, clamp((d-e)*3.4+.5,0.,1.)); }

void main(){
  vec2 p = vec2(gl_FragCoord.x, uRes.y*uPix - gl_FragCoord.y)/uPix;
  float t = uT, S = uS; vec2 q = p/S;
  float gone = 1.-ss(${(MOVE_FX_SECONDS - 0.55).toFixed(2)}, ${MOVE_FX_SECONDS.toFixed(2)}, t);
  vec2 bc = uB.xy + uB.zw*.5; vec2 cellPx = uB.zw/uGrid;
  vec2 g = (p-uB.xy)/cellPx; vec2 bd = abs(p-bc)-uB.zw*.5; float outB = max(bd.x,bd.y)/S; float inB = 1.-ss(-.02,.03,outB);
  vec3 E = vec3(0.);

  // the scene goes dark and takes the colour
  float dim = ss(0.,.12,t)*(1.-ss(1.05,1.9,t));
  if(uFx>4) dim *= mix(1.,.38,ss(.1,1.5,outB)); // her spells: the board goes dark, she stays lit, she is the joke
  float vig = length((p-bc)/uRes);
  over(uTint*.10 + vec3(.012,.008,.02), dim*(.46+.34*ss(.2,.75,vig)));

  // how far the energy has run over the board
  float dir = sign(uB.x+uB.z*.5-uHand.x);
  float reach;
  if(uFx==0) reach = ss(.0,.5, t*11.-1.0 - (dir<0. ? (uB.x+uB.z-p.x) : (p.x-uB.x))/S - abs(p.y-uFrom.y)/S*1.4);
  else if(uFx==2) reach = ss(0.,.8, t*13. - length(p-vec2(bc.x,uB.y+uB.w))/S);
  else if(uFx==3) reach = ss(0.,.5, (t-uCells[0].z+.12)*9.5 - (p.y-uB.y)/S)*exp(-pow(abs(p.x-uFrom.x)/S,2.)*.35);
  else if(uFx==4) reach = ss(0.,1., t*9. - length(p-uHand)/S);
  else { reach = 0.; for(int i=0;i<uN;i++) reach = max(reach, ss(0.,.1,t-uCells[i].z)*exp(-length(p-uCells[i].xy)/S*1.3)); }
  float fade = exp(-max(t-.45,0.)*2.1)*gone;

  // energy running along the grid lines
  vec2 gw = g + (vec2(n2(q*5.+t*3.),n2(q*5.-t*3.+9.))-.5)*.10;
  vec2 gf = abs(fract(gw+.5)-.5); float gl = min(gf.x,gf.y);
  float flick = .55+.9*n2(q*2.2+vec2(t*7.,-t*5.));
  float wire = (.010/(gl+.008) + .05*exp(-gl*16.))*flick;
  if(uFx!=1) E += (uTint*1.15+.12)*wire*reach*fade*inB*1.1;

  // every cell that changed: a flash, then edges that keep burning
  for(int i=0;i<uN;i++){ float ti=t-uCells[i].z; if(ti<0.) continue;
    vec2 l=(p-uCells[i].xy)/S; if(max(abs(l.x),abs(l.y))>1.6) continue;
    float b=max(abs(l.x),abs(l.y))-.455; float nn=fbm3(l*3.4+vec2(0.,ti*(uFx==0?3.4:1.4))+float(i)*3.1);
    float up = uFx==0||uFx==3 ? max(0.,-l.y-.35)*.5 : 0.;
    float band = exp(-max(abs(b+(nn-.5)*.16)-up*nn,0.)*17.);
    float live = exp(-ti*1.75)*gone;
    vec3 col = uFx==0 ? heat(band*(.55+nn)*live*1.5) : mix(uTint,vec3(1.),band*band*.65)*band*(.4+nn)*1.5*live;
    E += col;
    float r=length(l), star = max(0.,1.-r*1.05)*(.7+.6*n2(vec2(atan(l.y,l.x)*5.,float(i)*7.)));
    E += mix(uTint*1.4,vec3(1.35),.6*exp(-ti*14.))*exp(-ti*9.)*(star*star*2.4+.10/(r*r*5.+.10)*.7)*(uFx==1?.22:1.);
  }

  if(uFx==0){ // GRILL FLARE: a jet of flame from his side, then the whole row is alight
    vec2 edge = vec2(dir<0. ? uB.x+uB.z : uB.x, uFrom.y); vec2 ax = edge-uHand; float L=length(ax); ax/=max(L,1.);
    vec2 d=p-uHand; float al=dot(d,ax), ac=dot(d,vec2(-ax.y,ax.x));
    float k=al/max(L,1.); float open=.10+.50*clamp(k,0.,1.2);
    float jn=fbm(vec2(al/S*1.5-t*13., ac/S*1.9)+vec2(0.,t));
    float on=ss(-.02,.05,t-max(k,0.)*.10)*(1.-ss(.55,.85,t));
    float jet=(1.-abs(ac)/S/open)*1.15+(jn-.5)*1.5; jet*=ss(-.02,.06,k)*(1.-ss(1.,1.35,k))*on;
    E += heat(jet*1.15)*ss(.0,.35,jet)*1.25;
    float lick=(fbm3(vec2(q.x*2.2,q.y*1.4+t*5.))-.5); float x=(dir<0. ? edge.x-p.x : p.x-edge.x)/S+lick*.55; float front=t*13.-1.1; float lit=ss(0.,.7,front-x)*ss(-.35,.05,x)*(1.-ss(uB.z/S-.05,uB.z/S+.45,x));
    float life=lit*(1.-ss(.85,1.65,t)); float hh=(uFrom.y+S*.52-p.y)/S;
    vec2 fq=vec2(q.x*1.25, q.y*.72+t*4.6); float w1=fbm3(fq*1.1+3.), f1=fbm(fq+vec2(w1*1.1,0.)); float f2=ridge(vec2(q.x*2.1+w1, q.y*1.2+t*6.2));
    float tall=1.45+.9*n2(vec2(q.x*.9,t*2.6));
    float body=(.98-hh/tall)+(f1-.5)*2.3*(.55+.65*clamp(hh,0.,1.5)); body*=ss(-.22,.10,hh+lick*.75+(f1-.5)*.35);
    body=body*life; float hot=clamp(body,0.,1.4);
    over(vec3(.09,.025,.012),ss(.05,.5,hot)*.55);
    E += heat(hot*(.72+.55*f2))*ss(.06,.42,hot)*1.1;
    float sn=(uFrom.y-p.y)/S; vec2 sm=puff(q*.8,vec2(0.,t*1.7),vec2(0.,1.)); float sa=ss(.42,.74,sm.x)*lit*ss(.6,1.6,sn)*(1.-ss(2.0,4.2,sn))*(1.-ss(1.2,2.1,t));
    over(mix(vec3(.055,.045,.05),vec3(.62,.27,.08)*exp(-max(sn-1.,0.)*.8),sm.y*(1.-ss(.9,1.6,t))+.06),sa*.72);
    float gd=abs(p.y-uFrom.y)/S; E += vec3(1.,.36,.07)*life*exp(-gd*.85)*.42*(.8+.4*n2(vec2(t*16.,2.)));
  }
  else if(uFx==1){ // CUP TOSS: ropes of beer whip over, tear into drops, and each lands as a spiky crown. One height field, lit as liquid
    vec2 pw=p+(vec2(fbm3(q*2.1+t*1.8),fbm3(q*2.1+7.3-t*1.8))-.5)*S*.34; float F=0.; float foam=0.;
    for(int i=0;i<min(uN,5);i++){ vec2 c=uCells[i].xy; float hit=uCells[i].z, fly=.34, fi=float(i); float tt=(t-(hit-fly))/fly; if(tt<0.) continue;
      vec2 dd=c-uHand; float H=S*(.75+.7*h1(vec2(fi,3.)));
      if(tt<1.75){ vec2 a=vec2(0.); for(int j=0;j<11;j++){ float s0=tt-float(j)*.072; float s=clamp(s0,0.,1.); vec2 b=uHand+dd*s-vec2(0.,H*4.*s*(1.-s));
        if(j>0&&distance(a,b)>1.){ vec2 pa=pw-a, ba=b-a; float k=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); float w=float(j)-1.+k; float r=S*(.19*exp(-w*.25)+.022)*(.55+.9*n2(vec2(w*2.3+fi*9.,t*7.)));
          float br=ss(.18,.42,n2(vec2(w*1.7-t*4.,fi*5.))+.45*exp(-w*.5)); float d=length(pa-ba*k)/max(r,1.); F=max(F,exp(-d*d*.8)*br); } a=b; } }
      float ti=t-hit; if(ti>0.&&ti<1.15&&length(p-c)<S*2.){ vec2 l=(pw-c)/S+vec2(0.,-.10*ti); float len=length(l); vec2 di=l/max(len,.001);
        float sp=n2(di*2.9+fi*7.7), s2=n2(di*7.+fi*3.1); float open=1.-exp(-ti*10.); float RR=open*(.44+.98*pow(sp,2.)+.16*s2*s2);
        float h=ss(RR+.05,RR-.16,len); float hole=ss(.10,.50,ti); h*=mix(1.,ss(RR*.15,RR*.92,len)*(.35+.9*n2(l*6.+fi)),hole); h*=1.-ss(.42,1.1,ti+(1.-s2)*.25);
        F=max(F,h); foam=max(foam,h*(ss(RR-.24,RR-.03,len)*.9+.55*ss(.5,.7,n2(l*13.+t*2.)))); }
    }
    float a=ss(.30,.42,F); vec2 slope=vec2(dFdx(F),-dFdy(F)); if(a>.002){ vec2 gr=slope*uPix*S*.42+(vec2(n2(q*5.+t*4.),n2(q*5.+4.-t*4.))-.5)*.55; vec3 nr=normalize(vec3(-gr,.62)); float up=dot(nr,normalize(vec3(-.4,-.8,.5)));
      float depth=ss(.32,.95,F); vec3 beer=mix(vec3(.80,.40,.03),vec3(1.18,.74,.13),depth)*(.70+.50*max(up,0.)); beer+=vec3(1.1,.72,.18)*pow(1.-nr.z,2.)*max(-up,0.)*.9;
      float hi=pow(max(up,0.),18.)*1.5+pow(max(dot(nr,normalize(vec3(.6,.35,.7))),0.),42.)*.7; beer=mix(beer,vec3(1.,.955,.84)*(.62+.5*max(up,0.)),clamp(foam*.95,0.,.92)); beer+=vec3(1.,.95,.8)*hi;
      over(beer,a*mix(.86,.98,foam)*gone); }
    E += vec3(1.,.60,.14)*.16*ss(.0,.5,F)*(1.-a);
  }
  else if(uFx==2){ // BELLY FLOP: he lands and the ground breaks. Molten cracks, shock rings, a wall of dust
    vec2 im=vec2(bc.x,uB.y+uB.w); vec2 d=(p-im)/S; float r=length(d*vec2(1.,1.15));
    float wob=fbm3(q*1.3); vec2 v=voro(q*.95+(wob-.5)*.9); float cr=exp(-v.x*30.)+.32*exp(-v.x*7.); float ro=ss(0.,1.1,t*13.-r-wob*2.);
    float cool=exp(-max(t-.35,0.)*1.9)*gone; float mask=ro*(inB+.55*(1.-inB)*ss(.0,1.2,d.y+.8))*exp(-r*.13);
    over(vec3(.02,.01,.01),exp(-v.x*15.)*mask*.75*gone);
    E += heat(cr*mask*cool*(.75+.6*n2(q*3.+t*4.))*1.35)*1.15;
    for(int i=0;i<3;i++){ float a=t-float(i)*.10; if(a<0.) continue; float rr=(1.-exp(-a*2.6))*8.2; float w=abs(r-rr+(wob-.5)*.5); E += vec3(1.,.74,.36)*(.045/(w+.05)+.35*exp(-w*2.2))*exp(-a*3.4)*.95; }
    E += vec3(1.25,.92,.55)*exp(-t*7.)*exp(-r*.42)*1.5;
    float hgt=(uB.y+uB.w+S*.35-p.y)/S; float top=(1.-exp(-t*4.2))*3.1*(.55+.8*fbm3(vec2(q.x*.75,t*.5)));
    vec2 sm=puff(q*.85,vec2(-t*.7*d.x/(abs(d.x)+1.2),t*1.25),vec2(-.4,.9)); float den=ss(.30,.66,sm.x+(top-hgt)*.24-.06)*ss(-.1,.35,top-hgt+.6);
    float out2=1.-ss(.9,2.15,t); vec3 dust=mix(vec3(.23,.14,.085),vec3(.98,.76,.47),sm.y); dust+=vec3(1.1,.45,.08)*exp(-max(hgt,0.)*1.3)*cool*.65;
    over(dust,den*.84*out2*ss(0.,.1,t));
  }
  else if(uFx==3){ // LAWN MOWER: a spinning blade tears down the reel, green-hot, throwing cuttings out of both sides
    float x=(p.x-uFrom.x)/S; float z0=uCells[0].z, zn=uCells[max(uN-1,0)].z, vy=uN>1?(uCells[uN-1].y-uCells[0].y)/max(zn-z0,.02):S*10.; float fy=uCells[0].y+vy*(t-z0); float y=(p.y-fy)/S; float run=ss(-1.6,-.9,(fy-uB.y)/S)*(1.-ss(.2,1.3,(fy-uB.y-uB.w)/S));
    float sp=t*52.; float bob=sin(t*70.)*.03; vec2 e=vec2(x,(y+bob)*2.5); float rr=length(e), an=atan(e.y,e.x);
    float arm=0.; for(int k=0;k<7;k++) arm+=pow(abs(cos(an-sp+float(k)*.16)),46.)*(1.-float(k)*.13); float blade=arm*ss(1.0,.86,rr)*ss(.03,.2,rr); float whirl=.4+.6*n2(vec2(rr*15.,an*1.3-sp*.35)); float disc=ss(1.0,.9,rr)*whirl;
    over(vec3(.02,.05,.02),ss(1.05,.9,rr)*.55*run); E += (vec3(.32,.62,.20)*disc*.55+vec3(1.25,1.35,1.05)*blade*1.6+vec3(1.,1.25,.7)*exp(-abs(rr-.97)*26.)*(.35+.9*pow(abs(cos(an-sp)),6.))+vec3(1.2,1.3,1.)*.018/(rr*rr+.02))*run;
    float back=ss(0.,.35,-y)*ss(-.5,.1,(p.y-uB.y)/S+.2)*(1.-ss(-.02,.25,(p.y-uB.y-uB.w)/S)); float tr=exp(-max(-y,0.)*.55);
    float slash=ridge(vec2(x*3.1+(p.y/S)*.35, p.y/S*.55-t*2.5)); float cutm=ss(.60,.40,abs(x)+(fbm3(q*3.)-.5)*.3);
    over(vec3(.015,.05,.01),back*cutm*.45*(1.-ss(1.1,1.7,t)));
    E += mix(vec3(.22,.75,.10),vec3(1.05,1.25,.7),ss(.55,.9,slash))*pow(slash,2.2)*cutm*back*tr*1.9*(1.-ss(.95,1.6,t));
    float side=abs(x); float sy=y+side*.62-side*side*.11; float sn=fbm(vec2(side*2.1-t*17.,sy*(4.6/(.6+side*.5))+sign(x)*7.)+(fbm3(q*3.2)-.5)*1.7); float spray=ss(.40,.85,side)*exp(-side*.34)*exp(-abs(sy)*1.55/(.50+side*.62));
    float sd=ss(.34,.60,sn*(.40+spray*1.5)); vec3 gc=mix(vec3(.05,.20,.02),vec3(.52,.86,.16),ss(.36,.66,sn)); gc=mix(gc,vec3(.95,1.,.55),ss(.62,.80,sn)*.8); over(gc,min(sd*spray*3.4,.95)*run);
    E += vec3(.42,1.,.18)*run*(.62*exp(-length(vec2(x*.6,y))*.8)+.22*exp(-abs(x)*2.)*back); float stk=ridge(vec2(an*2.6-sp*.12,rr*.5)); E += vec3(.75,1.25,.4)*pow(stk,3.)*exp(-rr*.55)*ss(.8,1.2,rr)*.55*run;
    vec2 sm=puff(q*.9,vec2(x*-.4*t,t*1.1),vec2(0.,-.9)); float hz=ss(.40,.72,sm.x)*back*exp(-side*.85)*(1.-ss(.9,2.,t)); over(mix(vec3(.10,.17,.08),vec3(.68,.80,.45),sm.y),hz*.58);
  }
  else if(uFx==4){ // BEER BURP: a rolling cloud of gas pours out of him over the whole board, glowing from inside
    vec2 d=(p-uHand)/S; vec2 aim=normalize(bc-uHand); float r=length(d), an=atan(dot(d,vec2(-aim.y,aim.x)),dot(d,aim)); float grow=1.-exp(-t*2.7); float push=grow*9.8;
    vec2 qq=d*(1.02/(.34+.95*grow))+aim*-t*.55+vec2(0.,11.); vec2 sm=puff(qq,aim*-t*.35+vec2(0.,t*.20),vec2(-.30,-.95)); vec2 s3=puff(qq*2.3+3.,vec2(t*.5,-t*.35),vec2(-.3,-.95)); sm=mix(sm,s3,.30);
    float open=ss(1.42,.75,abs(an)+(sm.x-.5)*1.5+.28*exp(-r*.6)); float wave=push-r+(sm.x-.5)*5.;
    float den=ss(.0,1.1,wave)*ss(.33,.53,sm.x+.12*exp(-abs(wave-1.)*.8)+.10*exp(-r*.4))*open*(1.-ss(.8,1.95,t-r*.02+(.5-sm.x)*.6)); den*=ss(.05,.5,r);
    vec3 gas=mix(vec3(.10,.17,.015),vec3(.60,.80,.10),ss(.12,.72,sm.y)); gas=mix(gas,vec3(1.,1.02,.52),ss(.62,.98,sm.y)*.85); gas+=vec3(.55,.72,.06)*exp(-abs(wave-.4)*1.5)*.55;
    over(gas,den*.90);
    float jn=fbm(vec2(r*1.7-t*12.,an*6.)); float jet=(1.-abs(an)*2.6)*1.1+(jn-.5)*1.5; jet*=exp(-r*.62)*ss(0.,.05,t)*(1.-ss(.35,.65,t))*ss(0.,.25,r);
    E += vec3(.85,1.05,.30)*ss(.05,.7,jet)*1.15+vec3(.6,.6,.3)*ss(.6,1.1,jet);
    float ring=abs(r-push*.98+.2); E += vec3(.85,1.,.35)*(.035/(ring+.045))*exp(-t*2.8)*open*.9;
    E += vec3(1.,1.05,.5)*.10/(r*r+.10)*exp(-t*3.6)*1.2;
  }

  ${WITCH_GLSL[EFFECTS[fx]] ?? ''}

  // smoke rolling in front, along the ground, lit by the move
  float gh=(p.y-(uB.y+uB.w-S*.35))/S; if(gh>-1.2 && uFx!=1){ vec2 fg=puff(q*.62+vec2(0.,4.),vec2(t*.45,-t*.18),vec2(0.,-1.)); float fa=ss(.40,.70,fg.x+gh*.09)*ss(-.9,1.1,gh)*ss(0.,.3,t)*(1.-ss(1.2,2.2,t));
    over(mix(vec3(.05,.04,.07),uTint*.85+.12,fg.y*.8*fade+.08),fa*.62); }

  E *= gone; vec3 L = 1.-exp(-E*1.25); // light rolls off to white instead of clipping
  C = C*(1.-L*.55)+L; C = min(C,1.); A = max(A*(1.-max(L.r,max(L.g,L.b))*.2), max(C.r,max(C.g,C.b)));
  C += (h1(gl_FragCoord.xy+t)-.5)/255.; o = vec4(max(C,0.),clamp(A,0.,1.));
}`;

// the noise pictures, drawn once on the card itself: they repeat every 16 units, so any lookup is seamless
const BAKE = (stones: boolean) => `#version 300 es
precision highp float; out vec4 o; uniform float uSize;
float h1(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h2(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float n(vec2 p, float per, float k){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); vec2 a=mod(i,per)+k*37., b=mod(i+1.,per)+k*37.;
  return mix(mix(h1(a),h1(vec2(b.x,a.y)),f.x), mix(h1(vec2(a.x,b.y)),h1(b),f.x), f.y); }
void main(){ vec2 p = gl_FragCoord.xy/uSize*16.;
${stones ? `  vec2 i=floor(p), f=fract(p), mr=vec2(0.), mg=vec2(0.); float md=8.;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y), r=g+h2(mod(i+g,16.))*.9-f; float d=dot(r,r); if(d<md){ md=d; mr=r; mg=g; } }
  float e=8.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ vec2 g=mg+vec2(x,y), r=g+h2(mod(i+g,16.))*.9-f; if(dot(mr-r,mr-r)>.0001) e=min(e,dot(.5*(mr+r),normalize(r-mr))); }
  o = vec4(e, h1(mod(i+mg,16.)), 0., 1.);` : `  float v=0.,w=0.,u=0.,a=.5,k=1.,c=0.; for(int j=0;j<5;j++){ float m=n(p*k+c*5.3,16.*k,c); v+=a*m; if(j<3) w+=a*1.1*m; if(j<4){ float q=1.-abs(2.*n(p*k+c*3.7+2.,16.*k,c+7.)-1.); u+=a*q*q; } a*=.5; k*=2.; c+=1.; }
  o = vec4(v,w,u,n(p,16.,11.));`} }`;

type Kind = 'spark' | 'drop' | 'rock' | 'blade' | 'straw' | 'bubble' | 'slime' | 'star';
type Bit = { k: Kind; x: number; y: number; vx: number; vy: number; g: number; drag: number; at: number; life: number; r: number; rot: number; vr: number; v: number; near: number };

const rand = (a: number, b: number) => a + Math.random() * (b - a);
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16) / 255);

// the debris, painted once: lit from above, darker below, so a chunk reads as a thing and not a square
const art = new Map<string, HTMLCanvasElement>();
const paint = (kind: Kind, variant: number) => {
	const key = `${kind}${variant}`;
	let s = art.get(key);
	if (s) return s;
	s = document.createElement('canvas');
	s.width = s.height = 96;
	const c = s.getContext('2d')!;
	c.translate(48, 48);
	if (kind === 'rock') {
		const n = 8 + (variant % 4);
		const pts = Array.from({ length: n }, (_, i) => {
			const a = (i / n) * Math.PI * 2;
			const r = 22 + ((variant * 37 + i * 53) % 23);
			return [Math.cos(a) * r, Math.sin(a) * r * 0.86] as const;
		});
		const base = [['#b98552', '#7a4e2b', '#2b170b'], ['#8d6238', '#573618', '#1d0f06'], ['#cfa670', '#94683c', '#3a2210'], ['#a87445', '#6a4322', '#23130a']][variant % 4];
		const mid = [pts[1][0] * 0.25 - 4, pts[2][1] * 0.2 - 7] as const;
		pts.forEach((a, i) => {
			const b = pts[(i + 1) % n];
			const up = -(a[1] + b[1]) / 70 - (a[0] + b[0]) / 160;
			c.fillStyle = up > 0.35 ? base[0] : up > -0.35 ? base[1] : base[2];
			c.beginPath();
			c.moveTo(...mid);
			c.lineTo(...a);
			c.lineTo(...b);
			c.fill();
			c.strokeStyle = c.fillStyle;
			c.stroke();
		});
		c.strokeStyle = '#150a04';
		c.lineWidth = 3;
		c.lineJoin = 'round';
		c.beginPath();
		pts.forEach((a, i) => (i ? c.lineTo(...a) : c.moveTo(...a)));
		c.closePath();
		c.stroke();
	} else if (kind === 'blade') {
		const g = c.createLinearGradient(0, -12, 0, 12);
		const [hi, lo] = [['#d8ff8a', '#3c8f1c'], ['#a7ee55', '#256d12'], ['#7fd63d', '#1a5210']][variant % 3];
		g.addColorStop(0, hi);
		g.addColorStop(0.55, lo);
		g.addColorStop(1, '#0c2c07');
		c.fillStyle = g;
		c.beginPath();
		c.moveTo(-46, 6);
		c.quadraticCurveTo(-8, -20 - (variant % 2) * 6, 46, -4);
		c.quadraticCurveTo(-2, -2, -46, 6);
		c.fill();
	} else if (kind === 'straw') {
		const g = c.createLinearGradient(0, -6, 0, 6);
		g.addColorStop(0, '#ffe9a6');
		g.addColorStop(0.5, '#dc9b34');
		g.addColorStop(1, '#6b3d0e');
		c.strokeStyle = g;
		c.lineWidth = 8;
		c.lineCap = 'round';
		c.beginPath();
		c.moveTo(-40, 5);
		c.quadraticCurveTo(0, -12 + (variant % 3) * 9, 40, 3);
		c.stroke();
	} else if (kind === 'star') {
		const tone = ['#ffb3e6', '#ffe48a', '#d3b0ff'][variant % 3];
		const g = c.createRadialGradient(0, 0, 1, 0, 0, 44);
		g.addColorStop(0, '#ffffff');
		g.addColorStop(0.3, tone);
		g.addColorStop(1, tone);
		c.fillStyle = g;
		c.beginPath();
		for (let i = 0; i < 8; i += 1) {
			const a = (i / 8) * Math.PI * 2;
			const r = i % 2 ? 11 : 44;
			c.lineTo(Math.cos(a) * r, Math.sin(a) * r);
		}
		c.fill();
	} else if (kind === 'drop' || kind === 'slime') {
		const g = c.createRadialGradient(-10, -14, 2, 0, 0, 40);
		(kind === 'drop' ? ['#fffbe6', '#ffd05a', '#e08d12', '#8a4a04'] : ['#fbffe0', '#b9ff4a', '#4fb81a', '#17560a']).forEach((tone, i) => g.addColorStop([0, 0.22, 0.7, 1][i], tone));
		c.fillStyle = g;
		c.beginPath();
		c.arc(0, 0, 40, 0, 7);
		c.fill();
	} else if (kind === 'bubble') {
		const g = c.createRadialGradient(0, 0, 18, 0, 0, 42);
		g.addColorStop(0, 'rgba(240,255,150,0.05)');
		g.addColorStop(0.75, 'rgba(210,245,90,0.35)');
		g.addColorStop(1, 'rgba(245,255,190,0.95)');
		c.fillStyle = g;
		c.beginPath();
		c.arc(0, 0, 42, 0, 7);
		c.fill();
		c.fillStyle = 'rgba(255,255,255,0.95)';
		c.beginPath();
		c.ellipse(-15, -18, 9, 6, -0.7, 0, 7);
		c.fill();
	}
	art.set(key, s);
	return s;
};

const debris = (scene: MoveScene): Bit[] => {
	const { board: b, cell: s, hand, from, cells, effect } = scene;
	const list: Bit[] = [];
	const add = (n: number, make: (i: number) => Partial<Bit> & Pick<Bit, 'k' | 'x' | 'y'>) => {
		for (let i = 0; i < n; i += 1) list.push({ vx: 0, vy: 0, g: 0, drag: 0.6, at: 0, life: 1, r: s * 0.06, rot: rand(0, 6.3), vr: rand(-9, 9), v: Math.floor(rand(0, 12)), near: 0, ...make(i) });
	};
	const dir = b.left + b.width / 2 < hand.x ? -1 : 1;
	const bottom = b.top + b.height;
	// the mower: the blade is at each cell as it turns (the shader's fy, turned round)
	const [first, end] = [cells[0], cells[cells.length - 1]];
	const speed = cells.length > 1 ? (end.y - first.y) / Math.max(0.02, end.at - first.at) : s * 10;
	const mowed = (y: number) => (first ? first.at + (y - first.y) / speed : 0);
	if (effect === 'fire') {
		const start = dir < 0 ? b.left + b.width : b.left;
		add(100, () => {
			const p = Math.random();
			return { k: 'spark', x: start + dir * p * b.width, y: from.y + rand(0, 0.4) * s, vx: rand(-1.6, 1.6) * s, vy: rand(-7, -1.5) * s, g: rand(-1, 3) * s, drag: 1.5, at: 0.09 + p * 0.38 + rand(0, 0.55), life: rand(0.5, 1.25), r: rand(0.008, 0.024) * s };
		});
		add(26, () => ({ k: 'spark', x: hand.x, y: hand.y, vx: dir * rand(5, 14) * s, vy: rand(-3, 3) * s, g: 6 * s, drag: 1.2, at: rand(0, 0.35), life: rand(0.3, 0.7), r: rand(0.012, 0.028) * s }));
	} else if (effect === 'splash') {
		for (const cell of cells)
			add(26, () => {
				const a = rand(-Math.PI, 0.35 * Math.PI);
				const v = rand(2, 7) * s;
				return { k: 'drop', x: cell.x, y: cell.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - s, g: 13 * s, drag: 0.8, at: cell.at + rand(0, 0.05), life: rand(0.5, 0.95), r: rand(0.012, 0.014 + 0.05 * Math.random() ** 2) * s, vr: 0 };
			});
	} else if (effect === 'quake') {
		add(60, () => {
			const p = rand(-0.62, 0.62);
			return { k: 'rock', x: b.left + b.width * (0.5 + p), y: bottom + rand(-0.1, 0.2) * s, vx: p * rand(3, 9) * s, vy: -rand(4, 12.5) * s * (1.1 - Math.abs(p)), g: 15 * s, drag: 0.35, at: Math.abs(p) * 0.22 + rand(0, 0.06), life: 1.6, r: rand(0.03, 0.15) * s };
		});
		add(7, (i) => ({ k: 'rock', x: b.left + b.width * rand(0.1, 0.9), y: bottom, vx: (i % 2 ? 1 : -1) * rand(2, 6) * s, vy: -rand(9, 13) * s, g: 13 * s, drag: 0.2, at: rand(0, 0.08), life: 1.8, r: rand(0.26, 0.5) * s, vr: rand(-4, 4), near: 1 }));
		add(36, () => ({ k: 'straw', x: b.left + b.width * rand(0, 1), y: bottom, vx: rand(-4, 4) * s, vy: -rand(5, 13) * s, g: 8 * s, drag: 1.5, at: rand(0, 0.12), life: rand(1.2, 1.9), r: rand(0.08, 0.2) * s }));
	} else if (effect === 'mow') {
		add(230, (i) => {
			const p = Math.random();
			const side = i % 2 ? 1 : -1;
			const y = b.top + (b.height + 0.3 * s) * p;
			return { k: i % 5 ? 'blade' : 'straw', x: from.x + side * 0.3 * s, y, vx: side * rand(1.5, 12) * s, vy: rand(-8, 1.5) * s, g: 10 * s, drag: 1.4, at: mowed(y), life: rand(0.7, 1.4), r: rand(0.05, 0.08 + 0.12 * Math.random()) * s, vr: rand(-22, 22) };
		});
		add(5, (i) => ({ k: 'blade', x: from.x, y: b.top + b.height * rand(0.2, 0.9), vx: (i % 2 ? 1 : -1) * rand(5, 10) * s, vy: -rand(3, 8) * s, g: 9 * s, drag: 0.6, at: rand(0.35, 0.8), life: 1.3, r: rand(0.4, 0.75) * s, vr: rand(-9, 9), near: 1 }));
		add(34, () => {
			const p = Math.random();
			const y = b.top + b.height * p;
			return { k: 'spark', x: from.x, y, vx: rand(-9, 9) * s, vy: rand(-5, 3) * s, g: 9 * s, drag: 1.4, at: mowed(y), life: rand(0.25, 0.6), r: rand(0.01, 0.022) * s };
		});
	} else if (effect === 'burp') {
		// towards the middle of the board: beside him on a wide screen, above him on a phone
		const aim = Math.atan2(b.top + b.height / 2 - hand.y, b.left + b.width / 2 - hand.x);
		add(32, () => {
			const a = aim + rand(-0.95, 0.95);
			const v = rand(5, 17) * s;
			return { k: 'bubble', x: hand.x, y: hand.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: -1.4 * s, drag: 1.9, at: rand(0, 0.45), life: rand(0.8, 1.7), r: rand(0.03, 0.15) * s, vr: 0, rot: 0 };
		});
		add(5, () => ({ k: 'bubble', x: hand.x, y: hand.y, vx: Math.cos(aim) * rand(7, 14) * s, vy: Math.sin(aim) * rand(7, 14) * s + rand(-4, 4) * s, g: -s, drag: 1.4, at: rand(0.05, 0.3), life: rand(1, 1.5), r: rand(0.28, 0.42) * s, vr: 0, rot: 0, near: 1 }));
	} else if (effect === 'frogs') {
		for (const cell of cells)
			add(16, () => {
				const a = rand(-Math.PI, 0);
				const v = rand(2.5, 8) * s;
				return { k: 'slime', x: cell.x, y: cell.y + s * 0.3, vx: Math.cos(a) * v, vy: Math.sin(a) * v - s, g: 14 * s, drag: 0.7, at: cell.at + rand(0, 0.05), life: rand(0.5, 1), r: rand(0.014, 0.02 + 0.06 * Math.random() ** 2) * s, vr: 0 };
			});
	} else if (effect === 'broom') {
		const last = cells[cells.length - 1] ?? from;
		const run = Math.max(0.2, (last as MoveCell).at - (first?.at ?? 0.3) || 0.5);
		const wall = dir < 0 ? b.left : b.left + b.width;
		const rows = [...new Set((cells.length ? cells : [from]).map((cell) => cell.y))];
		add(90, (i) => {
			const p = Math.random();
			return { k: i % 3 ? 'straw' : 'star', x: (first?.x ?? b.left + b.width) + (wall - (first?.x ?? b.left + b.width)) * p, y: rows[i % rows.length] + rand(-0.2, 0.2) * s, vx: -dir * rand(0.5, 5) * s, vy: rand(-6, 2) * s, g: 7 * s, drag: 1.6, at: (first?.at ?? 0.3) + p * run * 1.1 + rand(0, 0.08), life: rand(0.6, 1.2), r: rand(0.05, 0.14) * s, vr: rand(-16, 16) };
		});
		add(70, (i) => ({ k: i % 4 ? 'straw' : 'rock', x: wall, y: rows[i % rows.length], vx: -dir * rand(-2, 11) * s, vy: rand(-10, 2) * s, g: 13 * s, drag: 0.7, at: (first?.at ?? 0.3) + run * 1.15 + rand(0, 0.05), life: rand(0.7, 1.3), r: rand(0.05, 0.17) * s, vr: rand(-18, 18) }));
	} else if (effect === 'claws') {
		const L = Math.hypot(0.62, 1);
		const [ax, ay] = [(dir * 0.62) / L, 1 / L];
		const [mx, my] = [b.left + b.width / 2, b.top + b.height / 2];
		add(130, (i) => {
			const u = rand(-0.95, 0.95);
			const k = (i % 4) - 1.5;
			const side = Math.random() < 0.5 ? -1 : 1;
			return { k: i % 5 ? 'spark' : 'star', x: mx + ax * u * b.height * 0.66 - ay * k * 1.22 * s, y: my + ay * u * b.height * 0.66 + ax * k * 1.22 * s, vx: (-ay * side * rand(1, 7) + ax * rand(2, 9)) * s, vy: (ax * side * rand(1, 7) + ay * rand(1, 7)) * s, g: 7 * s, drag: 1.7, at: 0.08 + ((u + 1) / 2) * 0.24 + rand(0, 0.05), life: rand(0.35, 0.9), r: rand(0.012, 0.03) * s * (i % 5 ? 1 : 4) };
		});
	} else if (effect === 'goo') {
		for (const cell of cells)
			add(9, () => ({ k: Math.random() < 0.45 ? 'bubble' : 'slime', x: cell.x + rand(-0.45, 0.45) * s, y: cell.y + rand(-0.3, 0.3) * s, vx: rand(-3, 3) * s, vy: rand(-6, -1.5) * s, g: 7 * s, drag: 1, at: cell.at + rand(-0.05, 0.5), life: rand(0.5, 1.1), r: rand(0.02, 0.1) * s, vr: 0, rot: 0 }));
	} else if (effect === 'poof') {
		add(120, () => {
			const a = rand(-Math.PI, Math.PI);
			const v = rand(1.5, 17) * s;
			return { k: 'star', x: from.x, y: from.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 1.6 * s, drag: 2.2, at: rand(0, 0.12), life: rand(0.8, 1.9), r: rand(0.04, 0.17) * s, vr: rand(-5, 5) };
		});
	}
	return list.sort((x, y) => x.near - y.near);
};

export class MoveFx {
	private gl: WebGL2RenderingContext | null;
	private programs: { program: WebGLProgram; at: Record<string, WebGLUniformLocation | null>; ready: boolean }[] = [];
	private scene?: MoveScene;
	private bits: Bit[] = [];
	private pix = 1;
	private box = [0, 0, 1];
	private slow = 1;
	private last = 0;
	private lag = 0;
	/** ms between frames just before the hit: a screen or browser that runs at 30 a second is not a slow device */
	private usual = 16;
	private watching = 0;

	readonly light = document.createElement('canvas');
	readonly front = document.createElement('canvas');

	constructor() {
		this.gl = this.light.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, powerPreference: 'high-performance' });
		for (const canvas of [this.light, this.front]) canvas.style.visibility = 'hidden';
	}

	/** Builds every effect ahead of time, behind the title screen, without ever holding the page up: the browser compiles
	 *  in the background where it can, one effect at a time, and each is drawn once, tiny, so its first real use costs nothing.
	 *  An effect that is not ready when a move lands goes without its light; the move itself never waits. */
	async prepare(used: string[] = EFFECTS) {
		const { gl } = this;
		for (const kind of ['rock', 'blade', 'straw', 'drop', 'bubble'] as const) for (let v = 0; v < 12; v += 1) paint(kind, v);
		if (used.some((name) => name in WITCH_GLSL)) {
			for (const kind of ['slime', 'star'] as const) for (let v = 0; v < 12; v += 1) paint(kind, v);
			prepareWitch();
		}
		if (!gl) return;
		const parallel = gl.getExtension('KHR_parallel_shader_compile');
		const rest = (ms = 0) => new Promise((resolve) => setTimeout(resolve, ms));
		const build = async (text: string) => {
			const program = gl.createProgram()!;
			const shaders = ([[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, text]] as const).map(([type, source]) => {
				const shader = gl.createShader(type)!;
				gl.shaderSource(shader, source);
				gl.compileShader(shader);
				gl.attachShader(program, shader);
				return shader;
			});
			gl.bindAttribLocation(program, 0, 'a');
			gl.linkProgram(program);
			if (parallel) while (!gl.isContextLost() && !gl.getProgramParameter(program, parallel.COMPLETION_STATUS_KHR)) await rest(40);
			else await rest(60);
			if (gl.getProgramParameter(program, gl.LINK_STATUS)) return program;
			if (!gl.isContextLost()) console.warn('moveFx: the light layer is off on this device', gl.getShaderInfoLog(shaders[1]));
			return undefined;
		};
		gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
		gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
		gl.enableVertexAttribArray(0);
		gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
		// the noise pictures (finer than 8 bits where the device can draw that)
		const deep = Boolean(gl.getExtension('EXT_color_buffer_half_float') ?? gl.getExtension('EXT_color_buffer_float'));
		for (const [unit, size] of [1024, 512].entries()) {
			const program = await build(BAKE(unit === 1));
			if (!program) return;
			gl.activeTexture(gl.TEXTURE0 + unit);
			gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
			gl.texStorage2D(gl.TEXTURE_2D, 1, deep ? gl.RGBA16F : gl.RGBA8, size, size);
			gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
			gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
			const target = gl.createFramebuffer();
			gl.bindFramebuffer(gl.FRAMEBUFFER, target);
			gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, gl.getParameter(gl.TEXTURE_BINDING_2D), 0);
			gl.viewport(0, 0, size, size);
			gl.useProgram(program);
			gl.uniform1f(gl.getUniformLocation(program, 'uSize'), size);
			gl.drawArrays(gl.TRIANGLES, 0, 3);
			gl.bindFramebuffer(gl.FRAMEBUFFER, null);
			gl.deleteFramebuffer(target);
			await rest();
		}
		for (let fx = 0; fx < EFFECTS.length; fx += 1) {
			if (!used.includes(EFFECTS[fx])) continue; // only what this game plays
			const program = await build(FRAG(fx));
			if (!program) continue;
			const at = Object.fromEntries(['uRes', 'uPix', 'uT', 'uB', 'uS', 'uGrid', 'uHand', 'uFrom', 'uTint', 'uCells', 'uN', 'uNoise', 'uStones'].map((name) => [name, gl.getUniformLocation(program, name)]));
			gl.useProgram(program);
			gl.uniform1i(at.uNoise, 0);
			gl.uniform1i(at.uStones, 1);
			if (!this.scene) {
				gl.viewport(0, 0, 2, 2);
				gl.drawArrays(gl.TRIANGLES, 0, 3);
				gl.clear(gl.COLOR_BUFFER_BIT);
			}
			this.programs[fx] = { program, at, ready: true };
			await rest(30);
		}
	}

	/** width and height in CSS px. The light layer is soft, so it is drawn at up to ~500k pixels and scaled up. */
	resize(width: number, height: number, dpr = 1) {
		this.box = [width, height, dpr];
		const area = Math.max(1, width * height);
		this.pix = Math.min(dpr, 1.25, Math.sqrt(500_000 / area)) * this.slow;
		const set = (canvas: HTMLCanvasElement, scale: number) => {
			const [w, h] = [Math.max(1, Math.round(width * scale)), Math.max(1, Math.round(height * scale))];
			if (canvas.width !== w) canvas.width = w;
			if (canvas.height !== h) canvas.height = h;
		};
		set(this.light, this.pix);
		const sharp = Math.min(dpr, 2, Math.sqrt(1_600_000 / area)) * (this.slow < 1 ? 0.75 : 1);
		set(this.front, sharp);
		this.front.getContext('2d')!.setTransform(sharp, 0, 0, sharp, 0, 0);
	}

	/** a device that falls behind draws the rest of the effect with fewer pixels, and starts the next one that way */
	private pace() {
		const now = performance.now();
		const step = now - this.last;
		this.last = now;
		if (step > 200) return;
		this.lag = this.lag * 0.8 + step * 0.2;
		if (this.lag < Math.max(24, this.usual * 1.4) || this.slow < 0.75) return; // one step only: any coarser looks blocky
		this.slow *= 0.7;
		this.lag = this.usual;
		this.resize(...(this.box as [number, number, number]));
	}

	/** while he winds up: how often does this device draw a frame when nothing heavy is on? */
	watch() {
		const steps: number[] = [];
		let last = performance.now();
		const tick = () => {
			const now = performance.now();
			steps.push(now - last);
			last = now;
			if (steps.length > 4) this.usual = [...steps].sort((a, b) => a - b)[Math.floor(steps.length / 2)];
			this.watching = steps.length < 200 ? requestAnimationFrame(tick) : 0;
		};
		cancelAnimationFrame(this.watching);
		this.watching = requestAnimationFrame(tick);
	}

	start(scene: MoveScene) {
		this.scene = scene;
		this.bits = debris(scene);
		this.last = performance.now();
		this.lag = this.usual;
		cancelAnimationFrame(this.watching);
		for (const canvas of [this.light, this.front]) canvas.style.visibility = 'visible';
	}

	/** draws the moment `t` seconds after the hit; false once it is over (and the canvases are clear) */
	draw(t: number, width: number, height: number) {
		this.pace();
		const c = this.front.getContext('2d')!;
		c.clearRect(0, 0, width, height);
		const { gl, scene } = this;
		const live = Boolean(scene) && t < MOVE_FX_SECONDS;
		const effect = scene && this.programs[Math.max(0, EFFECTS.indexOf(scene.effect))];
		if (gl && effect?.ready) {
			gl.viewport(0, 0, this.light.width, this.light.height);
			gl.clearColor(0, 0, 0, 0);
			gl.clear(gl.COLOR_BUFFER_BIT);
			if (live && scene) {
				const { at, program } = effect;
				const { board: b } = scene;
				const cells = scene.cells.slice(0, MAX_CELLS);
				gl.useProgram(program);
				gl.uniform2f(at.uRes, width, height);
				gl.uniform1f(at.uPix, this.light.height / height);
				gl.uniform1f(at.uT, t);
				gl.uniform4f(at.uB, b.left, b.top, b.width, b.height);
				gl.uniform1f(at.uS, scene.cell);
				gl.uniform2f(at.uGrid, ...(scene.grid ?? [5, 5]));
				gl.uniform2f(at.uHand, scene.hand.x, scene.hand.y);
				gl.uniform2f(at.uFrom, scene.from.x, scene.from.y);
				gl.uniform3fv(at.uTint, hex(scene.color));
				gl.uniform1i(at.uN, cells.length);
				if (cells.length) gl.uniform3fv(at.uCells, cells.flatMap((cell) => [cell.x, cell.y, cell.at]));
				gl.drawArrays(gl.TRIANGLES, 0, 3);
			}
		}
		if (!live) {
			this.scene = undefined;
			for (const canvas of [this.light, this.front]) canvas.style.visibility = 'hidden';
			return false;
		}
		if (scene!.effect in WITCH_GLSL) witchFront(c, scene!, t, height);
		for (const b of this.bits) {
			const a = t - b.at;
			if (a < 0 || a > b.life) continue;
			const k = b.drag > 0 ? (1 - Math.exp(-b.drag * a)) / b.drag : a;
			const x = b.x + b.vx * k;
			const y = b.y + b.vy * k + 0.5 * b.g * a * a;
			const p = a / b.life;
			const fade = Math.min(1, p / 0.04) * Math.min(1, (1 - p) / 0.3);
			if (b.k === 'spark') {
				const e = Math.exp(-b.drag * a);
				const [dx, dy] = [b.vx * e, b.vy * e + b.g * a];
				const tail = 0.03 * (1 - 0.6 * p);
				const hot = scene!.effect === 'mow' ? ['#f4ffd0', '#9dff4a'] : scene!.effect === 'claws' ? ['#fff0fb', '#ff4fc0'] : ['#fff3c4', '#ff8a24'];
				c.globalCompositeOperation = 'lighter';
				c.lineCap = 'round';
				c.globalAlpha = fade * 0.55;
				c.strokeStyle = hot[1];
				c.lineWidth = b.r * 3.6;
				c.beginPath();
				c.moveTo(x - dx * tail, y - dy * tail);
				c.lineTo(x, y);
				c.stroke();
				c.globalAlpha = fade;
				c.strokeStyle = hot[0];
				c.lineWidth = b.r * 1.1;
				c.stroke();
				c.globalCompositeOperation = 'source-over';
			} else {
				c.save();
				c.globalAlpha = fade * (b.k === 'bubble' ? 0.9 : 1);
				c.translate(x, y);
				if (b.k === 'drop' || b.k === 'slime') {
					const vy = b.vy * Math.exp(-b.drag * a) + b.g * a;
					const vx = b.vx * Math.exp(-b.drag * a);
					c.rotate(Math.atan2(vy, vx));
					c.scale(1 + Math.min(1.6, Math.hypot(vx, vy) / (scene!.cell * 9)), 0.8);
				} else c.rotate(b.rot + b.vr * a);
				c.drawImage(paint(b.k, b.v), -b.r, -b.r, b.r * 2, b.r * 2);
				c.restore();
			}
		}
		c.globalAlpha = 1;
		return true;
	}
}

let shared: MoveFx | undefined;
/** the one MoveFx of the game; the first call (the title screen) starts building it */
export const moveFx = (used?: string[]) => {
	if (!shared) {
		shared = new MoveFx();
		void shared.prepare(used);
	}
	return shared;
};
