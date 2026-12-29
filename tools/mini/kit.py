"""Handmade miniature kit: whittled wooden people, plaster houses, painted boards. Blender/Cycles, all from code."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=24
S=None; C=None; MATS={}; FOG={}; FOGN=[]
def reset(w,h,spp):
    global S,C
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); FOG.clear(); FOGN.clear()
    S=bpy.context.scene; C=S.collection
    S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transparent_max_bounces=8; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False
    c.use_fast_gi=False
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.fps=FPS; S.render.use_persistent_data=True
    S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True
    return S
def world(col,st=1): 
    b=S.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st; return b
def fog(col,d0,d1,amt):   # set before making materials
    FOG.update(col=col,d0=d0,d1=d1,amt=amt)
# ---------- materials
def _new(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
def _out(nt,sh,foggy=True):
    o=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links.new
    if FOG and foggy:
        cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=FOG['d0']; mr.inputs[2].default_value=FOG['d1']; mr.inputs[4].default_value=FOG['amt']; FOGN.append(mr); L(cd.outputs['View Distance'],mr.inputs[0])
        lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L(mr.outputs[0],mu.inputs[0]); L(lp.outputs['Is Camera Ray'],mu.inputs[1])
        e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG['col'],1); mx=nt.nodes.new('ShaderNodeMixShader'); L(mu.outputs[0],mx.inputs[0]); L(sh,mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
    L(sh,o.inputs[0])
def paint(name,col,rough=.62,var=.16,chip=.0,wood=(.30,.16,.075),bump=.25,scale=6.,stripe=None,sheen=0):
    """hand-painted surface: brushy colour change, small bumps, optional chips showing wood"""
    if name in MATS: return MATS[name]
    m,nt=_new(name); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=scale; n1.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n1.inputs['Vector'])
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*col,1); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-var*1.4; mr.inputs[4].default_value=1+var; L(n1.outputs[0],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value'])
    out=hs.outputs[0]
    if stripe:
        sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); ma=N('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=stripe[1]; L(sp.outputs[stripe[2] if len(stripe)>2 else 0],ma.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='FRACT'; L(ma.outputs[0],fr.inputs[0]); lt=N('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=stripe[3] if len(stripe)>3 else .35; L(fr.outputs[0],lt.inputs[0])
        mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(lt.outputs[0],mx.inputs[0]); L(out,mx.inputs[6]); mx.inputs[7].default_value=(*stripe[0],1); out=mx.outputs[2]
    if chip>0:
        n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*2.6; n2.inputs['Detail'].default_value=8; n2.inputs['Roughness'].default_value=.7; L(tc.outputs['Object'],n2.inputs['Vector'])
        gm=N('ShaderNodeNewGeometry'); ad=N('ShaderNodeMath'); ad.operation='ADD'; pt=N('ShaderNodeMapRange'); pt.inputs[1].default_value=.5; pt.inputs[2].default_value=.62; pt.inputs[4].default_value=.22; L(gm.outputs['Pointiness'],pt.inputs[0]); L(n2.outputs[0],ad.inputs[0]); L(pt.outputs[0],ad.inputs[1])
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.74-chip; r.inputs[2].default_value=.76-chip; L(ad.outputs[0],r.inputs[0])
        mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(r.outputs[0],mx.inputs[0]); L(out,mx.inputs[6]); mx.inputs[7].default_value=(*wood,1); out=mx.outputs[2]
    b=N('ShaderNodeBsdfPrincipled'); L(out,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    n3=N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=scale*5; n3.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n3.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L(n3.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    _out(nt,b.outputs[0]); MATS[name]=m; return m
def wood(name,col=(.36,.19,.09),dark=(.16,.075,.03),scale=3.,rough=.5,stretch=(1,1,.12)):
    if name in MATS: return MATS[name]
    m,nt=_new(name); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Object'],mp.inputs[0])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale*4; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=1.2; L(mp.outputs[0],n.inputs['Vector'])
    cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[0].color=(*dark,1); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(*col,1); L(n.outputs[0],cr.inputs[0])
    b=N('ShaderNodeBsdfPrincipled'); L(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.3; bp.inputs['Distance'].default_value=.02; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    _out(nt,b.outputs[0]); MATS[name]=m; return m
def emit(name,col,st,foggy=False):
    if name in MATS: return MATS[name]
    m,nt=_new(name); e=nt.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; _out(nt,e.outputs[0],foggy); MATS[name]=m; return m
def estr(m): return m.node_tree.nodes['E'].inputs[1]
# ---------- mesh helpers
def mesh(name,V,F,mat=None,smooth=False,loc=(0,0,0),rot=(0,0,0),sc=1,parent=None,bevel=0,seg=2):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.validate(); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    if mat: me.materials.append(mat)
    o.location=loc; o.rotation_euler=rot; o.scale=(sc,sc,sc) if not hasattr(sc,'__len__') else sc
    if parent: o.parent=parent
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.3
    return o
def inst(o,loc,rot=(0,0,0),sc=1,parent=None):
    n=o.copy(); C.objects.link(n); n.location=loc; n.rotation_euler=rot; n.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; n.parent=parent; return n
def empty(loc=(0,0,0),rot=(0,0,0),sc=1,parent=None):
    e=bpy.data.objects.new('e',None); C.objects.link(e); e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3; e.parent=parent; return e
def lathe(prof,seg,jit=0,seed=0,close=True,fold=0,nf=7,flat=1.0):
    """prof=[(r,z)...]; hand-cut look from jitter"""
    r=random.Random(seed); V=[];F=[]
    for k,(R,z) in enumerate(prof):
        for i in range(seg):
            a=2*math.pi*(i+(.5 if k%2 else 0)*.35)/seg; q=R*(1+fold*math.cos(nf*a+seed)*(1-k/len(prof)))*(1+r.uniform(-jit,jit)); V.append((q*math.cos(a),q*math.sin(a)*flat,z+r.uniform(-jit,jit)*.25))
    n=len(prof)
    for k in range(n-1):
        for i in range(seg): j=(i+1)%seg; F.append((k*seg+i,k*seg+j,(k+1)*seg+j,(k+1)*seg+i))
    if close: F.append(tuple(range(seg-1,-1,-1))); F.append(tuple((n-1)*seg+i for i in range(seg)))
    return V,F
def box(w,d,h,n=1,jit=0,seed=0,z0=0,taper=0):
    """subdivided box with slightly uneven sides"""
    r=random.Random(seed); 
    V=[];F=[];idx={}
    def v(i,j,k):
        key=(i,j,k)
        if key not in idx:
            x,y,z=(i/n-.5),(j/n-.5),k/n; s=1-taper*z; p=Vector((x*w*s,y*d*s,z0+z*h)); 
            if jit: p+=Vector((noise.noise(p*.9+Vector((seed,0,0))),noise.noise(p*.9+Vector((0,seed,9))),.5*noise.noise(p*.9+Vector((5,0,seed)))))*jit
            idx[key]=len(V); V.append(p)
        return idx[key]
    for a in range(n):
        for b in range(n):
            F+= [(v(a,b,0),v(a,b+1,0),v(a+1,b+1,0),v(a+1,b,0)),(v(a,b,n),v(a+1,b,n),v(a+1,b+1,n),v(a,b+1,n)),
                 (v(a,0,b),v(a+1,0,b),v(a+1,0,b+1),v(a,0,b+1)),(v(a,n,b),v(a,n,b+1),v(a+1,n,b+1),v(a+1,n,b)),
                 (v(0,a,b),v(0,a,b+1),v(0,a+1,b+1),v(0,a+1,b)),(v(n,a,b),v(n,a+1,b),v(n,a+1,b+1),v(n,a,b+1))]
    return V,F
def ico(R,sub=2,jit=0,seed=0,sq=(1,1,1)):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=R); r=random.Random(seed)
    V=[(v.co.x*sq[0]*(1+r.uniform(-jit,jit)),v.co.y*sq[1]*(1+r.uniform(-jit,jit)),v.co.z*sq[2]*(1+r.uniform(-jit,jit))) for v in b.verts]; F=[[v.index for v in f.verts] for f in b.faces]; b.free(); return V,F
def tube(p,q,r0,r1,seg=8,jit=0,seed=0):
    p,q=Vector(p),Vector(q); L=(q-p).length; V,F=lathe([(r0,0),((r0+r1)/2*1.02,L/2),(r1,L)],seg,jit,seed); R=(q-p).to_track_quat('Z','Y').to_matrix(); return [R@Vector(v)+p for v in V],F
def join(*parts):
    V=[];F=[]
    for v,f in parts: o=len(V); V+=list(v); F+=[tuple(i+o for i in g) for g in f]
    return V,F
def grid(w,d,nx,ny,fn):
    V=[];F=[]
    for j in range(ny+1):
        for i in range(nx+1): x=(i/nx-.5)*w; y=(j/ny-.5)*d; V.append((x,y,fn(x,y)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    return V,F
def T(parts,loc=(0,0,0),rot=(0,0,0),sc=1):
    M=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()@Matrix.Scale(sc,4); return [M@Vector(v) for v in parts[0]],parts[1]
# ---------- people (no faces)
SKIN=dict(a=(.50,.28,.15),b=(.38,.20,.10),c=(.60,.37,.21))
class Fig: pass
def person(loc,yaw,robe=(.55,.42,.28),cloak=None,head='turban',hcol=(.80,.76,.68),skin='a',beard=(.05,.03,.02),pose='stand',seed=1,sc=1.,stripe=None,belt=(.25,.10,.05)):
    """~1.62 tall when standing. +Y is the way he looks."""
    f=Fig(); f.root=empty(loc,(0,0,yaw),sc); rn=random.Random(seed); J=.035
    key='%.2f%.2f%.2f'%robe; mr=paint('robe'+key+str(bool(stripe)),robe,.7,.14,.045,stripe=stripe,scale=5); mh=paint('skin'+skin,SKIN[skin],.5,.08,0,scale=7,bump=.12); mc=paint('hc%.2f%.2f%.2f'%hcol,hcol,.75,.1,.02)
    f.body=empty(parent=f.root)
    if pose=='stand':
        P=[(.30,.0),(.31,.05),(.275,.35),(.235,.68),(.215,.86),(.235,1.05),(.235,1.16),(.17,1.27),(.085,1.33)]; sh=1.17
        mesh('body',*lathe(P,13,J,seed,fold=.07,flat=.78),mr,parent=f.body,bevel=.012)
        mesh('belt',*lathe([(.232,.80),(.242,.82),(.240,.88),(.230,.90)],13,.01,seed,flat=.80),paint('belt%.2f'%belt[0],belt,.7,.1,.05),parent=f.body,bevel=.008)
        for s in (-1,1): mesh('foot',*T(ico(.075,2,.05,seed,(.75,1.5,.5)),(s*.1,.16,.035)),paint('sandal',(.14,.07,.035)),parent=f.body)
        zh=1.33
    else:   # sitting on the ground, legs folded under the robe
        P=[(.43,.0),(.46,.07),(.42,.18),(.27,.27),(.225,.42),(.235,.58),(.235,.68),(.17,.79),(.085,.85)]; sh=.69
        mesh('body',*lathe(P,13,J,seed,fold=.05,flat=.86),mr,parent=f.body,bevel=.012)
        for s in (-1,1): mesh('knee',*T(ico(.17,2,.05,seed+s,(1.25,1.1,.62)),(s*.26,.22,.10)),mr,parent=f.body,bevel=.008)
        zh=.85
    if cloak:
        mk=paint('ck%.2f%.2f%.2f'%cloak,cloak,.78,.13,.045,scale=5); V,F=lathe([(r*1.13+.012,z+.01) for r,z in P[1:8]],13,J,seed+5,close=False,fold=.09,flat=.82 if pose=='stand' else .9)
        n=13; keep=[g for g in F if not all(V[i][1]>.05 and abs(V[i][0])<.15 for i in g)]; o=mesh('cloak',V,keep,mk,parent=f.body); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.022; b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=1
        ma=mk
    else: ma=mr
    f.neck=empty((0,0,zh),parent=f.body)
    mesh('neckm',*lathe([(.075,-.05),(.068,.06)],9),mh,parent=f.neck)
    H=empty((0,.012,.148),sc=.87,parent=f.neck); f.head=f.neck
    mesh('head',*ico(.148,3,.012,seed,(.90,.98,1.12)),mh,parent=H,smooth=False)
    if beard and head!='scarf':
        V,F=ico(.135,3,.03,seed+3,(.93,.95,.95)); V=[Vector(v)+Vector((0,.022,-.055)) for v in V]; F=[g for g in F if max(V[i].z for i in g)<-.035]; o=mesh('beard',V,F,paint('beard%.2f'%beard[0],beard,.8,.2,0,scale=12,bump=.5),parent=H); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.03; sd.offset=1
    if head=='turban':
        for i,(z,R,rr) in enumerate([(.055,.135,.052),(.105,.120,.055),(.150,.085,.050)]):
            V=[];F=[];a,b=18,7
            for u in range(a):
                for w in range(b):
                    A=2*math.pi*u/a; B=2*math.pi*w/b; q=R+rr*math.cos(B)*(1+rn.uniform(-.1,.1)); V.append((q*math.cos(A),q*math.sin(A)*1.04,z+rr*.8*math.sin(B)+.018*math.sin(A*1+i*2.1)))
            for u in range(a):
                for w in range(b): F.append((u*b+w,((u+1)%a)*b+w,((u+1)%a)*b+(w+1)%b,u*b+(w+1)%b))
            mesh('tb',V,F,mc,parent=H,bevel=.004,seg=1)
        mesh('tbt',*T(ico(.085,2,.04,seed,(1,1,.6)),(0,0,.16)),mc,parent=H)
    elif head=='cloth':   # draped head cloth with a cord
        V,F=lathe([(.275,-.30),(.255,-.22),(.225,-.12),(.200,-.05),(.182,.02),(.166,.085),(.135,.150),(.07,.192),(.012,.2)],26,.012,seed,close=False,fold=.09,nf=6)
        keep=[g for g in F if not (abs(math.atan2(sum(V[i][0] for i in g),sum(V[i][1] for i in g)))<.88 and sum(V[i][2] for i in g)/4<.045)]; o=mesh('gh',V,keep,mc,parent=H); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.016
        mesh('cord',*lathe([(.172,.078),(.182,.09),(.170,.106)],16,.01,seed,close=False),paint('cord',(.05,.035,.03)),parent=H)
    elif head=='scarf':
        V,F=lathe([(.31,-.34),(.285,-.26),(.245,-.18),(.205,-.12),(.186,-.06),(.180,.0),(.174,.05),(.160,.10),(.135,.150),(.08,.190),(.012,.2)],28,.010,seed,close=False,fold=.05,nf=5)
        keep=[g for g in F if not ((math.atan2(sum(V[i][0] for i in g),sum(V[i][1] for i in g))/.62)**2+((sum(V[i][2] for i in g)/4+.02)/.098)**2<1)]; o=mesh('sc',V,keep,mc,parent=H); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.018
        mesh('wrap',*T(ico(.155,2,.03,seed,(1.08,.92,.72)),(0,.028,-.145)),mc,parent=H)
    elif head=='hair':
        V,F=ico(.158,3,.045,seed,(.93,1.0,1.10)); F=[g for g in F if min(V[i][2] for i in g)>.045 or (max(V[i][1] for i in g)<.01 and min(V[i][2] for i in g)>-.07)]; o=mesh('hair',V,F,paint('hairm',(.035,.022,.016),.7,.2,0,scale=14,bump=.5),parent=H); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.018; sd.offset=1
    f.arm={}; f.fore={}
    for s in (-1,1):
        A=empty((s*.215,0,sh),parent=f.body); mesh('up',*lathe([(.088,.03),(.092,-.03),(.082,-.20),(.086,-.30)][::-1],9,.04,seed+s),ma,parent=A,bevel=.008)
        B=empty((0,0,-.28),parent=A); mesh('fo',*lathe([(.080,.04),(.088,-.10),(.100,-.235)][::-1],9,.05,seed+s+7),ma,parent=B,bevel=.008); mesh('hand',*T(ico(.055,2,.05,seed,(.75,.95,1.35)),(0,.0,-.285)),mh,parent=B)
        f.arm[s]=A; f.fore[s]=B; A.rotation_euler=(.10,-s*.10,0); B.rotation_euler=(.25,0,0)
        if pose!='stand': A.rotation_euler=(.55,-s*.12,0); B.rotation_euler=(.75,0,s*.45)
    f.seed=seed; return f
# ---------- buildings
def plaster(i=0):
    c=[(.56,.38,.23),(.62,.44,.28),(.50,.33,.20),(.66,.50,.34),(.58,.36,.22)][i%5]; return paint('pl%d'%(i%5),c,.9,.20,0,scale=1.6,bump=.55)
def window(par,x,y,z,yaw,w=.42,h=.58,lit=None):
    e=empty((x,y,z),(0,0,yaw),parent=par); fr=wood('frame',(.24,.12,.055),(.10,.045,.02))
    mesh('hole',*box(w,.03,h,z0=-h/2),lit or paint('dark',(.012,.010,.012),.9),loc=(0,-.005,0),parent=e)
    P=[T(box(w+.14,.09,.07,2,.012,3),(0,-.02,h/2)),T(box(w+.18,.13,.06,2,.012,4),(0,-.03,-h/2-.06))]+[T(box(.07,.09,h,2,.012,5+s),(s*(w/2+.03),-.02,-h/2)) for s in(-1,1)]+[T(box(.022,.04,h),(k*w/3-w/6*0,-.01,-h/2)) for k in(-.5,.5)]+[T(box(w,.04,.022),(0,-.01,0))]
    mesh('wf',*join(*P),fr,parent=e,bevel=.008,seg=1); return e
def door(par,x,y,z,yaw,w=.78,h=1.55,col=(.10,.27,.27)):
    e=empty((x,y,z),(0,0,yaw),parent=par); md=paint('door%.2f'%col[0],col,.65,.2,.13,scale=5)
    mesh('dp',*join(*[T(box(w/4-.012,.06,h*(1-.004*i),2,.01,i),(-w/2+w/8+i*w/4,-.015,0)) for i in range(4)]+[T(box(w,.05,.09,1),(0,-.05,zz)) for zz in(.28,h-.36)]),md,parent=e,bevel=.008,seg=1)
    mesh('df',*join(*[T(box(.10,.15,h+.08,2,.015,s),(s*(w/2+.05),-.03,0)) for s in(-1,1)]+[T(box(w+.32,.17,.12,2,.015,8),(0,-.03,h+.02))]),wood('frame',(.24,.12,.055),(.10,.045,.02)),parent=e,bevel=.012,seg=1); return e
def house(loc,yaw,w=3.,d=2.8,h=2.6,seed=0,win=2,lit=None,dr=True,up=False):
    e=empty(loc,(0,0,yaw)); r=random.Random(seed); m=plaster(seed)
    def block(w,d,h,z,seed):
        o=mesh('wall',*box(w,d,h,7,.09,seed,z,.05),m,parent=e,smooth=True,bevel=0); b=o.modifiers.new('b','BEVEL'); b.width=.07; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.7; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); 
        q=.955; P=[]
        for sx,sy,ww,dd in((0,-1,w*q,.17),(0,1,w*q,.17),(-1,0,.17,d*q),(1,0,.17,d*q)): P.append(T(box(ww,dd,.26,4,.04,seed+3),(sx*(w*q/2-.085),sy*(d*q/2-.085),z+h-.02)))
        mesh('par',*join(*P),m,parent=e,bevel=.045)
        n=max(2,int(w/.62)); mesh('beam',*join(*[tube((-w*.4+i*w*.8/(n-1),-d*q/2-.24,z+h-.28),(-w*.4+i*w*.8/(n-1),-d*q/2+.1,z+h-.27),.05,.055,7,.06,i) for i in range(n)]),wood('beam',(.30,.16,.08)),parent=e)
    block(w,d,h,0,seed); e2=None
    if up: block(w*.6,d*.7,h*.62,h,seed+11); window(e,0,-d*.7*.49,h+h*.33,0,.36,.48)
    f=-d/2+.02; dx=r.choice([-1,1])*w*.24 if dr else 0
    if dr: door(e,dx,f,0,0,col=r.choice([(.10,.27,.27),(.30,.12,.06),(.12,.22,.36),(.34,.24,.12)]))
    if win>=1: window(e,-dx if dr else 0,f+.02,h*.56,0,lit=lit)
    if win>=2: window(e,w/2-.05,0,h*.56,math.pi/2); window(e,-w/2+.05,.2,h*.56,-math.pi/2)
    return e
def palm(loc,h=4.,seed=0,sc=1):
    e=empty(loc,sc=sc); r=random.Random(seed); lean=Vector((r.uniform(-.5,.5),r.uniform(-.3,.3),0)); P=[]; n=11
    for i in range(n): t0,t1=i/n,(i+1)/n; p=lean*t0*t0+Vector((0,0,h*t0)); q=lean*t1*t1+Vector((0,0,h*t1)); P.append(tube(p,q,.13-.04*t0,.165-.045*t0,8,.05,i+seed))
    mesh('trunk',*join(*P),wood('ptrunk',(.33,.21,.12),(.15,.09,.05)),parent=e); top=lean+Vector((0,0,h)); L=[]
    for k in range(17):
        a=k*2.4+r.uniform(-.2,.2); up=r.uniform(.15,.95); ln=r.uniform(1.4,1.95); V=[];F=[]; m=9
        for i in range(m+1):
            t=i/m; x=ln*t*math.cos(up*.8)*(1-.12*t); z=ln*(math.sin(up)*t-1.05*t*t*(1.15-up*.35)); wd=.21*math.sin(math.pi*min(1,.12+t*.92))**.7+.012
            for s in(-1,0,1): V.append((x,s*wd*(1 if i%2 else .74),z-abs(s)*wd*.55))
        for i in range(m):
            for s in(0,1): F.append((i*3+s,i*3+s+1,i*3+s+4,i*3+s+3))
        L.append(T((V,F),top,(0,0,a)))
    o=mesh('leaf',*join(*L),paint('leaf',(.085,.17,.055),.6,.35,0,scale=3,bump=.1),parent=e); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.012
    for k in range(5): a=k*1.3; mesh('date',*T(ico(.10,1,.1,k),top+Vector((.17*math.cos(a),.17*math.sin(a),-.16))),paint('dates',(.22,.07,.02)),parent=e)
    return e
def pot(loc,sc=1,col=(.48,.20,.10),seed=0):
    return mesh('pot',*lathe([(.10,0),(.17,.05),(.21,.17),(.19,.30),(.10,.39),(.085,.43),(.115,.47),(.09,.47),(.07,.41)],14,.02,seed,close=False),paint('clay%.2f'%col[0],col,.7,.18,0,scale=5),loc=loc,sc=sc,smooth=True)
def lamp(loc,sc=1,st=40,col=(1,.52,.18),rad=.05):
    """small clay oil lamp with a real flame"""
    e=empty(loc,sc=sc); mesh('lm',*join(lathe([(.07,0),(.12,.03),(.135,.07),(.10,.11),(.045,.12)],12,.02,1),T(ico(.05,2,.03,1,(.8,1.7,.6)),(0,.15,.07))),paint('lampclay',(.34,.15,.07),.55),parent=e,smooth=True)
    fl=mesh('fl',*lathe([(.004,0),(.026,.035),(.024,.07),(.010,.125),(.001,.16)],10),emit('flame',(1,.50,.13),30),loc=(0,.21,.095),parent=e,smooth=True); fl.visible_shadow=False
    l=bpy.data.lights.new('l','POINT'); l.energy=st; l.color=col; l.shadow_soft_size=rad; o=bpy.data.objects.new('l',l); C.objects.link(o); o.parent=e; o.location=(0,.21,.24); e['x']=1; return e,l,fl
def light(kind,loc,to,en,col=(1,1,1),size=1.,spot=1.,blend=.5):
    l=bpy.data.lights.new('L',kind); l.energy=en; l.color=col
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=spot; l.spot_blend=blend
    o=bpy.data.objects.new('L',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
FONTS={}
def text(s,loc,size,rot=(math.pi/2,0,0),font='DMSerifDisplay-Regular',st=2.2,col=(1,.985,.96),align='CENTER',name=None):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s
    if font not in FONTS or FONTS[font].name not in bpy.data.fonts: FONTS[font]=bpy.data.fonts.load(os.path.join(HERE,'fonts',font+'.ttf'))
    cu.font=FONTS[font]; cu.size=size; cu.align_x=align; cu.align_y='CENTER'; m,nt=_new('tx'); e=nt.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.name='A'; mx.inputs[0].default_value=1; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0],o.inputs[0]); cu.materials.append(m)
    ob=bpy.data.objects.new('t',cu); C.objects.link(ob); ob.location=loc; ob.rotation_euler=rot; ob.visible_diffuse=False; ob.visible_glossy=False; ob.visible_shadow=False; ob['a']=1; ob.data['m']=m.name; return ob
def alpha(ob): return ob.data.materials[0].node_tree.nodes['A'].inputs[0]
def camera(fstop=2.8,lens=40):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); C.objects.link(o); S.camera=o; c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.clip_end=2000; c.clip_start=.02; return o
# ---------- time helpers
def cl(x,a=0,b=1): return max(a,min(b,x))
def sm(t,a,b): x=cl((t-a)/(b-a)) if b>a else float(t>=a); return x*x*(3-2*x)
def so(t,a,b): x=cl((t-a)/(b-a)); return 1-(1-x)**3
def lerp(a,b,x): return a+(b-a)*x
def vl(a,b,x): return Vector(a).lerp(Vector(b),x)
def path(keys,t):
    """smooth pass through (time,value) keys"""
    if t<=keys[0][0]: return Vector(keys[0][1])
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if t<=b: return vl(p,q,sm(t,a,b))
    return Vector(keys[-1][1])
ANIM=[]
def bake(D,upd):
    """upd(t) sets values and returns the list of (owner,path) that move"""
    n=max(2,round(D*FPS)); S.frame_start,S.frame_end=1,n
    return n
def look(cam,loc,to,roll=0,fd=None,lens=None):
    cam.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); e=q.to_euler(); cam.rotation_euler=e
    if roll: cam.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler()
    cam.data.dof.focus_distance=fd if fd else (Vector(to)-Vector(loc)).length
    if lens: cam.data.lens=lens
def walk(f,t,sp=1.9,amt=1.):
    """small puppet walk"""
    p=t*sp*math.pi; f.body.location.z=.022*abs(math.sin(p))*amt; f.body.rotation_euler=(.03*amt,.045*math.sin(p)*amt,.05*math.sin(p)*amt)
    for s in(-1,1): f.arm[s].rotation_euler=(.10+.38*s*math.sin(p)*amt,-s*.10,0)
def idle(f,t,a=1.):
    k=f.seed; f.body.rotation_euler=(.012*math.sin(t*1.1+k)*a,.010*math.sin(t*.8+k*2)*a,0); f.neck.rotation_euler.x=getattr(f,'nx',0)+.03*math.sin(t*.9+k*3)*a

def fogamt(v):
    for n in FOGN: n.inputs[4].default_value=v
def sky(col,st=1.,amb=(.6,.68,.8),ambst=.3):
    """what the camera sees behind everything, separate from the light it gives"""
    nt=S.world.node_tree; b=nt.nodes['Background']; o=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0]; b.inputs[0].default_value=(*amb,1); b.inputs[1].default_value=ambst; b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(*col,1); b2.inputs[1].default_value=st; lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
