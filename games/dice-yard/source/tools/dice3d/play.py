sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.cycles.pixel_filter_type='BOX'; sc.render.use_persistent_data=True
vl=sc.view_layers[0]; vl.use_pass_diffuse_direct=vl.use_pass_diffuse_color=vl.use_pass_normal=vl.use_pass_emit=True
sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.exr_codec='NONE'
J={}
for g_,p_ in PIV.items():
    e=bpy.data.objects.new('J'+g_,None); col.objects.link(e); e.location=p_; J[g_]=e
for g_,e in J.items():
    if g_!='root': e.parent=J['root']; e.matrix_parent_inverse=Matrix.Translation(-Vector(PIV['root']))
for o in col.all_objects:
    if o.type=='MESH': e=J[o['g']]; o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-Vector(PIV[o['g']]))
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def up(t,a,b,c,d): return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))          # rises a..b, holds, falls c..d
def osc(t,a,b,n): return math.sin(2*math.pi*n*(t-a)/(b-a))*math.sin(math.pi*(t-a)/(b-a)) if a<t<b else 0
def pose(clip,t):
    D={}
    def P(g,loc=(0,0,0),rot=(0,0,0),sc_=(1,1,1)):
        if g not in J: return
        l,r0,s0=D.get(g,((0,0,0),(0,0,0),(1,1,1))); sc_=(sc_,)*3 if not hasattr(sc_,'__len__') else sc_; D[g]=(tuple(a+b for a,b in zip(l,loc)),tuple(a+b for a,b in zip(r0,rot)),tuple(a*b for a,b in zip(s0,sc_)))
    def blink(a,b,k=1):
        for g in J:
            if g.startswith('lid'): P(g,rot=(58*k*up(t,a,a+(b-a)*.35,a+(b-a)*.6,b),0,0))
    def look(x,z=0):
        for g in J:
            if g.startswith('gaze'): P(g,rot=(z,0,x))
    def squash(k): P('root',sc_=(1+k*.55,1+k*.55,1-k))
    def fly(g,a,b,vx,vz,grav=2.2,s0=1,spin=0,vy=0,grow=0,st=0):
        if a<t<b: u=(t-a)/(b-a); P(g,loc=(vx*(st+(1-st)*u),vy*u,vz*u-grav*u*u),rot=(0,spin*u,0),sc_=s0*(1+grow*u)*min(1,u*7)*min(1,(1-u)*4))
        else: P(g,sc_=0)
    for g in FX: 
        if clip=='idle' or True: D[g]=((0,0,0),(0,0,0),(0,0,0))
    def fx(g,*a,**k): D.pop(g,None); fly(g,*a,**k)
    n=name; S=math.sin; tau=2*math.pi
    if clip=='idle':
        # every one moves its whole body, each in its own way: (sway, hop, roll, hops a loop)
        sw,ho,ro,nh=dict(rooster=(.10,.20,5,2),milk=(.12,.12,8,2),hay=(.20,.10,5,1),crate=(.17,.12,7,1),bull=(.06,.10,6,1),cow=(.12,.15,8,2),pig=(.10,.11,4,2),goat=(.12,.20,8,2),sheep=(.10,.24,8,3),wild=(.10,.18,8,2),bonus=(.20,.05,8,1))[n]
        bb=abs(S(math.pi*t*nh)); land=max(0,1-bb*4)*(1 if ho>.12 else .5); P('root',loc=(sw*S(tau*t),0,ho*bb),rot=(0,ro*S(tau*t),0),sc_=(1+.05*land-.0*1,1+.05*land,1-.08*land)); rest=1/ (1-.08*(1 if ho>.12 else .5)); P('root',sc_=(1/(1+.05*(1 if ho>.12 else .5)),1/(1+.05*(1 if ho>.12 else .5)),rest))
        if n=='rooster':
            y=-13*up(t,.06,.12,.32,.38)+22*up(t,.44,.50,.74,.82); P('root',rot=(0,-y*.22,y)); P('comb',rot=(0,osc(t,.06,.5,3)*13+osc(t,.44,.98,4)*13,0)); P('tail',rot=(0,osc(t,0,1,3)*7,0)); P('beakL',rot=(26*(up(t,.54,.58,.60,.64)+up(t,.65,.69,.71,.75)),0,0)); P('wattle',rot=(0,osc(t,.05,.98,4)*16,0)); P('wing',rot=(0,18*up(t,.5,.56,.66,.76),0)); blink(.22,.30); blink(.84,.92)
        if n=='milk':
            look(24*up(t,.08,.14,.30,.36)-26*up(t,.38,.44,.60,.66)); P('brow',loc=(0,0,.09*up(t,.08,.14,.2,.26)+.09*up(t,.26,.30,.34,.40)),rot=(0,7*up(t,.38,.44,.60,.66),0)); a=up(t,.58,.66,.74,.86); P('lid',loc=(0,0,.17*a),rot=(0,osc(t,.58,.9,3)*15,0)); P('root',rot=(0,osc(t,.55,.95,3)*4,0)); blink(.68,.76)
        if n=='hay':
            P('root',rot=(0,6.5*S(tau*t),5*S(tau*t))); P('stem',rot=(0,16*S(tau*t*2),12*S(tau*t))); P('eyes',sc_=(1,1,1-.55*up(t,.42,.48,.52,.60)))
        if n=='crate':
            w=S(tau*t); P('stalk',rot=(0,13*w,0)); P('leafR',loc=(.1*w,0,0),rot=(0,13*w+12*S(tau*t*2),0)); P('leafL',loc=(.1*w,0,0),rot=(0,13*w-12*S(tau*t*2),0)); look(26*up(t,.05,.12,.3,.37)-26*up(t,.42,.5,.7,.78),0); blink(.34,.42); blink(.86,.94); P('root',rot=(0,-3*w,0)); P('mouth',sc_=(1+.10*up(t,.5,.56,.7,.78),1,1))
        if n=='bull':
            a=up(t,.12,.34,.38,.46); P('root',rot=(-9*a+6*up(t,.42,.48,.60,.74),0,0),loc=(0,0,0)); P('ring',rot=(20*osc(t,.40,1,2.5)+6*S(tau*t),0,0)); P('brow',loc=(0,0,.06*a-.07*up(t,.42,.48,.66,.80))); P('muz',sc_=1+.09*a); look(0,8*a); blink(.02,.10)
            for q in range(4): sd=1 if q%2==0 else -1; fx(f'puff{q}',.44+.10*(q//2),.80+.10*(q//2),sd*.75,.18,.0,1.0,0,-.3,.7)
        if n=='cow':
            for g,o_ in (('tearA',0),('tearB',.45),('tearC',.7)):
                u=(t+o_)%1; k=smooth(u/.35) if u<.8 else 1-smooth((u-.8)/.2); u0=o_; k0=smooth(u0/.35) if u0<.8 else 1-smooth((u0-.8)/.2); fall=lambda v: -.55*smooth((v-.45)/.5); P(g,loc=(0,0,fall(u)-fall(u0)*0),sc_=max(.05,k))
            P('root',rot=(5*up(t,.1,.3,.6,.85),0,0),sc_=(1,1,1-.045*abs(S(tau*t*2)))); P('muz',sc_=(1,1,1+.08*S(tau*t*4)*up(t,.1,.2,.7,.9)))
            for sd in (-1,1): P(f'ear{sd}',rot=(0,sd*(13*S(tau*t)+0),0))
            P('brow',loc=(0,0,.06*up(t,.1,.25,.6,.8))); look(0,-10*up(t,.15,.3,.6,.8)); blink(.68,.80); P('tuft',rot=(0,8*S(tau*t),0))
        if n=='pig':
            P('root',rot=(0,7*S(tau*t),5*S(tau*t))); look(20*S(tau*t),6); P('therm',rot=(0,10*S(tau*t*2),0)); P('snout',sc_=(1+.07*S(tau*t*2),1,1-.07*S(tau*t*2))); u=t; P('sweat',loc=(0,0,-.5*smooth((u-.35)/.4)),sc_=1-up(t,.62,.75,.80,.97)*.99); blink(.42,.62,.8)
            for sd in (-1,1): P(f'ear{sd}',rot=(6*S(tau*t+1)-6*S(1),sd*9*S(tau*t),0))
            fx('bub0',.55,.98,.25,.65,0,.5); fx('bub1',.66,.99,-.2,.5,0,.35)
        if n=='goat':
            c=S(tau*t*3)*up(t,.05,.12,.6,.7); P('muz',loc=(.06*c,0,-.03*abs(c)),rot=(0,7*c,0)); P('beard',loc=(.06*c,0,-.03*abs(c)),rot=(0,15*c+6*S(tau*t),0)); P('brow',loc=(0,0,.13*(up(t,.66,.71,.75,.80)+up(t,.81,.86,.89,.95)))); P('ear1',rot=(0,-26*up(t,.3,.34,.36,.44),0)); P('ear-1',rot=(0,26*up(t,.5,.54,.56,.64),0)); P('root',rot=(0,4.5*S(tau*t),6*S(tau*t))); blink(.2,.28); look(20*up(t,.64,.7,.85,.95))
        if n=='sheep':
            j=S(tau*t*9)*up(t,.05,.15,.75,.9); P('root',loc=(.035*j,0,0)); look(26*up(t,.04,.09,.26,.31)-28*up(t,.36,.41,.62,.67)); a=up(t,.36,.42,.62,.75)
            for sd in (-1,1): P(f'ear{sd}',rot=(0,-sd*24*a,0)); P(f'eye{sd}',sc_=1+.10*a); P(f'gaze{sd}',sc_=1+.10*a)
            P('mouth',sc_=(1-.15*a,1,1+.22*a)); P('wool',sc_=(1+.03*S(tau*t),1+.03*S(tau*t),1+.07*S(tau*t))); P('brow',loc=(0,0,.10*a))
        if n=='wild':
            b=abs(S(tau*t*2))*up(t,.02,.12,.8,.98); P('root',loc=(0,0,.09*b),rot=(-5*b,3*S(tau*t),0)); P('mouth',sc_=(1,1,1+.12*b)); P('hat',loc=(0,0,.13*b),rot=(0,5*S(tau*t*2),0)); P('eyes',loc=(0,0,.03*b)); P('sign',rot=(0,4*S(tau*t),0))
        if n=='bonus':
            k=osc(t,.08,.52,3); P('egg',rot=(0,8*k,0)); P('top',rot=(0,8*k,0),loc=(lambda q,x,z: (x*math.cos(q)+z*S(q)-x,0,-x*S(q)+z*math.cos(q)-z))(R_(8*k),.6,2.0)); a=up(t,.58,.66,.80,.90); P('top',loc=(.10*a,0,.06*a),rot=(0,26*a,0)); D.pop('chick',None); P('chick',loc=(0,0,.04+.32*a),sc_=.86 if a>.02 else 0); P('sign',sc_=1+.05*S(tau*t)*up(t,0,.1,.9,1))
    else:
        h=0
        def hop(H,a=.14,b=.52,sq=.16):
            nonlocal h
            u=(t-a)/(b-a); h=4*H*u*(1-u) if 0<u<1 else 0; squash(sq*up(t,0,a*.75,a*.8,a*1.15)-.10*up(t,a,a+.05,a+.12,b)+sq*up(t,b-.01,b+.05,b+.07,b+.16)-.05*up(t,b+.14,b+.2,b+.22,b+.32)); P('root',loc=(0,0,h)); return max(0,min(1,u))
        if n=='rooster':
            u=hop(.42,.16,.60); f=osc(t,.14,.66,4); P('wing',rot=(0,40*up(t,.12,.2,.58,.7)+30*f,0)); P('tail',rot=(0,10*f,0),sc_=1+.18*up(t,.14,.22,.6,.8)); a=up(t,.18,.24,.62,.72); P('beakL',rot=(44*a,0,0),loc=(0,0,-.05*a)); P('beakU',rot=(-14*a,0,0)); P('comb',rot=(0,osc(t,.1,1,5)*18,0),sc_=(1,1,1+.22*a)); P('root',rot=(-13*a,7*f,0)); P('wattle',rot=(0,osc(t,.1,1,5)*24,0)); blink(.80,.90)
        if n=='milk':
            hop(.16,.12,.36,.14); P('root',rot=(0,osc(t,.1,.85,5)*8,0)); u=max(0,min(1,(t-.16)/.56)); k=4*u*(1-u); P('lid',loc=(0,0,.46*k),rot=(0,24*S(math.pi*u),0)); P('mouth',sc_=(1.06,1,1+.35*up(t,.15,.24,.6,.75))); P('brow',loc=(0,0,.14*up(t,.15,.22,.6,.75)))
            for q in range(8): x=(-1.15,1.1,-.75,.8,-.4,.45,-.95,.1)[q]; fx(f'milk{q}',.16+.035*(q%4),.62+.04*(q%4),x,1.35-.2*abs(x),1.8,1,st=.35)
        if n=='hay':
            u=hop(.46,.14,.58,.2); P('root',rot=(0,0,360*smooth(u))); P('stem',rot=(0,40*S(math.pi*u),0))
            for q in range(12): a=q/12*tau; fx(f'bit{q}',.12+.02*(q%5),.72+.03*(q%4),1.45*math.cos(a),1.0+.35*S(a*2),1.7,1,240*(1 if q%2 else -1),st=.72)
        if n=='crate':
            hop(.22,.14,.50,.16); a=up(t,.20,.34,.66,.88); w=osc(t,.2,1,4); P('stalk',rot=(0,12*w,0),sc_=(1+.2*a,1+.2*a,1+.45*a)); z=.20*a
            for g,sd in (('leafR',1),('leafL',-1)): P(g,loc=(.12*w,0,z),rot=(0,12*w-sd*26*osc(t,.2,1,5),0),sc_=1+.30*a)
            P('root',rot=(0,-7*w,0)); P('mouth',sc_=(1.05,1,1+.3*a))
            for g in ('eye0','eye1','gaze0','gaze1','lid0','lid1'): P(g,sc_=1+.12*a)
            for q in range(8): fx(f'lf{q}',.2+.03*(q%4),.74+.03*(q%4),(-1.2,1.2,-.8,.85,-1.45,1.4,-.3,.4)[q],(.95,.7,1.15,.5,.45,.85,1.3,1.05)[q],1.5,1,300,st=.45)
        if n=='bull':
            a=up(t,.02,.20,.24,.32); b=up(t,.25,.33,.44,.62); P('root',loc=(0,.5*a,.20*b),rot=(-17*a+17*b,osc(t,.30,.95,4)*8,0),sc_=1+.05*b); squash(.10*a); P('ring',rot=(24*osc(t,.25,1,4),0,0),loc=(0,0,.06*b)); P('brow',loc=(0,0,.08*a-.10*b)); P('muz',sc_=1+.10*a)
            for q in range(6): sd=1 if q%2==0 else -1; fx(f'puff{q}',.30+.09*(q//2),.72+.09*(q//2),sd*1.15,.35,0,1.25,0,-.2,.9)
        if n=='cow':
            hop(.18,.10,.30,.14); b=S(tau*t*5)*up(t,.12,.22,.7,.85); P('root',rot=(-10*up(t,.1,.22,.7,.86),4*b,0),sc_=(1,1,1+.03*b)); P('muz',sc_=(1.05,1,1+.24*up(t,.12,.2,.7,.85)+.05*b)); P('brow',loc=(0,0,.12*up(t,.1,.2,.7,.85))); blink(.14,.78,1)
            for sd in (-1,1): P(f'ear{sd}',rot=(0,-sd*(34*up(t,.1,.2,.7,.88)+10*b),0))
            for q in range(8): sd=1 if q%2==0 else -1; fx(f'cry{q}',.14+.12*(q//2),.50+.12*(q//2),sd*(1.0+.12*(q%3)),1.1,2.3,1.25,sd*120)
            for g in('tearA','tearB','tearC'): P(g,sc_=1-.98*up(t,.10,.16,.80,.95))
        if n=='pig':
            sh=S(tau*t*12)*up(t,.02,.08,.28,.36); a=up(t,.10,.32,.36,.42); b=up(t,.38,.44,.52,.70); P('root',loc=(.05*sh,0,.12*b),sc_=(1+.10*a-.05*b,1+.10*a,1+.05*a+.08*b),rot=(-8*b,osc(t,.4,1,3)*8,0)); P('therm',rot=(0,osc(t,.05,1,6)*14,0),sc_=1+.18*a); P('snout',sc_=1+.16*a); P('mouth',sc_=(1-.25*b,1,1+2.0*b))
            for g in ('eye0','eye1','gaze0','gaze1','lid0','lid1'): P(g,sc_=1+.13*a)
            for sd in (-1,1): P(f'ear{sd}',rot=(-30*a+20*b,0,0))
            for q in range(7): fx(f'bub{q}',.38+.035*q,.80+.028*q,(-.8,.7,-.35,.95,-1.05,.3,0)[q],(1.5,1.7,1.95,1.2,1.0,1.45,2.1)[q],0,(1.2,.9,1.4,.7,.8,1,.7)[q])
        if n=='goat':
            u=hop(.50,.16,.60,.2); P('root',loc=(0,0,0),rot=(0,-360*smooth(u),0)); c=osc(t,.6,1,2); P('beard',rot=(0,34*S(math.pi*u)*1+16*c,0)); P('brow',loc=(0,0,.12*up(t,.66,.72,.8,.92)))
            # turns about its middle, not its feet
            th=R_(-360*smooth(u)); D['root']=((D['root'][0][0]-S(th),0,D['root'][0][2]+1-math.cos(th)),)+D['root'][1:]
        if n=='sheep':
            hop(.36,.10,.52,.16); a=up(t,.08,.15,.50,.70); P('wool',sc_=(1+.10*a,1+.10*a,1+.24*a)); P('mouth',sc_=(1+.15*a,1,1+.55*a)); P('brow',loc=(0,0,.2*a)); P('root',loc=(.04*S(tau*t*10)*a,0,0))
            for sd in (-1,1): P(f'ear{sd}',rot=(0,-sd*(44*a+osc(t,.5,1,3)*14),0)); P(f'eye{sd}',sc_=1+.30*a); P(f'gaze{sd}',sc_=1+.30*a)
        if n=='wild':
            hop(.20,.12,.36,.14); u=max(0,min(1,(t-.14)/.56)); P('hat',loc=(0,0,.44*4*u*(1-u)),rot=(0,14*S(tau*u),360*smooth(u))); b=abs(S(tau*t*3))*up(t,.3,.36,.8,.95); a=up(t,.14,.22,.75,.9); P('root',rot=(-9*a,osc(t,.2,.95,4)*6,0),loc=(0,0,.05*b)); P('mouth',sc_=(1.05,1,1+.28*a)); P('sign',rot=(0,osc(t,.1,.95,4)*11,0),sc_=1+.08*a)
        if n=='bonus':
            k=osc(t,.0,.32,4); a=up(t,.28,.36,.72,.86); P('egg',rot=(0,10*k,0)); P('top',rot=(0,10*k,0),loc=(lambda q,x,z: (x*math.cos(q)+z*S(q)-x,0,-x*S(q)+z*math.cos(q)-z))(R_(10*k),.6,2.0)); P('top',loc=(.46*a,0,.20*a),rot=(0,58*a+osc(t,.36,.8,3)*8,0)); D.pop('chick',None); P('chick',loc=(0,0,-.02+.62*a),sc_=.94 if a>.01 else 0,rot=(0,osc(t,.36,.82,3)*12,0)); P('sign',sc_=1+.12*up(t,.28,.36,.6,.8),rot=(0,osc(t,.28,.9,4)*6,0)); squash(.05*up(t,.2,.26,.28,.34))
            for q in range(8): an=q/8*tau+.3; fx(f'sp{q}',.30+.02*(q%4),.74+.03*(q%4),1.25*math.cos(an),.10+.62*S(an),.1,1.15,120,st=.9)
    return D
import sys as _s; _s.path.insert(0,'/home/claude/dice3d'); from toon import toon; import cv2, numpy as np, os
BASE_LENS,BX,BY=cam.lens,cam.shift_x,cam.shift_y
DOWN=.07; IZ=720/560
def shot(clip,t,zoom,size,ss=2,spp=5):
    D=pose(clip,t) if clip!='still' else {g:((0,0,0),(0,0,0),(0,0,0)) for g in FX}
    for g,e in J.items():
        l,ro,sl=D.get(g,((0,0,0),(0,0,0),(1,1,1))); e.location=Vector(PIV[g])+Vector(l); e.rotation_euler=[R_(v) for v in ro]; e.scale=[max(v,1e-4) for v in sl]
    for o in col.all_objects:
        if o.type=='MESH' and o['g'] in FX: o.hide_render=max(D.get(o['g'],(0,0,(0,)))[2])<.03
    cam.lens=BASE_LENS/zoom; cam.shift_x=BX/zoom; cam.shift_y=BY/zoom+(DOWN if clip=='win' else 0); sc.render.resolution_x=sc.render.resolution_y=size*ss; sc.cycles.samples=spp
    f=f'/tmp/an_{name}.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); return cv2.cvtColor(toon(f,None,tuple(SUN),ss),cv2.COLOR_RGBA2BGRA)
def sheet(clip,frames,zoom,size,out,cols=6):
    S_=np.zeros((-(-frames//cols)*size,cols*size,4),np.uint8)
    for i in range(frames): y,x=i//cols*size,i%cols*size; S_[y:y+size,x:x+size]=shot(clip,i/frames,zoom,size)
    cv2.imwrite(out,S_)
W_='/home/claude/dice3d/out/'; os.makedirs(W_,exist_ok=True)
if 'still' in sys.argv[4:]: cv2.imwrite(W_+name+'.png',shot('still',0,1,1024 if 'big' in sys.argv else 512,2,8))
if 'test' in sys.argv[4:]: sheet('idle',12,IZ,200,W_+name+'_i.png',12); sheet('win',12,768/560,200,W_+name+'_w.png',12)
if 'full' in sys.argv[4:]: sheet('win',36,768/560,256,W_+name+'_win.png'); sheet('idle',36,IZ,232,W_+name+'_idle.png')
if 'idleonly' in sys.argv[4:]: sheet('idle',36,IZ,232,W_+name+'_idle.png')
