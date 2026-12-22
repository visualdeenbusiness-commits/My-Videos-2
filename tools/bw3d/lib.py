import bpy, math, sys, json, random, numpy as np
from mathutils import Vector as V, Matrix, Euler, Quaternion
import os as _o
R=_o.path.dirname(_o.path.abspath(__file__))
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if a.startswith('i_'):
            n.inputs[a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def math_(nt,op,a,b=None,clamp=False):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,x in enumerate((a,b)):
        if x is None: continue
        if hasattr(x,'links') or isinstance(x,bpy.types.NodeSocket): nt.links.new(x,n.inputs[i])
        else: n.inputs[i].default_value=x
    return n.outputs[0]
# ---- murk: cheap water haze. colour depends on view direction, amount on distance ----
MURK=dict(k=.12,top=(.10,.34,.34),mid=(.012,.075,.085),low=(.001,.008,.012),z0=-.35,z1=.75,gain=1.0)
def fog_colour(nt,vec_out,sign=1):
    s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vec_out,s.inputs[0])
    z=math_(nt,'MULTIPLY',s.outputs[2],sign); m=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(z,m.inputs[0]); m.inputs[1].default_value=MURK['z0']; m.inputs[2].default_value=MURK['z1']
    r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(m.outputs[0],r.inputs[0]); r.color_ramp.interpolation='EASE'
    e=r.color_ramp.elements; e[0].color=(*MURK['low'],1); e[1].color=(*MURK['top'],1); x=e.new(.42); x.color=(*MURK['mid'],1); return r.outputs[0]
def fogged(mat,shader_out,k=None):
    nt=mat.node_tree; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    g=nt.nodes.new('ShaderNodeNewGeometry'); col=fog_colour(nt,g.outputs['Incoming'],-1)
    em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(col,em.inputs[0]); em.inputs[1].default_value=MURK['gain']
    cd=nt.nodes.new('ShaderNodeCameraData'); d=math_(nt,'MULTIPLY',cd.outputs['View Distance'],-(k or MURK['k'])); t=math_(nt,'EXPONENT',d); f=math_(nt,'SUBTRACT',1.0,t)
    lp=nt.nodes.new('ShaderNodeLightPath'); f=math_(nt,'MULTIPLY',f,lp.outputs['Is Camera Ray'])
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f,mx.inputs[0]); nt.links.new(shader_out,mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,bump=None,fog=False,spec=.5,sss=0,var=None,coat=0,caus=0,rest=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.004,.002)
    tc=nt.nodes.new('ShaderNodeTexCoord'); TC=tc.outputs['Object']
    if rest: at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; TC=at.outputs['Vector']
    if var:  # (colour2, scale, contrast lo, hi)
        n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=var[1]; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65; nt.links.new(TC,n.inputs[0])
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=var[2]; r.color_ramp.elements[1].position=var[3]; r.color_ramp.elements[0].color=(*col,1); r.color_ramp.elements[1].color=(*var[0],1); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
        rr=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(n.outputs[0],rr.inputs[0]); rr.inputs[1].default_value=.3; rr.inputs[2].default_value=.7; rr.inputs[3].default_value=max(.03,rough-.15); rr.inputs[4].default_value=min(1,rough+.2); nt.links.new(rr.outputs[0],b.inputs['Roughness'])
    if bump:
        prev=None
        for sc,st in bump:
            n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=6; nt.links.new(TC,n.inputs[0])
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.02; nt.links.new(n.outputs[0],bp.inputs['Height'])
            if prev: nt.links.new(prev,bp.inputs['Normal'])
            prev=bp.outputs[0]
        nt.links.new(prev,b.inputs['Normal'])
    m['shader']=1
    if fog: fogged(m,b.outputs[0])
    return m
def refog(k=None):
    "wrap every material already in the file with murk"
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('fogdone'): continue
        out=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL']
        if not out or not out[0].inputs[0].links: continue
        fogged(m,out[0].inputs[0].links[0].from_socket,k); m['fogdone']=1
def world(fn=None,col=(0,0,0),strength=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
    if fn: fn(nt,bg)
def murk_world(ambient=.6):
    def f(nt,bg):
        tc=nt.nodes.new('ShaderNodeTexCoord'); c=fog_colour(nt,tc.outputs['Generated']); nt.links.new(c,bg.inputs[0])
        lp=nt.nodes.new('ShaderNodeLightPath'); mr=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); mr.inputs[3].default_value=ambient; mr.inputs[4].default_value=MURK['gain']; nt.links.new(mr.outputs[0],bg.inputs[1])
    world(f)
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,vs,fs,m=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=link(bpy.data.objects.new(name,me))
    if m: me.materials.append(m)
    return o
def light(kind,loc,energy,col=(1,1,1),size=1,target=None,**k):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=col
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    for a,b in k.items(): setattr(l,a,b)
    o=link(bpy.data.objects.new('l',l)); o.location=loc
    if target is not None: o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(loc,tgt,lens=35,dof=None,f=2.8,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_width=36; c.clip_end=5000; o=link(bpy.data.objects.new('c',c)); bpy.context.scene.camera=o; aim(o,loc,tgt,roll)
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    return o
def aim(o,loc,tgt,roll=0):
    o.location=loc; q=(V(tgt)-V(loc)).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Quaternion((0,0,1),roll)
def lerp(a,b,u): return a+(b-a)*u
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def lv(a,b,u): return V(a).lerp(V(b),u)
def tube(name,pts,r,m,seg=12,ribs=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_endpoint_u=True; s.order_u=min(4,len(pts)); s.resolution_u=seg
    if ribs:
        cu.bevel_depth=0; 
    o=link(bpy.data.objects.new(name,cu)); cu.materials.append(m); return o
def hose(name,pts,r,m,pitch=.012):
    "corrugated breathing hose as real rings"
    P=[V(p) for p in pts]
    def cr(u):
        n=len(P)-1; i=min(n-1,int(u*n)); t=u*n-i; p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(n,i+2)]
        return .5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
    L=sum((cr((i+1)/60)-cr(i/60)).length for i in range(60)); k=int(L/pitch)*4; vs=[];fs=[];S=16
    for i in range(k+1):
        c=cr(i/k); d=(cr(min(1,i/k+.01))-cr(max(0,i/k-.01))).normalized(); a=d.orthogonal().normalized() if i==0 else (a-d*a.dot(d)).normalized(); b=d.cross(a); rr=r*(1+.16*math.cos(i*math.pi/2))
        for j in range(S): t=2*math.pi*j/S; vs.append(c+(a*math.cos(t)+b*math.sin(t))*rr)
    for i in range(k):
        for j in range(S): fs.append((i*S+j,i*S+(j+1)%S,(i+1)*S+(j+1)%S,(i+1)*S+j))
    return mesh(name,vs,fs,m)
def particles(n,box,m,rmin=.001,rmax=.004,seed=1):
    rng=np.random.default_rng(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); p=bpy.context.object; p.data.materials.append(m); obs=[p]
    vs=[];fs=[]; base=[tuple(v.co) for v in p.data.vertices]; bf=[tuple(f.vertices) for f in p.data.polygons]; bpy.data.objects.remove(p)
    for i in range(n):
        c=[rng.uniform(a,b) for a,b in box]; r=rng.uniform(rmin,rmax)*rng.uniform(.5,1); k=len(vs); s=rng.uniform(.5,1.3,3)
        vs+=[(c[0]+v[0]*r*s[0],c[1]+v[1]*r*s[1],c[2]+v[2]*r*s[2]) for v in base]; fs+=[tuple(q+k for q in f) for f in bf]
    return mesh('parts',vs,fs,m)
def setup(w=1280,h=536,spp=24,bounces=3,fps=24):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.max_bounces=bounces; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.fps=fps; s.render.use_persistent_data=True; s.render.use_motion_blur=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='PNG'; s.render.threads_mode='FIXED'; s.render.threads=2
def shoot(name,frames,update,total):
    "render given frame numbers; update(u,t,f) poses the scene"
    import os,time
    s=bpy.context.scene; os.makedirs(f'{R}/fr/{name}',exist_ok=True)
    for f in frames:
        p=f'{R}/fr/{name}/{f:04d}.png'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        s.cycles.seed=f; update(f/max(1,total-1),f/24,f); s.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print('FR',name,f,round(time.time()-t,1),flush=True)
def main(name,sec,build,update,w=1280,h=536,spp=24):
    "python3 shot.py still 0.1,0.5 | render [k n]"
    tot=int(round(sec*24)); a=sys.argv
    build(); setup(w,h,spp)
    if a[1]=='still': shoot(name+'_st',[int(float(x)*(tot-1)) for x in a[2].split(',')],update,tot)
    else:
        k,n=(int(a[2]),int(a[3])) if len(a)>3 else (0,1); shoot(name,[f for f in range(tot) if f%n==k],update,tot)
