import bpy,bmesh,math,sys
from mathutils import Vector
A=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SHOT=A.get('shot','hero');VAR=A.get('variant','night');RES=float(A.get('res','1'));SPP=int(A.get('spp','96'))
R='/home/claude/ss/render/';OUT=A.get('out',f'{R}{SHOT}_{VAR}.png')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;coll=sc.collection
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)+(1,)
def pbsdf(m):
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree;b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if b is None:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled');o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None) or nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],o.inputs[0])
    return nt,b
def mat(name,color='#000000',rough=.5,metal=0,coat=0,emis=None,estr=0,sheen=0):
    m=bpy.data.materials.new(name);nt,b=pbsdf(m)
    b.inputs['Base Color'].default_value=lin(color);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    if emis:b.inputs['Emission Color'].default_value=lin(emis);b.inputs['Emission Strength'].default_value=estr
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    return m
def link(ob,parent,m=None):
    coll.objects.link(ob)
    if m is not None:ob.data.materials.append(m)
    ob.parent=parent;return ob
def rrect(w,h,r,seg=14):
    pts=[]
    for cx,cy,a0 in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg);pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def plate(name,w,h,r,y,cx,cz,m,parent,back=False,thick=0):
    me=bpy.data.meshes.new(name);bm=bmesh.new()
    vs=[bm.verts.new((cx+x,y,cz+z)) for x,z in rrect(w,h,r)]
    f=bm.faces.new(list(reversed(vs)) if back else vs);uvl=bm.loops.layers.uv.new()
    for l in f.loops:
        co=l.vert.co;l[uvl].uv=((co.x-cx+w/2)/w,(co.z-cz+h/2)/h)
    if thick:
        ex=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,thick if back else -thick,0),verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=False
    return link(bpy.data.objects.new(name,me),parent,m)
def prim(op,parent,m,smooth=True,**kw):
    scl=kw.pop('scale',None);op(**kw);ob=bpy.context.object;coll_u=ob.users_collection
    if scl:ob.scale=scl
    for c in coll_u:c.objects.unlink(ob)
    link(ob,parent,m)
    if smooth:
        for p in ob.data.polygons:p.use_smooth=True
    return ob
PI=math.pi;D=2.1;FY=-D/2
VARS=dict(night=dict(body='#0D1930',hook='#8E9BB3',sos='#D63A24',led='#2BE8B0',key='#22375A',ui='guard'),
 paper=dict(body='#D3D9E2',hook='#AEB7C4',sos='#D63A24',led='#12B88A',key='#CBD2DC',ui='baby'),
 signal=dict(body='#22DCA6',hook='#16243B',sos='#D63A24',led='#F4F6F8',key='#16B98A',ui='music'),
 rescue=dict(body='#CC3520',hook='#E6EAF0',sos='#F4F6F8',led='#F4F6F8',key='#A82A18',ui='sos'))
IMG={}
def img(path,cs='sRGB'):
    if path not in IMG:
        IMG[path]=bpy.data.images.load(path);IMG[path].colorspace_settings.name=cs
    return IMG[path]
def device(var,loc=(0,0,0),rotz=0,ui=None):
    V=VARS[var];root=bpy.data.objects.new('slate_'+var,None);coll.objects.link(root);root.scale=(.01,.01,.01);root.location=loc;root.rotation_euler=(0,0,math.radians(rotz))
    mb=mat('body_'+var,V['body'],.36,0,0.25)
    # body
    me=bpy.data.meshes.new('body');bm=bmesh.new();pts=rrect(7.4,16,1.25,18)
    f=[bm.verts.new((x,-D/2,z+8)) for x,z in pts];b=[bm.verts.new((x,D/2,z+8)) for x,z in pts]
    bm.faces.new(f);bm.faces.new(list(reversed(b)));n=len(pts)
    for i in range(n):
        j=(i+1)%n;bm.faces.new([f[j],f[i],b[i],b[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    body=link(bpy.data.objects.new('body',me),root,mb)
    bv=body.modifiers.new('bev','BEVEL');bv.width=.38;bv.segments=12;bv.limit_method='ANGLE';bv.angle_limit=math.radians(40)
    wn=body.modifiers.new('wn','WEIGHTED_NORMAL');wn.keep_sharp=False
    e=.012
    # camera barrel
    mglass=mat('pill','#04060B',.06,0,1)
    plate('barrel',6.27,2.27,1.13,FY-e,0,14.27,mglass,root,thick=.03)
    mmetal=mat('lensmetal','#1D2433',.28,1)
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mmetal,radius=.84,depth=.2,vertices=64,rotation=(PI/2,0,0),location=(0,FY-.1,14.27))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('lens','#0A1F5C',.02,.3,1),radius=.7,segments=48,ring_count=24,scale=(1,.3,1),location=(0,FY-.17,14.27))
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('trim','#C9D1DC',.2,1),major_radius=.72,minor_radius=.035,major_segments=64,minor_segments=10,rotation=(PI/2,0,0),location=(0,FY-.2,14.27))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('iris','#000000',.1,0,1),radius=.26,scale=(1,.4,1),location=(0,FY-.36,14.27))
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('ring','#0A1322',.3,0,0,emis='#B6F7E2',estr=1.4),major_radius=1.0,minor_radius=.03,major_segments=72,minor_segments=8,rotation=(PI/2,0,0),location=(0,FY-.045,14.27))
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('status','#0A1322',.3,emis='#2BE8B0',estr=4),radius=.14,depth=.03,vertices=32,rotation=(PI/2,0,0),location=(-2.13,FY-.05,14.27))
    for z in (14.54,14.0):
        prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('ir','#2A0E12',.08,0,1),radius=.1,depth=.03,vertices=24,rotation=(PI/2,0,0),location=(1.8,FY-.05,z))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('pir','#8A93A6',.35,0,.3),radius=.2,scale=(1,.45,1),location=(2.27,FY-.05,14.27))
    # light bar
    plate('barslot',5.47,.34,.17,FY-e,0,12.67,mat('slot','#04060B',.2),root)
    plate('bar',5.07,.15,.075,FY-e*2,0,12.67,mat('lightbar','#0A1322',.3,emis='#9FF5DA',estr=2.2),root)
    # screen
    ms=bpy.data.materials.new('screen_'+var);nt,bs=pbsdf(ms);tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img(f'{R}ui_{ui or V["ui"]}.png');tx.extension='EXTEND'
    bs.inputs['Base Color'].default_value=(0.002,0.003,0.006,1);bs.inputs['Roughness'].default_value=.05;bs.inputs['Coat Weight'].default_value=1;bs.inputs['Coat Roughness'].default_value=.02
    nt.links.new(tx.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=float(A.get('emis','1.6'))
    plate('screen',6.27,8.8,.67,FY-e,0,7.73,ms,root,thick=.025)
    # speaker grille
    mg=bpy.data.materials.new('grille_'+var);nt,bg=pbsdf(mg);dt=nt.nodes.new('ShaderNodeTexImage');dt.image=img(f'{R}dots.png','Non-Color')
    mix=nt.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.inputs['A'].default_value=lin(V['body']);mix.inputs['B'].default_value=(0.004,0.005,0.008,1)
    nt.links.new(dt.outputs['Color'],mix.inputs['Factor']);nt.links.new(mix.outputs['Result'],bg.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump');bp.invert=True;bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.0004
    nt.links.new(dt.outputs['Color'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],bg.inputs['Normal']);bg.inputs['Roughness'].default_value=.42
    plate('grille',5.2,1.5,.12,FY-e*.5,0,2.01,mg,root)
    for x in (-.8,-.27,.27,.8):
        prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('led','#0A1322',.3,emis=V['led'],estr=3 if x<.7 else .4),radius=.1,depth=.02,vertices=20,rotation=(PI/2,0,0),location=(x,FY-.01,.67))
    # side buttons
    def button(name,x,z,ly,lz,color,r=.3):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,z));ob=bpy.context.object;ob.scale=(.22,ly,lz);bpy.ops.object.transform_apply(scale=True)
        for c in ob.users_collection:c.objects.unlink(ob)
        link(ob,root,mat(name,color,r,0,.1));bvm=ob.modifiers.new('b','BEVEL');bvm.width=.1;bvm.segments=6
        for p in ob.data.polygons:p.use_smooth=True
        ob.modifiers.new('wn','WEIGHTED_NORMAL');return ob
    button('sos',3.7+.03,9.7,.8,2.2,V['sos'])
    button('vol1',-3.7-.02,9.83,.6,1.0,V['key']);button('vol2',-3.7-.02,8.5,.6,1.0,V['key'])
    # hook
    cu=bpy.data.curves.new('hook','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');y=.5
    P=[(-1,y,15.2),(-1,y,16.7)]+[(-math.cos(a)*1.0,y,16.7+math.sin(a)*1.0) for a in [PI*i/36 for i in range(1,36)]]+[(1,y,16.7),(1,y,15.2)]
    sp.points.add(len(P)-1)
    for p,c in zip(sp.points,P):p.co=(*c,1)
    cu.bevel_depth=.15;cu.bevel_resolution=8;cu.use_fill_caps=True
    link(bpy.data.objects.new('hook',cu),root,mat('hook_'+var,V['hook'],.25,1 if var in('night','paper') else .4,.2))
    # back
    BY=D/2
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('magnet','#2BE8B0',.45),major_radius=2.07,minor_radius=.09,major_segments=96,minor_segments=8,rotation=(PI/2,0,0),scale=(1,1,.18),location=(0,BY+.004,9.6))
    plate('recess',3.87,4.4,.73,BY+e,0,4.07,mat('recess','#070C16',.5),root,back=True)
    cu2=bpy.data.curves.new('hookrest','CURVE');cu2.dimensions='3D';s2=cu2.splines.new('POLY');Q=[(-1.2,BY+.1,5.6),(-1.2,BY+.1,3.3)]+[(-math.cos(a)*1.2,BY+.1,3.3-math.sin(a)*.6) for a in [PI*i/20 for i in range(1,20)]]+[(1.2,BY+.1,3.3),(1.2,BY+.1,5.6)]
    s2.points.add(len(Q)-1)
    for p,c in zip(s2.points,Q):p.co=(*c,1)
    cu2.bevel_depth=.1;cu2.bevel_resolution=6;cu2.use_fill_caps=True
    link(bpy.data.objects.new('hookrest',cu2),root,mat('hookpivot','#3A4458',.35,1))
    ml=bpy.data.materials.new('logo');nt,bl=pbsdf(ml);lt=nt.nodes.new('ShaderNodeTexImage');lt.image=img(f'{R}logo.png');lt.extension='CLIP'
    nt.links.new(lt.outputs['Color'],bl.inputs['Base Color']);nt.links.new(lt.outputs['Alpha'],bl.inputs['Alpha']);bl.inputs['Roughness'].default_value=.4
    lp=plate('logo',1.3,1.54,.05,BY+e,0,13.55,ml,root,back=True)
    for poly in lp.data.polygons:
        for li in poly.loop_indices:
            uv=lp.data.uv_layers[0].data[li].uv;uv.x=1-uv.x
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mmetal,radius=.32,depth=.04,vertices=32,rotation=(PI/2,0,0),location=(0,BY+.01,.93))
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('thread','#000000',.6),radius=.2,depth=.05,vertices=32,rotation=(PI/2,0,0),location=(0,BY+.012,.93))
    return root
def area(name,loc,target,size,power,sizey=None,color=(1,1,1),shadow=True):
    L=bpy.data.lights.new(name,'AREA');L.energy=power;L.color=color;L.use_shadow=shadow
    if sizey:L.shape='RECTANGLE';L.size=size;L.size_y=sizey
    else:L.size=size
    ob=bpy.data.objects.new(name,L);coll.objects.link(ob);ob.location=loc
    ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return ob
def camera(target,dist,az,el,lens=90,fstop=None):
    cd=bpy.data.cameras.new('cam');cd.lens=lens;cd.clip_start=.01;ob=bpy.data.objects.new('cam',cd);coll.objects.link(ob)
    a,e=math.radians(az),math.radians(el);t=Vector(target);ob.location=t+Vector((dist*math.sin(a)*math.cos(e),-dist*math.cos(a)*math.cos(e),dist*math.sin(e)))
    ob.rotation_euler=(t-ob.location).to_track_quat('-Z','Y').to_euler();sc.camera=ob
    if fstop:cd.dof.use_dof=True;cd.dof.focus_distance=dist;cd.dof.aperture_fstop=fstop
    return ob
# ground shadow catcher
bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,0));g=bpy.context.object;g.is_shadow_catcher=True
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bgn=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bgn.inputs[0].default_value=(.045,.055,.08,1);bgn.inputs[1].default_value=float(A.get('world','1.0'))
K=float(A.get('key','1'))
def studio(t=(0,0,.085)):
    area('key',(-.34,-.46,.5),t,.42,3.4*K)
    area('fill',(.42,-.4,.2),t,.5,1.0*K,shadow=False)
    area('rimL',(-.3,.32,.3),t,.12,3.2*K,.5,shadow=False)
    area('rimR',(.34,.26,.26),t,.1,3.4*K,.5,(.75,.9,1),shadow=False)
    area('top',(0,.12,.62),t,.4,1.2*K)
W,H=1000,1300
ROOT=None
if SHOT in('hero','spin'):
    ROOT=device(VAR);studio();CAM=camera((0,0,.088),.62,26,7,90)
    if SHOT=='spin':W,H=440,572
elif SHOT=='back':
    device(VAR,rotz=180);studio();camera((0,0,.088),.62,-24,7,90)
elif SHOT=='group':
    W,H=1900,1150
    for v,x,y,r in [('night',-.132,.02,17),('paper',-.045,0,6),('signal',.045,0,-6),('rescue',.132,.02,-17)]:device(v,(x,y,0),r)
    studio((0,0,.085));area('fill2',(-.45,-.45,.15),(0,0,.085),.5,.9*K,shadow=False);camera((0,0,.086),.9,0,8,80)
elif SHOT=='macro':
    W,H=1500,1000
    device(VAR);studio((0,0,.14));camera((0.004,-.0105,.135),.2,22,10,100,float(A.get('f','8')))
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.use_denoising=True
try:sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as ex:print('denoiser',ex)
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=float(A.get('thr','0.02'));sc.cycles.max_bounces=6;sc.cycles.glossy_bounces=4;sc.cycles.diffuse_bounces=3
sc.render.film_transparent=True;sc.render.resolution_x=int(W*RES);sc.render.resolution_y=int(H*RES);sc.render.resolution_percentage=100
sc.view_settings.view_transform=A.get('view','Standard')
try:sc.view_settings.look=A.get('look','None')
except Exception as ex:print('look',ex)
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.filepath=OUT
import time,json;t0=time.time()
if SHOT=='hero':
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    AN={'1':(0,FY,14.27),'2':(2.3,FY,12.67),'3':(0,.5,17.7),'4':(3.9,0,9.7),'5':(2.3,FY,6.2),'6':(0.9,0,0.05),'7':(-2.13,FY,14.27),'8':(-3.85,0,9.2),'9':(1.7,FY,2.0)}
    out={}
    for k,v in AN.items():
        c=world_to_camera_view(sc,CAM,ROOT.matrix_world@Vector(v));out[k]=[round(c.x,4),round(1-c.y,4)]
    json.dump(out,open(OUT.replace('.png','.json'),'w'))
if SHOT=='spin':
    N=int(A.get('n','36'))
    for i in range(N):
        ROOT.rotation_euler=(0,0,math.radians(-360*i/N));sc.render.filepath=OUT.replace('.png',f'_{i:02d}.png');bpy.ops.render.render(write_still=True)
    print('RENDERED spin',N,round(time.time()-t0,1),'s')
else:
    bpy.ops.render.render(write_still=True);print('RENDERED',OUT,round(time.time()-t0,1),'s')
