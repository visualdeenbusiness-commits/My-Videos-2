from lib import *
import lib
BONES=json.load(open(R+'/bones.json')) if __import__('os').path.exists(R+'/bones.json') else None
def append(blend,names=None,skip=()):
    with bpy.data.libraries.load(f'{R}/{blend}',link=False) as (a,b): b.objects=[n for n in a.objects if (names is None or n in names) and n not in skip]
    for o in b.objects: link(o)
    return b.objects
class Diver:
    def __init__(s):
        obs=append('body.blend'); s.rig=[o for o in obs if o.type=='ARMATURE'][0]; s.obs=obs
        for o in obs:
            if o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
        s.rest={b.name:(b.matrix_local.to_quaternion(),(b.tail_local-b.head_local).normalized(),b.parent.name if b.parent else None) for b in s.rig.data.bones}
        for p in s.rig.pose.bones: p.rotation_mode='QUATERNION'
        s.rot={}
    def reset(s): s.rot={}
    def x(s,b,deg,ax=(1,0,0)): s.rot[b]=Quaternion(ax,math.radians(deg))@s.rot.get(b,Quaternion())
    def acc(s,b):
        q=Quaternion(); ch=[]
        while b: ch.append(b); b=s.rest[b][2]
        for c in reversed(ch): q=q@s.rot.get(c,Quaternion())
        return q
    def point(s,b,d,child=None,twist=0):
        par=s.rest[b][2]; Qp=s.acc(par) if par else Quaternion(); d0=s.rest[b][1]; t=Qp.inverted()@V(d).normalized(); s.rot[b]=Quaternion(t,math.radians(twist))@d0.rotation_difference(t)
    def apply(s,loc=(0,0,0),rot=(0,0,0),pivot=(0,0,1.0)):
        for p in s.rig.pose.bones:
            q=s.rot.get(p.name)
            B=s.rest[p.name][0]; p.rotation_quaternion=(B.inverted()@q@B) if q else Quaternion()
        E=Euler([math.radians(a) for a in rot],'XYZ').to_matrix().to_4x4(); s.rig.matrix_world=Matrix.Translation(loc)@E@Matrix.Translation(-V(pivot)); bpy.context.view_layer.update()
    def world(s,b,tail=False):
        p=s.rig.pose.bones[b]; return s.rig.matrix_world@(p.tail if tail else p.head)
    def swim(s,t,amp=1,arms='trail',look=-40,rate=.55):
        "flutter kick; rest body stands facing -Y. +X rotation moves legs back"
        s.reset(); ph=t*rate*2*math.pi
        for sd,o in (('L',0),('R',math.pi)):
            a=math.sin(ph+o); s.x('upperleg01.'+sd,8+17*a*amp); s.x('lowerleg01.'+sd,16+15*math.sin(ph+o-1.1)*amp); s.x('foot.'+sd,48+12*math.sin(ph+o-1.7)*amp); s.x('fin1.'+sd,16*math.sin(ph+o-2.2)*amp); s.x('fin2.'+sd,22*math.sin(ph+o-2.7)*amp)
            sx=1 if sd=='L' else -1
            if arms=='trail': s.point('upperarm01.'+sd,(sx*.42,-.18,-.9)); s.point('lowerarm01.'+sd,(sx*.12,-.42,-.9)); 
            elif arms=='reach': s.point('upperarm01.'+sd,(sx*.38,-.55,.62)); s.point('lowerarm01.'+sd,(-sx*.10,-.30,.95))
            elif arms=='fold': s.point('upperarm01.'+sd,(sx*.35,-.45,-.8)); s.point('lowerarm01.'+sd,(-sx*.55,-.75,.2))
        s.x('spine03',-3+2*math.sin(ph)); s.x('spine01',-5); 
        for n in ('neck01','neck02','head'): s.x(n,look/3)
    def fingers(s,deg,sd='LR'):
        for k in sd:
            for f in '2345':
                for j in '123':
                    b=f'finger{f}-{j}.{k}'; d=s.rest[b][1]; pn=V((-1 if k=='L' else 1,0,-.3)); ax=d.cross(pn).normalized(); s.rot[b]=Quaternion(ax,math.radians(deg))
def surface(size=400,seed=0,bright=3.0,center=(0,0),spread=26,m=None,col=(.45,.85,.80)):
    "underside of the sea: bright rippled window straight above"
    m=bpy.data.materials.new('surf'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); nt.links.new(g.outputs['Position'],mp.inputs[0]); mp.name='move'
    n1=N(nt,'ShaderNodeTexNoise'); n1.noise_dimensions='4D'; n1.inputs['Scale'].default_value=.42; n1.inputs['Detail'].default_value=4; n1.inputs['Distortion'].default_value=.9; n1.name='w1'; nt.links.new(mp.outputs[0],n1.inputs[0])
    r=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',n1.outputs[0],.5)); r=math_(nt,'POWER',math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',1.0,math_(nt,'MULTIPLY',r,5.2)),0.0),3.0); r=math_(nt,'ADD',math_(nt,'MULTIPLY',r,1.3),.22)
    s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Incoming'],s.inputs[0]); up=math_(nt,'ABSOLUTE',s.outputs[2]); f=math_(nt,'POWER',up,3.0)
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); nt.links.new(math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',r,f),bright),em.inputs[1]); nt.links.new(em.outputs[0],o.inputs[0]); fogged(m,em.outputs[0]); m['fogdone']=1
    p=mesh('surface',[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)],[(0,1,2,3)],m,False); p.visible_shadow=False; p.visible_diffuse=False; p.visible_glossy=True
    return n1.inputs['W']
def shafts(n,area,top,length,col=(.35,.85,.8),power=.05,seed=3,tilt=(.12,.05),w=(.3,1.4)):
    "soft light shafts as crossed additive sheets"
    m=bpy.data.materials.new('shaft'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); tc=nt.nodes.new('ShaderNodeTexCoord'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],s.inputs[0])
    a=math_(nt,'POWER',math_(nt,'SINE',math_(nt,'MULTIPLY',s.outputs[0],math.pi)),2.0); b=math_(nt,'POWER',s.outputs[1],1.4); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='pw'; cd=nt.nodes.new('ShaderNodeCameraData'); fo=math_(nt,'EXPONENT',math_(nt,'MULTIPLY',cd.outputs['View Distance'],-lib.MURK['k']*.7))
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); nt.links.new(math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',a,b),at.outputs['Fac']),fo),em.inputs[1]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs[0]); m['fogdone']=1
    rng=random.Random(seed); out=[]
    for i in range(n):
        x=rng.uniform(*area[0]); y=rng.uniform(*area[1]); ww=rng.uniform(*w)
        me=bpy.data.meshes.new('sh'); L=length*rng.uniform(.7,1.1); dx,dy=tilt[0]*L,tilt[1]*L
        me.from_pydata([(-ww*2.2+dx,0+dy,-L),(ww*2.2+dx,0+dy,-L),(ww,0,0),(-ww,0,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
        for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[k].uv=c
        me.materials.append(m); ob=link(bpy.data.objects.new('sh',me)); ob.location=(x,y,top); ob['pw']=power*rng.uniform(.4,1.2); ob['p0']=ob['pw']; ob['ph']=rng.uniform(0,6.28); ob.visible_shadow=False; ob.visible_diffuse=False; ob.visible_glossy=False; out.append(ob)
    def upd(t,camloc):
        for o in out: d=V(camloc)-o.location; o.rotation_euler=(0,0,math.atan2(d.y,d.x)+math.pi/2); o['pw']=o['p0']*(.6+.4*math.sin(t*.9+o['ph'])); o.update_tag()
    return upd
def seamat(col=(.004,.010,.012),rough=.06,scale=1.0):
    m=bpy.data.materials.new('sea'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['IOR'].default_value=1.33; tc=nt.nodes.new('ShaderNodeNewGeometry'); prev=None; W=[]
    for sc,st,d in ((.18,.5,.6),(.9,.35,.12),(4.5,.22,.02)):
        n=N(nt,'ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=sc*scale; n.inputs['Detail'].default_value=3; nt.links.new(tc.outputs['Position'],n.inputs[0]); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=d; nt.links.new(n.outputs[0],bp.inputs['Height']); W.append((n.inputs['W'],sc))
        if prev: nt.links.new(prev,bp.inputs['Normal'])
        prev=bp.outputs[0]
    nt.links.new(prev,b.inputs['Normal']); m['W']=1
    def upd(t):
        for w,s in W: w.default_value=t*(.12+.10*s)
    return m,upd
def motes(n,c,r,seed=2,a=.0012,b=.0045,col=(.5,.7,.62),e=.25):
    m=mat('mote',col,.8); bn=m.node_tree.nodes['Principled BSDF']; bn.inputs['Emission Color'].default_value=(*col,1); bn.inputs['Emission Strength'].default_value=e
    return particles(n,[(c[i]-r[i],c[i]+r[i]) for i in range(3)],m,a,b,seed)
