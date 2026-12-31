"""3D farm dice, made and lit in Blender (bpy). python3 dice.py <name> <px> <samples>"""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix, Euler
name,px,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]+[1]
def mat(n,h,rough=.28,metal=0,coat=.6,sss=0,bump=0,scale=12,h2=None):
    metal=coat=sss=bump=0; rough=1; h2=None
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.25,.08,.05); b.inputs['Subsurface Scale'].default_value=.4
    if bump or h2:
        no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=6; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
        if bump: bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.03; nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
        if h2:
            r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=lin(h); r.color_ramp.elements[1].color=lin(h2); nt.links.new(no.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
CUR='root'; PIV={'root':(0,0,-1)}; FX=set()
def GRP(n,p=None,fx=False):
    global CUR
    for o in col.all_objects:
        if 'g' not in o: o['g']=CUR
    CUR=n
    if p is not None: PIV[n]=p
    if fx: FX.add(n)
def obj(n,me,m=None):
    o=bpy.data.objects.new(n,me); col.objects.link(o); o['g']=CUR
    if m: o.data.materials.append(m)
    return o
def ball(loc,r,m,sc_=(1,1,1),rot=(0,0,0),seg=48,cut=None,n='ball'):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r)
    if cut is not None: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,cut),plane_no=(0,0,1),clear_inner=True)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=obj(n,me,m); o.location=loc; o.scale=sc_; o.rotation_euler=rot; return o
def tube(pts,rad,m,n='tube'):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=8; c.resolution_u=20; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q,r in zip(s.bezier_points,pts,rad): p.co=q; p.radius=r; p.handle_left_type=p.handle_right_type='AUTO'
    return obj(n,c,m)
def blend(parts,m,voxel=.035,smooth=8,n='blend'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.6; o.data.materials.clear(); o.data.materials.append(m); return o
def feather(loc,rot,L,W,m,curl=.25,n='feather'):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=28,radius=1)
    for v in bm.verts:
        t=(v.co.z+1)/2; w=math.sin(math.pi*min(1,t*.82+.12))**.7; v.co.x*=W*w; v.co.y*=W*.24*w; v.co.z=t*L; v.co.y+=curl*L*t*t; v.co.y-=.03*W*(1-abs(v.co.x)/(W+1e-6))
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=obj(n,me,m); o.location=loc; o.rotation_euler=rot; return o
PIP=mat('pip','1a0f12',.25)
def die(m,pips,mouth=None):
    me=bpy.data.meshes.new('die'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bm.to_mesh(me); bm.free(); o=obj('die',me,m)
    b=o.modifiers.new('b','BEVEL'); b.width=.36; b.segments=14; b.profile=.62
    s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=4; s.subdivision_type='SIMPLE'
    cut=[]
    for face,uv in pips.items():
        for u,v in uv:
            p={'front':(u,-1.05,v),'right':(1.05,u,v),'top':(u,v,1.05)}[face]; q={'front':(1,.55,1),'right':(.55,1,1),'top':(1,1,.55)}[face]; cut.append(ball(p,.17,PIP,q,seg=40,n='cut'))
    if mouth: cut.append(mouth)
    bpy.ops.object.select_all(action='DESELECT')
    for c in cut: c.select_set(True)
    bpy.context.view_layer.objects.active=cut[0]; bpy.ops.object.join(); c=bpy.context.object; c.hide_render=True; c.hide_set(True)
    bo=o.modifiers.new('bo','BOOLEAN'); bo.object=c; bo.operation='DIFFERENCE'; bo.solver='EXACT'; bo.material_mode='TRANSFER'
    for p in me.polygons: p.use_smooth=True
    w=o.modifiers.new('sm','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=80; return o
WHITE=mat('eye','ffffff',.12,coat=1); BLACK=mat('pupil','0c0608',.9,coat=0); next(x for x in BLACK.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=0; GL=bpy.data.materials.new('gl'); GL.use_nodes=True; g=GL.node_tree; e=g.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=2.5; g.links.new(e.outputs[0],next(x for x in g.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
def eye(x,z,r,lid,iris,look=(0,0),tilt=0,drop=.35,low=None,y=-1.0):
    global CUR; was=CUR; k=sum(1 for q in PIV if q.startswith('eye')); GRP(f'eye{k}',(x,y,z)); ball((x,y,z),r,WHITE); GRP(f'gaze{k}',(x,y,z)); d=Vector((look[0],-1,look[1])).normalized(); rot=d.to_track_quat('-Y','Z').to_euler()
    p=Vector((x,y,z))
    ball(p+d*r*.80,r*.62,iris,(1,.42,1),rot); ball(p+d*r*.935,r*.40,BLACK,(1,.4,1),rot); ball(p+d*r*.97+Vector((-.09*r/.3,-.02,.10*r/.3)),r*.12,GL)
    GRP(f'lid{k}',(x,y,z)); o=ball((x,y,z),r*1.1,lid,(1,1,1),(math.radians(-24),tilt,0),cut=r*drop); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; s.offset=1
    if low is not None: o=ball((x,y,z),r*1.09,lid,(1,1,1),(math.radians(204),-tilt*.3,0),cut=r*low); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.04; s.offset=1
    GRP(was)
R_=math.radians
TITAN='/home/claude/demieyes/dnl-shell/games/cauldron-queen/source/fonts/TitanOne.ttf'
TOOTH=mat('tooth','fffdf2',.18,coat=.9); MOUTH=mat('mouth','4a0a16',.5,coat=0); TONG=mat('tong','f2596b',.3,sss=.2); GOLD=mat('gold2','ffbf1f',.16,.9,.4)
def ink(o,t): o['ink']=t; return o
def plate(pts,y0,y1,m,t=.03,bev=.02):
    bm=bmesh.new(); vs=[bm.verts.new((x,y0,z)) for x,z in pts]; f=bm.faces.new(vs); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,y1-y0,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('pl'); bm.to_mesh(me); bm.free(); o=obj('pl',me,m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=R_(40)
    return ink(o,t)
def mouth(cx,cz,w,h,smile,teeth=4,gold=None,tongue=False,tooth_h=.42,frown=False):
    N=48; X=[-1+2*i/N for i in range(N+1)]
    top=lambda u: cz+smile*u*u; bot=lambda u: top(u)-h*max(0,1-abs(u)**2.6)**.5
    if frown: top_=lambda u: cz-smile*u*u; bot=lambda u: top_(u)-0 ; b2=lambda u: top_(u)+h*max(0,1-abs(u)**2.6)**.5; top,bot=b2,top_
    P=[(cx+u*w,top(u)) for u in X]+[(cx+u*w,bot(u)) for u in X[::-1][1:-1]]
    plate(P,-.95,-1.03,MOUTH,.045,0)
    if tongue: ball((cx+.04,-1.0,cz-h*.86+smile*.1),w*.5,TONG,(1,.12,.55))
    for k in range(teeth):
        a,b=-.93+1.86*k/teeth+.008,-.93+1.86*(k+1)/teeth-.008; U=[a+(b-a)*i/10 for i in range(11)]
        lo=lambda u: max(bot(u)+.02,top(u)-h*tooth_h)
        Q=[(cx+u*w,top(u)-.012) for u in U]+[(cx+u*w,min(lo(u),top(u)-.03)) for u in U[::-1]]
        plate(Q,-.98,-1.075,GOLD if k==gold else TOOTH,.016,.015)
def arc(x,z,w,h,m,th=.055,y=-1.02): return ink(tube([(x-w,y,z),(x-w*.6,y-.03,z+h*.75),(x,y-.03,z+h),(x+w*.6,y-.03,z+h*.75),(x+w,y,z)],[th*.7,th,th,th,th*.7],m),0)
def word(txt,z,w,m,y=-1.55,ht=None):
    f=bpy.data.fonts.load(TITAN); c=bpy.data.curves.new('t','FONT'); c.body=txt; c.font=f; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.02; c.bevel_depth=.022; c.bevel_resolution=3; c.resolution_u=6; o=bpy.data.objects.new('txt',c); col.objects.link(o); c.materials.append(m)
    bpy.context.view_layer.update(); k=w/o.dimensions.x; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n=obj('word',me); n.scale=(k,k*1.12,1); n.rotation_euler=(R_(90),0,0); n.location=(0,y,z); 
    # letter ink: a dark fat copy just behind
    c2=bpy.data.curves.new('t2','FONT'); c2.body=txt; c2.font=f; c2.align_x='CENTER'; c2.align_y='CENTER'; c2.extrude=.005; c2.offset=.05; c2.bevel_depth=.03; c2.resolution_u=6; o2=bpy.data.objects.new('txt2',c2); col.objects.link(o2); c2.materials.append(DARK); bpy.context.view_layer.update(); me2=bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o2); n2=obj('word2',me2); n2.scale=n.scale; n2.rotation_euler=n.rotation_euler; n2.location=(.012,y+.035,z-.015); ink(n,0); ink(n2,0)
DARK=mat('dark2','1c0e0c',.5,coat=0)
def wood(n,a,b): return mat(n,a,.5,coat=.25,h2=b,scale=2.2,bump=.2)
def box(loc,size,m,bev=.05,rot=(0,0,0),t=.03,sub=0):
    me=bpy.data.meshes.new('bx'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))) for v in bm.verts]; bm.to_mesh(me); bm.free(); o=obj('bx',me,m); o.location=loc; o.rotation_euler=rot; b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4
    for p in me.polygons: p.use_smooth=True
    w=o.modifiers.new('w','WEIGHTED_NORMAL'); return ink(o,t)
def sign(txt,z,m,W=2.3):
    A=wood('signw','a8632a','8a4b1d'); box((0,-1.36,z),(W,.16,.72),A,.07,(0,0,0),.05)
    for s in (-1,1): ball((s*(W/2-.13),-1.46,z+.24),.05,GOLD,(1,.6,1)); ball((s*(W/2-.13),-1.46,z-.24),.05,GOLD,(1,.6,1))
    word(txt,z,W-.42,m,-1.52)
def lathe(prof,m,loc,seg=64):
    bm=bmesh.new(); rings=[[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for r,z in prof]
    for a,b in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    bm.faces.new(rings[-1]); bm.faces.new(rings[0][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('la'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; o=obj('la',me,m); o.location=loc; e=o.modifiers.new('e','WEIGHTED_NORMAL'); return o
def ears(m,inn,x=1.16,z=.5,droop=28,L=.34):
    for s in (-1,1): ball((s*x,-.25,z),L,m,(1.25,.42,.68),(0,R_(s*droop),R_(s*-10))); ink(ball((s*(x+.02),-.37,z),L*.7,inn,(1.25,.25,.62),(0,R_(s*droop),R_(s*-10))),0)
def ears1(s,m,inn,x,z,droop,L): ball((s*x,-.25,z),L,m,(1.25,.42,.68),(0,R_(s*droop),R_(s*-10))); ink(ball((s*(x+.02),-.37,z),L*.7,inn,(1.25,.25,.62),(0,R_(s*droop),R_(s*-10))),0)
def tear(x,y,z,r):
    o=ball((x,y,z),r,mat('tear','8fdcff',.05,coat=1)); me=o.data
    for v in me.vertices:
        if v.co.z>0: k=max(0,1-(v.co.z/r)); v.co.x*=.25+.75*k**.6; v.co.y*=.25+.75*k**.6; v.co.z*=1.9
    o.scale=(1,.6,1); return ink(o,.03)
def straws(n,seed,m,place,t=.02):
    rnd=random.Random(seed); bm=bmesh.new()
    for _ in range(n):
        p,d,L,w=place(rnd); d=d.normalized(); q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); r=bmesh.ops.create_cone(bm,segments=5,radius1=w,radius2=w*.3,depth=L,cap_ends=True,matrix=Matrix.Translation(p)@q)
    me=bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); return ink(obj('st',me,m),t)
SIDE=[(-.45,.5),(.45,-.5),(-.45,0),(.45,0),(.45,.5),(-.45,-.5)]
def spikes(n,r0,L,w,m,y=.25,z=.35,a0=-78,a1=78,alt=.72):
    for i in range(n):
        a=a0+(a1-a0)*i/(n-1); l=L*(1 if i%2==0 else alt); feather((r0*math.sin(R_(a)),y,z+r0*math.cos(R_(a))),(0,R_(a),0),l,w,m,0)
def flame(x,y,z,L,W,m,lean=0,curl=.1): return feather((x,y,z),(R_(-6),R_(lean),0),L,W,m,curl)
FR4=[(-.74,.76),(.74,.76),(-.74,-.76),(.74,-.76)]
if name=='sun':
    C=mat('g','ffbe1a'); O=mat('o','ff7a12'); Y=mat('y','ffe45c'); I=mat('i','c2410c'); W=mat('w','fff3d0')
    die(C,{'front':FR4,'right':SIDE,'top':[(0,0)]})
    GRP('rays',(0,.4,.1)); spikes(13,1.02,.98,.25,O,1.05,.12,-118,118,.68); spikes(12,1.0,.62,.19,Y,.90,.12,-108,108,1)
    GRP('root')
    for x,z,q in ((-.5,1.02,.3),(0,1.02,.42),(.5,1.02,.3)): feather((x,-.55,z-.08),(R_(-4),R_(x*22),0),q+.2,.19,O,0)
    eye(-.38,.22,.35,C,I,(.10,.02),R_(14),.30); eye(.38,.22,.35,C,I,(-.06,.02),R_(-14),.30)
    GRP('brow',(0,-1.2,.62))
    for s in (-1,1): tube([(s*.12,-1.30,.56),(s*.42,-1.32,.74),(s*.80,-1.12,.66)],[.06,.10,.03],O)
    GRP('mouth',(0,-1,-.3)); mouth(0,-.30,.52,.42,.14,5)
    GRP('root')
if name=='medusa':
    C=mat('t','18b8a0'); D=mat('dt','0b7f74'); S=mat('sn','7ddc3a'); S2=mat('sn2','3fae2a'); I=mat('i','ffcf2a'); L=mat('lip','c41f5a')
    die(C,{'front':[(-.76,-.76),(.76,-.76)],'right':SIDE,'top':[]})
    P=[(-.78,-.45,.95,-1.45,1.05,S),(-.55,-.6,1.0,-.95,1.72,S2),(-.18,-.5,1.0,-.30,1.98,S),(.22,-.5,1.0,.42,1.92,S2),(.58,-.55,1.0,1.05,1.62,S),(.82,-.4,.95,1.52,.98,S2)]
    for k,(x,y,z,X,Z,m) in enumerate(P):
        GRP(f'sn{k}',(x,y,z)); s=1 if X>0 else -1; mx,mz=(x+X)/2,(z+Z)/2
        tube([(x,y,z-.15),(x+s*.16+(X-x)*.2,y-.1,z+.30),(mx-s*.10,y-.15,mz+.12),(X-s*.04,y-.3,Z-.05),(X,y-.42,Z)],[.19,.18,.16,.14,.13],m)
        ball((X,y-.52,Z+.02),.20,m,(1,1.25,.82)); 
        for q in (-1,1): ink(ball((X+q*.10,y-.68,Z+.09),.055,WHITE),.012); ink(ball((X+q*.10,y-.73,Z+.09),.028,BLACK),0)
        ink(tube([(X,y-.76,Z-.05),(X+.02,y-.90,Z-.10),(X+.05,y-.98,Z-.06)],[.022,.02,.015],mat('tg','ff2f55')),.012)
    GRP('root'); eye(-.38,.24,.36,D,I,(.08,0),R_(16),.12,.72); eye(.38,.24,.36,D,I,(-.08,0),R_(-16),.12,.72)
    for s in (-1,1): ink(tube([(s*.66,-1.18,.42),(s*.90,-1.08,.58)],[.05,.02],DARK),0)
    GRP('mouth',(0,-1,-.42)); blend([ball((-.13,-1.06,-.40),.16,L,(1.1,.6,.6)),ball((.13,-1.06,-.40),.16,L,(1.1,.6,.6)),ball((0,-1.05,-.52),.2,L,(1.25,.6,.55))],L,.025,5); ink(tube([(-.27,-1.13,-.45),(0,-1.18,-.47),(.27,-1.13,-.42)],[.015,.028,.02],DARK),0)
    for s in (-1,1): ink(plate([(s*.14-.05,-.46),(s*.14+.05,-.46),(s*.14,-.62)],-1.12,-1.20,TOOTH,.014,.01),.014)
    GRP('root')
if name=='cyclops':
    C=mat('m','f0489a'); D=mat('dm','a81f66'); H=mat('h','ffe9c0'); I=mat('i','ff9a1a'); GR=mat('gr','ffc42e')
    die(C,{'front':[(-.76,-.10),(.76,-.10)],'right':SIDE,'top':[(-.55,.4),(.55,.4)]})
    GRP('horn',(0,-.55,.95)); tube([(0,-.60,.85),(.0,-.72,1.25),(.06,-.62,1.66)],[.24,.17,.02],H)
    for z,r in ((1.08,.225),(1.28,.185)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r*.95,minor_radius=.03,major_segments=40,minor_segments=10,location=(0,-.67 if z<1.2 else -.715,z),rotation=(R_(14),0,0)); t=bpy.context.object; t.data.materials.append(H); [setattr(q,'use_smooth',True) for q in t.data.polygons]; ink(t,.015)
    GRP('root')
    for s in (-1,1): GRP(f'ear{s}',(s*.95,-.25,.3)); ears1(s,C,D,1.18,.30,-14,.34)
    GRP('root'); eye(0,.26,.60,C,I,(.10,-.04),0,.26,.80)
    GRP('brow',(0,-1.3,.8)); tube([(-.62,-1.12,.72),(-.25,-1.52,.86),(.25,-1.54,.92),(.66,-1.14,.84)],[.06,.13,.13,.05],D)
    GRP('mouth',(0,-1,-.5)); mouth(0,-.52,.50,.24,.06,0); 
    for s in (-1,1): plate([(s*.30-.09,-.70),(s*.30+.09,-.70),(s*.30+.02,-.38)],-1.0,-1.12,TOOTH,.02,.015)
    GRP('root'); bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.045,major_segments=48,minor_segments=16,location=(1.36,-.36,.02),rotation=(R_(90),0,R_(10))); t=bpy.context.object; t.data.materials.append(GR); [setattr(q,'use_smooth',True) for q in t.data.polygons]
if name=='hermes':
    C=mat('c','eef4ff'); G=mat('gd','ffc02a'); W=mat('w','ffffff'); W2=mat('w2','9fdcff'); I=mat('i','1c8be0'); B=mat('b','2b8fe8')
    die(C,{'front':[(-.76,-.74),(.76,-.74)],'right':SIDE,'top':[]})
    GRP('helm',(0,0,.9)); lathe([(1.26,0),(1.30,.06),(1.20,.14),(1.02,.18),(.98,.36),(.78,.62),(.42,.80),(.10,.86)],G,(0,0,.80)); lathe([(1.035,.16),(1.03,.30),(1.0,.33)],B,(0,0,.80)); ball((0,-.96,1.04),.15,B,(1,.6,1.2))
    for s in (-1,1):
        GRP(f'wing{s}',(s*.98,.0,1.0))
        for i,(a,L,m) in enumerate(((22,1.10,W),(44,1.02,W2),(66,.88,W),(88,.68,W2))): feather((s*(.92+.02*i),-.30+.10*i,1.10-.10*i),(0,R_(s*a),0),L,.25,m,.05)
    GRP('root'); eye(-.38,.20,.35,C,I,(.14,.02),R_(4),.44); eye(.38,.20,.35,C,I,(.04,.02),R_(-16),.20)
    GRP('mouth',(0,-1,-.3)); ink(tube([(-.30,-1.03,-.40),(-.05,-1.08,-.50),(.24,-1.07,-.42),(.44,-1.03,-.22)],[.03,.055,.055,.03],DARK),0)
    GRP('root')
if name=='fire':
    C=mat('r','f23a1d'); O=mat('o','ff8a1a'); Y=mat('y','ffd93a'); I=mat('i','ffcf2a')
    die(C,{'front':FR4,'right':SIDE,'top':[]})
    for k,(x,y,L,W,le,m) in enumerate(((-.70,.1,.80,.30,-16,O),(-.32,.2,1.20,.38,-6,O),(.16,.1,1.42,.42,5,O),(.62,.2,1.0,.34,15,O),(-.50,-.35,.52,.22,-10,Y),(-.04,-.40,.82,.28,2,Y),(.40,-.35,.66,.24,10,Y))):
        GRP(f'fl{k}',(x,y,.9)); flame(x,y,.86,L,W,m,le)
    GRP('root'); eye(-.38,.24,.33,C,I,(.10,-.04),R_(26),.10); eye(.38,.24,.33,C,I,(-.10,-.04),R_(-26),.10)
    GRP('brow',(0,-1.2,.6))
    for s in (-1,1): tube([(s*.10,-1.32,.36),(s*.42,-1.34,.58),(s*.80,-1.12,.78)],[.07,.10,.03],DARK)
    GRP('mouth',(0,-1,-.3)); mouth(0,-.26,.50,.44,.10,6)
    GRP('root')
if name=='water':
    C=mat('b','2492f0'); D=mat('db','1461bd'); F=mat('f','d9f6ff'); L=mat('l','5fc8ff'); I=mat('i','0d3f8f')
    die(C,{'front':[(-.76,-.76),(.76,-.76)],'right':SIDE,'top':[]})
    GRP('wave',(0,0,.95)); blend([ball((-.55,-.1,1.05),.42,L,(1.1,1.5,.7)),ball((.0,-.1,1.18),.46,L,(1.1,1.5,.8)),ball((.5,-.1,1.05),.42,L,(1.1,1.5,.7))],L,.045,8)
    tube([(-.45,-.45,1.15),(-.10,-.55,1.72),(.42,-.60,1.92),(.78,-.62,1.62),(.60,-.64,1.40),(.42,-.64,1.52)],[.32,.30,.24,.17,.12,.06],L)
    for x,y,z,r in ((.80,-.72,1.70,.14),(.98,-.66,1.48,.11),(.52,-.78,2.02,.13),(-.86,-.72,.98,.17),(-.58,-.84,1.02,.18),(-.26,-.88,1.04,.18),(.08,-.90,1.03,.18),(.42,-.88,1.02,.18),(.74,-.80,1.0,.17)): ball((x,y,z),r,F,seg=28)
    GRP('root'); eye(-.38,.20,.35,D,I,(.06,.02),R_(-10),.30); eye(.38,.20,.35,D,I,(-.06,.02),R_(10),.30)
    GRP('beard',(0,-1.05,-.4)); 
    for x,a,Lb in ((-.42,196,.44),(-.22,188,.62),(0,180,.72),(.22,172,.62),(.42,164,.44)): feather((x,-1.06,-.44),(R_(8),R_(a),0),Lb,.17,F,.05)
    for s in (-1,1): feather((s*.03,-1.14,-.30),(0,R_(s*104),0),.52,.13,F,.02)
    GRP('root')
if name=='storm':
    C=mat('p','8a3fe8'); D=mat('dp','4c1a96'); CL=mat('cl','d8d2f2'); Y=mat('y','ffe02e'); I=mat('i','ffe02e')
    die(C,{'front':FR4,'right':SIDE,'top':[]})
    GRP('cloud',(0,0,1.0)); blend([ball((x,y,z),r,CL,seg=32) for x,y,z,r in ((-.75,-.2,1.12,.36),(-.36,-.35,1.30,.42),(.10,-.3,1.42,.46),(.55,-.3,1.25,.40),(.88,-.2,1.08,.30),(0,.2,1.25,.5),(-.5,.2,1.15,.4),(.5,.2,1.15,.4))],CL,.05,4)
    bolt=[(.10,.62),(.34,.62),(.20,.24),(.40,.24),(-.10,-.52),(.04,.04),(-.16,.04)]
    for k,(x,z,s,y) in enumerate(((-1.12,.55,.95,-.75),(1.16,.62,1.0,-.62))):
        GRP(f'bolt{k}',(x,y,z+.5)); plate([(x+(a if k else -a)*s,z+b*s) for a,b in bolt][::1 if k else -1],y,y-.16,Y,.045,.02)
    GRP('root'); eye(-.36,.22,.33,C,I,(.10,.02),R_(18),.16); eye(.36,.22,.33,C,I,(-.08,.02),R_(-18),.16)
    GRP('mouth',(0,-1,-.4)); ink(tube([(-.36,-1.03,-.50),(-.12,-1.06,-.38),(.12,-1.06,-.38),(.36,-1.03,-.50)],[.03,.055,.055,.03],DARK),0)
    GRP('root')
if name=='nature':
    C=mat('g','58bf2c'); D=mat('dg','2f8417'); G=mat('gd','ffc02a'); I=mat('i','7a4a10'); LF=mat('lf','b6ea4a')
    die(C,{'front':FR4,'right':SIDE,'top':[(0,0)]})
    for s in (-1,1):
        GRP(f'lau{s}',(0,-.5,.95))
        for i in range(6):
            t=i/5; x=s*(1.14-.72*t**1.4); z=.35+1.02*t**.8; feather((x,-.72+.12*t,z),(R_(8),R_(s*(38-74*t)),0),.52,.19,LF if i%2 else D,.12)
    GRP('root'); ball((0,-.86,1.02),.17,G,(1,.6,1))
    for s in (-1,1): arc(s*.36,.16,.22,.22,DARK,.065)
    for s in (-1,1): ink(ball((s*.60,-1.0,-.08),.13,D,(1.2,.15,.7)),0)
    GRP('mouth',(0,-1,-.3)); mouth(0,-.24,.34,.32,.10,0,tongue=True); GRP('root')
if name=='stone':
    C=mat('s','9aa3b5'); D=mat('ds','5f687c'); I=mat('i','ff5a1f'); M=mat('mo','6fae3a')
    die(C,{'front':[(-.76,-.76),(.74,.74)],'right':SIDE,'top':[(-.4,.3),(.45,-.1)]})
    for P in ([(-.98,.72),(-.62,.62),(-.50,.86),(-.22,.80)],[(.94,-.30),(.66,-.40),(.60,-.66),(.36,-.80)]):
        ink(tube([(x,-1.015,z) for x,z in P],[.02,.04,.035,.012],DARK),0)
    ink(tube([(1.015,-.2,.95),(1.02,-.05,.62),(1.02,.18,.5),(1.015,.22,.2)],[.03,.04,.03,.01],DARK),0)
    GRP('brow',(0,-1.2,.5)); box((0,-1.12,.52),(1.72,.44,.34),D,.10,(0,0,0),.045); GRP('root')
    eye(-.38,.16,.30,D,I,(.10,0),0,.10); eye(.38,.16,.30,D,I,(-.06,0),0,.10)
    box((0,-1.12,-.16),(.34,.36,.46),C,.10,(0,0,0),.04); GRP('jaw',(0,-1,-.5)); box((0,-1.10,-.70),(1.30,.38,.44),D,.10,(0,0,0),.045)
    for i in range(4): box((-.36+.24*i,-1.29,-.50),(.20,.10,.18),TOOTH,.03,t=.02)
    GRP('moss',(0,0,1)); blend([ball((x,y,1.0),r,M,(1,1,.45),seg=28) for x,y,r in ((-.62,-.55,.42),(-.2,-.72,.32),(-.72,0,.4),(-.3,-.2,.4))],M,.04,3)
    for x,L in ((-.8,.34),(-.5,.46),(-.16,.28)): feather((x,-.92,.98),(0,R_(180),0),L,.13,M,-.05)
    GRP('root')
if name=='wild':
    # his own head: a cream dice with one glowing red pip, collar and chain
    C=mat('cr','f6e3cc'); O=mat('or','f58a12'); G=mat('gd','ffc02a'); RD=mat('rd','ff1f1f'); DK=mat('dk','3a2530')
    die(C,{'right':[(0,.45),(0,0),(0,-.45)],'top':[(-.35,.25),(.4,-.2)]})
    ink(ball((0,-1.0,.22),.30,RD,(1,.35,1)),.05); ink(ball((-.09,-1.115,.31),.07,GL),0)
    GRP('coll',(0,0,-.8))
    for s in (-1,1): plate([(s*.10,-1.02),(s*1.22,-.98),(s*1.42,-.02),(s*.98,-.22)][::s],-.98,-1.16,O,.05,.05); ink(ball((s*1.12,-1.18,-.36),.07,G),.025)
    GRP('sign',(0,-1.4,-.92)); box((0,-1.36,-.94),(2.55,.16,.74),DK,.09,(0,0,0),.05)
    for s in (-1,1): box((s*1.18,-1.40,-.94),(.16,.20,.80),G,.05,(0,0,0),.03)
    word('BONUS',-.94,2.05,mat('wl','ffd21f'),-1.52); GRP('root')
if name=='bonus':
    # the temple of dice
    M=mat('mar','ffe9c8'); G=mat('gd','ffc02a'); O=mat('or','f58a12'); D=mat('in','5a1230'); GW=mat('gw','ff6a1a')
    box((0,0,-.95),(2.5,1.7,.22),M,.05,t=.045); box((0,0,-.72),(2.2,1.5,.24),M,.05,t=.04); box((0,.25,.0),(1.7,.6,1.3),D,.03,t=.02)
    for x in (-.84,-.32,.32,.84): lathe([(.17,-.60),(.17,-.50),(.125,-.46),(.115,.50),(.18,.56),(.18,.66)],M,(x,-.50,.0),32)
    GRP('orb',(0,-.55,0)); q=box((0,-.55,-.10),(.44,.44,.44),GW,.08,(R_(20),R_(12),R_(35)),.03); GRP('root')
    box((0,-.05,.78),(2.3,1.5,.24),G,.05,t=.045); plate([(-1.28,.90),(1.28,.90),(0,1.62)],-.85,.55,O,.05,.03); plate([(-.92,.98),(.92,.98),(0,1.46)],-.80,-.90,M,.03,.02); 
    for x,z in ((-.26,1.08),(.26,1.08),(0,1.26)): ink(ball((x,-.92,z),.075,PIP,(1,.4,1)),0)
    ball((0,-.2,1.72),.13,G)
    GRP('sign',(0,-1.2,-.92)); DK=mat('dk','3a2530'); box((0,-1.16,-.98),(2.75,.16,.70),DK,.09,(0,0,0),.05)
    for s in (-1,1): box((s*1.29,-1.20,-.98),(.16,.20,.76),G,.05,(0,0,0),.03)
    word('BONUS',-.98,2.2,mat('bl','ffffff'),-1.32); GRP('root')
if name.startswith('d') and name[1:].isdigit():
    PIP=mat('pw','fffbe6'); C=mat('am','ff8a14'); n=int(name[1:]); a=.44
    F={1:[(0,0)],2:[(-a,a),(a,-a)],3:[(-a,a),(0,0),(a,-a)],4:[(-a,a),(a,-a),(-a,-a),(a,a)],5:[(-a,a),(a,-a),(-a,-a),(a,a),(0,0)],6:[(-a,a),(-a,0),(-a,-a),(a,a),(a,0),(a,-a)]}[n]
    die(C,{'front':F,'right':[(-.4,.4),(.4,-.4),(0,0)] if n not in (3,4) else [(-.4,.4),(.4,-.4)],'top':[(0,0)] if n not in (1,6) else [(-.4,.35),(.4,.35),(-.4,-.35),(.4,-.35)]})
    O=mat('o2','ff4a12'); Y=mat('y2','ffd93a')
    for k,(x,y,z,L,W,le,m) in enumerate(((-1.0,1.1,-.6,1.2,.34,-24,O),(-.72,1.1,.55,1.15,.40,-18,O),(-.05,1.1,.8,1.35,.46,-2,O),(.62,1.1,.6,1.2,.42,16,O),(1.02,1.1,-.5,1.25,.36,24,O),(-.40,.95,.8,.80,.28,-8,Y),(.35,.95,.8,.85,.30,8,Y))): GRP(f'fl{k}',(x,y,z)); flame(x,y,z,L,W,m,le)
    GRP('root')
if name=='hand':
    K=mat('k','4a3344'); O=mat('or','f58a12'); G=mat('gd','ffc02a'); P=mat('mag','b01b58')
    parts=[ball((0,0,.30),.70,K,(1,.45,1.0)),ball((0,-.05,-.12),.66,K,(1.1,.45,.72))]
    for x,X,Z,b in ((-.56,-1.30,-1.30,-.50),(-.20,-.50,-1.78,-.70),(.20,.42,-1.78,-.70),(.56,1.22,-1.36,-.50)): parts.append(tube([(x,-.05,-.25),(x*.45+X*.55,-.22,-.95),(X,b,Z)],[.24,.225,.185],K))
    parts.append(tube([(-.50,-.1,.42),(-1.18,-.35,.18),(-1.72,-.62,-.18)],[.27,.24,.19],K)); blend(parts,K,.035,4)
    lathe([(.58,0),(.66,.05),(.66,.24),(.58,.28)],G,(0,0,.90)); lathe([(.70,0),(1.02,.10),(1.04,.55),(.98,.60)],P,(0,0,1.10)); lathe([(.92,0),(1.16,.05),(1.14,.9),(1.10,2.0),(1.08,3.0)],O,(0,0,1.45))
    for z in (2.2,3.2): ink(tube([(-1.1,-.42,z),(-.4,-1.06,z-.22),(.4,-1.06,z-.10),(1.1,-.42,z-.28)],[.01,.035,.035,.01],mat('fold','a8500a')),0)
    for x in (-.42,-.14,.14,.42): ink(ball((x,-.36,-.10),.09,G,(1,.5,1)),.02)
# ---- ink: a black shell behind every part, so it reads as the same hand as the farm
INK=bpy.data.materials.new('ink'); INK.use_nodes=True; nt=INK.node_tree; out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=lin('140c0c'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ge=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
GRP('root'); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); BASE=[]
for o in list(col.all_objects):
    if o.type in ('MESH','CURVE') and not o.hide_render:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q=bpy.data.objects.new(o.name.split('.')[0],me); q['g']=o['g']; q['dim']=max(o.dimensions)
        if 'ink' in o: q['ink']=o['ink']
        if any(abs(v)<1e-9 for v in o.scale) : continue
        BASE.append(q)
for o in list(col.all_objects): bpy.data.objects.remove(o)
for q in BASE: col.objects.link(q)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in col.all_objects if o.type in('MESH','CURVE') and not o.hide_render]:
    if o.data.materials and o.data.materials[0] in (GL,BLACK): continue
    if o.get('ink')==0: continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); die_=o.name.startswith('die'); T=.062 if die_ else (.03 if o['dim']<.5 else .048)
    T=o.get('ink',T)
    if die_:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bm.to_mesh(me:=bpy.data.meshes.new('dh')); bm.free()
    h=obj('ink',me); h['g']=o['g']; h.data.materials.clear(); h.data.materials.append(INK)
    for p in me.polygons: p.material_index=0; p.use_smooth=True
    if die_: b=h.modifiers.new('b','BEVEL'); b.width=.36; b.segments=14; b.profile=.62
    bm=bmesh.new(); dd=bpy.context.evaluated_depsgraph_get(); bm.from_object(h,dd); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    for v,n in [(v,v.normal.copy()) for v in bm.verts]: v.co+=n*T
    bmesh.ops.reverse_faces(bm,faces=bm.faces); h.modifiers.clear(); bm.to_mesh(me); bm.free()
    h['g']=o['g']; h.visible_shadow=h.visible_diffuse=h.visible_glossy=h.visible_transmission=False
# ---- light: warm key, cool fill, strong rims; soft studio world
SUN=Vector((-.46,-.62,.64)).normalized(); l=bpy.data.lights.new('s','SUN'); l.energy=math.pi; l.angle=0; o=bpy.data.objects.new('s',l); col.objects.link(o); o.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c'); cam.lens=85; c=bpy.data.objects.new('c',cam); col.objects.link(c); c.location=(3.7,-10.6,3.6); tz=.52 if name=='rooster' else .46; c.rotation_euler=(Vector((.12 if name=='rooster' else .02,0,tz))-c.location).to_track_quat('-Z','Y').to_euler(); cam.lens=99 if name=='rooster' else 104; sc.camera=c
sc.render.resolution_x=sc.render.resolution_y=px; bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wv
xs=[];ys=[]
for o in col.all_objects:
    if o.type in('MESH','CURVE') and not o.hide_render and o['g'] not in FX:
        for k in ([o.matrix_world@v.co for v in o.data.vertices] if o.type=='MESH' else [o.matrix_world@Vector(b) for b in o.bound_box]): p=wv(sc,c,k); xs.append(p.x); ys.append(p.y)
sp=max(max(xs)-min(xs),max(ys)-min(ys)); k=.955/sp; cam.lens*=k; cam.shift_x=((max(xs)+min(xs))/2-.5)*k; cam.shift_y=((max(ys)+min(ys))/2-.5)*k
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
def pose(clip,t): return {}
import sys as _s; _s.path.insert(0,'/home/claude/god'); from toon import toon; import cv2, numpy as np, os
BASE_LENS,BX,BY=cam.lens,cam.shift_x,cam.shift_y
DOWN=.07; IZ=720/560
def shot(clip,t,zoom,size,ss=2,spp=5):
    D=pose(clip,t) if clip!='still' else {g:((0,0,0),(0,0,0),(0,0,0)) for g in FX}
    for g,e in J.items():
        l,ro,sl=D.get(g,((0,0,0),(0,0,0),(1,1,1))); e.location=Vector(PIV[g])+Vector(l); e.rotation_euler=[R_(v) for v in ro]; e.scale=[max(v,1e-4) for v in sl]
    for o in col.all_objects:
        if o.type=='MESH' and o['g'] in FX: o.hide_render=max(D.get(o['g'],(0,0,(0,)))[2])<.03
    cam.lens=BASE_LENS/zoom; cam.shift_x=BX/zoom; cam.shift_y=BY/zoom+(DOWN if clip=='win' else 0); sc.render.resolution_x=sc.render.resolution_y=size*ss; sc.cycles.samples=spp
    f=f'/tmp/god_{name}.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); return cv2.cvtColor(toon(f,None,tuple(SUN),ss),cv2.COLOR_RGBA2BGRA)
def sheet(clip,frames,zoom,size,out,cols=6):
    S_=np.zeros((-(-frames//cols)*size,cols*size,4),np.uint8)
    for i in range(frames): y,x=i//cols*size,i%cols*size; S_[y:y+size,x:x+size]=shot(clip,i/frames,zoom,size)
    cv2.imwrite(out,S_)
W_='/home/claude/god/out/'; os.makedirs(W_,exist_ok=True)
if 'still' in sys.argv[4:]: cv2.imwrite(W_+name+'.png',shot('still',0,1,1024 if 'big' in sys.argv else 512,2,8))
if 'test' in sys.argv[4:]: sheet('idle',12,IZ,200,W_+name+'_i.png',12); sheet('win',12,768/560,200,W_+name+'_w.png',12)
if 'full' in sys.argv[4:]: sheet('win',36,768/560,256,W_+name+'_win.png'); sheet('idle',36,IZ,232,W_+name+'_idle.png')
if 'idleonly' in sys.argv[4:]: sheet('idle',36,IZ,232,W_+name+'_idle.png')
