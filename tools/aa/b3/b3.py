"""Cinematic 3D sets for Archive America. usage: b3.py scene keys.json texdir W H spp a:b out"""
import bpy,bmesh,os,sys,math,random,json
from mathutils import Vector as V,Matrix,Quaternion as Q,Euler
HERE=os.path.dirname(os.path.abspath(__file__));PH=os.path.join(HERE,'..','ph');FPS=30;PI=math.pi
S=None;SEQ=[]
io=lambda x:(lambda u:4*u*u*u if u<.5 else 1-(-2*u+2)**3/2)(max(0,min(1,x)));out=lambda x:1-(1-max(0,min(1,x)))**3;sm=lambda x:(lambda u:u*u*(3-2*u))(max(0,min(1,x)))
def reset(w,h,spp,world=(.004,.005,.008)):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;SEQ.clear();S.render.engine='CYCLES';c=S.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=40;c.transmission_bounces=2;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
    r=S.render;r.resolution_x=w;r.resolution_y=h;r.image_settings.file_format='JPEG';r.image_settings.quality=95;r.use_persistent_data=True;r.fps=FPS;S.view_settings.view_transform='Standard';r.use_motion_blur=True;r.motion_blur_shutter=.55
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(*world,1)
def link(o):S.collection.objects.link(o);return o
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def mat(n,col=(.5,.5,.5),rough=.6,metal=0,emit=None,strength=0,tex=None,texemit=0,alpha=1,spec=.5,bumpn=0,scale=20):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=spec
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=strength
    if tex:
        x=t.nodes.new('ShaderNodeTexImage');x.image=img(tex);x.extension='EXTEND';m['tex']=x.name
        if texemit:t.links.new(x.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=texemit;b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Specular IOR Level'].default_value=0
        else:t.links.new(x.outputs[0],b.inputs['Base Color'])
    if bumpn:
        x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bumpn;t.links.new(x.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def pbr(n,rep=(2,2),tint=(1,1,1),rmul=1.):
    m=mat(n);t=m.node_tree;b=t.nodes['Principled BSDF'];c=t.nodes.new('ShaderNodeTexCoord');p=t.nodes.new('ShaderNodeMapping');p.inputs['Scale'].default_value=(*rep,1);t.links.new(c.outputs['UV'],p.inputs[0]);d=os.path.join(PH,n)
    def T(f,data):x=t.nodes.new('ShaderNodeTexImage');x.image=img(os.path.join(d,f),data);t.links.new(p.outputs[0],x.inputs[0]);return x.outputs[0]
    k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';k.blend_type='MULTIPLY';k.inputs[0].default_value=1;t.links.new(T('d.jpg',0),k.inputs[6]);k.inputs[7].default_value=(*tint,1);t.links.new(k.outputs[2],b.inputs['Base Color']);q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=rmul;t.links.new(T('r.jpg',1),q.inputs[0]);t.links.new(q.outputs[0],b.inputs['Roughness']);u=t.nodes.new('ShaderNodeNormalMap');t.links.new(T('n.jpg',1),u.inputs[1]);t.links.new(u.outputs[0],b.inputs['Normal']);return m
def grid(n,w,h,nx,ny,f=None,m=None,uvrep=1):
    b=bmesh.new();uv=b.loops.layers.uv.new();P=[[b.verts.new((w*(i/nx-.5),h*(j/ny-.5),f(i/nx,j/ny) if f else 0)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            q=b.faces.new((P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]));q.smooth=True
            for l,(a,c) in zip(q.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):l[uv].uv=(a/nx*uvrep,c/ny*uvrep)
    e=bpy.data.meshes.new(n);b.to_mesh(e);b.free()
    if m:e.materials.append(m)
    return link(bpy.data.objects.new(n,e))
def boxes(n,L,m,bev=0):
    b=bmesh.new()
    for x,y,z,a,c,d in L:
        q=bmesh.ops.create_cube(b,size=1)['verts']
        for v in q:v.co=V((x+v.co.x*a,y+v.co.y*c,z+v.co.z*d))
    e=bpy.data.meshes.new(n);b.to_mesh(e);b.free();e.materials.append(m);o=link(bpy.data.objects.new(n,e))
    if bev:k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=3
    return o
def ball(n,r,m,seg=32,s=(1,1,1),p=(0,0,0)):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=r)
    for f in b.faces:f.smooth=True
    e=bpy.data.meshes.new(n);b.to_mesh(e);b.free();e.materials.append(m);o=link(bpy.data.objects.new(n,e));o.scale=s;o.location=p;return o
def dup(o,**k):
    q=o.copy();link(q)
    for a,v in k.items():setattr(q,a,v)
    return q
def light(kind,p,e,col=(1,1,1),size=.1,at=None,cone=50,blend=.6):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=col
    if kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    if kind=='SPOT':d.spot_size=math.radians(cone);d.spot_blend=blend
    o=link(bpy.data.objects.new('l',d));o.location=p
    if at is not None:o.rotation_euler=(V(at)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
def prop(n,p=(0,0,0),r=(0,0,0),s=1.,tint=None):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.path.join(PH,n,n+'.gltf'));N=[o for o in bpy.data.objects if o not in a];E=link(bpy.data.objects.new(n,None))
    for o in N:
        if o.parent is None:o.parent=E
        if tint and o.type=='MESH':
            for m in o.data.materials:
                b=m.node_tree.nodes.get('Principled BSDF');i=b.inputs['Base Color']
                if i.links and 'tinted' not in m:
                    src=i.links[0].from_socket;h=m.node_tree.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=tint[0];h.inputs['Value'].default_value=tint[1];m.node_tree.links.new(src,h.inputs['Color']);m.node_tree.links.new(h.outputs[0],i);m['tinted']=1
    E.location=p;E.rotation_euler=r;E.scale=(s,)*3;return E,N
def key(o,f,**k):
    for a,v in k.items():setattr(o,a,v);o.keyframe_insert(a,frame=f)
def anim(o,D,fn,a=0):
    """fn(t)->dict of loc/rot, one key per frame so motion blur is right"""
    for f in range(-1,int(D*FPS)+3):
        r=fn(f/FPS)
        if 'l' in r:o.location=r['l'];o.keyframe_insert('location',frame=f+1)
        if 'r' in r:o.rotation_mode='XYZ';o.rotation_euler=r['r'];o.keyframe_insert('rotation_euler',frame=f+1)
        if 's' in r:o.scale=r['s'] if isinstance(r['s'],tuple) else (r['s'],)*3;o.keyframe_insert('scale',frame=f+1)
def val(sock,D,fn,path='default_value'):
    for f in range(-1,int(D*FPS)+3):setattr(sock,path,fn(f/FPS));sock.keyframe_insert(path,frame=f+1)
def look(p,t,up=(0,0,1)):
    z=(V(p)-V(t)).normalized();x=V(up).cross(z)
    x=x.normalized() if x.length>1e-5 else V((1,0,0));y=z.cross(x);M=Matrix((x,y,z)).transposed();return V(p),M.to_quaternion()
def fill(o,w,cy=0.,lens=35,k=1.,z=0):
    """camera pose where a picture (object o, picture width w) exactly fills the frame"""
    bpy.context.view_layer.update();M=o.matrix_world;c=M@V((0,cy,z));n=(M.to_3x3()@V((0,0,1))).normalized();u=(M.to_3x3()@V((0,1,0))).normalized();s=M.to_scale().x;d=w*s*lens/36*k;return look(c+n*d,c,u)
def camera(D,keys,lens=35,f=None,sway=.0015,focus=None):
    """keys: (t,(pos,quat)[,ease]) ease of the move that ARRIVES at this key: 'io' whip, 'lin' drift, 'out'"""
    d=bpy.data.cameras.new('c');d.lens=lens;d.clip_start=.004;o=link(bpy.data.objects.new('c',d));S.camera=o;o.rotation_mode='QUATERNION';K=[(k[0],k[1],k[2] if len(k)>2 else 'lin') for k in keys]
    if f:d.dof.use_dof=True;d.dof.aperture_fstop=f
    pr=None
    for fr in range(-1,int(D*FPS)+3):
        t=fr/FPS;i=0
        while i<len(K)-2 and t>K[i+1][0]:i+=1
        a,b=K[i],K[i+1];u=(t-a[0])/max(1e-6,b[0]-a[0]);e={'io':io,'lin':lambda x:max(0,min(1.0,x)),'out':out,'sm':sm,'in':lambda x:max(0,min(1,x))**2.6}[b[2]](u);p=a[1][0].lerp(b[1][0],e);q=a[1][1].slerp(b[1][1],e)
        w=sway*(1 if t<K[-1][0]-.3 else 0);dq=Euler((w*math.sin(t*1.7)*1.3,w*math.sin(t*1.25+1)*1.5,w*.6*math.sin(t*1.9+2))).to_quaternion();q=q@dq
        if pr and pr.dot(q)<0:q=-q
        pr=q.copy();o.location=p;o.rotation_quaternion=q;o.keyframe_insert('location',frame=fr+1);o.keyframe_insert('rotation_quaternion',frame=fr+1)
        if f:
            if focus is None:n=q@V((0,0,-1));d.dof.focus_distance=max(.05,-p.z/n.z if n.z<-.05 else 3)
            else:d.dof.focus_distance=focus(t,p)
            d.dof.keyframe_insert('focus_distance',frame=fr+1)
    return o
TEX='.'
def seqmat(name,emit=0,rough=.35,**k):
    p=f'{TEX}/{name}/0001.jpg';m=mat(name,tex=p,texemit=emit,rough=rough,**k);x=m.node_tree.nodes[m['tex']];n=len(os.listdir(f'{TEX}/{name}'));SEQ.append((x.image,name,n));x.image=img(p);return m
def tick(f):
    for i,n,c in SEQ:
        p=f'{TEX}/{n}/{max(1,min(c,f)):04d}.jpg'
        if i.filepath!=p:i.filepath=p;i.reload()
def dust(D,box,n=70,r=.0012,e=3.,col=(1,.85,.62),seed=1,v=.02):
    R=random.Random(seed);m=mat('dust',emit=col,strength=e);b=ball('d',1,m,8)
    for i in range(n):
        q=b if i==0 else dup(b);p=[R.uniform(box[j],box[j+3]) for j in range(3)];a=[R.uniform(-v,v) for _ in range(3)];s=r*R.uniform(.4,1.5)
        q.scale=(s,)*3;q.location=p;q.keyframe_insert('location',frame=0);q.location=[x+y*D for x,y in zip(p,a)];q.keyframe_insert('location',frame=D*FPS)
        q.visible_shadow=False;q.visible_diffuse=False
    for act in bpy.data.actions:pass
# ------------------------------------------------------------------ photographs, paper, table
WHITE=None
def photo(name,w=.18,ar=4/3,emit=0,border=.045,curl=.004,seed=0,still=False,rough=.32):
    R=random.Random(seed);a,b=R.uniform(-1,1),R.uniform(-1,1);f=lambda u,v:curl*((2*u-1)**2*(.6+.4*a)+(2*v-1)**2*.5*(.5+.5*b)+.25*(u*2-1)*(v*2-1)*a)
    h=w/ar;E=link(bpy.data.objects.new('ph_'+name,None));p=grid('paper',w*(1+border*2),h+w*border*2,14,14,f,mat('pp',(.80,.77,.69),.5,bumpn=.05,scale=300));p.parent=E;p.modifiers.new('s','SOLIDIFY').thickness=.0009
    m=mat(name,tex=f'{TEX}/{name}.jpg',rough=rough) if still else seqmat(name,rough=rough);q=grid('pic',w,h,14,14,lambda u,v:f(.5+(u-.5)*(1/(1+2*border)),.5+(v-.5)*(h/(h+2*w*border)))+.0004,m);q.parent=E;E['w']=w;return E
def paper(name,w,h,still=True,curl=.003,seed=3,rough=.75):
    R=random.Random(seed);f=lambda u,v:curl*((2*u-1)**2*.6+max(0,(u+v)-1.55)**2*12*R.choice([1]));m=mat(name,tex=f'{TEX}/{name}.jpg',rough=rough) if still else seqmat(name,rough=rough);E=link(bpy.data.objects.new('pa_'+name,None));o=grid(name,w,h,18,18,f,m);o.parent=E;o.modifiers.new('s','SOLIDIFY').thickness=.0007;return E
def table(rep=(1.6,1.6),size=2.4,tint=(.60,.55,.44)):return grid('table',size,size,2,2,None,pbr('wood_table_001',rep,tint,1.35))
def drop(o,D,ta,p,yaw,h=.35,dx=(-.1,-.25),spin=.5,T=.34):
    """falls onto the table, lands at ta"""
    def fn(t):
        u=max(0,min(1,(t-ta+T)/T));e=u*u*(1.6-.6*u);b=.0035*math.exp(-max(0,t-ta)*13)*abs(math.sin(max(0,t-ta)*26)) if t>ta else 0
        if u<=0:return dict(l=(p[0],p[1],-5),r=(0,0,yaw))
        return dict(l=(p[0]+dx[0]*(1-e),p[1]+dx[1]*(1-e),p[2]+h*(1-e)+b),r=((1-e)*.5+b*4,(1-e)*-.35,yaw+spin*(1-e)))
    anim(o,D,fn)
def desklight(e=9,p=(-.52,.20,.60),at=(.0,.0,0),cool=1.2,cone=78):
    k=light('SPOT',p,e*1.35,(1,.74,.46),.035,at,cone,.85);light('AREA',(.8,-.5,.9),cool,(.45,.6,1),.7,(0,0,0));light('AREA',(-.2,1.2,.5),.8,(1,.8,.6),.5,(0,0,.0));return k
def deskprops(M=None):
    prop('magnifying_glass_01',(.36,.16,.012),(PI/2,0,.9),.8);prop('book_encyclopedia_set_01',(-.62,.42,0),(0,0,.15),1.);prop('pocket_watch',(-.30,-.13,.008),(-PI/2,0,.4),1.)
# ------------------------------------------------------------------ dark classroom
SW,SH=2.6,1.95;SC=V((0,4.6,1.95))
_KD={}
def blob(name,E_,M,res=.016):
    """smooth body from soft balls: E_=[(x,y,z,radius,sx,sy,sz)]"""
    if name in _KD:return _KD[name]
    m=bpy.data.metaballs.new('mb'+name);m.resolution=m.render_resolution=res;m.threshold=.12;o=bpy.data.objects.new('mb'+name,m);link(o)
    for x,y,z,rd,a,b,c in E_:
        e=m.elements.new(type='ELLIPSOID');e.co=(x,y,z);e.radius=rd*1.35;e.size_x,e.size_y,e.size_z=a,b,c;e.stiffness=2.
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(M)
    for p in me.polygons:p.use_smooth=True
    _KD[name]=me;return me
def kidmesh(M,girl,full,v=0):
    """origin at the middle of the head"""
    L=[(0,0,0,.098,1,1.02,1.16),(0,.005,-.115,.052,1,1,1.2),(0,0,-.245,.105,1.35,.72,1),(-.10,0,-.225,.06,1,1,.9),(.10,0,-.225,.06,1,1,.9),(0,0,-.37,.12,1.05,.72,1.2),(-.155,.0,-.33,.045,1,1,1.7),(.155,.0,-.33,.045,1,1,1.7),(-.165,.03,-.47,.04,1,1,1.7),(.165,.03,-.47,.04,1,1,1.7)]
    if girl:L+=[(0,-.012,.03,.112,1,1,1),(-.055,-.02,-.07,.06,1,1,1.3),(.055,-.02,-.07,.06,1,1,1.3),(0,-.035,-.09,.065,1.1,.9,1.2)]+([(.0,-.10,.02,.035,1,1,1),(.0,-.13,-.05,.03,1,1,1.8)] if v==1 else [(.055,-.03,.115,.026,1.6,.7,1),(.095,-.03,.125,.02,1.3,.7,1.2)] if v==0 else [])
    else:L+=[(0,-.01,.035,.106,.98,1,.95),(-.1,.005,-.012,.02,.6,1,1.4),(.1,.005,-.012,.02,.6,1,1.4)]+([(.01,.03,.115,.03,1.6,1.2,.7)] if v else [])
    if full:
        L+=[(0,0,-.52,.115,1.12,.75,1.2)]
        if girl:L+=[(0,0,-.66,.13,1.35,1,1.05),(0,0,-.76,.135,1.5,1.1,.7)]
        else:L+=[(-.06,0,-.68,.075,1,1,1.7),(.06,0,-.68,.075,1,1,1.7)]
        L+=[(q*.062,0,z,.047,1,1,1.9) for q in(-1,1) for z in(-.88,-1.0)]
    return blob(f'k{int(girl)}{int(full)}{v}',L,M)
def child(M,p,h=1.,yaw=0,girl=False,full=False,v=0):
    o=link(bpy.data.objects.new('kid',kidmesh(M,girl,full,v)));o.location=p;o.scale=(h,)*3;o.rotation_euler=(0,0,yaw);return o
def crouch(M):
    return blob('crouch',[(0,.10,.21,.15,1.05,1.25,.95),(0,-.04,.25,.13,1.15,1.1,.9),(0,-.20,.155,.098,1,1.1,.98),(0,-.185,.185,.105,1,1,.9),(-.13,-.10,.19,.05,1,1.5,1),(.13,-.10,.19,.05,1,1.5,1),(-.115,-.21,.20,.043,1,1.4,1),(.115,-.21,.20,.043,1,1.4,1),(-.06,-.245,.235,.04,1.5,.9,.8),(.06,-.245,.235,.04,1.5,.9,.8),(-.10,.13,.08,.075,.9,2,.9),(.10,.13,.08,.075,.9,2,.9),(-.09,.30,.045,.05,1,1.5,.8),(.09,.30,.045,.05,1,1.5,.8)],M,.014)
def classroom(name,emit=1.,kids=True,glow=26,rows=5,cols=6):
    fl=grid('fl',9,12,2,2,None,pbr('wood_floor_worn',(4,5),(.5,.42,.36)));w=pbr('painted_plaster_wall',(3,1.4),(.42,.44,.40));a=grid('front',9,3.6,2,2,None,w);a.location=(0,4.75,1.8);a.rotation_euler=(PI/2,0,0)
    for x,r in((-4.5,PI/2),(4.5,-PI/2)):b=grid('sd',12,3.6,2,2,None,w);b.location=(x,0,1.8);b.rotation_euler=(PI/2,0,r)
    boxes('ceil',[(0,-1,3.65,9.2,12.2,.1)],mat('cl',(.10,.10,.10),.9))
    light('AREA',(-4.2,-1.5,2.6),9,(.35,.5,1),2.,(0,0,1));wood=mat('wd',(.16,.075,.035),.45,bumpn=.1,scale=40);bb=mat('bb',(.012,.022,.018),.7,bumpn=.1,scale=9);boxes('bbd',[(0,4.72,1.62,6.6,.03,1.5)],bb);boxes('bf',[(0,4.70,.84,6.8,.09,.08),(0,4.70,2.40,6.8,.06,.07),(-3.36,4.7,1.62,.07,.06,1.6),(3.36,4.7,1.62,.07,.06,1.6)],wood,.01)
    blk=mat('blk',(.008,.008,.008),.6);boxes('scb',[(0,4.625,SC.z,SW+.12,.01,SH+.12)],blk);boxes('sct',[(0,4.6,SC.z+SH/2+.11,SW+.3,.09,.09),(0,4.6,SC.z-SH/2-.08,SW+.14,.04,.04)],mat('mt',(.25,.25,.24),.35,.9),.012)
    s=grid('screen',SW,SH,2,2,None,seqmat(name,emit=emit));s.location=SC;s.rotation_euler=(PI/2,0,0)
    g=light('AREA',(0,4.45,SC.z),glow,(.95,.96,1),2.2,(0,-3,.9));g.data.shape='RECTANGLE';g.data.size=SW;g.data.size_y=SH;g.visible_camera=False;g.visible_glossy=False
    _,N=prop('SchoolDesk_01',(0,0,-50),tint=(.9,.7));dk=[o for o in N if o.type=='MESH'][0];_,N=prop('SchoolChair_01',(0,0,-50),tint=(.1,.35));ch=[o for o in N if o.type=='MESH'][0];R=random.Random(4);km=mat('kid',(.035,.03,.028),.85,spec=.2)
    for r in range(rows):
        for c in range(cols):
            x=(c-(cols-1)/2)*1.12+(.32 if c>=cols/2 else -.32);y=2.4-r*1.15
            for m,o,z in((dk,(x,y,0),PI),(ch,(x,y-.42,0),PI)):
                q=bpy.data.objects.new('q',m.data);link(q);q.matrix_world=Matrix.Translation(o)@Matrix.Rotation(z,4,'Z')@Matrix.Scale(.86,4)@Matrix.Rotation(0,4,'X');q.rotation_euler=(PI/2 if m.rotation_euler.x else 0,0,z)
            if kids and R.random()<.93:child(km,(x+R.uniform(-.05,.05),y-.42+R.uniform(-.05,.05),1.10+R.uniform(-.05,.05)),R.uniform(.92,1.06),R.uniform(-.25,.25),R.random()<.5,False,R.randrange(3))
    return s,g
PP=V((0,-4.05,1.16))
def projector(D,on,off=99):
    boxes('stand',[(0,-4.2,.99,.62,.8,.05),(-.26,-4.5,.48,.04,.04,.98),(.26,-4.5,.48,.04,.04,.98),(-.26,-3.85,.48,.04,.04,.98),(.26,-3.85,.48,.04,.04,.98)],mat('st',(.13,.065,.03),.5,bumpn=.1,scale=30),.01)
    E,N=prop('filmstrip_projector_8mm',(0,-4.2,1.015),(0,0,PI),1.25,tint=(.12,.62))
    for o in list(N):
        if any(k in o.name for k in('cable','schuko','connector')):N.remove(o);bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    for o in N:
        if 'spool_feed' in o.name or 'spool_takeup' in o.name:
            b=o.rotation_quaternion.copy() if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion();o.rotation_mode='QUATERNION'
            for f in range(0,int(D*FPS)+3):
                t=f/FPS;a=-max(0,min(t,off)-on+.35)*2.4;o.rotation_quaternion=b@Q((1,0,0),a);o.keyframe_insert('rotation_quaternion',frame=f+1)
    return E,N
def beam(D,src,on,off=99,k=.05):
    """soft cone of light from lens to screen, brighter near the lens"""
    m=bpy.data.materials.new('beam');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');tr=t.nodes.new('ShaderNodeBsdfTransparent');em=t.nodes.new('ShaderNodeEmission');ad=t.nodes.new('ShaderNodeAddShader');t.links.new(tr.outputs[0],ad.inputs[0]);t.links.new(em.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],o.inputs[0]);em.inputs[0].default_value=(1,.95,.84,1)
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);cr=t.nodes.new('ShaderNodeMath');cr.operation='POWER';iv=t.nodes.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1.02;t.links.new(sp.outputs[1],iv.inputs[1]);t.links.new(iv.outputs[0],cr.inputs[0]);cr.inputs[1].default_value=3.2
    ns=t.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.2;mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';t.links.new(cr.outputs[0],mu.inputs[0]);t.links.new(ns.outputs[0],mu.inputs[1]);g=t.nodes.new('ShaderNodeMath');g.operation='MULTIPLY';t.links.new(mu.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],em.inputs[1])
    val(g.inputs[1],D,lambda x:k*1.4*sm((x-on)/.16)*(1-sm((x-off)/.2))*(1+.05*math.sin(x*61)))
    lp=t.nodes.new('ShaderNodeLightPath');mr=t.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.15;mr.inputs[2].default_value=2.6;t.links.new(lp.outputs['Ray Length'],mr.inputs[0]);g2=t.nodes.new('ShaderNodeMath');g2.operation='MULTIPLY';t.links.new(g.outputs[0],g2.inputs[0]);t.links.new(mr.outputs[0],g2.inputs[1]);t.links.new(g2.outputs[0],em.inputs[1])
    e=V(SC)
    for q in [1-i/9 for i in range(9)]:
        b=bmesh.new();c=[(-1,-1),(1,-1),(1,1),(-1,1)];A=[b.verts.new((src.x+.012*x*q,src.y,src.z+.009*y*q)) for x,y in c];B=[b.verts.new((e.x+SW/2*x*q,4.55,e.z+SH/2*y*q)) for x,y in c]
        for i in range(4):b.faces.new((A[i],A[(i+1)%4],B[(i+1)%4],B[i]))
        me=bpy.data.meshes.new('bm');b.to_mesh(me);b.free();me.materials.append(m);z=link(bpy.data.objects.new('bm',me));z.visible_shadow=False;z.visible_diffuse=False;z.visible_glossy=False
def scyc(cy,z=1.,ar=4/3):
    ch=(1/z)*9/16;H=1/ar;y=(H-ch)*cy;return (H/2-(y+ch/2))*SW      # centre of the visible crop, screen units
def S_open(D,K):
    """projector starts, camera flies along the beam over the children into the screen"""
    on=K['on'];s,g=classroom('open',emit=1.);E,N=projector(D,on);src=V((.069,-4.015,1.152));beam(D,src,on,k=.045);val(g.data,D,lambda t:.6+75*sm((t-on-.1)/.35),'energy');lm=mat('bulb',emit=(1,.93,.78),strength=0);b=ball('bulb',.013,lm,16,p=src);val(lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],D,lambda t:40*sm((t-on)/.15));p=light('POINT',src+V((0,.03,.02)),0,(1,.85,.6),.02);val(p.data,D,lambda t:2.4*sm((t-on)/.15),'energy')
    light('SPOT',(1.9,-4.9,2.5),75,(1,.68,.4),.12,(0,-4.2,1.2),34,.8);light('AREA',(-1.7,-3.2,1.7),7,(.4,.55,1),.6,(0,-4.2,1.2));dust(D,(-1.1,-4.6,.9,1.1,1,2.3),150,.0022,5.,v=.05)
    sc=mat('x');A=look((.98,-3.32,1.38),(.0,-4.06,1.23));A2=look((.84,-3.26,1.34),(.02,-4.0,1.22));C=look((.62,-2.35,1.33),(0,4.6,1.70));C2=look((.50,-1.75,1.31),(0,4.6,1.74));F=fill(s,SW/K['z'],scyc(K['cy'],K['z']))
    camera(D,[(0,A),(on+.75,A2,'sm'),(on+1.55,C,'io'),(K['dive'],C2),(D-.1,F,'io'),(D+.1,F)],35,f=2.2,focus=lambda t,p:max(.3,(p-V((0,-4.1,1.25))).length) if t<on+.9 else max(1.,4.6-p.y))
def S_title(D,K):
    """out of the film, back into the classroom: the real title card is on the screen"""
    s,g=classroom('title',emit=1.);g.data.energy=75;E,N=projector(D,-9);src=V((.069,-4.015,1.152));beam(D,src,-9,k=.035);dust(D,(-1.5,-3.,1.,1.5,3.5,2.6),120,.0028,3.,v=.05);F=fill(s,SW/1.03,scyc(.45,1.03));C=look((.68,-2.45,1.34),(0,4.6,1.68));C2=look((.52,-1.85,1.32),(0,4.6,1.72));camera(D,[(0,F),(1.25,C,'io'),(D,C2,'lin')],35,f=2.8,focus=lambda t,p:max(1,4.6-p.y))
def S_end(D,K):
    s,g=classroom('end',emit=1.);off=K['off'];val(g.data,D,lambda t:75*(1-sm((t-off)/.18)),'energy');m=s.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];val(m,D,lambda t:1-sm((t-off)/.16));E,N=projector(D,-9,off);src=V((.069,-4.015,1.152));beam(D,src,-9,off,k=.045);dust(D,(-1.2,-4.4,.9,1.2,2,2.4),130,.0026,3.5,v=.05);b=light('POINT',src+V((0,.03,.02)),2.4,(1,.85,.6),.02);val(b.data,D,lambda t:2.4*(1-sm((t-off)/.15)),'energy');light('SPOT',(1.9,-4.9,2.5),14,(1,.68,.4),.12,(0,-4.2,1.2),34,.8)
    F=fill(s,SW/1.04,scyc(.45,1.04));C=look((.70,-2.6,1.36),(0,4.6,1.70));C2=look((.62,-5.15,1.66),(-.02,3,1.58));camera(D,[(0,F),(K['pull'],F,'lin'),(K['pull']+1.5,C,'io'),(off,C2,'sm'),(D,look((.64,-5.3,1.67),(-.02,3,1.58)))],35,f=2.8,focus=lambda t,p:max(1,4.6-p.y))
def S_truman(D,K):
    table();deskprops();desklight(10);dust(D,(-.3,-.35,.05,.6,.3,.4),60,.0007,2.5,v=.01)
    P=photo('truman',.17,.8,still=True,seed=2);drop(P,D,K['photo'],(-.06,.02,.001),.06);L=paper('lab_truman',.135,.026,curl=.0006);drop(L,D,K['label'],(-.055,-.085,.006),.05,h=.12,dx=(.05,-.12),spin=-.3)
    d=paper('lab_date',.12,.024,curl=.0006);d.location=(-.05,.166,.001);d.rotation_euler=(0,0,-.03)
    Q_=paper('quote',.30,.225,still=False,seed=5,curl=.0035);Q_.location=(.305,-.005,.0006);Q_.rotation_euler=(0,0,-.045)
    a=look((-.10,-.36,.42),(-.06,.02,0));b=look((-.05,-.23,.31),(-.055,.03,0));q=look((.285,-.20,.27),(.303,.0,0));q2=look((.312,-.15,.262),(.306,.0,0));camera(D,[(0,a),(K['label']+.8,b,'sm'),(K['quote']-.55,look((-.045,-.21,.30),(-.054,.03,0))),(K['quote']+.15,q,'io'),(D,q2,'lin')],35,f=5.6)
def S_kids(D,K):
    table(tint=(.55,.42,.34));deskprops();desklight(10);dust(D,(-.4,-.35,.05,.4,.3,.4),60,.0007,2.5,v=.01);X=[(-.17,.05,.001),(.15,.075,.003),(.0,-.055,.006),(.215,-.10,.008)];Y=[.10,-.09,.03,-.05];O=[]
    for i,n in enumerate(('kid1','kid2','kid3','kid4')):
        P=photo(n,.185,4/3,seed=i+3,curl=.003);O.append(P);drop(P,D,K['at'][i],X[i],Y[i],dx=(-.12+.08*i,-.25))
    P=O[3];loc=V(X[3]);P2=link(bpy.data.objects.new('e',None));P2.location=loc;P2.rotation_euler=(0,0,Y[3]);F=fill(P2,.185/K['z'],-scyc(K['cy'],K['z'])/SW*-1*.185,z=.0006)
    camera(D,[(0,look((-.12,-.40,.40),(-.10,.02,0))),(K['at'][2],look((.0,-.34,.40),(.0,.01,0)),'sm'),(K['dive'],look((.04,-.31,.38),(.05,-.01,0))),(D-.06,F,'io'),(D+.1,F)],35,f=5.6)
def S_books(D,K):
    table(tint=(.55,.42,.34));desklight(11);R=random.Random(5);dust(D,(-.4,-.35,.05,.4,.3,.4),50,.0007,2.5,v=.01)
    for i in range(46):
        ta=-.25+D*.80*(i/46)**1.0;B=paper('booklet',.105,.148,curl=.0025,seed=i,rough=.5);r=.05+.30*math.sqrt(R.random());a=R.uniform(0,2*PI);drop(B,D,ta,(r*math.cos(a)*1.25,r*math.sin(a)*.8,.0012*i+.0005),R.uniform(-.7,.7),h=.4,dx=(R.uniform(-.2,.2),R.uniform(-.3,.1)),spin=R.uniform(-2,2),T=.36)
    camera(D,[(0,look((-.05,-.30,.34),(0,.0,0))),(D,look((.04,-.42,.56),(0,.0,0)),'sm')],35,f=5.6,focus=lambda t,p:(p-V((0,0,.03))).length)
def house(M,win,s=1.):
    E=link(bpy.data.objects.new('house',None));b=boxes('b',[(0,0,.045,.13,.09,.09)],M['w'],.002);r=bmesh.new();v=[r.verts.new(q) for q in((-.074,-.053,.088),(.074,-.053,.088),(.074,.053,.088),(-.074,.053,.088),(-.074,0,.13),(.074,0,.13))]
    for f in((0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)):r.faces.new([v[i] for i in f])
    e=bpy.data.meshes.new('r');r.to_mesh(e);r.free();e.materials.append(M['r']);ro=link(bpy.data.objects.new('r',e));t=boxes('t',[(0,-.02,.14,.026,.026,.05),(0,-.047,.018,.022,.004,.036)],M['w'],.001);t2=boxes('t2',[(0,-.02,.172,.034,.034,.008)],M['r'],.001);w=boxes('wn',[(x,-.0455,.05,.017,.002,.027) for x in(-.05,-.027,.027,.05)]+[(.0655,y,.05,.002,.017,.027) for y in(-.02,.02)]+[(0,-.0335,.146,.01,.002,.016)],win)
    for o in(b,ro,t,t2,w):o.parent=E
    E.scale=(s,)*3;return E
def S_schools(D,K):
    table(tint=(.42,.36,.34),rep=(2.2,2.2),size=3);M=dict(w=mat('hw',(.62,.12,.07),.6,bumpn=.2,scale=60),r=mat('hr',(.07,.075,.085),.6));light('AREA',(-.6,-.5,1.2),6,(.45,.58,1),.6,(0,0,0));light('SPOT',(.5,.7,1.1),16,(1,.72,.45),.05,(0,0,0),60,.9);dust(D,(-.8,-.5,.05,.8,.4,.5),70,.0011,2.,v=.015)
    for i in range(10):
        x=(i-4.5)*.178;y=.05-.035*math.cos((i-4.5)*.5);wm=mat('wi',(.02,.02,.025),.2,emit=(1,.66,.25),strength=0);E=house(M,wm);ta=.05+.07*i;anim(E,D,lambda t,x=x,y=y,ta=ta,i=i:dict(l=(x,y,.5*(1-min(1,max(0,(t-ta)/.35))**2) if t>ta else -3),r=(0,0,(i-4.5)*-.05)))
        if i<9:
            to=K['at']+i*.10;val(wm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],D,lambda t,to=to:7*sm((t-to)/.12)*(1+.6*math.exp(-max(0,t-to)*7)));L=light('POINT',(x,y-.085,.05),0,(1,.62,.25),.02);val(L.data,D,lambda t,to=to:.24*sm((t-to)/.12),'energy')
    camera(D,[(0,look((-.75,-.62,.20),(-.30,.02,.06))),(K['at']-.2,look((-.2,-1.35,.36),(-.02,.03,.12)),'sm'),(D,look((.03,-1.72,.46),(0,.03,.17)),'sm')],35,f=8,focus=lambda t,p:(p-V((p.x*.2,.02,.06))).length)
def tagmesh():
    b=bmesh.new();w,h,r=.026,.015,.0145;P=[]
    for cx,cy,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for k in range(9):a=math.radians(a0+k*90/8);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    vs=[b.verts.new((x,y,0)) for x,y in P];f=b.faces.new(vs);uv=b.loops.layers.uv.new()
    for l in f.loops:l[uv].uv=((l.vert.co.x/w+1)/2,(l.vert.co.y/h+1)/2)
    e=bpy.data.meshes.new('tag');b.to_mesh(e);b.free();m=mat('tagm',(.50,.50,.49),.34,1.);t=m.node_tree;x=t.nodes.new('ShaderNodeTexImage');x.image=img(f'{TEX}/tagbump.jpg',True);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.9;u.inputs['Distance'].default_value=.0006;t.links.new(x.outputs[0],u.inputs['Height']);bs=t.nodes['Principled BSDF'];t.links.new(u.outputs[0],bs.inputs['Normal']);mx=t.nodes.new('ShaderNodeMapRange');t.links.new(x.outputs[0],mx.inputs[0]);mx.inputs[3].default_value=.55;mx.inputs[4].default_value=.25;t.links.new(mx.outputs[0],bs.inputs['Roughness']);e.materials.append(m);return e
def tag(e,chain=True,seed=0):
    E=link(bpy.data.objects.new('tg',None));o=link(bpy.data.objects.new('t',e));o.parent=E;k=o.modifiers.new('s','SOLIDIFY');k.thickness=.0011;k.offset=1;bv=o.modifiers.new('b','BEVEL');bv.width=.0003;bv.segments=2;h=boxes('hole',[(0,0,0,.0001,.0001,.0001)],mat('hl',(.01,.01,.01),.8));bpy.data.objects.remove(h);d=ball('hole',.0021,mat('hl',(.004,.004,.004),.9),16,(1,1,.05),(-.0205,0,.00125));d.parent=E
    if chain:
        R=random.Random(seed);cm=mat('ch',(.7,.7,.68),.25,1.);b=ball('c',.0012,cm,10);b.parent=E;n=70;b.location=(-.021,0,.0016)
        for i in range(1,n):
            a=i/n*2*PI;x=-.021-.036*(1-math.cos(a))*(1+.12*math.sin(3*a+seed));y=.032*math.sin(a)*(1+.2*math.sin(2*a+seed*2));q=dup(b);q.parent=E;q.location=(x,y,.0013)
    return E
def S_tags(D,K):
    table(tint=(.40,.30,.25),rep=(3,3),size=1.6);desklight(2.6,p=(-.24,.08,.30),cool=.35,cone=70);light('AREA',(.05,.26,.20),.55,(1,.86,.7),.30,(0,0,0));dust(D,(-.15,-.15,.02,.15,.12,.2),50,.0004,2.5,v=.006);e=tagmesh();X=[(0,0,.0006),(.062,.030,.0006),(-.070,.036,.0006),(.066,-.036,.0006),(-.058,-.038,.0006),(.0,.052,.002),(.012,-.052,.002),(.118,.0,.0006),(-.122,.0,.0006)];Y=[.08]+[math.atan2(p[1],p[0])+PI for p in X[1:]]
    for i,(p,y) in enumerate(zip(X,Y)):drop(tag(e,seed=i),D,K['at']+(0 if i==0 else .35+.14*i),p,y,h=.16,dx=(-.03,-.08),spin=1.4,T=.26)
    camera(D,[(0,look((-.05,-.15,.15),(0,0,0))),(K['at']+1.6,look((-.012,-.095,.115),(.0,.0,0)),'sm'),(K['back'],look((.0,-.085,.105),(.0,.0,0))),(K['back']+1.2,look((.015,-.16,.21),(0,-.0,0)),'io'),(D,look((.02,-.15,.20),(0,0,0)))],50,f=5.6)
def S_four(D,K):
    table(tint=(.45,.35,.29),rep=(2,2));desklight(12,p=(-.55,.28,.62));dust(D,(-.5,-.35,.05,.5,.3,.4),70,.0008,2.5,v=.01);e=tagmesh();X=[(-.33,.02),(-.11,.0),(.11,.02),(.33,.0)];Y=[.05,-.03,.025,-.05]
    for i,n in enumerate(('four1','four2','four3','four4')):P=photo(n,.165,.86,seed=i,curl=.003);drop(P,D,K['at'][i],(X[i][0],X[i][1],.001),Y[i],dx=(-.1,-.28));g=tag(e,seed=i);g.scale=(1.5,)*3;drop(g,D,K['at'][i]+.42,(X[i][0]+.03,X[i][1]-.085,.0065),Y[i]+.25*(-1)**i,h=.2,dx=(0,-.1),spin=1.2,T=.24)
    f=lambda x:look((x,-.23,.27),(x,-.005,0));camera(D,[(0,f(-.36)),(K['at'][1]-.25,f(-.30)),(K['at'][1]+.3,f(-.12),'io'),(K['at'][2]-.2,f(-.08)),(K['at'][2]+.3,f(.12),'io'),(K['at'][3]-.25,f(.15)),(D,look((0,-.40,.50),(0,-.01,0)),'io')],35,f=5.6)
def S_strip(D,K):
    """film strip hanging in a dark room, every frame is running film"""
    n=6;w=.30;h=w*.75;gap=.022;W=n*(w+gap);bk=mat('film',(.012,.010,.009),.22,spec=.6);R=random.Random(2)
    b=bmesh.new();H=h+.11;curve=lambda x:.035*math.sin(x*1.5+.4);tw=lambda x:.0
    E=link(bpy.data.objects.new('strip',None));N=60
    def P(x,y):return (x,curve(x),y+.03*math.cos(x*.9))
    A=[(b.verts.new(P(-W/2-w+ (W+2*w)*i/N,-H/2)),b.verts.new(P(-W/2-w+(W+2*w)*i/N,H/2))) for i in range(N+1)]
    for i in range(N):f=b.faces.new((A[i][0],A[i+1][0],A[i+1][1],A[i][1]));f.smooth=True
    me=bpy.data.meshes.new('st');b.to_mesh(me);b.free();me.materials.append(bk);link(bpy.data.objects.new('st',me))
    hm=mat('hole',emit=(1,.72,.42),strength=.55);hs=[];x=-W/2-w
    while x<W/2+w:hs+= [(x,1),(x,-1)];x+=.034
    b=bmesh.new()
    for x,s in hs:
        q=[b.verts.new((lambda p:(p[0],p[1]-.0012,p[2]))(P(x+a,s*(h/2+.030)+c))) for a,c in((-.0085,-.011),(.0085,-.011),(.0085,.011),(-.0085,.011))];b.faces.new(q)
    me=bpy.data.meshes.new('h');b.to_mesh(me);b.free();me.materials.append(hm);link(bpy.data.objects.new('h',me));O=[]
    for i,nm in enumerate(('st0','st1','st2','st3','st4','st0')):
        cx=-W/2+(i+.5)*(w+gap);b=bmesh.new();uv=b.loops.layers.uv.new();V_=[]
        for a in range(9):V_.append([b.verts.new((lambda p:(p[0],p[1]-.0014,p[2]))(P(cx-w/2+w*a/8,-h/2+h*c))) for c in(0,1)])
        for a in range(8):
            f=b.faces.new((V_[a][0],V_[a+1][0],V_[a+1][1],V_[a][1]));f.smooth=True
            for l,(u,v) in zip(f.loops,((a/8,0),((a+1)/8,0),((a+1)/8,1),(a/8,1))):l[uv].uv=(u,v)
        me=bpy.data.meshes.new('fr');b.to_mesh(me);b.free();me.materials.append(seqmat(nm,emit=1.));link(bpy.data.objects.new('fr',me));p=P(cx,0);sl=.035*1.5*math.cos(cx*1.5+.4);e=link(bpy.data.objects.new('e',None));e.matrix_world=Matrix.Translation((p[0],p[1]-.0014,p[2]))@Matrix.Rotation(math.atan(sl),4,'Z')@Matrix.Rotation(PI/2,4,'X');O.append(e)
    w1=grid('wall',7,3,2,2,None,pbr('painted_plaster_wall',(3,1.3),(.30,.21,.13)));w1.location=(0,1.0,.2);w1.rotation_euler=(PI/2,0,0);light('SPOT',(-.9,.1,1.3),55,(1,.62,.30),.1,(-.3,1.,.2),70,.9);light('AREA',(1.6,-.9,.7),5,(.35,.5,1),.5,(0,0,0));met=mat('m',(.5,.5,.5),.3,1.)
    dust(D,(-1.1,-.6,-.4,1.1,.5,.5),110,.0016,4.,v=.03);fr=lambda i,k:fill(O[i],w,0,35,k)
    ts=K['at'];kk=[(0,look((-1.05,-.85,.18),(-.45,0,0)))]
    for j,i in enumerate((1,2,3,4)):
        a=fr(i,1.92);b_=fr(i,1.74);kk+=[(ts[j]+(.45 if j else .55),a,'io'),((ts[j+1] if j<3 else K['dive'])-.02,b_,'lin')]
    kk+=[(D-.05,fr(4,1/K['z']),'io'),(D+.1,fr(4,1/K['z']))];camera(D,kk,35,f=2.8,focus=lambda t,p:max(.1,-p.y))
def S_blast(D,K):
    """a school at dusk: the light arrives at once, the blast comes seconds later"""
    tl,tb=K['light'],K['blast'];S.world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.018,.035,1);bg=S.world.node_tree.nodes['Background'].inputs[1];val(bg,D,lambda t:1+(9*math.exp(-max(0,t-tl)*1.3) if t>tl else 0))
    g=mat('g',(.045,.05,.03),.95,bumpn=.6,scale=14);grid('gr',60,60,2,2,None,g);rd=mat('rd',(.05,.05,.052),.85,bumpn=.2,scale=30);boxes('road',[(0,-3.4,.01,60,1.8,.02)],rd);bk=mat('brick',(.20,.07,.045),.85,bumpn=.35,scale=28);tr=mat('trim',(.55,.52,.45),.7);rf=mat('roof',(.045,.045,.05),.7);R=random.Random(3)
    boxes('main',[(0,0,1.15,6.4,2.4,2.3),(0,-.25,1.35,1.9,2.4,2.7)],bk,.02);boxes('tr',[(0,0,2.36,6.6,2.6,.12),(0,-.25,2.76,2.1,2.6,.12),(0,-1.55,.20,1.3,.5,.40),(0,-1.80,.10,1.7,.6,.20)],tr,.01);boxes('rf',[(0,0,2.44,6.3,2.3,.06),(0,.1,3.05,.5,.5,.55)],rf,.01);boxes('dr',[(0,-1.46,.85,.62,.05,1.1)],mat('d',(.10,.05,.025),.5),.01)
    wm=mat('win',(.03,.03,.03),.1,emit=(1,.55,.20),strength=1.25);dkm=mat('wd',(.01,.01,.012),.4);WX=[(x,z) for x in(-2.75,-2.1,-1.45,1.45,2.1,2.75) for z in(.72,1.62)]+[(x,1.95) for x in(-.55,0,.55)]
    wb=boxes('win',[(x,(-1.215 if abs(x)>1 else -1.465),z,.44,.02,.62) for x,z in WX],wm);boxes('dw',[(x,(-1.20 if abs(x)>1 else -1.45),z,.44,.02,.62) for x,z in WX],dkm);boxes('fr',[(x,(-1.232 if abs(x)>1 else -1.482),z,.035,.02,.64) for x,z in WX]+[(x,(-1.232 if abs(x)>1 else -1.482),z,.46,.02,.035) for x,z in WX],tr)
    for f,h in((0,False),(int(tb*FPS)+1,True)):wb.hide_render=h;wb.keyframe_insert('hide_render',frame=f+1)
    pole=mat('pl',(.4,.4,.4),.4,.8);boxes('pole',[(-1.75,-2.3,1.9,.035,.035,3.8)],pole);fl=grid('flag',.75,.42,12,6,lambda u,v:.05*math.sin(u*9)*u,mat('flag',(.28,.03,.03),.8));fl.rotation_euler=(PI/2,0,0);fl.location=(-1.36,-2.3,3.5)
    tm=mat('tk',(.05,.035,.025),.9);lf=mat('lf',(.03,.045,.02),.95,bumpn=.8,scale=6)
    for x,y,s in((4.9,.5,1.35),(6.6,-1.6,1.),(8.5,2,1.5)):
        boxes('t',[(x,y,.7*s,.13,.13,1.5*s)],tm)
        for k in range(7):ball('lf',.62*s,lf,12,(1,1,.85),(x+R.uniform(-.5,.5)*s,y+R.uniform(-.4,.4)*s,(1.75+R.uniform(-.35,.55))*s))
    boxes('city',[(-66+i*3.3+R.uniform(-.4,.4),26+R.uniform(0,4),0,1.5+R.random(),1.5,2*R.uniform(1.2,5.2)) for i in range(29)],mat('ct',(.02,.022,.03),.9))
    fb=mat('fb',emit=(1,.72,.38),strength=0);B=ball('fire',1,fb,48,p=(-43,34,1));anim(B,D,lambda t:dict(s=max(.001,7*out((t-tl)/2.2)) if t>tl else .001));val(fb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],D,lambda t:(1.15+30*math.exp(-(t-tl)*2.2)) if t>tl else 0)
    fl_=light('SUN',(0,0,5),0,(1,.90,.74),.02,None);fl_.rotation_euler=(V((0,0,0))-V((-40,30,12))).to_track_quat('-Z','Y').to_euler();val(fl_.data,D,lambda t:16*math.exp(-(t-tl)*1.25) if t>tl else 0,'energy');f2=light('AREA',(-4,-9,5),0,(1,.85,.62),4,(0,0,1));val(f2.data,D,lambda t:1500*math.exp(-(t-tl)*1.35) if t>tl else 0,'energy')
    light('AREA',(5,-9,5),160,(.42,.55,1),5,(0,0,1));light('POINT',(0,-2.2,1.6),16,(1,.66,.32),.1)
    dm=mat('dst',(.40,.33,.25),1.);dm.blend_method='BLEND' if hasattr(dm,'blend_method') else None
    gm=mat('glass',(.75,.9,1),.05,.2,emit=(.7,.85,1),strength=.25);b=bmesh.new();v=[b.verts.new(q) for q in((-1,-.6,0),(.8,-.9,0),(.9,.7,.05),(-.3,1.,0))];b.faces.new(v);me=bpy.data.meshes.new('sh');b.to_mesh(me);b.free();me.materials.append(gm);G0=link(bpy.data.objects.new('sh',me));G0.hide_render=True
    for x,z in WX:
        for k in range(16):
            q=dup(G0);q.hide_render=False;px=x+R.uniform(-.2,.2);pz=z+R.uniform(-.28,.28);py=-1.25 if abs(x)>1 else -1.5;vx,vy,vz=R.uniform(-.8,1.2),-R.uniform(1.6,5.2),R.uniform(-.6,1.5);rx,ry=R.uniform(-14,14),R.uniform(-14,14);s_=R.uniform(.025,.085)
            anim(q,D,lambda t,px=px,py=py,pz=pz,vx=vx,vy=vy,vz=vz,rx=rx,ry=ry,s_=s_:(lambda a:dict(l=(px+vx*a,py+vy*a,max(.03,pz+vz*a-3.2*a*a)),r=((rx*a,ry*a,rx*.5*a) if pz+vz*a-3.2*a*a>.03 else (.05,.02,rx)),s=s_ if t>tb else .0001))(max(0,t-tb)))
    dust(D,(-3,-6,.2,3,-2.5,2.5),50,.006,1.5,v=.08);c0=look((3.7,-8.2,1.5),(-.2,0,1.45));c1=look((3.0,-7.6,1.5),(-.35,0,1.5));c2=look((2.4,-6.6,1.35),(-.35,0,1.45));cm=camera(D,[(0,c0),(tl,c1,'sm'),(tb,c2,'lin'),(D,look((2.2,-6.9,1.4),(-.3,0,1.4)),'lin')],30,f=None,sway=.002)
    for f in range(int(tb*FPS)+1,int(D*FPS)+3):
        a=.05*math.exp(-(f/FPS-tb)*3.2);cm.location=cm.location if 0 else None or cm.location;S.frame_set(f+1);l=cm.location.copy();cm.location=l+V((a*math.sin(f*2.9),0,a*math.cos(f*3.7)));cm.keyframe_insert('location',frame=f+1)
def desks44(rows=4,cols=11,sx=.98,sy=1.22):
    _,N=prop('SchoolDesk_01',(0,0,-50),tint=(.9,.75));dk=[o for o in N if o.type=='MESH'][0];out_=[]
    for r in range(rows):
        for c in range(cols):q=bpy.data.objects.new('q',dk.data);link(q);x,y=(c-(cols-1)/2)*sx,(r-(rows-1)/2)*sy;q.location=(x,y,0);q.rotation_euler=(dk.rotation_euler.x,0,0);out_.append((x,y))
    return out_
def S_window(D,K):
    """44 silhouettes at the tall windows, the glowing trail outside"""
    n=9;ww=1.12;H=2.5;out_=grid('sky',19,10.6,2,2,None,mat('sky',tex=f'{TEX}/trail.jpg',texemit=1.0));out_.location=(-.4,7,3.0);out_.rotation_euler=(PI/2,0,0)
    fl=grid('fl',14,9,2,2,None,pbr('wood_floor_worn',(6,4),(.45,.36,.30)));fl.location=(0,-2.5,0);wl=pbr('painted_plaster_wall',(3,1),(.10,.10,.10));wd=mat('fr',(.05,.04,.035),.6)
    boxes('wall',[(0,2.02,.42,14,.14,.84),(0,2.02,4.3,14,.14,2.0)]+[((i-n/2)*1.42,2.02,2.05,.30,.14,2.6) for i in range(n+1)],wd,.01);boxes('bars',[((i-(n-1)/2)*1.42,2.02,2.07,.045,.06,2.5) for i in range(n)]+[((i-(n-1)/2)*1.42,2.02,z,1.12,.06,.04) for i in range(n) for z in(1.45,2.07,2.69)],wd)
    light('AREA',(-.4,4.5,2.6),420,(1,.72,.48),4.5,(0,-3,0));light('AREA',(0,-5,3.2),26,(.35,.48,.9),4,(0,1,.8));km=mat('kid',(.03,.026,.024),.85,spec=.2);R=random.Random(8);k=0
    for row,cnt in((0,16),(1,15),(2,13)):
        for i in range(cnt):
            x=(i-(cnt-1)/2)*.62+R.uniform(-.06,.06);y=1.55-row*.46+R.uniform(-.06,.06);h=R.uniform(.98,1.2);E=child(km,(x,y,1.12*h),h,R.uniform(-.3,.3),R.random()<.5,True,R.randrange(3));ta=.05+R.random()*.9;b0=V(E.location)
            anim(E,D,lambda t,b0=b0,ta=ta:(lambda u:dict(l=b0+V((0,-3.4*(1-u),.035*abs(math.sin(u*13))*(1 if u<1 else 0)))))(sm((t-ta)/1.5)));k+=2
    print('children',k//2);dust(D,(-3,-2.5,.5,3,1.5,3),70,.006,1.6,v=.05);camera(D,[(0,look((1.5,-5.3,1.75),(.2,2,1.85))),(D,look((.35,-3.9,1.55),(0,2,1.95)),'sm')],30,f=2.8,focus=lambda t,p:1.6-p.y)
def S_desks(D,K):
    fl=grid('fl',18,14,2,2,None,pbr('wood_floor_worn',(7,6),(.42,.36,.32)));P=desks44();light('AREA',(-7,3,4),260,(.42,.55,1),3,(0,0,0));light('AREA',(6,-6,5),60,(1,.75,.5),3,(0,0,0));R=random.Random(6);gm=mat('glass',(.75,.9,1),.04,.3,emit=(.6,.8,1),strength=.12);b=bmesh.new();v=[b.verts.new(q) for q in((-1,-.6,0),(.8,-.9,0),(.9,.7,.1),(-.3,1.,0))];b.faces.new(v);me=bpy.data.meshes.new('sh');b.to_mesh(me);b.free();me.materials.append(gm)
    for i in range(900):o=link(bpy.data.objects.new('g',me));s_=R.uniform(.012,.05);o.scale=(s_,)*3;o.location=(R.uniform(-7,7),R.uniform(-4.5,4.5),.006);o.rotation_euler=(R.uniform(-.15,.15),R.uniform(-.15,.15),R.uniform(0,6))
    km=mat('kid',(.035,.033,.045),.85,spec=.25);w_=grid('bw',18,5,2,2,None,pbr('painted_plaster_wall',(5,1.4),(.30,.30,.30)));w_.location=(0,3.6,2.5);w_.rotation_euler=(PI/2,0,0)
    for j,(x,y) in enumerate(P):
        o=link(bpy.data.objects.new('cr',crouch(km)));o.location=(x+R.uniform(-.03,.03),y+.02,0);o.scale=(R.uniform(.92,1.04),)*3;o.rotation_euler=(0,0,R.uniform(-.2,.2));to=K['at']+(j%11)*.055+(j//11)*.13;L=light('POINT',(x,y+.10,.47),0,(1,.66,.28),.06);val(L.data,D,lambda t,to=to:8.5*sm((t-to)/.25),'energy')
    dust(D,(-4,-4,.6,4,3,3),60,.007,1.4,v=.05);camera(D,[(0,look((-2.6,-3.6,1.3),(-1.0,.0,.35))),(K['at']-.1,look((-1.2,-5.2,2.8),(-.2,.0,.2)),'sm'),(D,look((0,-8.3,6.2),(0,-.35,0)),'sm')],30,f=4,focus=lambda t,p:p.length)
def S_size(D,K):
    """true scale: 700 to 1 by volume of energy shown as area"""
    fl=grid('fl',60,60,2,2,None,mat('f',(.018,.018,.022),.18,bumpn=.03,scale=3));r0=.12;R1=r0*math.sqrt(700)
    def fire(n,e):
        m=mat(n);t=m.node_tree;b=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=2.4;x.inputs['Detail'].default_value=9;x.inputs['Distortion'].default_value=.6;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],x.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.34;r.color_ramp.elements[0].color=(.42,.035,.004,1);r.color_ramp.elements[1].position=.66;r.color_ramp.elements[1].color=(1,.72,.30,1);k=r.color_ramp.elements.new(.5);k.color=(1,.24,.03,1);t.links.new(x.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e;b.inputs['Base Color'].default_value=(0,0,0,1);return m
    a=ball('small',1,fire('f1',2.2),48);a.scale=(r0,)*3;a.location=(-2.2,-1.2,r0);l=light('POINT',(-2.2,-1.35,r0*2.6),5,(1,.5,.2),.1);B=ball('big',1,fire('f2',1.25),96);bx=V((1.6,3.2,0));T=K['big'];gr=lambda t:.001 if t<T else R1*(.04+.96*out((t-T)/1.7));anim(B,D,lambda t:dict(l=(bx.x,bx.y,gr(t)*.93),s=gr(t),r=(0,0,t*.12)));L=light('AREA',(.2,-1.4,2.5),0,(1,.45,.16),3,(-1,-6,0));val(L.data,D,lambda t:260*sm((t-T)/.9),'energy');dust(D,(-3,-3,.1,3,1,3),70,.006,2.,v=.08)
    c0=look((-2.0,-2.5,.42),(-2.15,-1.2,.16));c1=look((-1.95,-2.65,.44),(-2.1,-1.2,.2));c2=look((-1.0,-11.2,1.7),(-.05,1.2,2.75));camera(D,[(0,c0),(T-.1,c1),(T+1.45,c2,'io'),(D,look((-.9,-11.0,1.75),(0,1.2,2.8)))],30,f=4,focus=lambda t,p:max(.4,-1.2-p.y))
def S_name(D,K):
    table(tint=(.36,.30,.28));deskprops();desklight(9);dust(D,(-.3,-.3,.05,.4,.3,.4),60,.0007,2.5,v=.01);P=photo('trailp',.24,16/9,still=True,seed=4);P.location=(0,.045,.001);P.rotation_euler=(0,0,.045);L=paper('lab_yulia',.235,.044,curl=.0007);drop(L,D,K['at'],(.005,-.062,.006),-.02,h=.14,dx=(.04,-.14),spin=-.3);L2=paper('lab_teacher',.085,.024,curl=.0005);drop(L2,D,K['sub'],(-.07,-.103,.007),.03,h=.10,dx=(.04,-.12),spin=.4);camera(D,[(0,look((-.08,-.36,.36),(0,.0,0))),(D,look((.0,-.25,.29),(.0,-.012,0)),'sm')],35,f=5.6)
SC_={k[2:]:v for k,v in list(globals().items()) if k.startswith('S_')}
if __name__=='__main__':
    n,kj,TEX,w,h,spp,fr,O=sys.argv[1:9];w,h,spp=int(w),int(h),int(spp);K=json.load(open(kj))[n];D=K['D'];random.seed(1);reset(w,h,spp);SC_[n](D,K)
    for a in bpy.data.actions:
        try:cs=a.fcurves
        except Exception:cs=[c for l in a.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
        for c in cs:
            for p in c.keyframe_points:p.interpolation='LINEAR'
    import time
    F=range(*map(int,fr.split(':'))) if ':' in fr else [int(float(x)*FPS)+1 for x in fr.split(',')]
    for f in F:
        if f>round(D*FPS):break
        t=time.time();tick(f);S.frame_set(f);S.render.filepath=f'{O}/{n}_{f:04d}.jpg';bpy.ops.render.render(write_still=True);print('RT',n,f,round(time.time()-t,1),flush=True)
