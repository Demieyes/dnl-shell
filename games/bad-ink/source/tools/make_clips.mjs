// Bad Ink: the artist's clips, free. Two drawn poses (source/art/artist-idle.png, artist-lunge.png) moved by code and filmed
// frame by frame with a see-through background, then saved as WebM (and WebP for iPhones) in the clips' 900 x 1600 canvas.
//   . /tmp/fxh/env.sh; node games/bad-ink/source/tools/make_clips.mjs [clip ...]
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const { chromium } = await import(process.env.PW);
const G = 'games/bad-ink/', FPS = 24, SECS = 4, W = 900, H = 1600;
const uri = (f) => 'data:image/png;base64,' + fs.readFileSync(G + 'source/art/' + f).toString('base64');
// both poses cut to their own edges first (python), so the page places them by size alone
execFileSync('python3', ['-c', `
from PIL import Image
for n in ('artist-idle','artist-lunge'):
    im=Image.open('${G}source/art/'+n+'.png').convert('RGBA'); im=im.crop(im.getbbox()); im.save('/tmp/bi_'+n+'.png'); print(n, im.size)
# and scaled to the size they are drawn at, with a sharp filter: a browser scaling a big picture down softens it (the first clips
# kept 67% of the still's detail; Engine's Discord, 29 Dec 2026: "the character's animation looks pretty blurry")
a=Image.open('/tmp/bi_artist-idle.png'); b=Image.open('/tmp/bi_artist-lunge.png'); s=985/a.height
# (twice that size: the page is filmed at double size and each frame brought down with a sharp filter, so the small turns and squashes do not blur him either)
a.resize((round(a.width*s*2),1970),Image.LANCZOS).save('/tmp/bi_artist-idle-s.png'); b.resize((round(b.width*s*2.116),round(b.height*s*2.116)),Image.LANCZOS).save('/tmp/bi_artist-lunge-s.png')
`], { stdio: 'inherit' });
const size = (f) => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const [w1, h1] = size('/tmp/bi_artist-idle.png'), [w2, h2] = size('/tmp/bi_artist-lunge.png');
const P1H = 985, s1 = P1H / h1, P1W = w1 * s1, CX = 380, FLOOR = 1310; // his boots stand above the control bar and the buy coin, on the shop floor
const s2 = s1 * 1.058, P2W = w2 * s2, P2H = h2 * s2;
const page1 = `<!doctype html><style>html,body{margin:0;background:transparent}#c{position:relative;width:${W}px;height:${H}px;overflow:hidden}
img{position:absolute;transform-origin:${CX}px ${FLOOR}px;will-change:transform}
#p1{left:${(CX - P1W / 2).toFixed(1)}px;top:${(FLOOR - P1H).toFixed(1)}px;width:${P1W.toFixed(1)}px;height:${P1H}px;transform-origin:${(P1W / 2).toFixed(1)}px ${P1H}px}
#p2{left:3px;top:${(FLOOR + 4 - P2H).toFixed(1)}px;width:${P2W.toFixed(1)}px;height:${P2H.toFixed(1)}px;transform-origin:${(CX - 3).toFixed(1)}px ${P2H.toFixed(1)}px}</style>
<div id="c"><img id="p1" src="data:image/png;base64,${fs.readFileSync('/tmp/bi_artist-idle-s.png').toString('base64')}"><img id="p2" src="data:image/png;base64,${fs.readFileSync('/tmp/bi_artist-lunge-s.png').toString('base64')}"></div>
<script>
const TAU=Math.PI*2,sin=Math.sin,cos=Math.cos,abs=Math.abs,exp=Math.exp;
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)), smooth=(a,b,t)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)}, outCubic=x=>1-Math.pow(1-clamp(x),3);
const p1=document.getElementById('p1'),p2=document.getElementById('p2');
// one pose shows at a time; each call gives its shift, turn and squash about his boots
const show=(el,o)=>{const other=el===p1?p2:p1;other.style.opacity=0;el.style.opacity=1;el.style.transform='translate('+(o.x||0).toFixed(2)+'px,'+(o.y||0).toFixed(2)+'px) rotate('+(o.r||0).toFixed(2)+'deg) scale('+(o.sx||1).toFixed(4)+','+(o.sy||1).toFixed(4)+')'};
const shake=(t,k=1)=>({x:1.9*k*sin(TAU*17*t),y:1.4*k*cos(TAU*21*t)});
const rest=(t,k=1)=>{const j=shake(t,k),big=smooth(2.35,2.45,t)*(1-smooth(2.7,2.85,t));return {x:j.x*(1+2.2*big),y:j.y*(1+2.2*big),sy:1+0.009*sin(TAU*0.5*t),sx:1-0.004*sin(TAU*0.5*t)}};
const land=(t,t0)=>{const v=t-t0,b=v>0?exp(-7*v)*cos(17*v):0;return {sx:1+0.07*b,sy:1-0.09*b}};
function lunge(t,from,jabs=0,hopK=1){const u=t-from,st=exp(-8*u)*cos(21*u),j=shake(t,2.6);const jab=jabs?28*sin(TAU*jabs*u)*smooth(0.3,0.5,u):0;
  return {x:-46*(1-outCubic(u/0.16))+j.x+jab,y:-13*hopK*abs(sin(TAU*1.45*u))*smooth(0.25,0.5,u)+j.y,r:1.8*sin(TAU*1.45*u)+(jabs?2*sin(TAU*jabs*u):0),sx:1+0.11*st+(jabs?0.03*sin(TAU*jabs*u):0),sy:1-0.09*st}}
const crouch=(t,a,b)=>{const k=smooth(a,b,t),j=shake(t);return {x:j.x,y:j.y,sx:1+0.07*k,sy:1-0.1*k}};
const jump=(t,a,b)=>{const p=clamp((t-a)/(b-a)),up=sin(Math.PI*p),j=shake(t);return {x:j.x,y:-90*up+j.y,sx:1-0.06*up+0.08*(p>0.92),sy:1+0.08*up-0.08*(p>0.92),r:-3*sin(TAU*p)}};
const CLIPS={
 idle:t=>show(p1,rest(t)),
 win:t=>t<0.14?show(p1,crouch(t,0,0.14)):t<2.6?show(p2,lunge(t,0.14)):show(p1,{...rest(t),...land(t,2.6)}),
 bigwin:t=>t<0.14?show(p1,crouch(t,0,0.14)):t<3.4?show(p2,lunge(t,0.14,1.5,1.8)):show(p1,{...rest(t),...land(t,3.4)}),
 bonus:t=>t<0.14?show(p1,crouch(t,0,0.14)):t<1.1?show(p2,lunge(t,0.14)):t<1.75?show(p1,jump(t,1.1,1.75)):t<2.75?show(p2,lunge(t,1.75,2,1.4)):t<3.4?show(p1,jump(t,2.75,3.4)):show(p1,{...rest(t),...land(t,3.4)}),
 tease:t=>{const k=smooth(0,0.5,t)*(1-smooth(3.6,4,t)),j=shake(t,1+3.2*k*(0.6+0.4*sin(TAU*1.5*t)));show(p1,{x:j.x+10*k,y:j.y,r:4*k,sx:1+0.05*k,sy:1-0.07*k+0.012*sin(TAU*3*t)*k})},
 // what he does as a spin starts, and now and then when left alone (game.character.spinBeats, extras; studio rule 17):
 // idle2: a quick lunge at the board and back; idle3: a caffeine jolt, a startled hop and a shiver
 idle2:t=>t<0.12?show(p1,crouch(t,0,0.12)):t<0.95?show(p2,lunge(t,0.12,1.5,1.2)):show(p1,{...rest(t),...land(t,0.95)}),
 idle3:t=>{if(t<0.1)return show(p1,crouch(t,0,0.1));if(t<0.5){const p=(t-0.1)/0.4,up=sin(Math.PI*p),j=shake(t,3.2);return show(p1,{x:j.x,y:-58*up+j.y,sx:1-0.05*up,sy:1+0.07*up,r:-3.5*sin(TAU*p)})}const j=shake(t,1+3*exp(-5*(t-0.5)));return show(p1,{...rest(t),x:j.x,y:j.y,...land(t,0.5)})},
 letdown:t=>{const k=smooth(0.05,0.35,t)*(1-smooth(3.3,3.9,t)),sag=exp(-5*Math.max(t-0.05,0))*cos(13*t),j=shake(t,1-0.7*k);show(p1,{x:j.x-8*k,y:j.y,r:-5*k+1.2*k*sin(TAU*0.75*t),sx:1+0.06*k+0.04*sag*k,sy:1-0.09*k-0.05*sag*k})},
};
window.seek=(c,t)=>CLIPS[c](t);
</script>`;
fs.writeFileSync('/tmp/bi_clips.html', page1);
const want = process.argv.slice(2).length ? process.argv.slice(2) : ['idle', 'idle2', 'idle3', 'win', 'bigwin', 'bonus', 'tease', 'letdown'];
const LEN = { idle2: 1.6, idle3: 1.5 }; // seconds, where a clip is not the usual four
const b = await chromium.launch({ executablePath: process.env.CHROME });
const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
p.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 300)));
await p.goto('file:///tmp/bi_clips.html'); await p.waitForTimeout(500);
for (const c of want) {
	const dir = '/tmp/bi_clip'; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
	for (let i = 0; i < Math.round(FPS * (LEN[c] ?? SECS)); i++) { await p.evaluate(([c, t]) => window.seek(c, t), [c, i / FPS]); await p.screenshot({ path: `${dir}/${String(i).padStart(4, '0')}.png`, omitBackground: true }); }
	// his rest is then brought to life part by part (source/tools/life.py), before it is encoded
	if (c === 'idle') execFileSync('python3', [G + 'source/tools/life.py', dir], { stdio: 'inherit' });
	const out = `${G}assets/character/${c}`;
	execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', dir + '/%04d.png', '-vf', `scale=${W}:${H}:flags=lanczos`, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '2', '-row-mt', '1', '-auto-alt-ref', '0', out + '.webm']);
	execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', dir + '/%04d.png', '-vf', 'scale=450:800:flags=lanczos', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '58', '-loop', '0', out + '.webp']);
	if (c === 'win') fs.copyFileSync(dir + '/0030.png', '/tmp/bi_win_frame.png');
	if (!process.env.KEEP) fs.rmSync(dir, { recursive: true, force: true });
	console.log(c, Math.round(fs.statSync(out + '.webm').size / 1024) + ' KB webm', Math.round(fs.statSync(out + '.webp').size / 1024) + ' KB webp');
}
await b.close();
