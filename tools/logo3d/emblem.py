import bpy,bmesh,math,sys
from mathutils import Vector
A=dict(a.split('=') for a in sys.argv[1:] if '=' in a);VAR=A.get('variant','chrome');RES=float(A.get('res','1'));SPP=int(A.get('spp','96'));OUT=A.get('out','/home/claude/ss/logo3d/e.png')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;coll=sc.collection;PI=math.pi
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple((x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,color,rough=.3,metal=0,coat=0,emis=None,estr=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(color);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03
    if emis:b.inputs['Emission Color'].default_value=lin(emis);b.inputs['Emission Strength'].default_value=estr
    return m
def cubic(p0,p1,p2,p3,n=24):
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in [i/n for i in range(1,n+1)]]
sh=[(50,10),(84,21),(84,48)]+cubic((84,48),(84,69),(70,83),(50,91))+cubic((50,91),(30,83),(16,69),(16,48))+[(16,21)]
sp=[(41,76)]+cubic((41,76),(41,64),(59,64),(59,52),28)+cubic((59,52),(59,40),(41,40),(41,30),28)
W=lambda x,y:(x-50,50.5-y)   # logo -> (X,Z)
root=bpy.data.objects.new('root',None);coll.objects.link(root);S=.002;root.scale=(S,S,S)
def slab(name,pts,y0,y1,m,bev,seg=8,scale=1):
    me=bpy.data.meshes.new(name);bm=bmesh.new();P=[(W(x,y)[0]*scale,W(x,y)[1]*scale-(.1*(1-scale))) for x,y in pts]
    f=[bm.verts.new((x,y0,z)) for x,z in P];b=[bm.verts.new((x,y1,z)) for x,z in P];bm.faces.new(f);bm.faces.new(list(reversed(b)));n=len(P)
    for i in range(n):
        j=(i+1)%n;bm.faces.new([f[j],f[i],b[i],b[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.parent=root;ob.data.materials.append(m)
    bv=ob.modifiers.new('bev','BEVEL');bv.width=bev;bv.segments=seg;bv.limit_method='ANGLE';bv.angle_limit=math.radians(50);wn=ob.modifiers.new('wn','WEIGHTED_NORMAL');wn.keep_sharp=False;return ob
chrome=mat('chrome','#E9EEF4',float(A.get('cr','.07')),1)
if VAR=='chrome':face=mat('face','#CBD4DF',.26,1);ink=mat('ink','#0C1B33',.08,0,1)
else:face=mat('face','#0C1E3A',.1,0,1);ink=mat('ink','#EEF2F6',.07,1)
def lit(m,strength):
    nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    tc=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');pw=nt.nodes.new('ShaderNodeMath');ml=nt.nodes.new('ShaderNodeMath')
    mr.inputs['From Min'].default_value=-4;mr.inputs['From Max'].default_value=22;mr.clamp=True
    pw.operation='POWER';pw.inputs[1].default_value=2.2;ml.operation='MULTIPLY';ml.inputs[1].default_value=strength
    nt.links.new(tc.outputs['Object'],sx.inputs[0]);nt.links.new(sx.outputs['Z'],mr.inputs['Value']);nt.links.new(mr.outputs['Result'],pw.inputs[0]);nt.links.new(pw.outputs[0],ml.inputs[0])
    b.inputs['Emission Color'].default_value=lin('#19E596');nt.links.new(ml.outputs[0],b.inputs['Emission Strength'])
lit(ink,float(A.get('lit','1.5' if VAR=='chrome' else '.45')))
slab('shield',sh,-3.5,3.5,chrome,2.4)
slab('facep',sh,-4.2,-3.2,face,.45,4,.86)
cu=bpy.data.curves.new('s','CURVE');cu.dimensions='3D';s=cu.splines.new('POLY');s.points.add(len(sp)-1)
for p,(x,y) in zip(s.points,sp):
    X,Z=W(x,y);p.co=(X,-4.3,Z,1)
cu.bevel_depth=4.0;cu.bevel_resolution=10;cu.use_fill_caps=True;so=bpy.data.objects.new('s',cu);coll.objects.link(so);so.parent=root;so.data.materials.append(ink);so.scale=(1,.55,1);so.location=(0,-4.3*.45,0)
for x,y in (sp[0],sp[-1]):
    X,Z=W(x,y);bpy.ops.mesh.primitive_uv_sphere_add(radius=4.0,segments=48,ring_count=24,location=(X,-4.3,Z));o=bpy.context.object
    for c in o.users_collection:c.objects.unlink(o)
    coll.objects.link(o);o.parent=root;o.scale=(1,.55,1);o.data.materials.append(ink);[setattr(p,'use_smooth',True) for p in o.data.polygons]
gx,gz=W(41,27)
bpy.ops.mesh.primitive_torus_add(major_radius=7.4,minor_radius=1.5,major_segments=72,minor_segments=16,rotation=(PI/2,0,0),location=(gx,-4.6,gz));o=bpy.context.object
for c in o.users_collection:c.objects.unlink(o)
coll.objects.link(o);o.parent=root;o.data.materials.append(chrome);[setattr(p,'use_smooth',True) for p in o.data.polygons]
bpy.ops.mesh.primitive_uv_sphere_add(radius=6.6,segments=64,ring_count=32,location=(gx,-4.6,gz));o=bpy.context.object
for c in o.users_collection:c.objects.unlink(o)
coll.objects.link(o);o.parent=root;o.scale=(1,.62,1);o.data.materials.append(mat('gem','#06B25C',.06,0,1,emis='#0BE264',estr=float(A.get('gem','1.35'))));[setattr(p,'use_smooth',True) for p in o.data.polygons]
root.rotation_euler=(math.radians(float(A.get('tilt','-6'))),0,math.radians(float(A.get('rz','-16'))))
def area(name,loc,target,size,power,sizey=None,color=(1,1,1)):
    L=bpy.data.lights.new(name,'AREA');L.energy=power;L.color=color
    if sizey:L.shape='RECTANGLE';L.size=size;L.size_y=sizey
    else:L.size=size
    ob=bpy.data.objects.new(name,L);coll.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return ob
K=float(A.get('key','1'));t=(0,0,0)
area('key',(-.34,-.5,.3),t,.22,3.0*K);area('stripL',(-.42,-.18,.05),t,.06,6*K,.7);area('stripR',(.42,-.22,.02),t,.07,6*K,.7,(.85,.92,1));area('top',(0,-.1,.5),t,.4,1.3*K);area('low',(.1,-.5,-.35),t,.5,1.2*K,None,(.6,.72,1));area('mint',(-.2,-.4,-.25),t,.2,.9*K,None,(.3,1,.75))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.02,.03,.055,1);bg.inputs[1].default_value=float(A.get('world','1'))
cd=bpy.data.cameras.new('cam');cd.lens=90;cd.clip_start=.01;cam=bpy.data.objects.new('cam',cd);coll.objects.link(cam);cam.location=(0,-.62,.02);cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.use_denoising=True
try:sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as e:print(e)
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.max_bounces=8;sc.cycles.glossy_bounces=6
sc.render.film_transparent=True;sc.render.resolution_x=int(1300*RES);sc.render.resolution_y=int(1300*RES);sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=OUT
import time;t0=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',OUT,round(time.time()-t0,1),'s')
