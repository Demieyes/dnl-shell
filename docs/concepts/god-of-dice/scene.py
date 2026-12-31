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

M=mat('mar','ffe3c0'); M2=mat('mar2','e8b48c'); G=mat('gd','ffb51f'); O=mat('or','f27a1a'); CL=mat('cl','ffd9d0'); CL2=mat('cl2','f59aa0'); CL3=mat('cl3','c9527e'); DK=mat('dk','4a1d3a')
def column(x,y,z,h,r,m=M):
    lathe([(r*1.45,0),(r*1.45,h*.03),(r*1.15,h*.05),(r*1.0,h*.07),(r*.86,h*.90),(r*1.0,h*.92),(r*1.35,h*.96),(r*1.45,h*.97),(r*1.45,h)],m,(x,y,z),48)
    for i in range(9):
        a=R_(180+20*i); ink(tube([(x+r*.99*math.cos(a),y+r*.99*math.sin(a),z+h*.10),(x+r*.88*math.cos(a),y+r*.88*math.sin(a),z+h*.88)],[r*.05,r*.04],M2),0)
def cloud(x,y,z,s,m,seed,n=9):
    q=random.Random(seed); blend([ball((x+q.uniform(-1.6,1.6)*s,y+q.uniform(-.3,.3)*s,z+q.uniform(-.1,.45)*s*(1-abs(i-n/2)/n)),s*q.uniform(.45,.85),m,(1.15,.8,.8),seg=24) for i in range(n)],m,.07*s,3)
def bigdice(x,y,z,s,m,rz,rx=0):
    q=box((x,y,z),(2*s,2*s,2*s),m,.22*s,(R_(rx),0,R_(rz)),.06); e=Euler((R_(rx),0,R_(rz))).to_matrix()
    for f in (((-.45,-1,.45),(.45,-1,-.45),(0,-1,0)),((-1,-.45,.45),(-1,.45,-.45)),((1,-.45,.45),(1,.45,-.45)),((0,0,1),)):
        for p in f: v=e@Vector(p)*s; nn=e@Vector([c if abs(c)==1 else 0 for c in p]); ink(ball(Vector((x,y,z))+v,.17*s,PIP,(1,1,.25),nn.to_track_quat('Z','Y').to_euler(),seg=24),0)
for x,y in ((-9.4,2),(-12.2,-1.2),(9.4,2),(12.2,-1.2),(-6.9,6),(6.9,6)): column(x,y,-5.2,11.6,.95)
for s in (-1,1): box((s*9.6,2.2,6.9),(8.6,10,1.0),G,.12,t=.07); box((s*9.6,2.0,7.7),(9.4,10.6,.7),M,.12,t=.07); bigdice(s*8.6,-1.4,-4.0,1.05,M,s*-24)
for i,w in enumerate((30,26,22)): box((0,3+i*1.6,-5.9+.42*i),(w,7,.5),M if i%2 else M2,.06,t=.06)
# a far temple on its own island
def temple(x,y,z,s):
    box((x,y,z),(5*s,2.4*s,.4*s),M2,.05,t=.04)
    for i in range(5): column(x-2*s+i*s,y-.8*s,z+.2*s,2.4*s,.2*s)
    box((x,y+.3*s,z+1.4*s),(4*s,1*s,2.2*s),DK,.03,t=.02); box((x,y,z+2.8*s),(5*s,2.4*s,.4*s),G,.05,t=.04); o=plate([(x-2.7*s,z+3.0*s),(x+2.7*s,z+3.0*s),(x,z+4.4*s)],y-1.3*s,y+1.2*s,O,.05,.03)
    for i in range(3): blend([ball((x+(k-2)*.9*s,y,z-.5*s-.9*s*(1-abs(k-2)/2.4)),.8*s,M2,(1,.8,1.1),seg=20) for k in range(5)],M2,.09*s,2) if i==0 else None
temple(-3.6,16,-.6,.95); temple(4.6,20,1.6,.75)
for k,(x,y,z,s,m) in enumerate(((-7,24,-3.4,2.6,CL3),(0,26,-4.0,3.0,CL3),(8,24,-3.2,2.6,CL3),(-3,14,-4.0,2.0,CL2),(5,14,-3.8,2.1,CL2),(-9.5,12,-2.6,1.8,CL2),(10,12,-2.4,1.8,CL2),(-13,-2.5,-4.9,1.7,CL),(13,-2.5,-4.9,1.7,CL),(-5.6,-2.6,-5.6,1.2,CL),(5.4,-2.6,-5.7,1.3,CL),(-3,24,6.2,1.0,CL2),(5,24,7.0,1.2,CL2))): cloud(x,y,z,s,m,k+3)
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
cam=bpy.data.cameras.new('c'); cam.lens=34; c=bpy.data.objects.new('c',cam); col.objects.link(c); c.location=(0,-22,.4); c.rotation_euler=(R_(90),0,0); sc.camera=c
sc.render.resolution_x=sc.render.resolution_y=px; bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wv
xs=[];ys=[]
for o in col.all_objects:
    if o.type in('MESH','CURVE') and not o.hide_render and o['g'] not in FX:
        for k in ([o.matrix_world@v.co for v in o.data.vertices] if o.type=='MESH' else [o.matrix_world@Vector(b) for b in o.bound_box]): p=wv(sc,c,k); xs.append(p.x); ys.append(p.y)
sp=max(max(xs)-min(xs),max(ys)-min(ys)); k=.955/sp; 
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

for e in J.values(): pass
for o in col.all_objects:
    if o.type=='MESH' and o['g'] in FX: o.hide_render=True
W,H=2560,1440; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.cycles.samples=6; sc.render.filepath='/tmp/god_scene.exr'; bpy.ops.render.render(write_still=True)
im=toon('/tmp/god_scene.exr',None,tuple(SUN),1).astype(np.float32); a=im[...,3:]/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(xx-W*.5,yy-H*.40)/W; hx=lambda h: np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
sky=np.zeros((H,W,3),np.float32); sky[:]=hx('5a1747')
for r,h in ((.62,'7a1f55'),(.50,'a42d5e'),(.39,'cf4560'),(.29,'ee6a4d'),(.20,'ff9440'),(.115,'ffd25e')): m=np.clip((r-d)*W/2+.5,0,1)[...,None]; sky=sky*(1-m)+hx(h)*m
an=np.arctan2(yy-H*.40,xx-W*.5); ray=((np.sin(an*18)>.55)&(d>.125)).astype(np.float32); ray=cv2.GaussianBlur(ray,(0,0),1.2)[...,None]*.13; sky=sky*(1-ray)+hx('ffe08a')*ray
o=sky*(1-a)+im[...,:3]*a; cv2.imwrite('/home/claude/god/scene.png',cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
