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
WHITE=mat('eye','ffffff',.12,coat=1); BLACK=mat('pupil','120a0c',.06,coat=1); GL=bpy.data.materials.new('gl'); GL.use_nodes=True; g=GL.node_tree; e=g.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=2.5; g.links.new(e.outputs[0],next(x for x in g.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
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
# ---- ink: a black shell behind every part, so it reads as the same hand as the farm
INK=bpy.data.materials.new('ink'); INK.use_nodes=True; nt=INK.node_tree; out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=lin('140c0c'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ge=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in col.all_objects if o.type in('MESH','CURVE') and not o.hide_render]:
    if o.data.materials and o.data.materials[0] in (GL,BLACK): continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); die_=o.name.startswith('die'); T=.062 if die_ else (.03 if max(o.dimensions)<.5 else .048)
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
area((-3.6,-5,5),3,520,(1,.93,.82)); area((5,-3.5,1.5),4,170,(.72,.84,1)); area((3.4,4,4),2.2,620,(1,.85,.6)); area((-4.5,3,2.5),2,420,(.75,.85,1)); area((0,-5,-3),4,60,(1,.7,.5))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.66,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
cam=bpy.data.cameras.new('c'); cam.lens=85; c=bpy.data.objects.new('c',cam); col.objects.link(c); c.location=(3.7,-10.6,3.6); tz=.52 if name=='rooster' else .46; c.rotation_euler=(Vector((.12 if name=='rooster' else .02,0,tz))-c.location).to_track_quat('-Z','Y').to_euler(); cam.lens=99 if name=='rooster' else 104; sc.camera=c
sc.render.engine='CYCLES'; sc.cycles.samples=sm; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=px; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=f'/home/claude/dice3d/{name}.png'; bpy.ops.render.render(write_still=True)
