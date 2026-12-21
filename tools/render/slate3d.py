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
GRP=['x']
def G(n):GRP[0]=n
def link(ob,parent,m=None):
    coll.objects.link(ob)
    if m is not None:ob.data.materials.append(m)
    ob.parent=parent;ob['grp']=GRP[0];return ob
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
VARS=dict(night=dict(body='#0D1930',hook='#8E9BB3',sos='#D63A24',led='#2BE8B0',key='#18294A',ui='guard'),
 paper=dict(body='#D3D9E2',hook='#AEB7C4',sos='#D63A24',led='#12B88A',key='#CBD2DC',ui='baby'),
 signal=dict(body='#22DCA6',hook='#16243B',sos='#D63A24',led='#F4F6F8',key='#16B98A',ui='music'),
 rescue=dict(body='#CC3520',hook='#E6EAF0',sos='#F4F6F8',led='#F4F6F8',key='#A82A18',ui='sos'))
IMG={}
def img(path,cs='sRGB'):
    if path not in IMG:
        IMG[path]=bpy.data.images.load(path);IMG[path].colorspace_settings.name=cs
    return IMG[path]
def dbox(root,name,cx,cy,cz,sx,sy,sz,m=None,bev=0,seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz));ob=bpy.context.object;ob.name=name;ob.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in ob.users_collection:c.objects.unlink(ob)
    link(ob,root,m)
    if bev:
        b=ob.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg
        for p in ob.data.polygons:p.use_smooth=True
        ob.modifiers.new('wn','WEIGHTED_NORMAL')
    return ob
def solve_stand(phi,L=2.9,HZ=2.45):
    a=math.radians(phi);lift=.67*math.sin(a)+.38*(1-math.cos(a))
    f=lambda t:-(1.15+L*math.sin(t))*math.sin(a)+(HZ+L*math.cos(t))*math.cos(a)+lift-.1
    lo,hi=math.radians(60),math.radians(175)
    for _ in range(40):
        mid=(lo+hi)/2
        if f(mid)>0:lo=mid
        else:hi=mid
    return math.degrees(lo)
def place(root,x=0,y=0,rotz=0,tilt=0,z=0):
    a=math.radians(tilt);lift=D/2 if abs(tilt-90)<1 else .67*math.sin(a)+.38*(1-math.cos(a))
    root.location=(x,y,z+lift*.01);root.rotation_euler=(-a,0,math.radians(rotz));return root
BW,BH,CR=7.6,16.4,1.5
def device(var,loc=(0,0,0),rotz=0,ui=None,ports=False,door=0,stand=0,seam=True,emis=None,shut=None):
    if shut is None:shut=float(A.get('shut','0'))
    V=VARS[var];root=bpy.data.objects.new('slate_'+var,None);coll.objects.link(root);root.scale=(.01,.01,.01);root.location=loc;root.rotation_euler=(0,0,math.radians(rotz))
    mb=mat('body_'+var,V['body'],.36,0,0.25);G('body')
    nt,bb=pbsdf(mb);tc=nt.nodes.new('ShaderNodeTexCoord');nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=float(A.get('grain','55'));nz.inputs['Detail'].default_value=3;nz.inputs['Roughness'].default_value=.6
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector']);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=float(A.get('grainb','.22'));bp.inputs['Distance'].default_value=.02
    nt.links.new(nz.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],bb.inputs['Normal'])
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.32;mr.inputs['To Max'].default_value=.46;nt.links.new(nz.outputs['Fac'],mr.inputs['Value']);nt.links.new(mr.outputs['Result'],bb.inputs['Roughness'])
    # body
    me=bpy.data.meshes.new('body');bm=bmesh.new();pts=rrect(BW,BH,CR,18)
    f=[bm.verts.new((x,-D/2,z+BH/2)) for x,z in pts];b=[bm.verts.new((x,D/2,z+BH/2)) for x,z in pts]
    bm.faces.new(f);bm.faces.new(list(reversed(b)));n=len(pts)
    for i in range(n):
        j=(i+1)%n;bm.faces.new([f[j],f[i],b[i],b[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    body=link(bpy.data.objects.new('body',me),root,mb)
    bv=body.modifiers.new('bev','BEVEL');bv.width=.3;bv.segments=10;bv.limit_method='ANGLE';bv.angle_limit=math.radians(40)
    wn=body.modifiers.new('wn','WEIGHTED_NORMAL');wn.keep_sharp=False
    e=.012;XS=-BW/2;XR=BW/2
    if seam:
        G('seam');cs=bpy.data.curves.new('seam','CURVE');cs.dimensions='3D';ss=cs.splines.new('POLY');pp=rrect(BW,BH,CR,18);ss.points.add(len(pp)-1)
        for p,(x,z) in zip(ss.points,pp):p.co=(x,.52,z+BH/2,1)
        ss.use_cyclic_u=True;cs.bevel_depth=.012;cs.bevel_resolution=3;link(bpy.data.objects.new('seam',cs),root,mat('seam','#03050A',.5))
    if ports:
        G('port');mins=mat('portmetal','#7E848E',.34,1);mdk=mat('portdark','#06080C',.5)
        def cutbox(x0,x1,sy,sz,cz,bev=0):
            c=dbox(root,'cut',(x0+x1)/2,0,cz,x1-x0,sy,sz,None,bev,6);c.hide_render=True;return c
        def cut(t,c):
            md=t.modifiers.new('cut','BOOLEAN');md.operation='DIFFERENCE';md.object=c;md.solver='EXACT'
        body.modifiers.remove(wn)
        cut(body,cutbox(XS-.3,XS+.06,.95,4.6,4.0));bayf=dbox(root,'bayfloor',XS+.056,0,4.0,.008,.945,4.595,mb)
        for nm,cz,sz,sy,bev in [('hdmi',5.25,1.45,.5,0),('usbc1',3.75,.88,.3,.13),('usbc2',2.65,.88,.3,.13)]:
            cb=cutbox(XS-.3,XS+1.0,sy,sz,cz,bev);cut(body,cb);cut(bayf,cb)
            ins=dbox(root,nm,XS+.53,0,cz,.94,sy-.004,sz-.004,mins,bev,6);cut(ins,cutbox(XS-.3,XS+.9,sy-.09,sz-.09,cz,max(0,bev-.035)))
        dbox(root,'t1',XS+.5,0,5.25,.75,.1,1.05,mdk);dbox(root,'t3',XS+.45,0,3.75,.6,.06,.6,mdk);dbox(root,'t4',XS+.45,0,2.65,.6,.06,.6,mdk)
        dbox(root,'sd',XS+.05,0,1.98,.012,.12,.5,mdk)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0));dr=bpy.context.object;dr.scale=(.05,.93,4.54);bpy.ops.object.transform_apply(scale=True)
        for v in dr.data.vertices:v.co.x-=.025;v.co.y-=.465
        for c in dr.users_collection:c.objects.unlink(dr)
        link(dr,root,mat('door_'+var,V['body'],.62));dr.location=(XS+.055,.465,4.0);dr.rotation_euler=(0,0,-math.radians(door));bd=dr.modifiers.new('b','BEVEL');bd.width=.018;bd.segments=3
        wn=body.modifiers.new('wn','WEIGHTED_NORMAL');wn.keep_sharp=False
    G('front')
    # one-piece glass front
    mglass=mat('pill','#04060B',.05,0,1);GZ0,GZ1=1.85,BH-.38
    plate('glass',BW-.5,GZ1-GZ0,1.25,FY-e,0,(GZ0+GZ1)/2,mglass,root,thick=.03)
    F=FY-.046;CZ=BH-1.42;LX=-1.75
    # camera with sliding shutter
    plate('track',3.75,1.42,.71,F,LX+1.0,CZ,mat('track','#0D1420',.3,0,.4),root)
    mmetal=mat('lensmetal','#1D2433',.28,1);G('lens')
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mmetal,radius=.6,depth=.07,vertices=64,rotation=(PI/2,0,0),location=(LX,F-.035,CZ))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('lens','#0A1F5C',.02,.3,1),radius=.5,segments=48,ring_count=24,scale=(1,.13,1),location=(LX,F-.07,CZ))
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('trim','#C9D1DC',.2,1),major_radius=.52,minor_radius=.025,major_segments=64,minor_segments=10,rotation=(PI/2,0,0),location=(LX,F-.075,CZ))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('iris','#000000',.1,0,1),radius=.19,scale=(1,.3,1),location=(LX,F-.115,CZ))
    sx=LX+(1-shut)*2.0;msh=mat('shutter','#C3CAD4',.32,1,.2)
    plate('shutter',1.5,1.3,.65,F-.15,sx,CZ,msh,root,thick=.07)
    for dx in (-.22,0,.22):dbox(root,'grip',sx+dx,F-.235,CZ,.07,.03,.62,mat('grip','#7C8694',.4,1),.012,2)
    G('front')
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('ring','#0A1322',.3,0,0,emis='#B6F7E2',estr=1.4 if shut<.5 else 0),major_radius=.67,minor_radius=.022,major_segments=72,minor_segments=8,rotation=(PI/2,0,0),location=(LX,F-.01,CZ))
    prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('status','#0A1322',.3,emis='#2BE8B0' if shut<.5 else '#D63A24',estr=4),radius=.11,depth=.03,vertices=32,rotation=(PI/2,0,0),location=(2.0,F-.005,CZ))
    for z in (CZ+.25,CZ-.25):
        prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('ir','#2A0E12',.08,0,1),radius=.09,depth=.03,vertices=24,rotation=(PI/2,0,0),location=(2.5,F-.005,z))
    prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('pir','#8A93A6',.35,0,.3),radius=.19,scale=(1,.4,1),location=(3.0,F-.005,CZ))
    # light bar
    plate('bar',5.7,.12,.06,F,0,13.74,mat('lightbar','#0A1322',.3,emis='#9FF5DA',estr=2.2),root)
    # 5-inch screen
    ms=bpy.data.materials.new('screen_'+var);nt,bs=pbsdf(ms);tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img(f'{R}ui_{ui or V["ui"]}.png');tx.extension='EXTEND'
    bs.inputs['Base Color'].default_value=(0.002,0.003,0.006,1);bs.inputs['Roughness'].default_value=.05;bs.inputs['Coat Weight'].default_value=1;bs.inputs['Coat Roughness'].default_value=.02
    nt.links.new(tx.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=emis if emis is not None else float(A.get('emis','1.6'))
    plate('screen',6.21,11.04,.42,F,0,7.72,ms,root)
    # speaker grille in the chin
    mg=bpy.data.materials.new('grille_'+var);nt,bg=pbsdf(mg);dt=nt.nodes.new('ShaderNodeTexImage');dt.image=img(f'{R}dots2.png','Non-Color')
    mix=nt.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.inputs['A'].default_value=lin(V['body']);mix.inputs['B'].default_value=(0.004,0.005,0.008,1)
    nt.links.new(dt.outputs['Color'],mix.inputs['Factor']);nt.links.new(mix.outputs['Result'],bg.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump');bp.invert=True;bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.0004
    nt.links.new(dt.outputs['Color'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],bg.inputs['Normal']);bg.inputs['Roughness'].default_value=.42
    plate('grille',4.4,.7,.1,FY-e*.5,-.55,.98,mg,root)
    for k,x in enumerate((2.3,2.6,2.9,3.2)):
        prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('led','#0A1322',.3,emis=V['led'],estr=3 if k<3 else .4),radius=.07,depth=.02,vertices=20,rotation=(PI/2,0,0),location=(x,FY-.01,.98))
    G('side')
    def button(name,x,z,ly,lz,color,r=.3):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,z));ob=bpy.context.object;ob.scale=(.22,ly,lz);bpy.ops.object.transform_apply(scale=True)
        for c in ob.users_collection:c.objects.unlink(ob)
        link(ob,root,mat(name,color,r,0,.1));bvm=ob.modifiers.new('b','BEVEL');bvm.width=.1;bvm.segments=6
        for p in ob.data.polygons:p.use_smooth=True
        ob.modifiers.new('wn','WEIGHTED_NORMAL');return ob
    button('sos',XR+.03,11.3,.8,2.2,V['sos']);button('ptt',XR+.02,8.5,.62,1.5,V['led'],.4)
    button('vol1',XS-.02,11.9,.6,1.0,V['key']);button('vol2',XS-.02,10.6,.6,1.0,V['key']);button('pwr',XS-.02,8.7,.6,.8,V['key'])
    # moulded carry loop with the radio antenna inside
    cu=bpy.data.curves.new('hook','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');hw,z0,zt,rr=2.0,BH-.4,BH+1.5,.95
    P=[(-hw,0,z0),(-hw,0,zt-rr)]+[(-hw+rr-rr*math.cos(a),0,zt-rr+rr*math.sin(a)) for a in [PI/2*i/14 for i in range(1,15)]]+[(hw-rr+rr*math.sin(a),0,zt-rr+rr*math.cos(a)) for a in [PI/2*i/14 for i in range(0,15)]]+[(hw,0,z0)]
    sp.points.add(len(P)-1)
    for p,c in zip(sp.points,P):p.co=(*c,1)
    cu.bevel_depth=.27;cu.bevel_resolution=8;cu.use_fill_caps=True
    link(bpy.data.objects.new('hook',cu),root,mat('hook_'+var,V['hook'],.5,0,.15))
    for x in (-hw,hw):prim(bpy.ops.mesh.primitive_cylinder_add,root,mat('collar_'+var,V['key'],.4,0,.1),radius=.36,depth=.16,vertices=32,location=(x,0,BH+.06))
    G('back')
    BY=D/2
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('magnet','#2BE8B0',.45),major_radius=2.6,minor_radius=.09,major_segments=96,minor_segments=8,rotation=(PI/2,0,0),scale=(1,1,.18),location=(0,BY+.004,10.3))
    plate('magbar',.3,1.0,.15,BY+e*.4,0,6.95,mat('magnet2','#2BE8B0',.45),root,back=True)
    plate('recess',3.87,4.4,.73,BY+e,0,4.07,mat('recess','#070C16',.5),root,back=True)
    HZ=2.45;cu2=bpy.data.curves.new('foot','CURVE');cu2.dimensions='3D';s2=cu2.splines.new('POLY')
    Q=[(-1.2,0,0),(-1.2,0,2.3)]+[(-math.cos(a)*1.2,0,2.3+math.sin(a)*.6) for a in [PI*i/20 for i in range(1,20)]]+[(1.2,0,2.3),(1.2,0,0)]
    s2.points.add(len(Q)-1)
    for p,c in zip(s2.points,Q):p.co=(*c,1)
    cu2.bevel_depth=.1;cu2.bevel_resolution=6;cu2.use_fill_caps=True;mfoot=mat('hookpivot','#3A4458',.35,1)
    foot=link(bpy.data.objects.new('foot',cu2),root,mfoot);foot.location=(0,BY+.1,HZ);foot.rotation_euler=(-math.radians(stand),0,0)
    for x in (-1.2,1.2):prim(bpy.ops.mesh.primitive_cylinder_add,root,mfoot,radius=.14,depth=.42,vertices=24,rotation=(0,PI/2,0),location=(x,BY+.08,HZ))
    ml=bpy.data.materials.new('logo');nt,bl=pbsdf(ml);lt=nt.nodes.new('ShaderNodeTexImage');lt.image=img(f'{R}logo.png');lt.extension='CLIP'
    nt.links.new(lt.outputs['Color'],bl.inputs['Base Color']);nt.links.new(lt.outputs['Alpha'],bl.inputs['Alpha']);bl.inputs['Roughness'].default_value=.4
    lp=plate('logo',1.3,1.54,.05,BY+e,0,BH-1.95,ml,root,back=True)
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

TRANSP=True;ANCH=None
def unground():
    bpy.data.objects.remove(g,do_unlink=True)
def texmat(name,c1,c2,scale=(3,40,3),rough=.45,bump=.08,metal=0,noise=6,coat=0):
    m=bpy.data.materials.new(name);nt,b=pbsdf(m)
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale
    ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=noise;ns.inputs['Detail'].default_value=10;ns.inputs['Roughness'].default_value=.65
    cr=nt.nodes.new('ShaderNodeValToRGB');el=cr.color_ramp.elements;el[0].color=lin(c1);el[1].color=lin(c2);el[0].position=.3;el[1].position=.72
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']);nt.links.new(mp.outputs['Vector'],ns.inputs['Vector']);nt.links.new(ns.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.001;nt.links.new(ns.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;return m
def imgmat(name,path,emis=0,rough=.3,coat=0):
    m=bpy.data.materials.new(name);nt,b=pbsdf(m);tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img(path);tx.extension='EXTEND'
    if emis:
        b.inputs['Base Color'].default_value=(0.003,0.004,0.006,1);nt.links.new(tx.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emis
    else:nt.links.new(tx.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03;return m
def wplane(sx,sy,loc,rot,m):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot);ob=bpy.context.object;ob.scale=(sx,sy,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.data.materials.append(m);return ob
def wbox(sx,sy,sz,loc,m,bev=0,rot=(0,0,0),seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);ob=bpy.context.object;ob.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.data.materials.append(m)
    if bev:
        b=ob.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg
        for p in ob.data.polygons:p.use_smooth=True
        ob.modifiers.new('wn','WEIGHTED_NORMAL')
    return ob
def wcyl(r,d,loc,m,rot=(0,0,0),v=64,r2=None):
    if r2 is None:bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=v,location=loc,rotation=rot)
    else:bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=d,vertices=v,location=loc,rotation=rot)
    ob=bpy.context.object;ob.data.materials.append(m)
    for p in ob.data.polygons:p.use_smooth=True
    es=ob.modifiers.new('es','EDGE_SPLIT');es.split_angle=math.radians(40);return ob
def wcurve(pts,r,m,bez=True):
    cu=bpy.data.curves.new('cable','CURVE');cu.dimensions='3D';cu.resolution_u=24
    if bez:
        sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
        for bp,p in zip(sp.bezier_points,pts):bp.co=p;bp.handle_left_type=bp.handle_right_type='AUTO'
    else:
        sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        for bp,p in zip(sp.points,pts):bp.co=(*p,1)
    cu.bevel_depth=r;cu.bevel_resolution=6;cu.use_fill_caps=True;ob=bpy.data.objects.new('cable',cu);coll.objects.link(ob);ob.data.materials.append(m);return ob
def wpt(root,p):
    bpy.context.view_layer.update();return root.matrix_world@Vector(p)
def wdir(root,d):
    bpy.context.view_layer.update();return (root.matrix_world.to_3x3()@Vector(d)).normalized()
def ringmesh(name,w,h,r,t,y0,y1,m,parent,cz=8):
    outer=rrect(w,h,r,18);inner=rrect(w-2*t,h-2*t,max(.05,r-t),18);bm=bmesh.new();n=len(outer)
    of=[bm.verts.new((x,y0,z+cz)) for x,z in outer];ob_=[bm.verts.new((x,y1,z+cz)) for x,z in outer];jf=[bm.verts.new((x,y0,z+cz)) for x,z in inner];jb=[bm.verts.new((x,y1,z+cz)) for x,z in inner]
    for i in range(n):
        j=(i+1)%n;bm.faces.new([of[i],of[j],jf[j],jf[i]]);bm.faces.new([ob_[j],ob_[i],jb[i],jb[j]]);bm.faces.new([of[j],of[i],ob_[i],ob_[j]]);bm.faces.new([jf[i],jf[j],jb[j],jb[i]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    ob=link(bpy.data.objects.new(name,me),parent,m);es=ob.modifiers.new('es','EDGE_SPLIT');es.split_angle=math.radians(35);return ob
def phone(loc,rotz,on=True):
    root=bpy.data.objects.new('phone',None);coll.objects.link(root);root.scale=(.01,.01,.01)
    me=bpy.data.meshes.new('pb');bm=bmesh.new();pts=rrect(7.15,14.8,1.0,14);d=.82
    f=[bm.verts.new((x,-d/2,z+7.4)) for x,z in pts];b=[bm.verts.new((x,d/2,z+7.4)) for x,z in pts];bm.faces.new(f);bm.faces.new(list(reversed(b)));n=len(pts)
    for i in range(n):
        j=(i+1)%n;bm.faces.new([f[j],f[i],b[i],b[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    body=link(bpy.data.objects.new('pb',me),root,mat('phonebody','#2B2F36',.3,.9));bv=body.modifiers.new('bev','BEVEL');bv.width=.3;bv.segments=8;bv.limit_method='ANGLE';bv.angle_limit=math.radians(40);body.modifiers.new('wn','WEIGHTED_NORMAL')
    plate('pscreen',6.75,14.4,.8,-d/2-.012,0,7.4,imgmat('phoneui',R+'phone_ui.png',1.3,.05,1) if on else mat('phoneoff','#05070B',.06,0,1),root,thick=.02)
    root.location=(loc[0],loc[1],loc[2]+d/2*.01);root.rotation_euler=(-PI/2,0,math.radians(rotz));return root
def plugend(p,dirv,m,size=(.011,.0062,.02)):
    # small connector housing centred a bit out from the port, long axis along dirv
    q=Vector((0,0,1)).rotation_difference(Vector(dirv));c=Vector(p)+Vector(dirv)*(size[2]/2+.001)
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);ob=bpy.context.object;ob.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.rotation_mode='QUATERNION';ob.rotation_quaternion=q
    ob.data.materials.append(m);b=ob.modifiers.new('b','BEVEL');b.width=.0018;b.segments=4
    for pl in ob.data.polygons:pl.use_smooth=True
    ob.modifiers.new('wn','WEIGHTED_NORMAL');return Vector(p)+Vector(dirv)*(size[2]+.001)
def exploded(var):
    V=VARS[var];root=device(var,seam=False);mb=bpy.data.materials['body_'+var];GAP=6.5
    off=dict(front=-2*GAP,lens=-GAP+.25,side=-GAP,back=2*GAP)
    for ob in list(root.children):
        gname=ob.get('grp')
        if gname=='body':bpy.data.objects.remove(ob,do_unlink=True);continue
        ob.location.y+=off.get(gname,0)
    G('x1');f1=plate('fascia',BW,BH,CR,FY+.22-2*GAP,0,BH/2,mb,root,thick=.22)
    # frame
    G('x2');mfr=mat('frame_'+var,V['body'],.38,.2,.2);ringmesh('frame',BW,BH,CR,.34,-.6-GAP,.6-GAP,mfr,root,BH/2)
    dk=mat('xdark','#10151F',.45);sil=mat('xsilver','#B9BEC6',.32,1);gold=mat('xgold','#C9A24A',.3,1)
    for z in (3.45,12.5):dbox(root,'rib',0,-GAP,z,6.8,1.1,.14,mfr)
    dbox(root,'cammod',-1.75,-GAP,14.98,1.3,.7,1.3,mat('barrelx','#161C28',.35,0,.3),.08,4);dbox(root,'rail',-.75,-GAP-.3,14.98,3.6,.1,1.2,sil,.04,3)
    for x in (-1.75,.65):
        prim(bpy.ops.mesh.primitive_cylinder_add,root,dk,radius=.66,depth=.75,vertices=64,rotation=(PI/2,0,0),location=(x,-GAP,1.0))
        prim(bpy.ops.mesh.primitive_torus_add,root,sil,major_radius=.62,minor_radius=.05,major_segments=64,minor_segments=10,rotation=(PI/2,0,0),location=(x,-GAP-.38,1.0))
        prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('cone','#2A3140',.5),radius=.54,segments=48,ring_count=20,scale=(1,.22,1),location=(x,-GAP-.34,1.0))
        prim(bpy.ops.mesh.primitive_uv_sphere_add,root,mat('dust','#0B0E14',.3,0,.5),radius=.22,segments=32,ring_count=16,scale=(1,.5,1),location=(x,-GAP-.5,1.0))
    # main board
    G('x3');pcb=mat('pcb','#0B3A46',.45,0,.4);plate('pcb',6.7,15.0,.7,.06,0,BH/2,pcb,root,thick=.12)
    can=lambda cx,cz,sx,sz,h=.2,m=sil:dbox(root,'can',cx,-.06-h/2,cz,sx,h,sz,m,.03,3)
    can(-1.35,11.0,2.0,2.0);can(1.45,11.2,2.2,1.5);can(1.9,9.2,1.05,1.05,.16);can(.35,9.15,1.2,.95,.16);can(-1.4,8.75,1.3,1.05,.1,dk);can(2.2,7.6,.55,.65,.08,dk);can(-2.2,6.2,.9,1.6,.1,dk)
    can(0,6.35,1.0,.36,.12,mat('conn','#E8E4D8',.5));can(-.2,13.0,1.3,.3,.12,mat('conn2','#E8E4D8',.5));can(1.4,5.2,1.7,1.2,.14);can(-1.3,4.0,1.1,1.1,.1,dk)
    import random;rnd=random.Random(7);big=[(-1.35,11.0,2.0,2.0),(1.45,11.2,2.2,1.5),(1.9,9.2,1.05,1.05),(.35,9.15,1.2,.95),(-1.4,8.75,1.3,1.05),(2.2,7.6,.55,.65),(-2.2,6.2,.9,1.6),(0,6.35,1.0,.36),(-.2,13.0,1.3,.3),(1.4,5.2,1.7,1.2),(-1.3,4.0,1.1,1.1)]
    smd=[mat('smd1','#1A1410',.5),mat('smd2','#8A6A3A',.45),mat('smd3','#C9C3B6',.4)];k=0
    while k<70:
        cx=rnd.uniform(-2.2,2.9);cz=rnd.uniform(1.4,14.2);sx=rnd.choice([.12,.16,.22,.3]);sz=rnd.choice([.08,.12,.2])
        if any(abs(cx-bx)<bw/2+sx and abs(cz-bz)<bh/2+sz for bx,bz,bw,bh in big):continue
        dbox(root,'smd',cx,-.06-.03,cz,sx,.06,sz,rnd.choice(smd));k+=1
    for cz,sz,sy in [(5.25,1.45,.5),(3.75,.88,.3),(2.65,.88,.3)]:dbox(root,'portx',-3.25,-.06-sy/2,cz,1.0,sy,sz,sil,.03,3)
    for x in (-3.0,3.0):
        for z in (14.3,.8):prim(bpy.ops.mesh.primitive_cylinder_add,root,gold,radius=.16,depth=.05,vertices=24,rotation=(PI/2,0,0),location=(x*.9,-.07,z))
    # battery
    G('x4');foil=mat('foil','#9EA5AF',.36,.9);dbox(root,'batt',0,GAP,7.9,5.8,.8,8.6,foil,.14,6)
    plate('battlabel',5.0,5.5,.15,GAP-.4-.006,0,7.6,imgmat('battl',R+'batt_label.png',0,.5),root)
    dbox(root,'tab',0,GAP-.2,12.55,1.6,.05,.9,mat('kapton','#B8741E',.4,.2,.3));dbox(root,'tabc',0,GAP-.26,12.85,1.0,.1,.3,mat('conn3','#E8E4D8',.5))
    # back plate (seen from inside)
    G('x5');plate('backplate',BW,BH,CR,D/2+2*GAP,0,BH/2,mb,root,thick=.22)
    yb=D/2-.22+2*GAP
    for i in range(18):
        a=2*PI*i/18;mg=dbox(root,'mag',2.6*math.cos(a),yb-.06,10.3+2.6*math.sin(a),.5,.12,.3,sil,.02,2);mg.rotation_euler=(0,-a+PI/2,0)
    prim(bpy.ops.mesh.primitive_torus_add,root,mat('coil','#B87333',.35,1),major_radius=1.95,minor_radius=.16,major_segments=96,minor_segments=10,rotation=(PI/2,0,0),scale=(1,1,.3),location=(0,yb-.05,10.3))
    plate('recessin',3.87,4.4,.73,yb-.002,0,4.07,mat('recin','#0C111B',.5),root,thick=.14)
    prim(bpy.ops.mesh.primitive_cylinder_add,root,gold,radius=.36,depth=.4,vertices=32,rotation=(PI/2,0,0),location=(0,yb-.2,.93))
    for x,z in [(-3.0,14.6),(3.0,14.6),(-3.0,1.4),(3.0,1.4),(-3.25,8),(3.25,8)]:prim(bpy.ops.mesh.primitive_cylinder_add,root,dk,radius=.16,depth=.3,vertices=20,rotation=(PI/2,0,0),location=(x,yb-.15,z))
    return root,[(-2.6,-2*GAP+FY,16.4),(-2.6,-GAP-.6,16.4),(-2.4,-.06,15.55),(-2.2,GAP-.4,12.2),(-2.6,yb,16.4)]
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
    ROOT=device(VAR,ports=True);studio();CAM=camera((0,0,.092),.66,26,7,90)
    if SHOT=='spin':W,H=440,572
elif SHOT=='back':
    device(VAR,rotz=180,ports=True);studio();camera((0,0,.092),.66,-24,7,90)
elif SHOT=='group':
    W,H=1900,1150
    for v,x,y,r in [('night',-.132,.02,17),('paper',-.045,0,6),('signal',.045,0,-6),('rescue',.132,.02,-17)]:device(v,(x,y,0),r)
    studio((0,0,.085));area('fill2',(-.45,-.45,.15),(0,0,.085),.5,.9*K,shadow=False);camera((0,0,.086),.9,0,8,80)
elif SHOT=='talk':
    W,H=900,1200
    ROOT=device(VAR,ports=True);studio();area('side',(.5,-.25,.12),(.03,0,.085),.3,2.4*K,shadow=False);CAM=camera((.012,0,.086),float(A.get('dist','.5')),float(A.get('az','56')),float(A.get('el','5')),90)
elif SHOT=='privacy':
    W,H=1500,1000
    device(VAR,shut=1);studio((0,0,.14));camera((-.006,-.0105,.143),.22,float(A.get('az','18')),10,100,float(A.get('f','8')))
elif SHOT=='macro':
    W,H=1500,1000
    device(VAR);studio((0,0,.14));camera((-.006,-.0105,.143),.22,float(A.get('az','18')),10,100,float(A.get('f','8')))
elif SHOT=='foot':
    phi=15;ROOT=device(VAR,ports=True,stand=solve_stand(phi));place(ROOT,0,0,180+float(A.get('rz','32')),phi);studio();area('backfill',(.3,-.5,.1),(0,0,.06),.4,1.5*K,shadow=False);CAM=camera((0,0,.082),.62,float(A.get('az','-20')),float(A.get('el','9')),90)
elif SHOT=='exploded':
    W,H=1900,1150
    ROOT,ANCH=exploded(VAR);studio((0,0,.085));area('fill2',(.5,-.5,.25),(0,0,.085),.6,1.6*K,shadow=False);area('front',(-.1,-.7,.12),(0,0,.085),.5,1.2*K,shadow=False)
    CAM=camera((0,0,.088),1.25,float(A.get('az','60')),float(A.get('el','13')),85)
elif SHOT=='ports':
    W,H=1500,1000
    ROOT=device(VAR,ports=True,door=float(A.get('door','93')));studio((-.037,0,.04));area('side',(-.5,-.2,.12),(-.037,0,.04),.35,2.2*K,shadow=False)
    CAM=camera((-.030,0,.047),.31,float(A.get('az','-70')),float(A.get('el','8')),100,float(A.get('f','11')))
    ANCH=[(-3.8,0,5.25),(-3.8,0,3.75),(-3.8,0,2.65),(-3.8,0,1.98)]
elif SHOT in ('lineup','dock','tags','duo'):
    W,H=(2200,1000) if SHOT=='lineup' else (1800,1125);TRANSP=False;unground();phi=15;dark=SHOT!='tags'
    fc,bc=('#0A111C','#0C1727') if dark else ('#CDD2DA','#D3D8DF')
    wplane(6,6,(0,0,0),(0,0,0),mat('sfloor',fc,.2 if dark else .32,0,.7 if dark else .3))
    wplane(8,4,(0,1.4,1.5),(PI/2,0,0),mat('sback',bc,.95))
    bgn.inputs[0].default_value=(.02,.03,.05,1) if dark else (.9,.92,.95,1);bgn.inputs[1].default_value=.5 if dark else .45
    def acc(name,loc,rot):
        r=bpy.data.objects.new(name,None);coll.objects.link(r);r.scale=(.01,.01,.01);r.location=loc;r.rotation_euler=rot;return r
    def tagobj(col,x,y,rz,btn='#D63A24'):
        r=acc('tag',(x,y,.0092),(-PI/2,0,math.radians(rz)));m=mat('tag'+col,col,.4,0,.2)
        plate('tagb',3.8,3.8,1.05,0,0,0,m,r,thick=.9).modifiers.new('b','BEVEL').width=.12
        prim(bpy.ops.mesh.primitive_cylinder_add,r,mat('tagbtn'+btn,btn,.35,0,.2),radius=1.0,depth=.14,vertices=64,rotation=(PI/2,0,0),location=(0,-.95,0))
        prim(bpy.ops.mesh.primitive_torus_add,r,mat('tagring','#0A1322',.4),major_radius=1.12,minor_radius=.035,major_segments=64,minor_segments=8,rotation=(PI/2,0,0),location=(0,-.905,0))
        prim(bpy.ops.mesh.primitive_cylinder_add,r,mat('tagled','#0A1322',.3,emis='#2BE8B0',estr=3),radius=.07,depth=.02,vertices=16,rotation=(PI/2,0,0),location=(1.35,-.905,1.35));return r
    if dark:
        area('key',(-.9,-.05,.5),(0,0,.08),.7,14*K);area('fill',(.6,-.5,.25),(0,0,.08),.6,1.6*K,shadow=False)
        area('rim',(.42,.38,.32),(0,0,.1),.1,9*K,.8,(.72,.9,1),shadow=False);area('rimL',(-.45,.35,.3),(0,0,.1),.08,5*K,.7,shadow=False)
        area('wash',(.5,.5,.03),(.15,1.4,.5),1.0,7*K,color=(.16,.9,.72),shadow=False);area('top',(.1,.5,.7),(0,0,.08),.5,3*K)
    else:
        area('key',(-.8,-.3,.8),(0,0,.08),.9,7*K);area('fill',(.65,-.5,.35),(0,0,.08),.8,2*K,shadow=False);area('top',(0,.1,.8),(0,0,.08),.7,2*K)
        area('rim',(.4,.45,.3),(0,0,.1),.12,3*K,.8,shadow=False);area('wallwash',(0,.2,1.2),(0,1.4,.6),1.4,8*K,shadow=False)
    if SHOT=='lineup':
        for i,v in enumerate(['night','paper','signal','rescue']):
            r=device(v,ports=True,stand=solve_stand(phi));place(r,-.168+.112*i,.012*abs(i-1.5),(1.5-i)*-9,phi)
        area('rimR2',(.6,.2,.25),(.1,0,.1),.1,6*K,.8,(.72,.9,1),shadow=False)
        CAM=camera((0,0,.08),float(A.get('dist','1.2')),float(A.get('az','0')),float(A.get('el','6')),85,float(A.get('f','11')))
    elif SHOT=='dock':
        r=device('paper',loc=(0,0,.03),rotz=float(A.get('rz','-20')),ports=True,ui='guard');md=mat('dock','#151D2E',.42,0,.2)
        prim(bpy.ops.mesh.primitive_cylinder_add,r,md,radius=4.7,depth=1.2,vertices=96,location=(0,.9,-2.4)).modifiers.new('b','BEVEL').width=.3
        dbox(r,'arm',0,2.55,5.1,3.0,.7,13.8,md,.3,6)
        prim(bpy.ops.mesh.primitive_cylinder_add,r,md,radius=2.95,depth=1.1,vertices=96,rotation=(PI/2,0,0),location=(0,1.65,10.3))
        prim(bpy.ops.mesh.primitive_torus_add,r,mat('dockring','#0A1322',.3,emis='#2BE8B0',estr=2.5),major_radius=4.45,minor_radius=.05,major_segments=128,minor_segments=8,location=(0,.9,-1.78))
        CAM=camera((0,0,.088),float(A.get('dist','.8')),float(A.get('az','16')),float(A.get('el','8')),85,float(A.get('f','8')))
    elif SHOT=='tags':
        r=device('night',ports=True,stand=solve_stand(phi));place(r,-.075,.03,-14,phi)
        tagobj('#EEF1F5',.03,-.045,18);tagobj('#16243B',.095,.0,-12,'#2BE8B0');tagobj('#2BE8B0',.135,-.06,8,'#0E1B2E')
        st=acc('strip',(.028,-.092,.0045),(0,0,math.radians(18)));dbox(st,'strip',0,0,0,3.8,1.0,.9,mat('tag#EEF1F5','#EEF1F5',.4,0,.2),.2,5)
        CAM=camera((.02,0,.07),float(A.get('dist','.82')),float(A.get('az','8')),float(A.get('el','16')),85,float(A.get('f','11')))
    else:
        r=device('rescue',ports=True,stand=solve_stand(phi),ui='talk');place(r,-.062,0,-20,phi)
        r2=device('signal',ports=True,stand=solve_stand(phi),ui='talk2');place(r2,.066,.03,16,phi)
        area('warm',(-.6,.4,.25),(-.06,0,.1),.2,7*K,.8,(1,.72,.45),shadow=False)
        CAM=camera((.0,0,.08),float(A.get('dist','.85')),float(A.get('az','6')),float(A.get('el','7')),85,float(A.get('f','8')))
elif SHOT.startswith('studio'):
    W,H=1800,1125;TRANSP=False;unground();phi=15;dark=SHOT!='studio_b'
    fc,bc=('#0A111C','#0C1727') if dark else ('#CDD2DA','#D3D8DF')
    wplane(6,6,(0,0,0),(0,0,0),mat('sfloor',fc,.2 if dark else .32,0,.7 if dark else .3))
    wplane(8,4,(0,1.4,1.5),(PI/2,0,0),mat('sback',bc,.95))
    bgn.inputs[0].default_value=(.02,.03,.05,1) if dark else (.9,.92,.95,1);bgn.inputs[1].default_value=float(A.get('world','.5' if dark else '.45'))
    if SHOT=='studio_a':
        r=device(VAR,ports=True,stand=solve_stand(phi));place(r,.0,0,float(A.get('rz','-22')),phi)
        area('key',(-.9,-.05,.5),(0,0,.08),.7,14*K);area('fill',(.6,-.5,.25),(0,0,.08),.6,1.6*K,shadow=False)
        area('rim',(.42,.38,.32),(0,0,.1),.1,9*K,.8,(.72,.9,1),shadow=False);area('rimL',(-.45,.35,.3),(0,0,.1),.08,5*K,.7,shadow=False)
        area('wash',(.5,.5,.03),(.15,1.4,.5),1.0,float(A.get('wash','7'))*K,color=(.16,.9,.72),shadow=False);area('top',(.1,.5,.7),(0,0,.08),.5,3*K)
        CAM=camera((.0,0,.076),float(A.get('dist','.8')),float(A.get('az','14')),float(A.get('el','7')),85,float(A.get('f','8')))
    elif SHOT=='studio_b':
        r=device('paper',ports=True,stand=solve_stand(phi));place(r,-.052,-.02,-16,phi)
        r2=device('rescue',ports=True,stand=solve_stand(phi));place(r2,.062,.05,180+30,phi)
        area('key',(-.8,-.3,.8),(0,0,.08),.9,7*K);area('fill',(.65,-.5,.35),(0,0,.08),.8,2*K,shadow=False);area('top',(0,.1,.8),(0,0,.08),.7,2*K)
        area('rim',(.4,.45,.3),(0,0,.1),.12,3*K,.8,shadow=False);area('wallwash',(0,.2,1.2),(0,1.4,.6),1.4,8*K,shadow=False)
        CAM=camera((.004,0,.074),float(A.get('dist','.88')),float(A.get('az','6')),float(A.get('el','8')),85,float(A.get('f','11')))
    else:
        r=device(VAR,ports=True,stand=solve_stand(phi));place(r,0,0,float(A.get('rz','-30')),phi)
        area('key',(-.5,-.4,.35),(0,0,.04),.5,7*K);area('rim',(.4,.3,.2),(0,0,.05),.08,8*K,.6,(.72,.9,1),shadow=False);area('fill',(.5,-.5,.15),(0,0,.04),.5,1.6*K,shadow=False)
        area('wash',(.5,.5,.03),(.15,1.4,.4),1.0,6*K,color=(.16,.9,.72),shadow=False)
        CAM=camera((.0,-.004,.04),float(A.get('dist','.3')),float(A.get('az','22')),float(A.get('el','6')),100,float(A.get('f','11')))
elif SHOT.startswith('ortho'):
    W,H=1000,1800;ROOT=device(VAR,ports=True,rotz={'ortho_front':0,'ortho_back':180,'ortho_left':-90,'ortho_right':90}[SHOT]);studio()
    CAM=camera((0,0,.092),1.0,0,0,90);CAM.data.type='ORTHO';CAM.data.ortho_scale=.2
elif SHOT=='stand':
    W,H=1200,900;TRANSP=False;unground()
    wplane(3,3,(0,0,0),(0,0,0),texmat('desk','#B98C60','#93693F',(3,45,3),.36,.05,coat=.15))
    wplane(5,2.4,(0,1.0,1.0),(PI/2,0,0),mat('wall','#C9C2B5',.9))
    phi=15;r=device('signal',ports=True,stand=solve_stand(phi));place(r,0,0,-16,phi)
    wbox(.24,.17,.028,(-.27,.33,.014),mat('bk1','#27405E',.6),.003,(0,0,.35));wbox(.22,.155,.022,(-.265,.33,.039),mat('bk2','#E4DCCD',.6),.003,(0,0,.2))
    wcyl(.042,.09,(.2,.3,.045),mat('mug','#EDEAE3',.25,0,.4));wcyl(.036,.002,(.2,.3,.0905),mat('coffee','#2A1A10',.2))
    area('key',(-.55,-.45,.6),(0,0,.08),.55,9*K);area('fill',(.6,-.5,.3),(0,0,.08),.6,2.2*K,shadow=False);area('rim',(.35,.4,.35),(0,0,.1),.2,5*K,.5,(1,.9,.8),shadow=False);area('wallwash',(-.8,.5,1.3),(0,1.0,.5),1.0,16*K,color=(1,.93,.85),shadow=False)
    CAM=camera((0,0,.082),.6,float(A.get('az','30')),9,75,float(A.get('f','4')))
elif SHOT=='hang':
    W,H=1200,900;TRANSP=False;unground()
    dw=texmat('doorwood','#8A5F40','#64412A',(70,4,4),.42,.04,coat=.25,noise=9);wplane(3,3,(0,.0128,.2),(PI/2,0,0),dw)
    gv=mat('groove','#2E1D12',.6)
    for sx,sz,cx,cz in [(.6,.004,.0,.232),(.004,.6,.118,-.07),(.004,.6,-.19,-.07)]:wbox(sx,.002,sz,(cx,.0128,cz),gv)
    brass=mat('brass','#B8954E',.22,1)
    wcyl(.017,.005,(0,.0105,.1722),brass,(PI/2,0,0));wcurve([(0,.012,.1722),(0,-.004,.1722),(0,-.017,.1722),(0,-.0245,.178),(0,-.0255,.19)],.003,brass)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0048,location=(0,-.0255,.1915));bpy.context.object.data.materials.append(brass);[setattr(p,'use_smooth',True) for p in bpy.context.object.data.polygons]
    r=device('night',ports=True)
    area('key',(-.6,-.5,.55),(0,0,.1),.5,12*K);area('fill',(.5,-.6,.2),(0,0,.1),.7,3*K,shadow=False);area('top',(0,-.2,.7),(0,0,.1),.4,3*K,shadow=False)
    CAM=camera((0,0,.098),.64,float(A.get('az','-27')),4,75,float(A.get('f','5.6')))
elif SHOT=='stick':
    W,H=1200,900;TRANSP=False;unground()
    steel=texmat('steel','#B4BAC2','#9DA4AD',(1.5,260,1.5),.42,.02,metal=1,noise=4)
    wplane(3,3,(0,.0108,.2),(PI/2,0,0),steel);wbox(3,.006,.004,(0,.0108,-.014),mat('gap','#0D0F13',.6))
    chrome=mat('chrome','#D9DDE2',.2,1);wcyl(.011,.9,(-.185,-.035,.3),chrome)
    wcyl(.008,.05,(-.185,-.012,-.1),chrome,(PI/2,0,0))
    r=device('rescue',ports=True)
    area('key',(-.7,-.6,.45),(0,0,.09),.8,5*K);area('fill',(.7,-.7,.1),(0,0,.09),1.0,3*K,shadow=False);area('front',(.1,-.9,.25),(0,0,.09),.5,2.5*K,shadow=False)
    CAM=camera((0,0,.09),.62,float(A.get('az','28')),5,75,float(A.get('f','5.6')))
elif SHOT=='plug':
    W,H=1200,900;TRANSP=False;unground()
    wplane(3,3,(0,0,0),(0,0,0),texmat('table','#D9C6A9','#C4A985',(3,45,3),.4,.04))
    r=device('paper',ports=True,door=150,ui='guard');place(r,.045,-.035,-10,90)
    ph=phone((-.095,-.075,0),96)
    p1=wpt(r,(-3.8,0,2.65));d1=wdir(r,(-1,0,0));p2=wpt(ph,(0,0,0));d2=wdir(ph,(0,0,-1))
    white=mat('cablew','#ECEAE4',.45);alu=mat('plugalu','#C9CDD3',.3,1)
    a=plugend(p1,d1,alu);b=plugend(p2,d2,alu)
    mid=(a+b)/2;wcurve([tuple(a-d1*.004),tuple(a+d1*.014+Vector((0,0,-.004))),(mid.x,mid.y-.022,.0028),tuple(b+d2*.014+Vector((0,0,-.001))),tuple(b-d2*.004)],.0019,white)
    area('key',(-.5,-.5,.7),(-.05,0,0),.6,10*K);area('fill',(.6,-.3,.5),(-.05,0,0),.8,3*K,shadow=False);area('back',(.1,.6,.4),(-.05,0,0),.4,4*K,.8,shadow=False)
    CAM=camera((-.05,.0,.0),.72,float(A.get('az','14')),float(A.get('el','50')),60,float(A.get('f','8')))
elif SHOT=='tv':
    W,H=1600,900;TRANSP=False;unground()
    wbox(2.4,.62,.5,(0,-.03,-.25),texmat('console','#6B4A32','#4A311F',(3,45,3),.4,.05,coat=.2),.004)
    wplane(6,3,(0,.30,.6),(PI/2,0,0),mat('wall2','#39404E',.88))
    wbox(.98,.03,.565,(-.14,.262,.44),mat('tvb','#060709',.28,0,.5),.004);wplane(.96,.5535,(-.14,.2455,.44),(PI/2,0,0),imgmat('tvui',R+'tv_ui.png',float(A.get('tve','2.4')),.22,.35))
    phi=15;r=device('night',ports=True,stand=solve_stand(phi),door=118);place(r,.33,-.25,-24,phi)
    p1=wpt(r,(-3.8,0,5.25));d1=wdir(r,(-1,0,0));blk=mat('cableb','#0B0C0F',.5);a=plugend(p1,d1,blk,(.02,.009,.03))
    wcurve([tuple(a-d1*.004),tuple(a+d1*.03+Vector((0,0,-.02))),(.16,-.1,.0045),(.06,.1,.0045),(.0,.22,.0045),(-.02,.262,.05),(-.02,.268,.2)],.0032,blk)
    wcyl(.05,.16,(-.66,.12,.08),mat('vase','#D9D2C5',.5),r2=.03);wbox(.23,.16,.03,(-.4,.0,.015),mat('bk3','#B7533A',.6),.003,(0,0,.2));wbox(.21,.15,.025,(-.4,.0,.0425),mat('bk4','#E4DCCD',.6),.003,(0,0,.05))
    area('key',(.5,-.7,.6),(.3,-.08,.08),.5,6*K);area('fill',(-.6,-.8,.4),(0,0,.2),1.0,2.0*K,shadow=False);area('warm',(1.1,.0,.5),(.2,.2,.2),.3,10*K,color=(1,.72,.45),shadow=False)
    CAM=camera((float(A.get('tx','-.02')),.1,float(A.get('tz','.27'))),float(A.get('dist','1.36')),float(A.get('az','14')),5,float(A.get('lens','30')),float(A.get('f','8')))
    CAM.data.dof.focus_distance=(CAM.location-wpt(r,(0,0,8))).length
elif SHOT=='night':
    W,H=1600,1000;TRANSP=False;unground()
    wplane(1.4,.9,(0,.05,0),(0,0,0),texmat('walnut','#5B3B28','#3B2416',(3,45,3),.42,.05,coat=.08))
    wplane(6,3,(0,.5,.7),(PI/2,0,0),mat('wallN','#5A5148',.9))
    fab=mat('linen','#E8E4DC',.85,0,0,sheen=.4);wbox(1.8,2.2,.5,(1.27,.3,-.17),fab,.06,seg=8);wbox(.6,.4,.15,(.72,.3,.15),fab,.07,(0,.12,.1),8)
    brass=mat('brass','#B08D4A',.3,1);wcyl(.055,.012,(-.21,.3,.006),brass);wcyl(.007,.24,(-.21,.3,.13),brass)
    sh=mat('shade','#F4E3C8',.8,emis='#FFC583',estr=float(A.get('lamp','2.2')));wcyl(.11,.15,(-.21,.3,.31),sh,r2=.085)
    L=bpy.data.lights.new('bulb','POINT');L.energy=float(A.get('bulb','3.5'));L.color=(1,.74,.48);L.shadow_soft_size=.04;lo=bpy.data.objects.new('bulb',L);coll.objects.link(lo);lo.location=(-.21,.3,.22)
    wbox(.0856,.054,.0009,(.115,-.085,.00045),mat('cardb','#F3F1EC',.35),0,(0,0,.45));wplane(.0856,.054,(.115,-.085,.001),(0,0,.45),imgmat('card',R+'keycard.png',0,.35))
    phi=13;r=device('night',ports=True,stand=solve_stand(phi),emis=float(A.get('emis','1.3')));place(r,0,0,-18,phi)
    area('moon',(.6,-.8,.7),(0,0,.08),.8,float(A.get('moon','1.6'))*K,color=(.6,.75,1),shadow=False);area('kick',(-.5,-.5,.3),(0,0,.08),.3,.9*K,color=(.7,.85,1),shadow=False)
    CAM=camera((.04,0,.115),.7,float(A.get('az','22')),7,50,float(A.get('f','2.8')))
    CAM.data.dof.focus_distance=(CAM.location-wpt(r,(0,-1,8))).length
elif SHOT=='nursery':
    W,H=1600,1000;TRANSP=False;unground()
    wbox(1.8,.56,.04,(0,.06,-.02),mat('dresser','#F3F0EA',.38,0,.3),.004)
    wplane(8,4,(0,1.9,.6),(PI/2,0,0),mat('wallB','#E9D8CB',.92))
    cw=mat('cribw','#F7F4EE',.42,0,.25);TZ=.2;CX=.56
    for yy in (.72,1.38):
        wbox(1.3,.04,.05,(CX,yy,TZ),cw,.008)
        for i in range(15):wcyl(.011,.6,(CX-.595+i*.085,yy,TZ-.3),cw,v=16)
    for xx in (CX-.65,CX+.65):wbox(.055,.055,.9,(xx,.72,TZ-.4),cw,.008);wbox(.055,.055,.9,(xx,1.38,TZ-.4),cw,.008)
    strg=mat('string','#E9E3D8',.8)
    for x,z,col,rr in [(.3,.47,'#BFE9DA',.036),(.45,.39,'#F6D9A8',.03),(.6,.45,'#C9D6F2',.036),(.75,.37,'#F3C6C0',.03)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr,location=(x,1.05,z),segments=32,ring_count=16);o=bpy.context.object;o.data.materials.append(mat('mob'+col,col,.7,sheen=.4));[setattr(p,'use_smooth',True) for p in o.data.polygons]
        wcyl(.0012,.9-z,(x,1.05,z+(.9-z)/2),strg,v=8)
    glow=mat('moonlamp','#FFF3DC',.6,emis='#FFD9A0',estr=float(A.get('lamp','2.6')))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(-.3,.2,.062),segments=48,ring_count=24);o=bpy.context.object;o.data.materials.append(glow);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    wcyl(.03,.012,(-.3,.2,.006),mat('lampbase','#C9A77A',.5))
    L=bpy.data.lights.new('moonl','POINT');L.energy=float(A.get('bulb','1.2'));L.color=(1,.8,.58);L.shadow_soft_size=.06;lo=bpy.data.objects.new('moonl',L);coll.objects.link(lo);lo.location=(-.3,.12,.13)
    phi=13;r=device('paper',ports=True,stand=solve_stand(phi),ui='baby',emis=float(A.get('emis','1.4')));place(r,0,-.04,-16,phi)
    area('moon',(.5,-.9,.7),(0,0,.1),.9,float(A.get('moon','5'))*K,color=(.86,.9,1),shadow=False);area('cribwash',(1.2,.1,1.3),(.6,1.1,.2),1.2,float(A.get('wash','7'))*K,color=(.9,.92,1),shadow=False)
    CAM=camera((.1,0,.12),.76,float(A.get('az','17')),6,46,float(A.get('f','2.8')));CAM.data.dof.focus_distance=(CAM.location-wpt(r,(0,-1,8))).length
elif SHOT=='pet':
    W,H=1600,1000;TRANSP=False;unground()
    wplane(8,8,(0,1.5,0),(0,0,0),texmat('floor','#CDAE86','#B49066',(3,30,3),.4,.04,coat=.12))
    wbox(1.7,1.2,.012,(.42,.9,.006),mat('rug','#E9E3D9',.95,sheen=.5),.005)
    wplane(10,4,(0,2.7,1.4),(PI/2,0,0),mat('wallP','#E4DFD6',.92))
    sofa=mat('sofa','#7F8E9C',.9,sheen=.5);wbox(2.0,.85,.42,(.55,2.15,.21),sofa,.09,seg=8);wbox(2.0,.28,.5,(.55,2.5,.6),sofa,.09,seg=8)
    bedm=mat('petbed','#B7A28A',.95,sheen=.6);bpy.ops.mesh.primitive_torus_add(major_radius=.27,minor_radius=.08,major_segments=64,minor_segments=24,location=(.42,.82,.08));o=bpy.context.object;o.data.materials.append(bedm);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.25,location=(.42,.82,.055),segments=48,ring_count=24);o=bpy.context.object;o.scale=(1,1,.22);o.data.materials.append(mat('cush','#EFE9DF',.95,sheen=.6));[setattr(p,'use_smooth',True) for p in o.data.polygons]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.033,location=(.2,.3,.033),segments=32,ring_count=16);o=bpy.context.object;o.data.materials.append(mat('ball','#C9DD3C',.95,sheen=.8));[setattr(p,'use_smooth',True) for p in o.data.polygons]
    st=mat('bowl','#C4C9D0',.25,1);wcyl(.062,.05,(-.3,.75,.025),st,r2=.08);wcyl(.072,.004,(-.3,.75,.048),mat('kibble','#7A5233',.9))
    phi=13;r=device('signal',ports=True,stand=solve_stand(phi),ui='pet');place(r,0,-.02,-14,phi)
    area('window',(-1.6,.2,1.5),(.3,.8,0),1.2,float(A.get('win','90'))*K,color=(1,.96,.9));area('fill',(.8,-1.0,.6),(0,0,.1),1.0,3*K,shadow=False);area('bounce',(.2,-.6,.25),(0,0,.08),.5,1.6*K,shadow=False)
    CAM=camera((.14,0,.11),.84,float(A.get('az','16')),8,42,float(A.get('f','3.2')));CAM.data.dof.focus_distance=(CAM.location-wpt(r,(0,-1,8))).length
elif SHOT=='kit':
    W,H=1600,1000;TRANSP=False;unground()
    wplane(3,3,(0,0,0),(0,0,0),texmat('linen','#BFB8AB','#B2AA9C',(70,70,70),.92,.1,noise=30))
    r=device('signal',ports=True,ui='locate');place(r,.03,-.09,7,90)
    phone((-.2,-.1,0),-12,on=False)
    wbox(.088,.125,.006,(.25,.0,.0034),mat('passb','#18284A',.6),.002,(0,0,-.22));wplane(.088,.125,(.25,.0,.0066),(0,0,-.22),imgmat('passp',R+'passport.png',0,.55))
    wplane(.2,.08,(.19,-.03,.0005),(0,0,.16),imgmat('board',R+'boarding.png',0,.6))
    wbox(.0856,.054,.0009,(-.07,-.17,.00045),mat('cardb2','#F3F1EC',.35),0,(0,0,.3));wplane(.0856,.054,(-.07,-.17,.001),(0,0,.3),imgmat('card2',R+'keycard.png',0,.35))
    wbox(.062,.048,.024,(-.24,.11,.012),mat('buds','#F4F4F2',.25,0,.5),.011,(0,0,.4),8)
    area('key',(-.7,.5,.9),(0,0,0),.45,float(A.get('key2','15'))*K,color=(1,.97,.92));area('fill',(.6,-.5,.8),(0,0,0),1.2,3*K,shadow=False)
    CAM=camera((.045,-.03,0),.84,float(A.get('az','3')),float(A.get('el','74')),50,float(A.get('f','8')))
elif SHOT=='box':
    W,H=1600,1000;TRANSP=False;unground()
    wplane(3,3,(0,0,0),(0,0,0),mat('paperbg','#B9C0CB',.85))
    wbox(.19,.105,.044,(-.13,.1,.022),mat('boxw','#FAFAF8',.5),.0022,(0,0,.14));wplane(.186,.101,(-.13,.1,.0443),(0,0,.14),imgmat('boxtop',R+'box_top.png',0,.5))
    r=device('night',ports=True,ui='guard');place(r,.12,-.02,-9,90)
    steel=texmat('plate','#D4D8DE','#C2C7CE',(1.5,260,1.5),.5,.02,metal=.55,noise=4);wcyl(.031,.0022,(.27,.16,.0011),steel)
    wbox(.0856,.054,.0009,(-.2,-.11,.00045),mat('cardb3','#FFFFFF',.35),0,(0,0,-.16));wplane(.0856,.054,(-.2,-.11,.001),(0,0,-.16),imgmat('pair',R+'paircard.png',0,.4))
    white=mat('cablew3','#ECEAE4',.45);alu=mat('plugalu3','#C9CDD3',.3,1);import math as _m
    pts=[(-.03+(.028+.0016*t)*_m.cos(t*.8),-.13+(.028+.0016*t)*_m.sin(t*.8),.0022) for t in range(0,22)];wcurve(pts,.0019,white)
    area('key',(-.7,.5,.9),(0,0,0),.5,float(A.get('key2','15'))*K);area('fill',(.6,-.5,.8),(0,0,0),1.2,3*K,shadow=False)
    CAM=camera((.02,.01,0),.86,float(A.get('az','6')),float(A.get('el','62')),50,float(A.get('f','8')))
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.use_denoising=True
try:sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as ex:print('denoiser',ex)
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=float(A.get('thr','0.02'));sc.cycles.max_bounces=6;sc.cycles.glossy_bounces=4;sc.cycles.diffuse_bounces=3
sc.render.film_transparent=TRANSP;sc.render.resolution_x=int(W*RES);sc.render.resolution_y=int(H*RES);sc.render.resolution_percentage=100
sc.view_settings.view_transform=A.get('view','Standard')
try:sc.view_settings.look=A.get('look','None')
except Exception as ex:print('look',ex)
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.filepath=OUT
import time,json;t0=time.time()
if SHOT=='hero':
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    AN={'1':(-1.75,FY,14.98),'2':(2.3,FY,13.74),'3':(0,0,18.1),'4':(3.9,0,11.3),'5':(2.3,FY,6.2),'6':(-3.9,-.3,4.0),'7':(.25,FY,14.98),'8':(-3.95,0,11.2),'9':(-.5,FY,.98),'10':(3.9,0,8.5)}
    out={}
    for k,v in AN.items():
        c=world_to_camera_view(sc,CAM,ROOT.matrix_world@Vector(v));out[k]=[round(c.x,4),round(1-c.y,4)]
    json.dump(out,open(OUT.replace('.png','.json'),'w'))
if ANCH:
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update();out=[]
    for v in ANCH:
        c=world_to_camera_view(sc,CAM,ROOT.matrix_world@Vector(v));out.append([round(c.x,4),round(1-c.y,4)])
    json.dump(out,open(OUT.replace('.png','.json'),'w'))
if SHOT=='spin':
    N=int(A.get('n','36'))
    for i in range(N):
        ROOT.rotation_euler=(0,0,math.radians(-360*i/N));sc.render.filepath=OUT.replace('.png',f'_{i:02d}.png');bpy.ops.render.render(write_still=True)
    print('RENDERED spin',N,round(time.time()-t0,1),'s')
else:
    bpy.ops.render.render(write_still=True);print('RENDERED',OUT,round(time.time()-t0,1),'s')
