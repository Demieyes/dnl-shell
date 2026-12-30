"""3D farm dice, made and lit in Blender (bpy). python3 dice.py <name> <px> <samples>"""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix, Euler
name,px,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]+[1]
def mat(n,h,rough=.28,metal=0,coat=.6,sss=0,bump=0,scale=12,h2=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.25,.08,.05); b.inputs['Subsurface Scale'].default_value=.4
    if bump or h2:
        no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=6; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
        if bump: bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.03; nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
        if h2:
            r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=lin(h); r.color_ramp.elements[1].color=lin(h2); nt.links.new(no.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def obj(n,me,m=None):
    o=bpy.data.objects.new(n,me); col.objects.link(o)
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
    ball((x,y,z),r,WHITE); d=Vector((look[0],-1,look[1])).normalized(); rot=d.to_track_quat('-Y','Z').to_euler()
    p=Vector((x,y,z))
    ball(p+d*r*.80,r*.62,iris,(1,.42,1),rot); ball(p+d*r*.935,r*.40,BLACK,(1,.4,1),rot); ball(p+d*r*.97+Vector((-.09*r/.3,-.02,.10*r/.3)),r*.12,GL)
    o=ball((x,y,z),r*1.1,lid,(1,1,1),(math.radians(-24),tilt,0),cut=r*drop); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; s.offset=1
    if low is not None: o=ball((x,y,z),r*1.09,lid,(1,1,1),(math.radians(204),-tilt*.3,0),cut=r*low); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.04; s.offset=1
if name=='rooster':
    G=mat('gold','ffb703',.24,coat=.9,sss=.12); R=mat('red','e3131f',.3,sss=.35,bump=.25,scale=9); O=mat('beak','ff7a00',.22,coat=1,sss=.15); T1=mat('teal','067a7a',.25); T2=mat('nav','0c3b6e',.25); FR=mat('fr','c4161c',.3); FO=mat('fo','ff8a00',.3); I=mat('iris','8a3d00',.15)
    die(G,{'front':[(-.68,.72),(.68,-.72),(-.68,-.72)],'right':[(-.45,.45),(.45,-.45),(0,0),(.45,.45),(-.45,-.45)],'top':[(.55,-.5),(.55,.5)]})
    blend([ball((x*.92,-.30+.03*i,z),r*.9,R,(1,.62,1.35)) for i,(x,z,r) in enumerate([(-.62,1.2,.3),(-.28,1.42,.36),(.12,1.5,.38),(.48,1.28,.3),(-.05,1.1,.45)])],R,.024,14)
    eye(-.40,.30,.37,G,I,(.16,-.06),math.radians(10),.22,.74); eye(.42,.30,.37,G,I,(-.04,-.06),math.radians(-12),.36,.74)
    # beak: two halves, open in a grin
    def beak(z,h,L,W,down,mm):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1)
        for v in bm.verts:
            t=max(0,-v.co.y); k=1-.82*t**1.5; v.co.x*=W*k; v.co.z*=h*k; v.co.y*=L if v.co.y<0 else .3; v.co.z+=down*t*t
        me=bpy.data.meshes.new('bk'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; o=obj('bk',me,mm); o.location=(0.02,-.98,z); return o
    beak(-.12,.23,.72,.40,-.20,O); beak(-.36,.13,.46,.31,-.10,mat('beak2','d95300',.25)); ball((.02,-1.12,-.27),.2,mat('tongue','b3121d',.2),(1,1.2,.35))
    blend([ball((-.13,-1.08,-.60),.17,R,(.8,.7,1.5)),ball((.18,-1.08,-.60),.17,R,(.8,.7,1.5)),ball((.02,-1.02,-.45),.17,R)],R,.03)
    for i,(a,m) in enumerate([(-10,FO),(14,FR)]): feather((-.92,-.30+.1*i,-.12-.1*i),(math.radians(0),math.radians(-62-26*i),0),.92-.1*i,.24,m,.1)
    for a,L,m in ((-12,1.65,T1),(12,1.7,T2),(34,1.55,T1),(56,1.35,FR)): feather((.35+.4*a/50,.85,.25),(math.radians(-18),math.radians(a),0),L,.38,m,.12)
if name=='bull':
    C=mat('red','d3161f',.30,coat=.8,sss=.15); K=mat('dark','7d0a14',.35); M=mat('muz','ffb59a',.35,coat=.4,sss=.4); H=mat('horn','fff0cf',.25,coat=.8,sss=.2,h2='d9b27a',scale=3); GD=mat('gold','ffc22e',.12,1,.3); I=mat('iris','ffb400',.15); TE=mat('teeth','fffdf2',.18,coat=.9); HR=mat('hair','3a0a10',.45,coat=.2); NO=mat('nos','4a0d14',.4)
    die(C,{'front':[(-.7,.74),(.7,.74)],'right':[(-.45,.5),(.45,-.5),(-.45,0),(.45,0),(.45,.5),(-.45,-.5)],'top':[(-.4,.45),(.45,.45)]})
    for s in (-1,1):
        tube([(s*.72,-.2,.92),(s*1.22,-.32,1.18),(s*1.42,-.5,1.62),(s*1.22,-.72,2.02)],[.27,.235,.16,.02],H); tube([(s*.66,-.19,.9),(s*.84,-.22,.99)],[.32,.29],K)
        ball((s*1.18,-.25,.55),.3,C,(1.15,.42,.72),(0,math.radians(s*28),math.radians(s*-10))); ball((s*1.2,-.37,.55),.21,M,(1.15,.25,.66),(0,math.radians(s*28),math.radians(s*-10)))
    eye(-.40,.36,.34,C,I,(.10,-.10),math.radians(24),.12,.72); eye(.40,.36,.34,C,I,(-.16,-.10),math.radians(-24),.12,.72)
    for s in (-1,1): tube([(s*.12,-1.36,.56),(s*.44,-1.36,.80),(s*.82,-1.12,1.0)],[.09,.115,.04],HR)
    blend([ball((-.30,-1.12,-.34),.40,M,(1.05,.85,.9)),ball((.30,-1.12,-.34),.40,M,(1.05,.85,.9)),ball((0,-1.1,-.44),.42,M,(1.3,.85,.85))],M,.035,10)
    for s in (-1,1): ball((s*.27,-1.475,-.25),.11,NO,(1,.5,.72),(0,math.radians(s*-22),0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.23,minor_radius=.052,major_segments=64,minor_segments=24,location=(0,-1.53,-.50),rotation=(math.radians(78),0,0)); t=bpy.context.object; t.data.materials.append(GD); [setattr(p,'use_smooth',True) for p in t.data.polygons]
    ball((0,-1.0,-.80),.4,NO,(1.05,.35,.30))
    for i in range(6):
        bpy.ops.mesh.primitive_cube_add(size=.155,location=(-.33+i*.132,-1.12,-.755)); t=bpy.context.object; t.scale=(.8,.6,.95); t.data.materials.append(TE); b=t.modifiers.new('b','BEVEL'); b.width=.035; b.segments=5
    for i,(x,a,L) in enumerate([(-.3,-34,.42),(-.1,-14,.56),(.1,8,.6),(.28,30,.46)]): feather((x*.7,-.72,.93),(math.radians(48),math.radians(a),0),L,.17,HR,.3)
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
if name=='cow':
    C=mat('blue','35a7f2',.28,coat=.8,sss=.1); D=mat('patch','1667b8',.3,coat=.7); M=mat('muz','ffc0b0',.35,coat=.4,sss=.4); H=mat('horn','fff0cf',.25,h2='e8cf9e',scale=3); NO=mat('nos','7a2b38',.4)
    die(C,{'front':[(-.74,.76),(.74,.76)],'right':SIDE,'top':[(-.5,-.4),(.0,.2),(.55,.55)]})
    for s in (-1,1): tube([(s*.55,-.1,.95),(s*.74,-.18,1.2),(s*.66,-.26,1.48)],[.2,.16,.03],H)
    ears(C,M,1.2,.62,38,.36)
    I=mat('iris','1c4a8a',.15)
    eye(-.40,.28,.36,C,I,(.10,.14),R_(-26),.36); eye(.40,.28,.36,C,I,(-.10,.14),R_(26),.36)
    HR=mat('hr','0d3f78',.4)
    for s in (-1,1): tube([(s*.14,-1.3,.86),(s*.42,-1.3,.76),(s*.74,-1.12,.55)],[.05,.085,.04],HR)
    for i,(x,a,L) in enumerate([(-.22,-30,.42),(0,-4,.5),(.2,24,.42)]): feather((x*.7,-.8,.9),(R_(62),R_(a),0),L,.16,HR,.3)
    blend([ball((-.28,-1.1,-.42),.36,M,(1.05,.8,.85)),ball((.28,-1.1,-.42),.36,M,(1.05,.8,.85)),ball((0,-1.08,-.5),.38,M,(1.3,.8,.85))],M,.035,10)
    for s in (-1,1): ink(ball((s*.27,-1.40,-.34),.085,NO,(1,.5,.8),(0,R_(s*-22),0)),0)
    ink(tube([(-.26,-1.38,-.70),(-.1,-1.42,-.60),(.1,-1.42,-.60),(.26,-1.38,-.70)],[.02,.034,.034,.02],NO),0)
    tear(-.70,-1.16,-.12,.15); tear(.76,-1.14,-.2,.17); tear(-.78,-1.1,-.62,.11)
if name=='pig':
    C=mat('green','6cc62f',.28,coat=.8,sss=.15); D=mat('dg','3f8f1c',.35); M=mat('snt','a6e35c',.3,sss=.3); NO=mat('nos','2f6612',.4); I=mat('iris','6a5a00',.2)
    die(C,{'front':[(-.74,.76),(.74,.76),(.72,-.76)],'right':SIDE,'top':[(-.3,.3),(.45,.0)]})
    for s in (-1,1):
        e=feather((s*.66,-.55,.86),(R_(4),R_(s*20),0),.74,.46,C,-.75); ink(e,.045); e=feather((s*.67,-.64,.90),(R_(4),R_(s*20),0),.58,.30,mat('pin','f58fa8',.35,sss=.3),-.85); ink(e,0)
    eye(-.40,.28,.36,D,I,(.06,-.16),R_(-14),.02); eye(.40,.28,.36,D,I,(-.06,-.10),R_(14),.16)
    for s in (-1,1): ink(tube([(s*.16,-1.18,-.02),(s*.42,-1.24,-.13),(s*.70,-1.1,-.02)],[.02,.04,.02],D),0)
    blend([ball((0,-1.05,-.24),.36,M,(1.12,.75,.85)),ball((0,-1.22,-.24),.33,M,(1.12,.45,.85))],M,.03,6)
    for s in (-1,1): ink(ball((s*.13,-1.385,-.24),.085,NO,(.75,.4,1.25)),0)
    ink(tube([(-.42,-1.03,-.72),(-.22,-1.05,-.62),(0,-1.05,-.72),(.2,-1.05,-.62),(.42,-1.03,-.70)],[.035,.05,.05,.05,.035],DARK),0)
    W=mat('therm','ffffff',.1); T=mat('thr','ff2a2a',.15)
    tube([(.18,-1.05,-.66),(.72,-1.72,-.50)],[.085,.085],W,'th'); ink(tube([(.32,-1.30,-.56),(.70,-1.76,-.44)],[.035,.035],T),0); ball((.74,-1.75,-.495),.13,T)
    for x,z,r in((-.72,-.32,.09),(-.80,-.12,.06),(-.62,-.5,.05)): ink(ball((x,-1.0,z),r,D,(1,.3,1)),0)
    tear(.98,-1.0,.62,.12)
if name=='goat':
    C=mat('purp','8a3fe0',.28,coat=.8,sss=.12); D=mat('dp','4e1a94',.35); M=mat('muz','d9b8ff',.35,sss=.3); H=mat('horn','f0dcb8',.35,h2='c39a63',scale=4); I=mat('iris','ffd23a',.12); BR=mat('beard','f3e9ff',.4,coat=.2)
    die(C,{'front':[(-.74,.76),(.72,-.74)],'right':SIDE,'top':[(-.6,.5),(.6,.4)]})
    for s in (-1,1):
        P=[(s*.40,-.35,.95),(s*.52,-.30,1.45),(s*.86,.0,1.72),(s*1.22,.25,1.55),(s*1.34,.3,1.2)]; tube(P,[.24,.21,.17,.11,.02],H)
        for a,b,r in ((0,.5,.255),(0,1.0,.228),(1,.5,.20),(2,.4,.155)):
            p=Vector(P[a]).lerp(Vector(P[a+1]),b)
            if (a,b)==(1,.5): p+=Vector((-s*.05,0,.06))
            d=(Vector(P[a+1])-Vector(P[a])).normalized(); bpy.ops.mesh.primitive_torus_add(major_radius=r*.93,minor_radius=.035,major_segments=40,minor_segments=12,location=p,rotation=d.to_track_quat('Z','Y').to_euler()); t=bpy.context.object; t.data.materials.append(H); [setattr(q,'use_smooth',True) for q in t.data.polygons]; ink(t,.018)
    ears(C,M,1.22,.42,22,.36)
    eye(-.40,.28,.37,C,I,(.14,-.02),R_(14),.22)
    ink(tube([(.10,-1.06,.22),(.28,-1.1,.36),(.48,-1.1,.37),(.72,-1.06,.20)],[.045,.075,.075,.045],DARK),0); ink(tube([(.66,-1.05,.27),(.84,-1.03,.32)],[.05,.02],DARK),0)
    for s,z in((-1,.80),(1,.66)): tube([(s*.14,-1.2,z-.08),(s*.42,-1.22,z+.08),(s*.76,-1.08,z)],[.05,.085,.03],D)
    blend([ball((0,-1.05,-.22),.40,M,(1.0,.75,.75)),ball((0,-1.05,-.42),.42,M,(1.15,.7,.75))],M,.03,8)
    for s in (-1,1): ink(tube([(s*.07,-1.36,-.22),(s*.17,-1.35,-.13)],[.03,.045],D),0)
    ink(tube([(-.30,-1.33,-.46),(-.05,-1.39,-.56),(.22,-1.36,-.48),(.42,-1.24,-.28)],[.02,.036,.036,.03],D),0)
    for x,a,L in((-.13,186,.52),(.13,172,.52),(0,180,.72)): feather((x,-1.18,-.68),(R_(10),R_(a),0),L,.17,BR,.08)
    B=mat('pl','f2c79a',.5,coat=.1); box((.70,-1.02,-.30),(.46,.07,.18),B,.04,(0,R_(-32),0),.025); ink(box((.70,-1.05,-.30),(.15,.05,.15),mat('pad','fbe6c8',.6,coat=0),.02,(0,R_(-32),0),0),0); 
if name=='sheep':
    C=mat('pink','ff5fae',.28,coat=.8,sss=.2); W=mat('wool','ecdcc4',.8,coat=0,sss=.2,bump=.5,scale=7); I=mat('iris','7a2bbf',.12); IN=mat('inn','ffb3d6',.35,sss=.3)
    die(C,{'front':[(-.72,-.74),(.72,-.74)],'right':SIDE,'top':[]})
    rnd=random.Random(4); L=[]
    for x in(-.85,-.45,0,.45,.85):
        for y in(-.7,-.2,.35,.8): L.append(ball((x+rnd.uniform(-.06,.06),y,1.06+.20*(1-abs(x))+rnd.uniform(-.05,.07)),.36,W,seg=24))
    for x,z in((-.62,.92),(-.22,.98),(.2,1.0),(.6,.92)): L.append(ball((x,-.98,z),.27,W,seg=24))
    blend(L,W,.045,3)
    ears(C,IN,1.24,.42,14,.38)
    for s in (-1,1):
        ball((s*.38,-1.0,.22),.37,WHITE); ball((s*.38+.02,-1.33,.23),.13,I,(1,.35,1)); ball((s*.38+.025,-1.365,.23),.08,BLACK,(1,.35,1)); ball((s*.38-.03,-1.40,.29),.035,GL)
    for s in (-1,1): ink(tube([(s*.14,-1.32,.66),(s*.38,-1.36,.72),(s*.62,-1.24,.64)],[.03,.045,.03],DARK),0)
    ink(ball((-.03,-1.03,-.20),.09,mat('n','b0256e',.3),(1.2,.6,.7)),0)
    th=[2*math.pi*i/48 for i in range(48)]; plate([(.27*math.cos(a),-.60+.27*math.sin(a)) for a in th],-.95,-1.05,MOUTH,.045,0); ink(ball((0,-1.02,-.73),.19,TONG,(1,.2,.55)),0)
    plate([(x,z) for x,z in((-.13,-.375),(.13,-.375),(.12,-.47),(-.12,-.47))],-1.0,-1.085,TOOTH,.015,.02)
if name=='milk':
    S=mat('steel','c3ccd6',.24,.85,.5,bump=.06,scale=3); S2=mat('steel2','8d99a8',.25,.9,.5); I=mat('iris','2f6fd0',.12)
    die(S,{'front':[(-.74,.74),(.74,.74),(-.74,-.76),(.74,-.76)],'right':SIDE,'top':[]})
    lathe([(.82,0),(.80,.08),(.56,.24),(.54,.42),(.60,.46),(.60,.50)],S,(0,0,.95)); lathe([(.74,0),(.78,.04),(.78,.13),(.72,.18),(.5,.26),(.2,.30)],S2,(0,0,1.42)); tube([(-.24,0,1.70),(-.18,0,1.90),(.18,0,1.90),(.24,0,1.70)],[.07]*4,S2)
    for s in (-1,1): tube([(s*.62,-.1,1.28),(s*1.05,-.15,1.34),(s*1.28,-.2,1.0),(s*1.02,-.25,.62)],[.09]*4,S2)
    LID=mat('lid','a9b5c2',.25,.8,.5)
    eye(-.38,.30,.35,LID,I,(.16,-.05),R_(16),.10); eye(.38,.30,.35,LID,I,(-.10,-.05),R_(-16),.22)
    for s in (-1,1): tube([(s*.10,-1.32,.56),(s*.42,-1.34,.76),(s*.76,-1.12,.84)],[.05,.085,.03],DARK)
    mouth(0,-.30,.60,.46,.16,5,gold=1)
    tube([(.60,-1.0,1.02),(.62,-1.12,.78),(.62,-1.12,.55)],[.12,.12,.15],mat('milkw','fffdf6',.12,sss=.3)) if False else None
if name=='hay':
    Y=mat('hay','f0b32a',.55,coat=.1); Y2=mat('hay2','ffd65c',.5,coat=.1); Y3=mat('hay3','c98a17',.55,coat=.1); RR=mat('twine','d8232a',.35)
    die(Y,{'front':[(-.80,.74),(.80,.74),(.80,-.74),(-.80,-.74)],'right':SIDE,'top':[]})
    def onface(rnd):
        f=rnd.choice('FFRRTT'); u,v=rnd.uniform(-.86,.86),rnd.uniform(-.86,.86); a=rnd.gauss(0,.35); L=rnd.uniform(.3,.6)
        if f=='F':
            if abs(u)<.68 and abs(v)<.6: v=.78*(1 if v>0 else -1)
            return Vector((u,-1.0,v)),Vector((math.cos(a),rnd.uniform(-.1,.1),math.sin(a))),L*.7,.022
        if f=='R': return Vector((1.0,u,v)),Vector((rnd.uniform(-.1,.1),math.cos(a),math.sin(a))),L,.022
        return Vector((u,v,1.0)),Vector((math.cos(a),math.sin(a),rnd.uniform(-.1,.12))),L,.022
    straws(90,1,Y2,onface,.012); straws(60,2,Y3,onface,.012)
    def tuft(rnd):
        s=rnd.choice((-1,1)); k=rnd.random(); z=rnd.uniform(-.85,.95); y=rnd.uniform(-.9,.9)
        if k<.55: p=Vector((s*1.0,y,z)); d=Vector((s*1,rnd.uniform(-.3,.3),rnd.uniform(-.5,.6)))
        else: p=Vector((rnd.uniform(-.85,.85),y,1.0)); d=Vector((rnd.uniform(-.7,.7),rnd.uniform(-.2,.2),1))
        return p+d.normalized()*.10,d,rnd.uniform(.34,.62),.036
    straws(130,3,Y2,tuft,.02); straws(60,9,Y3,tuft,.02)
    for x in (-.70,.70):
        P=[(x,-1.05,-.92),(x,-1.07,0),(x,-1.05,.90),(x,-.92,1.05),(x,0,1.08),(x,.95,1.04)]; tube(P,[.055]*6,RR)
    for s in (-1,1): arc(s*.36,.10,.24,.24,DARK,.065)
    for s in (-1,1): ink(ball((s*.52,-1.0,-.12),.12,mat('blush','ff8a4a',.5,coat=0),(1.2,.15,.7)),0)
    ink(tube([(-.28,-1.03,-.24),(-.12,-1.07,-.38),(.1,-1.07,-.40),(.32,-1.03,-.22)],[.035,.055,.055,.035],DARK),0)
    tube([(-.10,-1.06,-.38),(-.5,-1.5,-.52),(-.82,-1.75,-.42)],[.04,.04,.035],Y2); 
    for i in range(5): ball((-.80-.07*i,-1.75-.03*i,-.42+.05*i),.06,Y2,(1,1,1.5),(0,R_(-50),0),seg=20)
if name=='crate':
    A=wood('w1','b06a2e','93531f'); B=wood('w2','c27a38','a5622a'); D=wood('w3','8a4c1f','71390f'); I=mat('iris','4d8f1e',.12)
    ink(box((0,0,0),(1.86,1.86,1.86),DARK,.02),0)
    for i in range(4):
        z=-.735+.49*i; m=(A,B)[i%2]; box((0,-.95,z),(1.84,.12,.46),m,.05,t=.02); box((.95,0,z),(.12,1.84,.46),(B,A)[i%2],.05,t=.02)
        box((0,-.735+.49*i,.95),(1.84,.46,.12),(B,A)[i%2],.05,t=.02)
    for s in (-1,1): box((s*.87,-1.02,0),(.26,.12,2.02),D,.05,t=.035); box((1.02,s*.87,0),(.12,.26,2.02),D,.05,t=.035)
    box((0,-1.0,.98),(2.06,.14,.20),D,.05,t=.03); box((1.0,0,.98),(.14,2.06,.20),D,.05,t=.03)
    N=mat('nail','d9dde2',.25,.9)
    for s in (-1,1):
        for z in(-.8,.74): ball((s*.87,-1.09,z),.07,N,(1,.5,1))
    for v,w in SIDE: ink(ball((1.03,v*.95,w),.13,PIP,(.25,1,1)),0)
    eye(-.34,.30,.33,B,I,(.20,0),R_(6),.42); eye(.34,.30,.33,B,I,(.14,0),R_(-10),.30)
    mouth(0,-.22,.52,.36,.14,0,tongue=False)
    for x in(-.12,.12): box((x,-1.10,-.36),(.23,.10,.34),TOOTH,.05,t=.022)
    G=mat('leaf','4fb81f',.3,coat=.6); tube([(0,-.2,.98),(.03,-.2,1.25),(0,-.22,1.5)],[.06,.055,.05],G); feather((0,-.22,1.46),(0,R_(62),0),.75,.27,G,-.12); feather((0,-.22,1.46),(0,R_(-58),0),.68,.25,G,-.12)
if name=='wild':
    C=mat('white','fbfaf6',.22,coat=.9,sss=.05); ST=mat('straw','f2bd3d',.55,coat=.1,bump=.6,scale=22); RD=mat('band','d8232a',.4)
    die(C,{'front':[(-.76,.70),(.76,.70)],'right':SIDE,'top':[]})
    lathe([(1.42,.05),(1.50,.0),(1.46,.06),(1.0,.12),(.74,.16),(.70,.58),(.58,.74),(.3,.80)],ST,(0,0,.98)); lathe([(.755,.14),(.755,.34),(.74,.36)],RD,(0,0,.98))
    for s in (-1,1): arc(s*.38,.26,.25,.26,DARK,.075)
    mouth(0,-.02,.60,.60,.10,4,tongue=True)
    sign('WILD',-.92,mat('wl','ffd21f',.22,coat=.9),2.7)
if name=='bonus':
    G=mat('egg','ffc400',.2,.2,1,sss=.1); 
    o=ball((0,0,.35),1.0,G,(1,1,1.0),seg=96)
    for v in o.data.vertices:
        k=1-.14*(v.co.z); v.co.x*=k; v.co.y*=k; v.co.z*=1.28
    for a,z in((-38,.78),(30,.86),(62,.15),(80,.62),(88,.0)):
        q=z/1.28; r=(1-q*q)**.5*(1-.14*q); x,y=r*math.sin(R_(a)),-r*math.cos(R_(a)); nn=Vector((x,y,z/1.28**2)).normalized(); ink(ball((x,y,z+.35),.14,PIP,(1,.22,1),nn.to_track_quat('Y','Z').to_euler()),0)
    for s in (-1,1):
        q=arc(s*.33,.42,.2,.22,DARK,.065,-1.0)
    P=[(-.32,.24),(-.17,.13),(0,.10),(.17,.13),(.32,.24)]; ink(tube([(x,-1.04,z) for x,z in P],[.035,.055,.055,.055,.035],DARK),0)
    Y=mat('n1','f0b32a',.55,coat=.1); Y2=mat('n2','ffd65c',.5,coat=.1); Y3=mat('n3','b87a14',.55,coat=.1)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05,minor_radius=.36,major_segments=64,minor_segments=24,location=(0,0,-.62)); t=bpy.context.object; t.data.materials.append(Y3)
    def nest(rnd):
        a=rnd.uniform(0,2*math.pi); b=rnd.uniform(-.6,2.6); r=1.05+.38*math.cos(b); p=Vector((r*math.cos(a),r*math.sin(a),-.62+.38*math.sin(b))); d=Vector((-math.sin(a)+rnd.gauss(0,.35),math.cos(a)+rnd.gauss(0,.35),rnd.gauss(0,.3))); return p,d,rnd.uniform(.5,.95),.04
    straws(150,5,Y,nest,.02); straws(110,6,Y2,nest,.02)
    sign('BONUS',-.92,mat('bl','ffffff',.2,coat=.9),2.9)
# ---- ink: a black shell behind every part, so it reads as the same hand as the farm
INK=bpy.data.materials.new('ink'); INK.use_nodes=True; nt=INK.node_tree; out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=lin('140c0c'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ge=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in col.all_objects if o.type in('MESH','CURVE') and not o.hide_render]:
    if o.data.materials and o.data.materials[0] in (GL,BLACK): continue
    if o.get('ink')==0: continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); die_=o.name.startswith('die'); T=.062 if die_ else (.03 if max(o.dimensions)<.5 else .048)
    T=o.get('ink',T)
    if die_:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bm.to_mesh(me:=bpy.data.meshes.new('dh')); bm.free()
    h=obj('ink',me); h.data.materials.clear(); h.data.materials.append(INK)
    for p in me.polygons: p.material_index=0; p.use_smooth=True
    if die_: b=h.modifiers.new('b','BEVEL'); b.width=.36; b.segments=14; b.profile=.62
    bm=bmesh.new(); dd=bpy.context.evaluated_depsgraph_get(); bm.from_object(h,dd); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    for v,n in [(v,v.normal.copy()) for v in bm.verts]: v.co+=n*T
    bmesh.ops.reverse_faces(bm,faces=bm.faces); h.modifiers.clear(); bm.to_mesh(me); bm.free()
    h.visible_shadow=h.visible_diffuse=h.visible_glossy=h.visible_transmission=False
# ---- light: warm key, cool fill, strong rims; soft studio world
def area(loc,size,power,c,target=(0,0,.1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=c; o=bpy.data.objects.new('a',l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3.6,-5,5),3,520,(1,.93,.82)); area((5,-3.5,1.5),4,70,(.72,.84,1)); area((3.4,4,4),2.2,420,(1,.85,.6)); area((-4.5,3,2.5),2,420,(.75,.85,1)); area((0,-5,-3),4,60,(1,.7,.5))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.66,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
cam=bpy.data.cameras.new('c'); cam.lens=85; c=bpy.data.objects.new('c',cam); col.objects.link(c); c.location=(3.7,-10.6,3.6); tz=.52 if name=='rooster' else .46; c.rotation_euler=(Vector((.12 if name=='rooster' else .02,0,tz))-c.location).to_track_quat('-Z','Y').to_euler(); cam.lens=99 if name=='rooster' else 104; sc.camera=c
sc.render.resolution_x=sc.render.resolution_y=px; bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wv
xs=[];ys=[]
for o in col.all_objects:
    if o.type in('MESH','CURVE') and not o.hide_render:
        for k in ([o.matrix_world@v.co for v in o.data.vertices] if o.type=='MESH' else [o.matrix_world@Vector(b) for b in o.bound_box]): p=wv(sc,c,k); xs.append(p.x); ys.append(p.y)
sp=max(max(xs)-min(xs),max(ys)-min(ys)); k=.93/sp; cam.lens*=k; cam.shift_x=((max(xs)+min(xs))/2-.5)*k; cam.shift_y=((max(ys)+min(ys))/2-.5)*k
sc.render.engine='CYCLES'; sc.cycles.samples=sm; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=px; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=f'/home/claude/dice3d/{name}.png'; bpy.ops.render.render(write_still=True)
