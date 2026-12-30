"""Builds the moving version of make/toonmake: python3 rig.py -> dice_anim.py"""
s=open('toonmake.py').read()
def r(a,b,c=1):
    global s
    assert a in s,a[:90]; s=s.replace(a,b,c)
def before(a,g): r(a,g+a)
# --- groups: everything made after G('name',pivot) belongs to that part
r("def obj(n,me,m=None):","""CUR='root'; PIV={'root':(0,0,-1)}; FX=set()
def G(n,p=None,fx=False):
    global CUR
    for o in col.all_objects:
        if 'g' not in o: o['g']=CUR
    CUR=n
    if p is not None: PIV[n]=p
    if fx: FX.add(n)
def obj(n,me,m=None):""")
r("    o=bpy.data.objects.new(n,me); col.objects.link(o)\n","    o=bpy.data.objects.new(n,me); col.objects.link(o); o['g']=CUR\n")
r("metal=coat=sss=bump=0; rough=1","metal=coat=sss=bump=0; rough=1; h2=None")
# eyes
r("    ball((x,y,z),r,WHITE); d=Vector","    global CUR; was=CUR; k=sum(1 for q in PIV if q.startswith('eye')); G(f'eye{k}',(x,y,z)); ball((x,y,z),r,WHITE); G(f'gaze{k}',(x,y,z)); d=Vector")
r("    o=ball((x,y,z),r*1.1,lid,","    G(f'lid{k}',(x,y,z)); o=ball((x,y,z),r*1.1,lid,")
r("s.thickness=.04; s.offset=1\n","s.thickness=.04; s.offset=1\n    G(was)\n")
def sub(sec,pairs):
    """inside `if name=='sec'` only"""
    global s
    i=s.index(f"if name=='{sec}':"); j=s.find("\nif name==",i); k=s.find("\n# ----",i); j=min(x for x in (j,k) if x>0); t=s[i:j]
    for a,b in pairs: assert a in t,(sec,a[:80]); t=t.replace(a,b,1)
    s=s[:i]+t+s[j:]
sub('rooster',[("'ffb703'","'ff7d1a'"),("'ff7a00'","'ffd21f'"),("'d95300'","'f0a800'"),
 ("    blend([ball((x*.92","    G('comb',(0,-.2,1.0)); blend([ball((x*.92"),("    eye(-.40,.30","    G('root'); eye(-.40,.30"),
 ("    beak(-.12,.23,.72,.40,-.20,O); beak(","    G('beakU',(0,-.95,-.12)); beak(-.12,.23,.72,.40,-.20,O); G('beakL',(0,-.95,-.36)); beak("),
 ("    blend([ball((-.13,-1.08,-.60)","    G('wattle',(0,-1.05,-.42)); blend([ball((-.13,-1.08,-.60)"),
 ("    for i,(a,m) in enumerate([(-10,FO),(14,FR)]): feather((-.92,-.30+.1*i,-.12-.1*i),(math.radians(0),math.radians(-62-26*i),0),.92-.1*i,.24,m,.1)","    G('wing',(-.95,-.25,-.15))\n    for i,(a,m) in enumerate([(-10,FO),(14,FR)]): feather((-.90,-.30+.1*i,-.12-.12*i),(0,math.radians(-64-26*i),0),.74-.08*i,.25,m,.1)\n    G('tail',(.35,.8,.3))"),
 ("(-12,1.65,T1),(12,1.7,T2),(34,1.55,T1),(56,1.35,FR)","(-10,1.55,T1),(12,1.62,T2),(33,1.45,T1),(54,1.18,FR)")])
sub('bull',[("    for s in (-1,1): tube([(s*.10,-1.42,.45)" if "tube([(s*.10,-1.42,.45)" in s else "    for s in (-1,1): tube([(s*.12,-1.36,.56)","    G('brow',(0,-1.2,.7))\n    for s in (-1,1): tube([(s*.12,-1.36,.56)"),
 ("    blend([ball((-.30,-1.12,-.34)","    G('muz',(0,-1.0,-.4)); blend([ball((-.30,-1.12,-.34)"),
 ("    bpy.ops.mesh.primitive_torus_add(","    G('ring',(0,-1.5,-.30)); bpy.ops.mesh.primitive_torus_add("),
 ("    ball((0,-1.0,-.80),.4,NO","    G('root'); ball((0,-1.0,-.80),.4,NO"),
 ("L,.17,HR,.3)","L,.17,HR,.3)\n    PF=mat('puff','f4f4fa')\n    for q in range(6):\n        sd=-1 if q%2 else 1; G(f'puff{q}',(sd*.27,-1.5,-.27),True); ball((sd*.27,-1.5,-.27),.17,PF); ball((sd*.27+.12,-1.5,-.20),.12,PF); ball((sd*.27-.10,-1.5,-.32),.11,PF)")])
sub('cow',[("    ears(C,M,1.2,.62,38,.36)","    for sd in (-1,1): G(f'ear{sd}',(sd*.95,-.25,.72)); ears1(sd,C,M,1.2,.62,38,.36)\n    G('root')"),
 ("    for s in (-1,1): tube([(s*.14,-1.3,.86)","    G('brow',(0,-1.2,.7))\n    for s in (-1,1): tube([(s*.14,-1.3,.86)"),
 ("    for i,(x,a,L) in enumerate([(-.22","    G('tuft',(0,-.8,.95))\n    for i,(x,a,L) in enumerate([(-.22"),
 ("    blend([ball((-.28,-1.1","    G('muz',(0,-1.0,-.45)); blend([ball((-.28,-1.1"),
 ("    tear(-.70,-1.16,-.12,.15); tear(.76,-1.14,-.2,.17); tear(-.78,-1.1,-.62,.11)","    G('tearA',(-.70,-1.16,-.0)); tear(-.70,-1.16,-.12,.15); G('tearB',(.76,-1.14,-.05)); tear(.76,-1.14,-.2,.17); G('tearC',(-.78,-1.1,-.5)); tear(-.78,-1.1,-.62,.11)\n    for q in range(8):\n        sd=-1 if q%2 else 1; G(f'cry{q}',(sd*.55,-1.35,.2),True); tear(sd*.55,-1.35,.2,.13)")])
sub('pig',[("    for s in (-1,1):\n        e=feather(","    for s in (-1,1):\n        G(f'ear{s}',(s*.66,-.55,.86)); e=feather("),
 ("    eye(-.40,.28","    G('root'); eye(-.40,.28"),("    blend([ball((0,-1.05,-.24)","    G('snout',(0,-1.0,-.24)); blend([ball((0,-1.05,-.24)"),
 ("    ink(tube([(-.42,-1.03,-.72)","    G('mouth',(0,-1.0,-.68)); ink(tube([(-.42,-1.03,-.72)"),
 ("    tube([(.18,-1.05,-.66)","    G('therm',(.18,-1.05,-.66)); tube([(.18,-1.05,-.66)"),("    for x,z,r in((-.72","    G('root')\n    for x,z,r in((-.72"),
 ("    tear(.98,-1.0,.62,.12)","    G('sweat',(.98,-1.0,.80)); tear(.98,-1.0,.62,.12)\n    BU=mat('bub','a8ef4a')\n    for q in range(7): G(f'bub{q}',(0,-1.3,-.6),True); ball((0,-1.3,-.6),.16,BU); ink(ball((-.05,-1.44,-.54),.05,WHITE),0)")])
sub('goat',[("    for s in (-1,1):\n        P=[(s*.40,-.35,.95),(s*.52,-.30,1.45),(s*.86,.0,1.72),(s*1.22,.25,1.55),(s*1.34,.3,1.2)]","    for s in (-1,1):\n        P=[(s*.42,-.35,.95),(s*.54,-.30,1.32),(s*.86,-.05,1.52),(s*1.18,.2,1.36),(s*1.28,.25,1.04)]"),
 ("    ears(C,M,1.22,.42,22,.36)","    for sd in (-1,1): G(f'ear{sd}',(sd*.95,-.25,.5)); ears1(sd,C,M,1.22,.42,22,.36)\n    G('root')"),
 ("    for s,z in((-1,.80),(1,.66)):","    G('brow',(-.4,-1.2,.75))\n    for s,z in((-1,.80),(1,.66)):"),
 ("    blend([ball((0,-1.05,-.22)","    G('muz',(0,-1.0,-.2)); blend([ball((0,-1.05,-.22)"),
 ("    for x,a,L in((-.13,186","    G('beard',(0,-1.18,-.66))\n    for x,a,L in((-.13,186"),("    B=mat('pl'","    G('root'); B=mat('pl'")])
sub('sheep',[("    rnd=random.Random(4)","    G('wool',(0,0,.8)); rnd=random.Random(4)"),("    ears(C,IN,1.24,.42,14,.38)","    for sd in (-1,1): G(f'ear{sd}',(sd*.95,-.25,.45)); ears1(sd,C,IN,1.24,.42,14,.38)\n    G('root')"),
 ("        ball((s*.38,-1.0,.22),.37,WHITE); ball(","        G(f'eye{s}',(s*.38,-1.0,.22)); ball((s*.38,-1.0,.22),.37,WHITE); G(f'gaze{s}',(s*.38,-1.0,.22)); ball("),
 ("    for s in (-1,1): ink(tube([(s*.14,-1.32,.66)","    G('brow',(0,-1.2,.68))\n    for s in (-1,1): ink(tube([(s*.14,-1.32,.66)"),
 ("    ink(ball((-.03,-1.03,-.20)","    G('root'); ink(ball((-.03,-1.03,-.20)"),("    th=[2*math.pi","    G('mouth',(0,-1.0,-.60)); th=[2*math.pi")])
sub('milk',[("lathe([(.74,0),(.78,.04)","G('lid',(0,0,1.42)); lathe([(.74,0),(.78,.04)"),("    for s in (-1,1): tube([(s*.62,-.1,1.28)","    G('root')\n    for s in (-1,1): tube([(s*.62,-.1,1.28)"),
 ("    for s in (-1,1): tube([(s*.10,-1.32,.56)","    G('brow',(0,-1.2,.7))\n    for s in (-1,1): tube([(s*.10,-1.32,.56)"),("    mouth(0,-.30,","    G('mouth',(0,-1.0,-.30)); mouth(0,-.30,"),
 ("    tube([(.60,-1.0,1.02)","    MW=mat('mw','fffaf0')\n    for q in range(8): G(f'milk{q}',(0,0,1.35),True); tear(0,0,1.35,.15 if q%2 else .19); col.objects[-1].data.materials[0]=MW\n    G('root'); tube([(.60,-1.0,1.02)")])
sub('hay',[("    for s in (-1,1): arc(s*.36","    G('eyes',(0,-1.0,.22))\n    for s in (-1,1): arc(s*.36"),("    for s in (-1,1): ink(ball((s*.52","    G('root')\n    for s in (-1,1): ink(ball((s*.52"),
 ("    tube([(-.10,-1.06,-.38)","    G('stem',(-.10,-1.06,-.38)); tube([(-.10,-1.06,-.38)"),
 ("(0,R_(-50),0),seg=20)","(0,R_(-50),0),seg=20)\n    for q in range(12): G(f'bit{q}',(0,-.6,.6),True); tube([(-.26,-.6,.6),(0,-.62,.64),(.26,-.6,.6)],[.05,.055,.04],Y2)")])
sub('crate',[("    G=mat('leaf'","    LF=mat('leaf'"),("1.5)],[.06,.055,.05],G); feather((0,-.22,1.46),(0,R_(62),0),.75,.27,G,-.12); feather((0,-.22,1.46),(0,R_(-58),0),.68,.25,G,-.12)","1.42)],[.06,.055,.05],LF); G('leafR',(0,-.22,1.40)); feather((0,-.22,1.40),(0,R_(62),0),.75,.27,LF,-.12); G('leafL',(0,-.22,1.40)); feather((0,-.22,1.40),(0,R_(-58),0),.68,.25,LF,-.12)\n    GR=mat('grain','5e3010')\n    G('root')\n    for x,z,w in ((-.5,.86,.22),(.45,.70,.2),(-.55,-.12,.14),(.55,-.62,.2),(-.4,-.86,.24),(.5,-.95,.12)): ink(tube([(x-w,-1.012,z),(x,-1.02,z+.015),(x+w,-1.012,z)],[.006,.022,.006],GR),0)\n    for y,z,w in ((-.4,.72,.2),(.4,.25,.2),(-.3,-.28,.18),(.35,-.8,.2)): ink(tube([(1.012,y-w,z),(1.02,y,z+.015),(1.012,y+w,z)],[.006,.022,.006],GR),0)\n    for q in range(8): G(f'lf{q}',(0,-.6,1.2),True); feather((0,-.6,1.1),(0,R_(20),0),.34,.13,LF,0)"),
 ("    LF=mat('leaf','4fb81f',.3,coat=.6); tube(","    LF=mat('leaf','4fb81f',.3,coat=.6); G('stalk',(0,-.2,.98)); tube("),
 ("    mouth(0,-.22","    G('mouth',(0,-1.0,-.22)); mouth(0,-.22")])
sub('wild',[("    lathe([(1.42,.05)","    G('hat',(0,0,1.0)); lathe([(1.42,.05)"),("    for s in (-1,1): arc(s*.38","    G('eyes',(0,-1.0,.36))\n    for s in (-1,1): arc(s*.38"),("    mouth(0,-.02","    G('mouth',(0,-1.0,-.02)); mouth(0,-.02"),("    sign('WILD'","    G('sign',(0,-1.4,-.92)); sign('WILD'")])
sub('bonus',[("    G=mat('egg'","    EG=mat('egg'"),("o=ball((0,0,.35),1.0,G,(1,1,1.0),seg=96)","G('egg',(0,0,-.75)); o=ball((0,0,.35),1.0,EG,(1,1,1.0),seg=192)"),
 ("    for s in (-1,1):\n        q=arc(","""    # the shell opens on a jagged line: the top is its own part, with a chick inside
    bm=bmesh.new(); bm.from_mesh(o.data); zig=lambda a: .80+.13*abs(((a/math.pi*6.5)%2)-1)
    tops=[f for f in bm.faces if (lambda c: c.z>zig(math.atan2(c.y,c.x)))(f.calc_center_median())]; b2=bm.copy(); ids={f.index for f in tops}; bm.faces.ensure_lookup_table(); b2.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in ids],context='FACES'); bmesh.ops.delete(b2,geom=[f for f in b2.faces if f.index not in ids],context='FACES'); bm.to_mesh(o.data); m2=bpy.data.meshes.new('top'); b2.to_mesh(m2); [setattr(p,'use_smooth',True) for p in m2.polygons]
    G('top',(.6,0,1.25)); t=obj('top',m2,EG); t.location=o.location
    for q in list(col.all_objects):
        if q.get('g')=='egg' and q is not o and q.location.z>1.18: q['g']='top'
    CH=mat('chick','ffe14a'); CB=mat('cbeak','ff7a14'); G('chick',(0,-.1,.2),True); ball((0,-.1,.75),.56,CH); ball((-.17,-.62,.92),.07,BLACK,(1,.5,1.3)); ball((.21,-.60,.92),.07,BLACK,(1,.5,1.3)); ball((.02,-.68,.76),.12,CB,(1.1,1.0,.7))
    for a in (-24,0,24): feather((0,-.1,1.24),(0,R_(a),0),.26,.08,CH,0)
    SP=mat('spark','fff3a8')
    for q in range(8): G(f'sp{q}',(0,-.9,1.1),True); feather((0,-.9,1.1),(0,0,0),.22,.09,SP,0); feather((0,-.9,1.1),(0,R_(180),0),.22,.09,SP,0); feather((0,-.9,1.1),(0,R_(90),0),.22,.09,SP,0); feather((0,-.9,1.1),(0,R_(-90),0),.22,.09,SP,0)
    G('egg')
    for s in (-1,1):
        q=arc("""),("    Y=mat('n1'","    G('root'); Y=mat('n1'"),("    sign('BONUS'","    G('sign',(0,-1.4,-.92)); sign('BONUS'")])
r("def tear(x,y,z,r):","def ears1(s,m,inn,x,z,droop,L): ball((s*x,-.25,z),L,m,(1.25,.42,.68),(0,R_(s*droop),R_(s*-10))); ink(ball((s*(x+.02),-.37,z),L*.7,inn,(1.25,.25,.62),(0,R_(s*droop),R_(s*-10))),0)\ndef tear(x,y,z,r):")
sub('hay',[("rnd.choice('FFRRTT')","rnd.choice('FFRRTTBL')"),("        return Vector((u,v,1.0)),","        if f=='B': return Vector((u,1.0,v)),Vector((math.cos(a),0,math.sin(a))),L,.022\n        if f=='L': return Vector((-1.0,u,v)),Vector((0,math.cos(a),math.sin(a))),L,.022\n        return Vector((u,v,1.0)),"),("(x,.95,1.04)]; tube(P,[.055]*6,RR)","(x,.95,1.04),(x,1.07,.85),(x,1.08,0),(x,1.05,-.92)]; tube(P,[.055]*9,RR)")])
# --- bake the parts to plain meshes, ink them, hang them on their joints
i=s.index("bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()\nfor o in [o"); 
s=s[:i]+'''G('root'); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); BASE=[]
for o in list(col.all_objects):
    if o.type in ('MESH','CURVE') and not o.hide_render:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q=bpy.data.objects.new(o.name.split('.')[0],me); q['g']=o['g']; q['dim']=max(o.dimensions)
        if 'ink' in o: q['ink']=o['ink']
        if any(abs(v)<1e-9 for v in o.scale) : continue
        BASE.append(q)
for o in list(col.all_objects): bpy.data.objects.remove(o)
for q in BASE: col.objects.link(q)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
'''+s[i+len("bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()\n"):]
r("(.03 if max(o.dimensions)<.5 else .048)","(.03 if o['dim']<.5 else .048)")
r("    h.visible_shadow=","    h['g']=o['g']; h.visible_shadow=")
r("    h=obj('ink',me)","    h=obj('ink',me); h['g']=o['g']")
r("    if o.type in('MESH','CURVE') and not o.hide_render:","    if o.type in('MESH','CURVE') and not o.hide_render and o['g'] not in FX:")
r("k=.93/sp","k=.955/sp")
i=s.index("sc.render.engine='CYCLES'"); s=s[:i]+open('play.py').read()
import re; s=re.sub(r"\bG\((?=['fwn])",'GRP(',s); open('dice_anim.py','w').write(s); compile(s,'dice_anim.py','exec'); print('ok')
